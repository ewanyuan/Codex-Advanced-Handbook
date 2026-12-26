# Codex 进阶手册 全书连续实战配套 （V1.28书稿配套；v1.3参考程序）
全套数据、商家、产品、业务规则均为虚构教学材料；不连接真实商户、订单、支付、物流。仅在 127.0.0.1 启动。不是生产级认证或公网服务。

## 用自己的项目持续建设
先按仓库根目录 README 获取资料。ch01 为地图，ch02 开始在 Codex 中打开 my-project。每章在同一项目继续使用各章 PROMPT.md，必要资料由Codex按相对路径读取、归档，不让读者手动复制，不覆盖个人成果。各章 checkpoint 是作者制作并检查的完成状态，初学者可请Codex准备独立参考副本。

## 已完成的参考版本
ch02–04 有原始表、整理参考结果、项目资料、只读查询工具与 MCP 示例；ch05 是可运行命令行咨询智能体；ch06–07 是只读网页原型；ch08–10 是共享源文件、阶段开关不同的三个完整参考快照，源代码包含后续分支以便对照，不代表第8章已启用第9、10章功能。各阶段数据库独立。Windows 双击 start.bat（修复了失效 py 启动器问题）；终端也可运行 python start.py --chapter 6，macOS/Linux 用 python3。关闭时 Ctrl+C。Python 3.10+，除可选真实接口外无需外部依赖。

## 读者实际使用 Codex 与离线验证的区别
第2、3、4、5、7章中标注 Codex 客户端的操作需有当前可用账号、工具、权限；实际模型输出、耗时、子智能体轨迹、Plan mode 记录可请Codex保存，读者核对。配套参考结果不是模型对照实验。参考应用默认为规则模拟，真实模型模式需自行设置 OPENAI_API_KEY 与 OPENAI_MODEL，可能另行计费；不得把密钥写进项目、对话或日志。设置上述环境变量后，在根目录运行 `python start.py --chapter 6 --live`（其他章节按书中说明）。真实 API 环境本次未验证。规则模拟也不意味着AI理解已经验证。

## 验证记录
verification/ 保存可重复执行的离线验证脚本；发行包不包含作者的内部日志和历史图源。各章 readme、prompt、checkpoint 和正文路径对应；不要求读者一次安装所有环境。ch01 的原有PPT案例、ch04的建模案例等仍在书中，单独案例素材仅提供本次已有或重新制作的材料，未提供原作者私有文件。

第8—10章各参考版本在自己的checkpoint/data保存模拟数据库。若要从头重做实验，请Codex先停止本次服务，再准备独立初始副本，保留原有数据库及个人项目资料。第8、9章只测试当章已学知识，第10章引入经确认的K01–K03与K04发布实验。

## V1.1 纸质书操作补充
- 第2章：请Codex从 ../ch02/materials/ 读取原始留言及模型比较记录模板，将两次模型输出直接保存为顾客留言整理表_模型A.csv、顾客留言整理表_模型B.csv；两次推理配置的结果另存为顾客咨询处理建议_配置A.csv、顾客咨询处理建议_配置B.csv。由读者选定后请Codex保存正文指定的标准文件名。ch02/checkpoint是独立人工参考。
- 第3章：在my-project发给Codex的提示词使用 ../ch03/materials/fixtures.json 和 ../ch03/materials/policy.md；由Codex自动归档到项目根目录和docs/，已有文件不直接覆盖。命令行恢复会话用codex resume，分支用codex fork。
- 第4章：进入ch04/独立实验按各目录README运行诊断、净销售额工具、经营分析Skill、视频MCP、软件调用Codex及REA教学程序六组独立材料。API和客户端实验需要实际账号与权限；本包的离线结果仅验证执行层。
- 第7章：在根目录运行 python start.py --chapter 7。
- 第8至10章：切换章节前在旧程序终端Ctrl+C；关闭浏览器不会终止服务。重复测试请Codex准备独立初始副本，保留先前记录。第10章需两端口均可用，例如 python start.py --chapter 10 --port 8770，访问http://localhost:8770、http://localhost:8771。
- 第9章：请Codex进入ch09/checkpoint，运行 python scan_once.py --db data/chapter9.sqlite3，确保与网页使用同一数据库。
- 第10章：ch10/materials/供应商确认单_K01-K03.json 与 K04.md；技能见ch10/checkpoint/.agents/skills/part-compatibility/SKILL.md，插件示例见ch10/checkpoint/part-compatibility-plugin/.codex-plugin/plugin.json。
- 可请Codex在根目录运行 `python verification/test_four_labs.py` 作离线验证；其他验证详见 verification/README.md。模型辅助实验需在实际授权环境验证。
- 公开配套入口为 https://github.com/ewanyuan/Codex-Advanced-Handbook；使用许可见本仓库授权说明。

## 第四章四项独立实验
从根目录运行 python lab04.py --help。具体直接操作见《第四章四项补充实验.md》：05 三种工具调用方式，07 REA自有预编译样本，14 六个Skill触发测试项目，15 可操作的项目管理应用。真实API、Codex、REA接入所需权限和依赖分别标注，不把离线夹具或运行记录表称作模型实测。

## 使用条件
有真实模型操作需求时，仅在官方支持且有授权的环境使用。第5—10章默认离线参考程序不需要账号。Windows下优先在 PowerShell 执行 `python --version` 再执行 `python start.py --chapter 6`；如使用 py 启动器，则用 `py -3` 替代。macOS/Linux 从终端执行 `python3 start.py --chapter 6`，无需双击脚本。第4章程序调用Codex的实验需另装并认证CLI。

## V1.28实操指引

[附录F：Codex CLI使用手册](../resources/appendix-f-cli-guide.md)。第3章的会话交接文件参考在 ch03/materials；第4章的[网页资料与界面操作](ch04/独立实验/07_网页资料与界面操作/README.md)含离线资料和本地网页。各章提示词与书稿对应，第2章比较模型和推理配置不再要求手工记录，第8章增加代码变更审阅步骤；已有阶段程序和教学数据保持不变。
