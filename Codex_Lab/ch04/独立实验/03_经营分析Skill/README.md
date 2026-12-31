# 4.4　经营分析 Skill

4.4.1 的表 4-12 可用 [stores_example.csv](stores_example.csv) 复算。未营业期间用 0 表示该类门店对当期销售额的贡献。分别计算全店与两年均正常营业的门店，比较两个变化率。

## 4.4.2　提示词 6

自行创建 Skill 时请使用空白工作副本。要体验已有范例，打开本目录，查看 [.agents/skills/retail-analysis](.agents/skills/retail-analysis) 中的说明、指标口径、脚本和报告模板。

在终端进入 `.agents/skills/retail-analysis`，运行以下命令，应返回 9000 分。

```text
python scripts/net_sales.py --sales-cents 10000 --returns-cents 1000
```

回到本项目，新开会话并显式使用 `retail-analysis`，分别发送 [tasks.json](tasks.json) 中前三项的 `prompt`，保留 `expected` 供事后核对。检查实际加载记录和脚本返回值，核对两区净额、不可比指标以及只给区域汇总时能否判断单店原因。

另做 A/B/C 对照时用 [groups.md](groups.md) 和 [stores_holdout.csv](stores_holdout.csv)。这组数据按月统计，和表 4-12 的年度示例分开使用。触发准确度练习见[第四章独立实验索引](../README.md)。
