# 接口与状态契约
- query_order：选定订单的核实情况、来源、配送、库存；库存查询不是预留。
- propose_action：只提出补寄/换货；程序保存建议编号和证据，未产生业务受理。
- confirm：必须提交服务端保存的建议编号；创建普通补寄或待审批换货；重复确认返回原申请。
- approve/reject：只接受当前待审批申请编号，批准后受理。
- reserve / reserve_fail：待预留进入已预留/待重新协商。后者不允许履约或办结。
- replan：仅待重新协商的B001；读取新门店查询及原诉求，模型提出新建议。顾客确认后原方案已取消、新申请待审批。原受理记录保留。第二店也失败时无确认库存，转人工。
- exchange：已预留后由模拟门店实际登记，进入待顾客确认。
- ship/deliver：补寄从待寄出到待送达、待顾客确认。
- close：已履约，人员核实问题解决后办结；不允许从待审批、待预留、已预留等状态直接办结。
- progress：按订单读取实际业务记录；返回状态，不生成履约事实。

## 本机 JSON 接口

网页与接口使用同一套业务判断。直接测试时，从售后页面隐藏字段 csrf 取得当前服务凭证，在请求头传 X-CSRF-Token 和 Content-Type: application/json。每次重启后重新获取。这里用角色名模拟岗位，真实部署还须独立验证身份。下列接口均使用 POST。申请编号不含展示用的井号。

| 路径 | 入参及约束 | 成功或拦截 |
|---|---|---|
| /api/requests/confirm | order_id、proposal_id、customer_confirmed（布尔值 true） | 受理补寄或创建待审批换货，初始 version 为 1。资格不足、未确认、建议不匹配返回 403 PRECONDITION_FAILED |
| /api/requests/{id}/approve | actor_role 为 owner、actor_name、proposal_id、decision 为 approve 或 reject、expected_version | 仅待审批有效，批准后进入待预留。换店沿用旧建议或旧 approval_id 返回 403 PROPOSAL_MISMATCH |
| /api/requests/{id}/contact | staff 身份及姓名、contact_note、expected_status、expected_version | 已联系待回执，仍为 pending_reservation |
| /api/requests/{id}/reservation | store 身份、store_name、result 为 reserved 或 failed、expected_version，分别填写 reserve_code 或 failure_reason；可填确认人 actor_name 和期限 deadline | 成功留货记录数量 1 和留货码，失败进入 needs_renegotiation。晚到回执返回 409 STATE_VERSION_CONFLICT |
| /api/requests/{id}/notify-pickup | staff 身份和姓名 | 仅 reserved 且有留货码时允许登记本地模拟通知，未留货返回 403 GATE_BLOCKED |

身份和姓名字段为 actor_role 和 actor_name。状态变更均比对版本与状态。审批和留货接口可由动作推导唯一允许的前置状态，亦可显式传 expected_status。错误响应含 http_status、error_code 与 message，版本冲突还返回 current_status 与 current_version。
