# 第9章　故障实验与运行管理

## 启动参考程序

以下命令在 `Codex_Lab/ch09/checkpoint` 目录执行，使用 Python 3.10 或更高版本。macOS 和 Linux 可将 `python` 换成 `python3`。

- 真实模型模式默认启用，调用可能计费。先按[配套说明](../../../README.md)在 `Codex_Lab` 根目录完成本机配置，再回到本章的 `checkpoint` 目录运行 `python start.py`。配置或调用失败时，程序不会自动切换为离线模式。
- 要体验离线规则流程，运行 `python start.py --offline`。该模式不调用真实模型。

默认访问 `http://127.0.0.1:8765`。端口占用时可在启动命令后加 `--port 8875`。

在“故障实验”中选择“实际受理成功，但响应丢失”，核对相同请求重试后的受理记录数。检查待办时，可在本目录运行 `python scan_once.py --db data/chapter9.sqlite3`，读取网页使用的同一数据库。

## 保留实验记录

按 Ctrl+C 停止服务。关闭浏览器后服务仍会运行。业务状态保存在 `data/chapter9.sqlite3`，重启会沿用既有记录。要从头实验，请另建不含旧数据库的独立源代码副本，保留原有记录。

## 离线验收

按[验收条件](acceptance.md)核对业务流程。运行本章参考程序的指定测试组可使用以下命令。

```bash
python -m unittest -v test_lab test_readtools
```

运行 `python -m unittest discover -v` 会一并检查 `test_agent.py` 中的咨询回归用例。上述测试使用离线规则或模型协议替身。真实模型的建议和工具调用需要在实际配置的环境中另行验证。
