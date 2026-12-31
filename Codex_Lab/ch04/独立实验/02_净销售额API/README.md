# 4.1.2　调用现成的命令行程序

在本目录打开 Codex，发送提示词 2。检查执行记录中是否先查看帮助，再使用整数分计算销售 100 元、退货 10 元的净额。也可以手动核对。

```text
python net_sales.py --help
python net_sales.py --sales-cents 10000 --returns-cents 1000
```

程序应返回 `{"net_cents": 9000}`，即 90 元。

## 4.2　工具与批量调用

- `python api_experiment.py` 离线验证通用命令与专用工具执行结果，同时检查净额为负、输入非法两种情况。
- `python compare_departments.py` 检查 20 个部门，严格按降幅大于 10% 筛选，应命中 D02、D04、D07、D10、D18。
- `python compare_modes.py` 默认离线运行，只检查请求和计算流程。三种方式的实际模型调用、覆盖率、耗时和用量对照见[第四章四项补充实验](../../../第四章四项补充实验.md)。

### 可选的真实模型实验

真实调用可能产生费用。获准后按 [Codex_Lab 说明](../../../README.md)配置本机，再使用 `python compare_modes.py --live`，或执行 `python api_experiment.py --live --variant A --repeat 3 --out A.json`，把 A 依次换成 B、C、shell 并更换输出文件名。各任务从独立输入开始，按 `tasks.json` 核对工具选择、参数、错误与最终答复。请妥善保管实际记录。
