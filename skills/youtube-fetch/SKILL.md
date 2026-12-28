---
name: youtube-fetch
description: >-
  Search YouTube by keyword, evaluate candidate videos via metadata and
  transcripts to pick genuine knowledge content, download selected videos or
  timestamped slices locally via yt-dlp / yt-dlp-mcp, and organize outputs with
  subtitles and metadata JSON for downstream analysis (such as Interview Scope,
  face tracking, or editing).
---

# YouTube 知识视频搜索与切片工作流

配合 `yt-dlp`（或 `@kevinwatt/yt-dlp-mcp` MCP 服务）完成“**扩大搜索 → 看元数据与字幕筛选 → 精准下载/切片 → 归档**”。

## 推荐前置环境

- 本机安装 `yt-dlp` 与 `ffmpeg`（macOS：`brew install yt-dlp ffmpeg`；Windows：`winget install yt-dlp ffmpeg`）。
- 若使用 MCP 客户端，可配置 `@kevinwatt/yt-dlp-mcp`（环境变量：`YTDLP_DOWNLOADS_DIR`、`YTDLP_DEFAULT_RESOLUTION`、`YTDLP_PROXY`、`YTDLP_COOKIES_FILE` / `YTDLP_COOKIES_FROM_BROWSER`）。

## 标准 4 步执行流程

### 1. 扩大范围搜索候选
- 若使用 MCP：`ytdlp_search_videos`（建议 `maxResults: 8`–`15`）。若未带时间筛选偶发触发人机验证，可加 `uploadDateFilter: "year"` 或 `"month"`。
- 若使用命令行（轻量列表探测，不拉单页播放器）：
  ```bash
  yt-dlp --flat-playlist --print "%(id)s | %(duration_string)s | %(uploader)s | %(title)s" "ytsearch12:<关键词>"
  ```
- 中英文关键词都值得搜：学术/技术原理解析通常英文更全，中文语境/影视/职场分析优先中文。

### 2. 智能筛选（先读信息与字幕，再决定下载）
- 调用 `ytdlp_get_video_metadata_summary`（或 `yt-dlp --dump-json --no-download`）检查时长、频道、发布日期与简介。
- 若有可用字幕，优先读取 `zh-Hans` / `zh` / `en` 纯文本转录稿，排除标题党、纯音乐、营销搬运。
- 面向**情绪/音高/微表情分析**时，优先选择**原声无旁白、近景特写多、背景音乐克制**的片段。

### 3. 下载或精准切片
- 需要整段时下载 1080p MP4（兼容 OpenCV / MediaPipe / PowerPoint）：
  ```bash
  yt-dlp -f "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080]" \
    --merge-output-format mp4 --write-sub --write-info-json \
    -o "<out_dir>/%(id)s.%(ext)s" "<URL>"
  ```
- 只需要长视频中的某几分钟时，优先用 `--download-sections "*MM:SS-MM:SS"` 精准切片，节省时间与磁盘空间。

### 4. 归档规范
建议按 `<downloads_dir>/<topic>/<video_id>/` 存放 `video.mp4`、`*.vtt/*.srt` 和 `*.info.json`，方便后续程序直接遍历。

## 常见问题

- **访问超时（`ffmpeg` / `yt-dlp`）**：`ffmpeg` 默认不继承系统代理；请同时设置环境变量 `http_proxy` / `https_proxy` 并传递 `--proxy`。
- **提示 `Sign in to confirm you're not a bot`**：通过合法的 `--cookies <cookies.txt>` 或 `--cookies-from-browser <browser>` 传递登录态（macOS 上读取 Safari Cookie 容器需给终端或宿主应用授予「完全磁盘访问权限」；更推荐仅导出单个网站的 `cookies.txt`）。
- **字幕下载返回 HTTP 429**：YouTube 对自动机翻字幕（如 `zh-Hans`）限流较严；可先拉取原文自动字幕或下载音轨交给 Whisper 转写。
