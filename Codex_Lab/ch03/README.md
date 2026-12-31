# 第三章　统筹你的任务信息

在第二章的 `my-project` 中按[第 3.5 节提示词](PROMPT.md)练习。若需要从这里开始，请按附录 D.1 在 `Codex_Lab` 下另建 [ch02/checkpoint](../ch02/checkpoint) 的工作副本。

| 步骤 | 所需资料 | 对照结果 |
| --- | --- | --- |
| 3.5.1 分开存放事实与规则 | [订单、商品与咨询登记](materials/fixtures.json)、[售后规定](materials/policy.md) | [四条留言核查参考](checkpoint/context_answers.md) |
| 3.5.2 在新会话中检查项目指引 | [AGENTS.md 示例](checkpoint/AGENTS.md) | 只问 001 与 006，核对答复是否给出订单与政策依据 |
| 3.5.3 让新会话接续工作 | [待办事项参考](checkpoint/docs/待办事项.md) | 能指出 B001 仍需经营者批准、门店实际预留 |

表 3-8 的 004 没有关联订单。请按留言编号查 `fixtures.json` 中的 `inquiries`，从商品咨询登记获取型号与批次。商品存在、有库存，都不能证明配件适配。

`checkpoint/` 中的分析和待办为人工参考。请保留自己的实际输出，不要整目录覆盖。
