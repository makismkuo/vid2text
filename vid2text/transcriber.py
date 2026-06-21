"""语音转文字模块 - 支持 openai-whisper 和 faster-whisper"""

import time
import re

from opencc import OpenCC

_t2s = OpenCC("t2s")  # 繁体→简体


def _format_timestamp(seconds: float) -> str:
    """将秒数转为 SRT 风格时间戳 00:00.0"""
    m, s = divmod(seconds, 60)
    return f"{int(m):02d}:{s:05.2f}"


def transcribe(
    audio_path: str,
    engine: str = "auto",
    model_size: str = "medium",
    language: str = "zh",
    output_format: str = "text",
):
    """
    转写音频文件。

    Args:
        audio_path: WAV 文件路径
        engine: "whisper" (openai), "faster" (faster-whisper), 或 "auto"
        model_size: 模型大小 (tiny/base/small/medium/large)
        language: 语言代码 (zh/yue/en 等)
        output_format: "text" (纯文案), "srt" (带时间戳), "both"

    Returns:
        dict: {"text": "...", "segments": [...], "engine": "..."}
    """
    if engine == "auto":
        # openai-whisper medium 质量更高，作为默认
        engine = "whisper"

    t0 = time.time()
    print(f"  🎤 转写中 (engine={engine}, model={model_size}, lang={language})...")

    if engine == "whisper":
        result = _transcribe_whisper(audio_path, model_size, language)
    elif engine == "faster":
        result = _transcribe_faster(audio_path, model_size, language)
    else:
        raise ValueError(f"未知引擎: {engine}")

    elapsed = time.time() - t0
    print(f"  ✓ 转写完成 ({len(result['segments'])} 段, 耗时 {elapsed:.1f}s)")

    return result


def _transcribe_whisper(audio_path: str, model_size: str, language: str):
    """使用 openai-whisper"""
    import whisper

    model = whisper.load_model(model_size)
    # 语言映射: zh → Chinese, yue → Chinese (whisper 没有专门的粤语模型)
    whisper_lang = "Chinese" if language in ("zh", "yue") else language
    result = whisper.transcribe(model, audio_path, language=whisper_lang)

    segments = []
    texts = []
    for seg in result["segments"]:
        segments.append({
            "start": seg["start"],
            "end": seg["end"],
            "text": seg["text"].strip(),
        })
        texts.append(seg["text"].strip())

    return {"text": "\n".join(texts), "segments": segments, "engine": "whisper"}


def _transcribe_faster(audio_path: str, model_size: str, language: str):
    """使用 faster-whisper"""
    from faster_whisper import WhisperModel

    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments_gen, info = model.transcribe(audio_path, language=language)

    segments = []
    texts = []
    for seg in segments_gen:
        segments.append({
            "start": seg.start,
            "end": seg.end,
            "text": seg.text.strip(),
        })
        texts.append(seg.text.strip())

    return {"text": "\n".join(texts), "segments": segments, "engine": "faster"}


def simplify_text(text: str) -> str:
    """繁体转简体"""
    return _t2s.convert(text)


def format_output(result, fmt: str = "text", simplify: bool = True) -> str:
    """格式化输出"""
    _text = simplify_text(result["text"]) if simplify else result["text"]
    _segments = result["segments"]
    if simplify:
        _segments = [{**s, "text": simplify_text(s["text"])} for s in _segments]

    if fmt == "text":
        return _text
    elif fmt == "srt":
        lines = []
        for i, seg in enumerate(_segments, 1):
            start = _format_timestamp(seg["start"])
            end = _format_timestamp(seg["end"])
            lines.append(f"{i}")
            lines.append(f"{start} --> {end}")
            lines.append(seg["text"])
            lines.append("")
        return "\n".join(lines)
    elif fmt == "tsv":
        lines = ["start\tend\ttext"]
        for seg in _segments:
            start = _format_timestamp(seg["start"])
            end = _format_timestamp(seg["end"])
            lines.append(f"{start}\t{end}\t{seg['text']}")
        return "\n".join(lines)
    else:
        raise ValueError(f"未知格式: {fmt}")
