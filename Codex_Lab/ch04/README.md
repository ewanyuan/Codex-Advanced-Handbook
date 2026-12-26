# 第4章
    用查询工具、MCP和Skill扩展工作能力。

    ## 先使用自己的项目
    在Codex打开自己的my-project，把PROMPT.md中对应任务交给Codex。由Codex按实际路径读取本章所需资料，并负责必要归档、备份、运行和测试；不要覆盖已有成果。读者检查实际结果并确认业务、权限及模型选择。

    ## 参考检查点
    可运行 readtools.py、MCP服务及技能。
    进入 checkpoint：python readtools.py B001；python -m unittest -v test_readtools。请Codex协助完成MCP配置；若客户端必须由读者确认权限或重启，再按提示操作。
    checkpoint/ 是作者提供的完成态参考，不是要求读者把整个目录覆盖到自己的项目。

## 独立实验（与连续售后案例互不覆盖）
01_能力诊断：python verify.py；02_净销售额API：python api_experiment.py、python compare_departments.py；03_经营分析Skill：见目录README及groups.md；04_视频处理MCP：安装FFmpeg后执行python test_mcp.py；05_软件调用Codex：使用独立目录内PROMPT.md与delivery.md。均位于ch04/独立实验，各自工作目录内执行。真实模型对照另行记录。

## V1.2补充
本书新增 CH04-005、007、013、014 四项完整配套；从 Codex_Lab 根目录执行 python lab04.py --help，按根目录《第四章四项补充实验.md》操作。05的离线测试不代表模型对照；14/15真实CLI需已登录并支持相应模式。
