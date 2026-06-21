"""vid2text CLI"""

import argparse
import os
import re
import sys
from datetime import datetime
from pathlib import Path

from . import __version__
from .downloader import download_video, extract_audio
from .transcriber import transcribe, format_output


OBSIDIAN_VAULT = os.path.expanduser("~/Obsidian/素材库")


def _obsidian_note_path(url: str, video_title: str) -> str:
    """生成 Obsidian 笔记文件名"""
    ts = datetime.now().strftime("%Y%m%d_%H%M")
    # 从 URL 提取简短来源标识
    source = "视频"
    if "douyin.com" in url:
        source = "抖音"
    elif "x.com" in url or "twitter.com" in url:
        source = "X"
    elif "bilibili.com" in url or "b23.tv" in url:
        source = "B站"
    elif "youtube.com" in url or "youtu.be" in url:
        source = "YouTube"
    # 标题截取前 30 字符
    clean_title = re.sub(r'[\\/:*?"<>|#]', "", video_title)[:30]
    filename = f"{ts} 【{source}】{clean_title}.md"
    return os.path.join(OBSIDIAN_VAULT, filename)


def _obsidian_content(text: str, url: str, video_title: str) -> str:
    """生成 Obsidian 笔记内容"""
    ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [
        "---",
        f"source: \"{url}\"",
        f"title: \"{video_title}\"",
        f"date: {ts}",
        "tags: [素材库, 视频文案]",
        "---",
        "",
        f"# {video_title}",
        "",
        f"来源: [{url}]({url})",
        "",
        "---",
        "",
        text,
    ]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        prog="vid2text",
        description="视频下载 + 语音转文字工具。支持抖音 / Twitter(X) / B站 / YouTube 等。",
    )
    parser.add_argument("url", help="视频链接")
    parser.add_argument("-o", "--output", help="输出文件路径 (默认: 视频同目录同名.txt)")
    parser.add_argument("--dir", default="~/Downloads", help="下载目录 (默认: ~/Downloads)")
    parser.add_argument("--engine", choices=["whisper", "faster", "auto"], default="auto",
                        help="转写引擎: whisper(高质量), faster(快速), auto(默认=whisper)")
    parser.add_argument("--model", default="medium",
                        help="模型大小: tiny/base/small/medium/large (默认: medium)")
    parser.add_argument("--lang", default="zh", help="语言代码: zh/yue/en (默认: zh)")
    parser.add_argument("--format", choices=["text", "srt", "tsv"], default="text",
                        help="输出格式: text(纯文案), srt(时间戳), tsv(表格) (默认: text)")
    parser.add_argument("--no-download", action="store_true",
                        help="跳过下载，直接转写本地视频文件")
    parser.add_argument("--keep-audio", action="store_true",
                        help="保留提取的音频文件 (默认自动删除)")
    parser.add_argument("--obsidian", action="store_true",
                        help="保存到 Obsidian 素材库 (~/Obsidian/素材库/)")
    parser.add_argument("--version", action="version", version=f"vid2text v{__version__}")

    args = parser.parse_args()

    try:
        _run(args)
    except Exception as e:
        print(f"\n✗ 错误: {e}", file=sys.stderr)
        sys.exit(1)


def _run(args):
    print(f"vid2text v{__version__}")
    print("=" * 40)

    # Step 1: 获取视频
    if args.no_download:
        video_path = args.url
        if not os.path.exists(video_path):
            raise FileNotFoundError(f"文件不存在: {video_path}")
        print(f"  使用本地文件: {os.path.basename(video_path)}")
    else:
        video_path = download_video(args.url, args.dir)

    # Step 2: 提取音频
    audio_path = video_path.rsplit(".", 1)[0] + "_audio.wav"
    extract_audio(video_path, audio_path)

    # Step 3: 转写
    result = transcribe(audio_path, engine=args.engine, model_size=args.model,
                        language=args.lang)

    # Step 4: 输出
    if args.output:
        out_path = args.output
    else:
        out_path = video_path.rsplit(".", 1)[0] + ".txt"

    output_text = format_output(result, args.format)
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(output_text)
        f.write("\n")

    print(f"\n  ✓ 输出文件: {out_path}")
    print(f"  ─────────────────────────")
    print(output_text[:500] + ("..." if len(output_text) > 500 else ""))
    print()

    # Step 5: Obsidian
    if args.obsidian:
        _video_title = os.path.splitext(os.path.basename(video_path))[0]
        note_path = _obsidian_note_path(args.url, _video_title)
        note_content = _obsidian_content(output_text, args.url, _video_title)
        with open(note_path, "w", encoding="utf-8") as f:
            f.write(note_content)
        print(f"  🗂 已存入 Obsidian: {note_path}")

    # Step 6: 清理音频
    if not args.keep_audio and os.path.exists(audio_path):
        os.remove(audio_path)

    print(f"  完成! 文案已保存到: {out_path}")


if __name__ == "__main__":
    main()
