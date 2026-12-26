# 07 网页资料与界面操作（4.2.4）

## 公开研究资料
在Codex中打开可写的独立实验目录，使用具备浏览器操作能力的环境。打开 https://openai.com/research/index/，整理最近5篇Research或Publication条目（不含单独产品发布），生成《OpenAI研究成果.xlsx》，列出原标题、日期、中文概括、原文地址。请它核对5条记录、重复链接和实际网页；若访问受限，停止并说明。只有在网站允许自动访问时才研究重复采集工具。

`research_snapshot.json` 是2026-12-26核对的5篇公开条目快照，可请Codex从中生成Excel。以下命令在本目录的独立副本中复现离线筛选，不请求网络：
```
python collect_snapshot.py --from 2026-12-01 --to 2026-12-26 --limit 5
python -m unittest -v test_snapshot
```
预期输出CSV 5条，日期范围缩至12月20日至26日为3条；文件已存在时用新的 --output 路径。不是Codex或在线爬虫的实测结果。

## 表单与网页测试
请Codex准备本目录的独立副本，从该目录运行 `python -m http.server 8878 --bind 127.0.0.1`，打开 `http://127.0.0.1:8878/project_form.html`。端口冲突时由Codex选择其他端口并告知地址。读取 projects.json 第一条，映射“项目责任人”到“负责人”，试填其他字段，先不保存，核对记录数为0。经读者确认后可保存教学记录，再搜索、编辑、删除测试记录。页面刷新会清空内存数据。请Codex结束本次服务并保存实际截图、发现的问题及运行记录。此页面并非真实业务系统，不能证明已经进行了实际Codex浏览器调用。

如本机已有Node.js，可运行 `node test_form.mjs project_form.html` 复核六项网页JavaScript事件逻辑（模拟DOM，不等同真实浏览器）。
