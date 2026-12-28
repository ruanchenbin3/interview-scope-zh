# Interview Scope 中文版 Skill

一套可复用的 **AI Agent Skill + Google Colab T4 GPU Notebook + 轻量 CLI**，完整打通从**视频搜索与精准切片**到 **1080p 深色 HUD 仪表盘成片** 的 4 步自动化流水线：

```text
YouTube / 本地视频切片（youtube-fetch / yt-dlp）
  → Whisper large-v3（Colab T4 GPU 简体转写 + 专有名词纠错）
  → MediaPipe 眼线倾角 + OpenCV 嘴部光流 + librosa 基频/响度/静音停顿
  → analysis.json + 1080p 深色 HUD MP4（H.264 Main@L3.1 + AAC 44.1kHz 立体声）
```

> 灵感来自 Kōda 的 `Interview Scope` 概念展示。**科学边界声明**：音高起伏、静音停顿、眼线倾角与光流均**不能证明人在说谎**，仅用于呈现表达张力、节奏变化与潜台词分析的客观辅助证据。

## 目录结构

```text
interview-scope-zh/
├── SKILL.md                           # 主技能定义（核心 4 步 + 依赖 + 避坑指南）
├── skills/
│   └── youtube-fetch/
│       └── SKILL.md                   # 内置的 YouTube 搜索/筛选/切片技能
├── notebooks/
│   └── interview_scope_zh_colab.ipynb # 可直接在 Google Colab（T4 GPU）一键运行的 Notebook
├── scripts/
│   └── scope_cli.py                   # 统一 CLI：slice / summarize / transcode-ppt
└── references/
    └── hud_design_spec.md             # 1080p 深色 HUD 排版规范、配色与排错
```

## 快速开始

### 1. 安装 Skill 到你的 Agent（以 Antigravity / Codex 为例）

```bash
# Antigravity 全局技能目录
cp -r . ~/.gemini/config/skills/interview-scope-zh

# 或者只安装其中的 youtube-fetch
cp -r ./skills/youtube-fetch ~/.gemini/config/skills/youtube-fetch
```

### 2. 使用本地 CLI 精准切片（可选）

前置依赖：`yt-dlp`、`ffmpeg`、`ffprobe`、`uv`。

```bash
# 仅截取目标几分钟（避免下载整集 4K 视频）
uv run scripts/scope_cli.py slice \
  --url "https://www.youtube.com/watch?v=<VIDEO_ID>" \
  --start "17:00" --end "29:00" \
  --output "./downloads/clip.mp4"

# 如需代理或合法登录态：
uv run scripts/scope_cli.py slice \
  --url "https://www.youtube.com/watch?v=<VIDEO_ID>" \
  --start "17:00" --end "29:00" \
  --proxy "http://127.0.0.1:7890" \
  --cookies "./youtube_cookies.txt" \
  --output "./downloads/clip.mp4"
```

### 3. 在 Google Colab（T4 GPU）跑分析与 HUD 渲染

1. 在 Google Drive 创建 `MyDrive/interview-scope-zh/input/` 并上传切片 MP4。
2. 上传并打开 `notebooks/interview_scope_zh_colab.ipynb` → 选择 **T4 GPU**。
3. 修改 Cell 1 参数（`VIDEO_NAME`、`CLIP_START`、`CLIP_END`、`SCENE_TITLE`、`INITIAL_PROMPT`、`CUSTOM_FIX_DICT`、`INCLUDE_FINAL_CARD`）。
4. 点击 **全部运行**，结果自动写入 `MyDrive/interview-scope-zh/output/`：
   * `<prefix>_analysis.json`：逐帧人脸关键点、眼线倾角、嘴部光流、音高基频、响度、静音区间与逐词时间戳台词
   * `<prefix>_interview_scope.mp4`：1080p 深色 HUD 成片（含 5 个定格放大高光卡片 + `±2.5s` 局部音高曲线，兼容 PowerPoint / WPS / Keynote）
   * `<prefix>_run.log`：完整运行日志

### 4. 本地汇总统计 / PPT 视频兼容转码

```bash
# 从 analysis.json 提取关键指标与 5 个高光摘要
uv run scripts/scope_cli.py summarize \
  --analysis "./output/clip_analysis.json" \
  --output "./output/summary.json"

# 将任意 MP4 重编码为 PowerPoint/WPS 全兼容格式
uv run scripts/scope_cli.py transcode-ppt \
  --input "./raw.mp4" \
  --output "./ppt_ready.mp4"
```

## 许可协议

MIT License
