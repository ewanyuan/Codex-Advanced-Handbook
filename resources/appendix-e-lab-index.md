# 附录E｜本书连续实战配套资源索引

当前仓库在 [Codex_Lab](../Codex_Lab/README.md) 中保留 v1.3 连续实战参考程序，任务与书稿 V1.29.3 对应。请按[仓库首页](../README.md)的提示词让Codex获取资料，打开 Codex_Lab/my-project；所有教学数据为虚构。

## E.1 按章节选取实战材料

- [ch01](../Codex_Lab/ch01/README.md)（1.4）　从功能地图了解Codex，无需安装全部扩展软件。
- [ch02](../Codex_Lab/ch02/README.md)（2.5）　在Codex中打开my-project，整理顾客咨询并比较模型与推理配置。
- [ch03](../Codex_Lab/ch03/README.md)（3.5）　加入店铺业务资料，比较信息供给带来的差异。
- [ch04](../Codex_Lab/ch04/README.md)（4.6）　配备只读订单查询、MCP示例和Skill；独立实验/包含能力诊断、工具调用、经营分析Skill、视频MCP和软件交付实验。
- [ch05](../Codex_Lab/ch05/README.md)（5.7）　建设可在命令行运行的售后咨询智能体。
- [ch06](../Codex_Lab/ch06/README.md)（6.6）　建设只读网页原型。
- [ch07](../Codex_Lab/ch07/README.md)（7.4）　以咨询原型为基础设计售后系统。
- [ch08](../Codex_Lab/ch08/README.md)（8.7）　开发并验收售后系统，验证补寄、换货和预留失败后的重新审批。
- [ch09](../Codex_Lab/ch09/README.md)（9.4）　复现重复办理故障，检查待办与恢复。
- [ch10](../Codex_Lab/ch10/README.md)（10.4）　提取第九章已发布兼容知识为独立共享资产，回归原应用，建设商品咨询助手并验证一次发布、两应用复用。

## E.2 查找配套文件

- [总体说明](../Codex_Lab/README.md)
- [持续建设项目](../Codex_Lab/my-project/)
- [操作手册](../Codex_Lab/操作手册.md)
- [第四章四项补充实验](../Codex_Lab/第四章四项补充实验.md)
- [功能备查](../Codex_Lab/功能备查/)
- [离线验证](../Codex_Lab/verification/)

每章的 README.md、PROMPT.md 和 checkpoint/ 分别对应任务说明、给 Codex 的任务材料和阶段参考成果；以实际目录为准。

## E.3 配置API并运行各章的参考程序

符合条件的Pro会员先按[总体说明](../Codex_Lab/README.md#第4章api实验及第5至10章一次配置后续由codex启动)领取订阅附带的API额度（政策核对日：2026-12-26），在关联API组织中创建密钥。请按总体说明在本机运行 configure_api.py，选择并验证支持Responses API文本及函数工具调用的模型。配置成功后，可请Codex在 Codex_Lab 根目录运行 python start.py --chapter 6，默认真实API调用；macOS/Linux可用 python3，无法使用API时显式添加 --offline。遇到429按程序具体提示处理余额、支出上限或请求频率，不必一概充值。

## 补充实验与CLI

第3章会话交接参考：ch03/materials/待办事项_参考.md。第4章独立实验：ch04/独立实验/07_网页资料与界面操作。CLI安装、会话及故障处理见[附录F](appendix-f-cli-guide.md)。

第10章的参考程序启动须先按10.4.2从第9章已发布S01的数据库提取出独立业务库与正式知识库，再按10.4.3指定 --db 和 --knowledge-db 启动。详见 [第10章操作说明](../Codex_Lab/ch10/README.md)。
