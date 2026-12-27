# 第10章参考检查点
第10章通过extract_assets.py从第9章既有正式版本1提取共享知识到独立SQLite库。原售后数据复制到业务库，两个应用复用只读查询；售前不接入售后业务库。根启动器须指定--db和--knowledge-db，--customer-only用于旧应用回归。
