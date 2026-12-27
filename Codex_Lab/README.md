# Codex 进阶手册 全书连续实战配套 （V1.29.8书稿配套；v1.3参考程序）
全套数据、商家、产品、业务规则均为虚构教学材料；不连接真实商户、订单、支付、物流。仅在 127.0.0.1 启动。不是生产级认证或公网服务。

## 用自己的项目持续建设
先按仓库根目录 README 获取资料。ch01 为地图，ch02 开始在 Codex 中打开 my-project。每章在同一项目按各章 PROMPT.md 的操作顺序，逐次发送提示词，先验证前一步的成果，再选择下一步；条件不足或失败时只执行对应的分支，必要资料由Codex按相对路径读取、归档，不让读者手动复制，不覆盖个人成果。各章 checkpoint 是作者制作并检查的完成状态，初学者可请Codex准备独立参考副本。

## 已完成的参考版本
ch02–04 有原始表、整理参考结果、项目资料、只读查询工具与 MCP 示例；ch05 是可运行命令行咨询智能体；ch06–07 是只读网页原型；ch08–10 是三个完整参考快照，阶段开关决定启用能力。第9、10章在既有代码上增加知识反馈、受控发布及数据库延续；第8章仍保留原基线。默认数据库独立，第9至10章实战通过 --db 指定同一升级副本。Windows 双击 start.bat（修复了失效 py 启动器问题）；终端也可运行 python start.py --chapter 6，macOS/Linux 用 python3。关闭时 Ctrl+C。Python 3.10+，离线应用使用标准库；真实模型需API访问权限及本机凭据管理依赖。

## 读者实际使用 Codex 与离线验证的区别
第2、3、4、5、7章中标注 Codex 客户端的操作需有当前可用账号、工具、权限；实际模型输出、耗时、子智能体轨迹、Plan mode 记录可请Codex保存，读者核对。配套参考结果不是模型对照实验。第5至10章参考应用默认使用真实模型，按下方说明完成一次本机API配置。没有API条件时加 --offline，明确区分规则流程和模型调用。

## 验证记录
verification/ 保存可重复执行的离线验证脚本；发行包不包含作者的内部日志和历史图源。各章 readme、prompt、checkpoint 和正文路径对应；不要求读者一次安装所有环境。ch01 的原有PPT案例、ch04的建模案例等仍在书中，单独案例素材仅提供本次已有或重新制作的材料，未提供原作者私有文件。

第8—9章默认在自己的checkpoint/data保存模拟数据库。第9章9.4.4已审核发布S01（K01–K03，版本1）；停止第9章服务后，按第10章README.md执行extract_assets.py，生成独立售后业务库与共享知识库，源库保持不变。先回归原客服，随后建设商品咨询助手并复用K02、K03，再审核、预演并发布S02（K04）。重复实验使用新输出路径，不清空已有记录。

## 纸质书操作补充
- 第2章：请Codex从 ../ch02/materials/ 读取原始留言及模型比较记录模板，将两次模型输出直接保存为顾客留言整理表_模型A.csv、顾客留言整理表_模型B.csv；两次推理配置的结果另存为顾客咨询处理建议_配置A.csv、顾客咨询处理建议_配置B.csv。由读者选定后请Codex保存正文指定的标准文件名。ch02/checkpoint是独立人工参考。
- 第3章：在my-project发给Codex的提示词使用 ../ch03/materials/fixtures.json 和 ../ch03/materials/policy.md；由Codex自动归档到项目根目录和docs/，已有文件不直接覆盖。命令行恢复会话用codex resume，分支用codex fork。
- 第4章：进入ch04/独立实验按各目录README运行诊断、净销售额工具、经营分析Skill、视频MCP、软件调用Codex及REA教学程序六组独立材料。API和客户端实验需要实际账号与权限；本包的离线结果仅验证执行层。
- 第7章：在根目录运行 python start.py --chapter 7。
- 第8至10章：切换章节前在旧程序终端Ctrl+C；关闭浏览器不会终止服务。重复测试请Codex准备独立初始副本，保留先前记录。第10章先按10.4.2提取知识，使用 --db <售后业务库路径> --knowledge-db <独立知识库路径> --customer-only 回归原客服；10.4.3省略 --customer-only 启动双入口。若 --port 8770，访问http://localhost:8770、http://localhost:8771。顾客咨询与商品咨询复用同一正式知识库，只有售后客服读取业务库。命令见ch10/README.md。
- 第9章：请Codex进入ch09/checkpoint，运行 python scan_once.py --db data/chapter9.sqlite3，确保与网页使用同一数据库。
- 第10章：ch10/materials/S01.md、供应商确认单_K01-K03.json 与 K04.md；技能见ch10/checkpoint/.agents/skills/part-compatibility/SKILL.md，插件示例见ch10/checkpoint/part-compatibility-plugin/.codex-plugin/plugin.json。
- 可请Codex在根目录运行 `python verification/test_four_labs.py` 作离线验证；其他验证详见 verification/README.md。模型辅助实验需在实际授权环境验证。
- 公开配套入口为 https://github.com/ewanyuan/Codex-Advanced-Handbook；使用许可见本仓库授权说明。

## 第四章四项独立实验
从根目录运行 python lab04.py --help。具体直接操作见《第四章四项补充实验.md》：05 三种工具调用方式，07 REA自有预编译样本，14 六个Skill触发测试项目，15 可操作的项目管理应用。真实API、Codex、REA接入所需权限和依赖分别标注，不把离线夹具或运行记录表称作模型实测。

## 使用条件
有真实模型操作需求时，仅在官方支持且有授权的环境使用。第5—10章首选实际调用模型；仅在使用 --offline 时不需要模型账号。Windows下优先在 PowerShell 执行 `python --version` 再执行 `python start.py --chapter 6`；如使用 py 启动器，则用 `py -3` 替代。macOS/Linux 从终端执行 `python3 start.py --chapter 6`，无需双击脚本。第4章程序调用Codex的实验需另装并认证CLI。

## V1.29实操指引

[附录F：Codex CLI使用手册](../resources/appendix-f-cli-guide.md)。第3章的会话交接文件参考在 ch03/materials；第4章的[网页资料与界面操作](ch04/独立实验/07_网页资料与界面操作/README.md)含离线资料和本地网页。各章提示词与书稿对应，第2章比较模型和推理配置不再要求手工记录，第8章增加代码变更审阅步骤；阶段程序的模型调用及业务判断已更新，教学数据保持不变。

## 第4章API实验及第5至10章：一次配置，后续由Codex启动

1. 在 https://platform.openai.com/settings/organization/billing/ 检查计划使用的API组织的额度及有效期。**截至2026年12月26日的政策**：符合条件且付费满7天的Pro订阅可领取相应的月度API额度，首次领取按本计费周期剩余时间折算。用与ChatGPT订阅相同的邮箱登录API平台，选择自己拥有的API组织，在Billing中找到 Monthly subscription benefit，关联订阅，确认组织后点击 Done。刷新并在 Billing → Credit grants 检查可用余额及有效期；已获有效额度时无需添加付款方式。也可从 https://chatgpt.com/settings/billing 发起关联。入口缺失时先核对订阅、邮箱和组织所有者权限。详情见 https://help.openai.com/en/articles/20001626-api-credits-benefit-for-eligible-chatgpt-subscriptions 。确认后在 https://platform.openai.com/api-keys 选择关联组织下的项目，创建API密钥并复制。ChatGPT登录不等于API授权，真实API可能计费。如果密钥已泄露，请撤销并重新创建。
2. 请本机Codex在 Codex_Lab 根目录检查 Python 3.10+，安装本机凭据管理依赖：

   ```text
   python -m pip install -r requirements-api.txt
   ```

   Windows如果使用py启动器，把python换成py -3；macOS/Linux用python3。若系统Python不允许安装，请Codex创建本地虚拟环境，并确保配置程序、实验、参考项目和自己的应用都用同一个Python解释器。不要把虚拟环境上传GitHub。
3. 仅此一步由读者亲自操作：在文件管理器进入 Codex_Lab，打开本机系统终端（Windows地址栏输入powershell并回车；macOS/Linux在终端cd到该目录）。运行：

   ```text
   python configure_api.py
   ```

   按提示粘贴密钥、回车（不会回显），程序从API取得模型ID列表。参照 https://developers.openai.com/api/docs/models 选择支持Responses API文本与函数工具调用的模型编号，输入y确认两次实际调用（可能计费）。看到“配置成功”才关闭终端。密钥存入Windows凭据管理器、macOS钥匙串或Linux桌面Secret Service/KWallet；本机用户目录 .codex-handbook/api.json 只保存模型ID和凭据索引。Linux需可用、已解锁的桌面凭据服务；不支持时不会退回明文存储。
4. 回到本机Codex，发送：“请在 Codex_Lab 根目录运行 python configure_api.py --status，确认已配置；再运行 python start.py --chapter 5，按B001、‘杯子坏了，周六要出门’完成咨询，展示工具调用与实际结果。” 如果使用虚拟环境，让Codex使用刚才配置时的Python绝对路径。状态检查不联网、不显示密钥；可在一个新终端或新Codex会话中验证，无须设置环境变量。注意系统凭据属于当前本机用户，不会自动传递给云端、其他用户或容器。
5. 第4章真实API实验按独立实验README执行；C组程序化工具调用要求模型明确支持Programmatic Tool Calling，可在配置程序重新选择模型。第5至10章参考程序均自动读取配置；自己的项目使用随配套提供的 api_config.py（第5章提示词要求Codex复制），不读取或打印密钥。首次运行/切换模型时按需要执行 `python configure_api.py --check` 或 `python verification/verify_live.py 5`（真实API，可能计费）；其他章替换章号。检查业务答复，不只检查连接。
6. 真实调用错误不自动降级。HTTP 401检查密钥有效性并重新配置，403/404检查模型权限，429按错误代码区分余额耗尽、计费或额度限制、组织/项目/密钥支出上限及请求频率限制；余额/上限问题须处理后再试，频率问题按提示等待并降低频率，不要因任意429直接充值；配置验证遇到429即停止，处理原因后重新运行，原配置不变；更换密钥/模型时重新运行配置程序，验证通过才替换原配置。没有API条件时明确使用 --offline；无须安装keyring。既有高级用户在未建立本机配置时仍可使用完整的环境变量对 OPENAI_API_KEY 和 OPENAI_MODEL，不与凭据库混用。

API密钥只由用户直接输入配置程序，绝不放进提示词、项目文件、Git、终端命令或网页。不要请求Codex输出或查看密钥。运行 `python verification/verify_all.py` 可检查离线流程；`python verification/test_api_config.py` 验证配置协议与跨进程调用，使用假凭据和本地测试服务，不是在线模型实测。


第四章的独立练习见[第四章独立实验操作指引](第四章独立实验操作指引.md)。第五至十章的验收步骤以各章 PROMPT.md 和[连续实战操作手册](操作手册.md)为准。参考实现与自己的开发版本应分开，不覆盖已有结果。

第八章V1.29.8：新增具体审批证据、实际进度查询、门店预留失败后重新分析与新方案确认/审批的教学路径；在ch08/checkpoint运行 python -m unittest -v test_lab test_readtools test_replan。真实模型需读者以本机配置执行。

第9至10章连续验收（离线、标准库、临时数据库）：在Codex_Lab目录运行 python verification/verify_ch09_ch10.py，检查第9章正式知识、独立资产提取、原应用回归、新应用复用既有知识、预演发布、两入口共享更新、权限拒绝和重启恢复。不调用真实模型，也不访问真实业务数据。
