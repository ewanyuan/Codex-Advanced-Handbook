# 第四章　给 AI 配扩展坞

## 在独立目录练习

[独立实验索引](独立实验/README.md)按正文提示词 1–6 列出工作目录、命令和验收方法。建模素材在[独立案例](独立案例/README.md)，经营分析 Skill 和视频 MCP 在各自的实验目录。所有实验均与 `my-project` 分开。

## 在同一网店项目继续开发

回到第三章的 `my-project`，按[第 4.5.3 节提示词 7–9](PROMPT.md)创建只读查询、可选的 `shop-readonly` MCP 和售后核查 Skill。若需要从本章开始，按附录 D.1 建立 [ch03/checkpoint](../ch03/checkpoint) 的独立副本。

要核对参考程序，在 `ch04/checkpoint` 打开终端，依次运行以下命令。

```text
python readtools.py B001
python readtools.py NO
python -m unittest -v test_readtools
```

表 4-20 中 B001 应显示普通配送预计周日、城西门店 A 库存快照 2 件、资格已核实。NO 应明确返回「订单不存在」。测试会启动一个临时 STDIO 子进程，检查初始化、工具列表和只读查询，不会修改客户端配置。

最后在新会话中核对 [after-sales-review](checkpoint/.agents/skills/after-sales-review/SKILL.md) 的实际调用依据。门店库存需要再次确认，整件换货须经经营者批准。没有客户端连接时可先通过命令行练习只读查询，后续章节仍可继续。

其他独立扩展实验见[第四章四项补充实验](../第四章四项补充实验.md)，入口为 `Codex_Lab` 下的 `python lab04.py --help`。
