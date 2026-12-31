# 第七章　从只读咨询到双页静态草图

本章继续使用第六章的咨询原型，新增的是设计交接材料。按 [7.4 的三条提示词](PROMPT.md) 在自己的 `my-project` 中完成练习。以下文件供独立对照，不覆盖练习目录。

## 试用与对照

在 `Codex_Lab` 根目录执行 `python start.py --chapter 7`，默认调用真实 API，可能计费。未按附录 D.2 配置时，可加 `--offline` 验证只读规则。详见 [运行说明](checkpoint/docs/run.md)。

| 交接材料 | 核对内容 |
| --- | --- |
| [原型试用记录](checkpoint/docs/原型试用记录.md) | 先读三笔查询结果，再查还有哪些事必须由人接手 |
| [设计方案](checkpoint/docs/design.md) | 五角色的权限、S0–S5 及三道状态闸门 |
| [顾客进度页](checkpoint/docs/mockups/customer.html) | 先单独看 S3，判断顾客现在能不能出发。切到 S4，找留货码和截止时间 |
| [店员与经营者后台](checkpoint/docs/mockups/staff.html) | 对照两个时刻的批准、预留、通知、核销及记录提供方 |

请在本地双击两个 HTML 文件，按表 7-11 分别切换 S3 和 S4。无需网页服务，无业务写入。GitHub 文件页显示 HTML 源码，请先下载完整仓库。第六章原有测试可在 `ch07/checkpoint` 运行 `python -m unittest -v` 复查。
