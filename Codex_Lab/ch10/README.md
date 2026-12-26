# 第10章
    提炼共享知识、建设第二款商品咨询应用。

    ## 先使用自己的项目
    在Codex打开自己的my-project，把PROMPT.md中对应任务交给Codex。由Codex按实际路径读取本章所需资料，并负责必要归档、备份、运行和测试；不要覆盖已有成果。读者检查实际结果并确认业务、权限及模型选择。

    ## 参考检查点
    本章可启动完整参考代码；继承前期咨询模块与查询模块。
    python start.py --chapter 10；python -m unittest -v test_lab test_readtools。详细操作见根目录操作手册.md。
    checkpoint/ 是作者提供的完成态参考，不是要求读者把整个目录覆盖到自己的项目。

重复测试请Codex准备独立初始参考副本，确保K04未发布。供应商确认单_K01-K03.json和K04.md位于materials，插件示例manifest位于checkpoint/part-compatibility-plugin/.codex-plugin/plugin.json。

真实AI主线：首次按 Codex_Lab/README.md 运行 configure_api.py 完成本机API配置；以后请本机Codex直接启动本项目（默认真实模型；--live 亦可）。没有调用条件时显式加 --offline，仅体验确定性规则和业务流程。使用自己的项目时以实际运行命令为准；checkpoint 是单独参考，不覆盖已有成果。
