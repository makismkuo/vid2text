"""视频下载模块 - 封装 yt-dlp"""

import subprocess
import sys
import os
from pathlib import Path


def download_video(url: str, output_dir: str = "~/Downloads") -> str:
    """
    下载视频，返回下载后的文件路径。
    支持抖音、Twitter/X、B站、YouTube 等 yt-dlp 支持的网站。
    """
    output_dir = os.path.expanduser(output_dir)
    os.makedirs(output_dir, exist_ok=True)

    cmd = [
        sys.executable, "-m", "yt_dlp",
        url,
        "-o", os.path.join(output_dir, "%(title)s.%(ext)s"),
        "--no-playlist",
        "--print", "after_move:filepath",
    ]

    print(f"  ↓ 正在下载: {url}")
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)

    if result.returncode != 0:
        raise RuntimeError(f"下载失败:\n{result.stderr.strip()}")

    filepath = result.stdout.strip().split("\n")[-1].strip()
    if not filepath or not os.path.exists(filepath):
        raise FileNotFoundError(f"下载完成但找不到文件: {filepath}")

    size_mb = os.path.getsize(filepath) / (1024 * 1024)
    print(f"  ✓ 下载完成: {os.path.basename(filepath)} ({size_mb:.1f}MB)")
    return filepath


def extract_audio(video_path: str, output_path: str = None) -> str:
    """
    从视频中提取音频 (16kHz WAV mono)。
    返回音频文件路径。
    """
    if output_path is None:
        base = os.path.splitext(video_path)[0]
        output_path = base + "_audio.wav"

    cmd = [
        "ffmpeg", "-y",
        "-i", video_path,
        "-vn",
        "-acodec", "pcm_s16le",
        "-ar", "16000",
        "-ac", "1",
        output_path,
    ]

    print(f"  ♪ 提取音频...")
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)

    if result.returncode != 0:
        raise RuntimeError(f"音频提取失败:\n{result.stderr.strip()}")

    size_kb = os.path.getsize(output_path) / 1024
    print(f"  ✓ 音频提取完成 ({size_kb:.0f}KB)")
    return output_path
