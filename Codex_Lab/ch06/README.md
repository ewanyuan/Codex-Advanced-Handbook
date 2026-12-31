# 第六章　独立运行的售后咨询网页

在自己的 `my-project` 里按 [6.7 的三条提示词](PROMPT.md) 开发、验收，再为自己通过验收的版本保存本地 Git 标签 `v0.1`。参考程序不替你创建标签。

## 查看参考程序

在 `Codex_Lab` 根目录运行 `python start.py --chapter 6`。默认真实 API 调用可能计费，首次使用见附录 D.2。尚未准备 API 可运行 `python start.py --chapter 6 --offline`。若默认端口被占用，可加 `--port 8770`。

按表 6-9 逐笔咨询。展开工具轨迹，A001 应有杯盖破损记录、库存 0、时效未知，B001 应为周日送达、库存 2 件，C001 需要补充核实。程序只提供建议。

[运行说明](checkpoint/docs/run.md) 包括怎样单独启动、保留命令行查询和验证服务启停。在 `ch06/checkpoint` 运行 `python -m unittest -v` 可离线检查工具、咨询和网页。
