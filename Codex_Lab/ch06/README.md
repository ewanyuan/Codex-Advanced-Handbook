# 第6章
    把已有咨询逻辑变成可独立启动的网页。

    ## 先使用自己的项目
    在Codex打开自己的my-project，把PROMPT.md中对应任务交给Codex。由Codex按实际路径读取本章所需资料，并负责必要归档、备份、运行和测试；不要覆盖已有成果。读者检查实际结果并确认业务、权限及模型选择。

    ## 参考检查点
    readtools、agent和只读服务从上一章延续，新增HTTP服务。
    双击checkpoint/start.bat或 python start.py。
    checkpoint/ 是作者提供的完成态参考，不是要求读者把整个目录覆盖到自己的项目。

真实AI主线：首次按 Codex_Lab/README.md 运行 configure_api.py 完成本机API配置；以后请本机Codex直接启动本项目（默认真实模型；--live 亦可）。没有调用条件时显式加 --offline，仅体验确定性规则和业务流程。使用自己的项目时以实际运行命令为准；checkpoint 是单独参考，不覆盖已有成果。
