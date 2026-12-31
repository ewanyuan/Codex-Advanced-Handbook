# 运行本机只读咨询原型

在本目录使用 Python 3.10 或更新版本。以下命令用同一解释器运行，macOS 或 Linux 可将 `python` 换成 `python3`。

```sh
python -m unittest -v
python start.py --offline
```

打开终端显示的地址，默认是 `http://127.0.0.1:8765`。端口被占用可加 `--port 8770`，不自动打开浏览器可加 `--no-browser`。Windows 也可执行 `start.bat --offline`。

在 A001 和 B001 输入「杯子坏了，周六要出门怎么办？」，在 C001 输入「杯盖破了，可以补寄吗？」。点击「向助手咨询」，再展开「查看工具调用轨迹」，核对每条记录的订单号、资格、配送和库存。网页只给建议，不保存申请。命令行入口仍可单独使用。

```sh
python consult_cli.py --offline --order B001 --message "杯子坏了，周六要出门"
```

要验证模型判断，先在 `Codex_Lab` 执行 `python configure_api.py` 完成附录 D.2 的配置，回到本目录执行 `python start.py`。默认真实调用可能计费，检查页首的模式与模型。调用失败会展示错误，不自动切换为离线模拟。

按 Ctrl+C 停机。在系统独立终端用同一解释器重启后重新查询，不要重新提交上一次的表单。关闭 Codex 后仍能完成真实查询，才通过表 6-10 的独立性验收。
