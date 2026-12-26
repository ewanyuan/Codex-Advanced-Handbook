# 视频处理 MCP（CH04-008）
安装 FFmpeg 与 FFprobe（https://ffmpeg.org/download.html），确保可从终端执行。进入本目录，运行 python test_mcp.py。脚本使用30秒测试色块和单频测试信号生成原始视频，真实启动server.py、发现工具、裁剪、提取音频、验证错误和原始文件SHA-256。输出位于outputs/。不覆盖既有文件。
要连接真实Codex：在有权配置MCP的环境执行 codex mcp add teaching-video -- python "本目录绝对路径/server.py"（若实际解释器为python3请替换）；使用 /mcp 或客户端工具列表确认，令Codex调用video_info、clip_video、extract_audio并核实实际工具调用记录。不使用终端直接调用FFmpeg冒充MCP。第二款兼容客户端另按其STDIO配置接入。
