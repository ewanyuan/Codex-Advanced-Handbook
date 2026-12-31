# 第八章　用系统将AI想法落地

顾客接受换货建议后，经营者要核对依据，门店要确认预留。城西门店 A 无法预留时，顾客和经营者还要分别确认新方案。本章用这两条路径验证售后系统。

## 继续开发自己的项目

在 Codex 中打开上一章的 `my-project`，按[8.6 的提示词](PROMPT.md)先保护原版本，再核对[开发规格](specs/business.md)和[验收条件](specs/acceptance.md)。请 Codex 在独立工作树或副本中开发，保留原咨询功能和已有数据。

## 运行本章参考程序

请 Codex 为 `Codex_Lab` 准备独立副本，保留自己的项目和原有教学数据库。真实模型可能计费，首次使用先按[配套说明](../README.md)完成本机配置。

在 `Codex_Lab` 根目录按所选方式启动。

- 使用真实模型时运行 `python start.py --chapter 8`。
- 仅体验离线规则时运行 `python start.py --chapter 8 --offline`。

先试普通补寄、正常换货和资格不足，再按[运行说明](checkpoint/docs/run.md)使用独立空数据库验证换店和转人工。两次实验沿用读者选择的运行模式。

在 `Codex_Lab/ch08/checkpoint` 目录运行 `python -m unittest -v test_lab test_readtools test_replan` 可执行书中的离线检查。运行 `python -m unittest discover -v` 还会检查原咨询功能。在线答复和实际工具调用需单独验收。

## 分库实验

五份开发规格在 [specs](specs/) 下。学生项目的第七章设计、交接记录与双页草图由读者保留和迁入。使用参考程序时进入 ch08/checkpoint，运行以下第一条命令。完成 A 组、按 Ctrl+C 停止后，再运行第二条。若文件已存在请换新名称。

```text
python start.py --offline --db data/db_exp_a.sqlite
python start.py --offline --db data/db_exp_b.sqlite
```

核对 [验收记录](checkpoint/docs/acceptance-result.md) 时，请将自己的网页、数据库和实际模型结果分开记录。
