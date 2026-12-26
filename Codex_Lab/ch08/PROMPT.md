# 第8章｜发给 Codex 的提示词

在 Codex_Lab/my-project 中使用这些任务。文件准备、运行及记录由Codex协助完成，保留读者的已有成果。模型选择、需要授权的操作及业务判断由读者确认。

## 增量开发

如果尚未使用Git，可请Codex初始化本地仓库，并提交当前可运行原型作为基线，无需远程仓库。

请先备份当前可运行的原型，读取 ../ch08/checkpoint/docs 中的business.md、architecture.md、interfaces.md和acceptance.md，与自己的docs/design.md对照；如有冲突，先报告并等待确认。保留已有readtools.py和agent.py，按照确认后的规格增加SQLite业务记录、顾客确认、经营者审批、仓库与门店实际办理的入口。模型只提出建议，程序校验资格和状态，不允许在审批或履约之前声称已办结。默认规则模拟，不连接真实业务。先实现最小业务闭环，再逐项执行验收。

## 审阅本次代码变更

开发完成后，在Codex会话输入 `/review`，选择 Review uncommitted changes；已提交的改动可选择相对于原版本审阅。桌面应用在项目变更区域进入Review，CLI直接查看会话结果。展开文件差异并定位问题。

> 请处理刚才审阅发现的问题，重点检查顾客确认、换货审批和原有查询功能是否符合acceptance.md中的要求。修改完成后重新运行测试。

## 独立验收

在新会话只读检查验收条件及实现，尤其是审批前是否实际受理、未履约是否可以办结、C001是否能被绕过；执行 python -m unittest -v test_readtools test_lab，核对真实模拟业务数据。保存证据、版本和待人工验证事项，不修改规格让测试通过。
