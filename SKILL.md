---
name: interview-scope-zh
description: >-
  End-to-end Chinese multimodal video analysis workflow: search & slice source
  videos via youtube-fetch (yt-dlp), transcribe with GPU Whisper large-v3 into
  clean Simplified Chinese, extract MediaPipe eye-line tilt, OpenCV optical flow,
  and librosa pitch/pause metrics on Google Colab T4 GPU, and render a 1080p
  dark forensic HUD MP4 plus structured analysis.json. Use when the user asks
  to analyze dialogue tension, sarcasm/subtext, micro-expressions, or build an
  Interview Scope style annotated video from YouTube or local clips.
---

# Interview Scope 中文版

将任意中文访谈、影视对白或知识视频片段转化为**带客观音画证据的 1080p 深色 HUD 分析视频**与结构化 `analysis.json`。

## 核心 4 步流水线

```text
YouTube / 本地视频切片
  → Whisper large-v3（GPU 简体转写 + 专有名词纠错）
  → MediaPipe 眼线倾角 + OpenCV 嘴部光流 + librosa 基频/响度/静音停顿
  → analysis.json + 1080p 深色 HUD MP4（H.264 Main@L3.1 + AAC 44.1kHz 立体声）
```

## Dependencies

- **`youtube-fetch`**（本仓库 `skills/youtube-fetch/SKILL.md` 已内置便携版）：负责关键词搜片、查看字幕/元数据与合规截取原片片段。
- **本机可选依赖**：`yt-dlp`、`ffmpeg`、`ffprobe`、`uv`（用于本地切片和兼容转码）。
- **云端推荐环境**：Google Colab（**T4 GPU**）+ Google Drive（不占本机磁盘，GPU 跑 `large-v3` 更快）。

## Quick Start

1. **搜索并截取原片片段**（调用 `youtube-fetch` 或本机 CLI）：
   ```bash
   uv run scripts/scope_cli.py slice \
     --url "https://www.youtube.com/watch?v=<VIDEO_ID>" \
     --start "17:00" --end "29:00" \
     --output "./downloads/clip.mp4"
   ```
   *(若所在网络需要代理或 YouTube 登录态，请通过 `--proxy` 与 `--cookies-from-browser` / `--cookies` 显式传入。)*

2. **上传到 Google Drive**：
   * 放入 `MyDrive/interview-scope-zh/input/<your_clip>.mp4`。
   * 上传 `notebooks/interview_scope_zh_colab.ipynb` 并用 **Google Colaboratory** 打开。

3. **在 Colab（T4 GPU）中运行全部 Cell**：
   * 在 Cell 1 配置 `VIDEO_NAME`、`CLIP_START`、`CLIP_END`、`SCENE_TITLE`、`INITIAL_PROMPT`、`CUSTOM_FIX_DICT` 与 `INCLUDE_FINAL_CARD`。
   * 自动完成依赖安装 → 裁剪与音频提取 → `openai-whisper large-v3` + `zhconv` 简体转写 → `librosa` 音高/电平/静音停顿 → `MediaPipe` 眼线倾角 + `OpenCV` Farneback 嘴部光流 → 输出 `output/<prefix>_analysis.json`、`output/<prefix>_interview_scope.mp4` 与 `output/<prefix>_run.log`。

4. **检查摘要统计（本地轻量读取 JSON）**：
   ```bash
   uv run scripts/scope_cli.py summarize \
     --analysis "./output/clip_analysis.json" \
     --output "./output/summary.json"
   ```

## Utility Scripts

| 子命令 | 作用 | 必填参数 |
| :--- | :--- | :--- |
| `slice` | 用 `yt-dlp` 截取指定时间段的 1080p MP4（不整集下载） | `--url` `--start` `--end` `--output` |
| `summarize` | 读取 `analysis.json`，输出核心统计与 5 个高光节点 JSON | `--analysis` `--output` |
| `transcode-ppt` | 将任意 MP4 重编码为全平台兼容的 `H.264 Main@L3.1 + AAC 44.1kHz 立体声 + faststart` | `--input` `--output` |

所有子命令均默认把结构化结果写入 `--output` 指定文件，终端只打印简短状态。

## 科学边界与合规说明

- 本流程提取的基频（Hz）、静音停顿（dBFS）、眼线倾角（°）与嘴部光流（px/fr）**不能证明人物是否在说谎**，仅作为表达张力、停顿节奏与潜台词分析的客观辅助线索。
- 抓取视频请遵守目标平台条款与版权规范；遇到登录/年龄限制或人机验证时，请使用合法授权的 Cookie，不要尝试绕过平台安全校验。

## Common Mistakes

1. **FFmpeg `-ss` 与 `-to` 混用**：把 `-ss` 写在 `-i` 前面时，`-to` 会被当作**持续时长**而非结束时间。本仓库 Notebook 和 `scope_cli.py` 已统一改用显式持续时长 `-t`。
2. **Colab 上 `faster-whisper` 报错 `metadata_errors`**：新版 PyAV 与部分 `faster-whisper` 版本存在参数冲突。Notebook 已默认使用 GPU 版 `openai-whisper (large-v3)` + `zhconv`。
3. **PowerPoint/WPS 无法播放导出的视频**：`av1` 或 `H.264 High` + 单声道 `16kHz` 音频在部分演示软件里无法播放。请使用 `transcode-ppt` 或直接采用 Notebook 默认的 `Main@L3.1 + AAC 44.1kHz 立体声 + faststart` 编码。
4. **原片自带硬字幕时重复叠字幕**：若原片画面底部已有硬字幕，请把识别台词放在右侧卡片内显示，不要叠在画面底部造成双层遮挡。
