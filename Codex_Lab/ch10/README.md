# 第10章：复用已经正式发布的知识资产

从 Codex_Lab 根目录执行。先按9.4.3—9.4.4完成第9章参考程序并停止服务，保留原库；S01版本1、K01—K03、B001待预留。若指定过 --db，将实际源库路径代入。两个输出须尚不存在。

```text
python ch10/checkpoint/extract_assets.py --source ch09/checkpoint/data/chapter9.sqlite3 --business-db ch10/checkpoint/data/business.sqlite3 --knowledge-db ch10/checkpoint/data/catalog.sqlite3
python start.py --chapter 10 --db ch10/checkpoint/data/business.sqlite3 --knowledge-db ch10/checkpoint/data/catalog.sqlite3 --customer-only --offline
```

原客服回归验证通过后停止服务，再运行：

```text
python start.py --chapter 10 --db ch10/checkpoint/data/business.sqlite3 --knowledge-db ch10/checkpoint/data/catalog.sqlite3 --offline
```

默认售后 8765、商品咨询 8766；--port 可指定起始端口。商品咨询进程只获得知识库路径，不连接售后库。使用已配置API的真实模式时删除 --offline 或改为 --live，可能计费。配置失败不自动降级。

两个应用先验证已有K02、K03。之后在售后知识管理中准备、审核S02，在两个数据库的独立SQLite备份上预演发布及联合回归，原共享库仍为1；通过后回到正式实验库发布S02一次，两应用均取得K04，正式版本2。重复发布不升版。关闭服务后，同路径重启会保持业务和知识版本。不要清空旧库。

只读查询：在ch10/checkpoint执行 python query_knowledge.py --db data/catalog.sqlite3 --product C500 --batch B --part G1。早期readtools/mcp_server的静态样例不得替代正式知识查询。

验收：根目录 python verification/verify_ch09_ch10.py；本章checkpoint内 python -m unittest discover -v。离线规则和API协议替身不等于真实模型实测。

读者自己的项目以PROMPT.md及操作手册为准，checkpoint是独立参考。

审核 S02 后，正式发布前，在 Codex_Lab 根目录执行以下副本预演。若指定了其他数据路径，请同步替换。核对原库仍为版本 1，副本为版本 2。预演失败请保留原库，先按错误提示核对第九章交接条件。

```text
python ch10/checkpoint/rehearse.py --db ch10/checkpoint/data/business.sqlite3 --knowledge-db ch10/checkpoint/data/catalog.sqlite3
```
