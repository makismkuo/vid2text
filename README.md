# vid2text

一条命令完成：下载视频 → 提取音频 → 语音转文字 → 输出文案。

支持抖音、Twitter/X、B站、YouTube 等主流平台（基于 yt-dlp）。

## 安装

```bash
# 1. 克隆
git clone https://github.com/makismkuo/vid2text.git
cd vid2text

# 2. 安装
pip install -e .

# 3. （可选）安装 faster-whisper 引擎，速度更快但质量略低
pip install -e .[fast]
```

**依赖**：yt-dlp, ffmpeg, openai-whisper（首次跑会自动下载 medium 模型，约 1.4GB）

## 使用

```bash
# 抖音 → 文案
vid2text "https://v.douyin.com/xxxxx/"

# Twitter/X → 文案
vid2text "https://x.com/user/status/12345/video/1"

# 指定输出
vid2text "https://..." -o ~/Desktop/文案.txt

# 输出 SRT 字幕格式
vid2text "https://..." --format srt

# 快速模式（用 faster-whisper base 模型，比默认快 3-4 倍）
vid2text "https://..." --engine faster --model base

# 处理本地视频（跳过下载）
vid2text --no-download ./video.mp4
```

## 参数

| 参数 | 说明 | 默认 |
|------|------|------|
| `--engine` | 转写引擎: whisper / faster / auto | whisper |
| `--model` | 模型: tiny / base / small / medium / large | medium |
| `--lang` | 语言: zh / yue / en | zh |
| `--format` | 输出: text / srt / tsv | text |
| `--no-download` | 处理本地视频 | false |
| `--keep-audio` | 保留临时音频 | false |
| `-o` | 输出路径 | 自动生成 |

## 效果参考

| 引擎 | 模型 | 1分钟视频耗时 | 准确率 |
|------|------|-------------|--------|
| whisper | medium | ~30s | ★★★★★ |
| whisper | base | ~15s | ★★★★ |
| whisper | tiny | ~8s | ★★★ |
| faster | base | ~9s | ★★★ |

## 项目结构

```
vid2text/
├── vid2text/
│   ├── __init__.py      # 版本
│   ├── cli.py           # 命令行入口
│   ├── downloader.py    # 视频下载 + 音频提取
│   └── transcriber.py   # 语音转文字
├── pyproject.toml
└── README.md
```
