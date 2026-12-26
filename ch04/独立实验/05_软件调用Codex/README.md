在本目录运行 codex exec --skip-git-repo-check --sandbox read-only -o report.md - < PROMPT.md（PowerShell可用 Get-Content -Raw PROMPT.md | codex exec ... -）。需已登录且支持CLI，不执行真实发布。核查报告指出人工验收与回退方案缺失，并保存CLI实际日志。

CH04-013：将本目录作为Codex工作目录，以独立会话运行触发测试任务.json中的正负例，只给模型任务文字，不提供预期。v1.2 已配齐六个独立教学工程，根目录 python lab04.py 14 prepare 自动建立；真实加载证据由运行记录保存。触发测试记录.csv为空白记录，不是实测成绩。

## V1.2补充
本书新增 CH04-005、007、013、014 四项完整配套；从 Codex_Lab 根目录执行 python lab04.py --help，按根目录《第四章四项补充实验.md》操作。05的离线测试不代表模型对照；14/15真实CLI需已登录并支持相应模式。

### 项目管理实验（配套v1.3）
在配套根目录运行 `python lab04.py 15`。程序实际读取 project_review/ 中五个指定文件，保留 input_snapshot.json 后以只读模式调用 Codex；检查报告须有真实回合完成事件、五个文件证据、合法JSON结构和未修改项目的校验。模型不必自行执行PowerShell读取文件。离线测试不代表在线模型已通过。
