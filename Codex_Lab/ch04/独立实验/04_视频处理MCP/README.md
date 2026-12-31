# 4.3.3　用 MCP 查询、裁剪视频并提取 MP3

提示词 5 使用 [video_server.py](video_server.py) 作为 STDIO 服务入口。请先确认本机终端能运行 `ffmpeg` 和 `ffprobe`。所需软件见 [FFmpeg 下载页](https://ffmpeg.org/download.html)。

在本目录运行 `python test_mcp.py`。脚本启动本地服务、初始化连接、列出工具，再通过 MCP 处理 `samples/test.mp4`。这是一段约 30 秒的合成测试视频。若素材缺失，测试会先用 FFmpeg 生成它。

| 工具 | 参数示例 | 如何核对 |
| --- | --- | --- |
| `get_video_info` | `{"file":"test.mp4"}` | 返回时长、画面尺寸和音轨 |
| `trim_video` | `{"file":"test.mp4","start":5,"end":15}` | 约 10 秒，保留视频和音轨 |
| `extract_audio` | `{"file":"test.mp4"}` | 约 30 秒，只有 MP3 音轨 |

测试会用 FFprobe 检查输出，并比较源文件操作前后的 SHA-256。输入限于 `samples` 内的相对路径。时间范围非法、文件不存在或路径越界时应被拒绝。新文件保存到 `outputs`，使用独立名称，不覆盖原件。

测试不会改动全局客户端配置。若获准连接 Codex，在本目录之外使用服务器脚本的绝对路径，例如 `codex mcp add teaching-video -- python "本目录绝对路径/video_server.py"`。在新会话通过 `/mcp` 核对工具，实际调用后保存证据。其他兼容客户端可使用同一 STDIO 入口。

早期实验使用的 `server.py` 仍可单独启动，原工具名为 `video_info`、`clip_video` 和 `extract_audio`。请选择与所用指引匹配的入口。
