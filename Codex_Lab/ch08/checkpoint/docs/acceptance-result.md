# 第八章参考程序离线验收

本记录对应配套程序。读者自行开发时请在工作副本中记录自己的版本及执行结果。

进入 `ch08/checkpoint` 执行 `python -m unittest discover -v`。本轮本地离线测试通过 25 项。使用临时 SQLite 文件、本机回环服务和模拟模型协议，没有调用真实 API。

- A001 确认后免审批进入待寄出，寄出、送达、核实后办结。C001 直调确认返回 403，申请表无新增。
- B001 审批后未留货不能通知出发。店员可登记联系记录，实际留货后能查到 R-802。
- 换店重新确认后，旧申请为 cancelled，版本 4。向旧单补交版本 2 的回执返回 409，沿用先前批准返回 403。双店失败转人工时保留五项交接信息。
- 旧批误用回归入口为 `python -m unittest -v test_replan.V4Tests.test_old_approval_cannot_authorize_new_store_proposal`。

本次未做在线模型验收。读者项目中的独立 /review、基线标签和实际模型响应须按自己运行的证据另记。
