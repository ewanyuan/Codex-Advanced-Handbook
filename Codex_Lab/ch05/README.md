# 第五章　售后咨询智能体

先在自己的 `my-project` 里按 [5.7 的五条提示词](PROMPT.md) 处理三笔咨询，再用本章 `checkpoint` 对照。不要把参考成品复制到已有练习目录。

## 运行参考程序

在 `Codex_Lab` 根目录执行 `python start.py --chapter 5`，按提示输入订单号和诉求。真实模型调用可能计费，首次使用按附录 D.2 配置。没有 API 时，在命令末尾加 `--offline`。

需要直接指定订单时，进入 `ch05/checkpoint`，执行以下离线示例。

```sh
python -m unittest -v
python start.py --offline --order B001 --message "杯子坏了，周六要出门"
python start.py --offline --order A001 --message "杯盖破了，可以补寄吗？"
python start.py --offline --order C001 --message "杯盖破了，可以补寄吗？"
python start.py --offline --order B001 --message "G1 杯盖能不能用？"
```

移除 `--offline` 即使用配置好的真实模型。查看 `model`、`trace` 和 `calls`，逐项核对模型、查询顺序与工具返回值。离线模式显示 `model: null`，只验证规则。最后一条还会查询配件关系，本章没有正式适配依据，应显示「待核实」。

参考 [三笔咨询记录](checkpoint/docs/三笔咨询记录.md) 和 [三项复核](checkpoint/docs/咨询复核.md) 时，请保留自己运行的结果。子智能体的实际检查记录由你在练习时生成。
