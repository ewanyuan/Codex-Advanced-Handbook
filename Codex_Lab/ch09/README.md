# 第9章
用真实故障实验比较基线和改进。

## 先使用自己的项目
在Codex打开自己的my-project，把PROMPT.md中对应任务交给Codex。由Codex按实际路径读取本章所需资料，并负责必要归档、备份、运行和测试；不要覆盖已有成果。读者检查实际结果并确认业务、权限及模型选择。

## 参考检查点
本章可启动完整参考代码；继承前期咨询模块与查询模块。
在 Codex_Lab 根目录启动 `python start.py --chapter 9`。在 ch09/checkpoint 执行 `python -m unittest -v test_lab test_readtools`。详细操作见根目录操作手册.md。
checkpoint/ 是作者提供的完成态参考，不是要求读者把整个目录覆盖到自己的项目。

真实AI主线：首次按 Codex_Lab/README.md 运行 configure_api.py 完成本机API配置；以后请本机Codex直接启动本项目（默认真实模型；--live 亦可）。没有调用条件时显式加 --offline，仅体验确定性规则和业务流程。使用自己的项目时以实际运行命令为准；checkpoint 是单独参考，不覆盖已有成果。

## 连续衔接第10章
按9.4.3保留B001待预留申请及受理记录；按9.4.4使用知识管理准备S01候选、核对审核并发布，正式版本1。选择A001与B001询问G2，分别取得K02不适配、K03适配。保留实际数据库路径；第10章提取既有正式记录，不覆盖第9章。参考根启动器支持 python start.py --chapter 9 --db <数据库路径>；不传时使用本章默认库。

## 对照表 9-9 和交接记录

在 `ch09/checkpoint` 执行 `python -m unittest -v test_regression`，检查 R01–R10。使用自己的数据库时按 [第九章交接清单](checkpoint/docs/ch09-handover.md) 逐项核对。独立巡检程序只读现有业务库，网页的“运行一次待办检查”会写本地模拟通知和运行日志。
