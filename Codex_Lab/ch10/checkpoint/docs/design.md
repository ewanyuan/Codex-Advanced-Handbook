# 售后系统初步建设方案
现状：第6章网页可以返回有依据的咨询建议，没有实际受理入口和持久化业务记录。
目标：顾客获得商品问题的实际解决；经营者控制整件换货风险；仓库和门店登记实际履约。
首版范围：顾客确认、资格校验、补寄受理、换货人工审批、履约登记、真实状态查询。保留先咨询后决定的边界。尚未核实资格不得办理。待预留不同于已换货，不能提前办结。
架构草案：已有咨询与只读工具 + 业务服务（SQLite）+ 经营者后台 + 仓库门店后台；模型仅提出建议。具体用例、流程、接口和独立验收由第8章形成。
不在首版范围：真实支付、真实顾客、生产级认证、外部真实物流、复杂多店调度。

## 第八章落库映射

- S0 未建单。C001 先补核验资料。S1 只写入建议快照。
- S2 对应 pending_approval。A001 预授权补寄直接进入 pending_shipment。
- S3 对应 pending_reservation。contact_status 在 not_contacted、contacted_waiting 间记录换班进展。每次有效更新都增加一次 version。
- S4 对应 reserved。门店回执须带留货码、门店和经手人。S5 拆成 pending_confirm 和 completed。
- 失败时进入 needs_renegotiation。客户确认新方案后原单 cancelled、新单待独立审批。rejected、cancelled、escalated、completed 均为终态。

## 第七章设计依据

随本章保留[原型试用记录](原型试用记录.md)、[顾客草图](mockups/customer.html)与[后台草图](mockups/staff.html)。[第七章原始设计](../../../ch07/checkpoint/docs/design.md)记录各岗位的职责和 S0–S5。上文为落库后的映射，接口字段和错误码以本章 [接口规格](interfaces.md) 为准。
