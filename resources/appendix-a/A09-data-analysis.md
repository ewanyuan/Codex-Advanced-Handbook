# A.9 用AI进行数据分析与可视化
对于表格、数据库和大量业务记录，Codex可以通过成熟的数据处理工具直接执行计算，再把结果转换为可交互的图表。这样，分析得到的数字来自实际计算，而不是模型根据表格推测的结果。


## 数据查询与处理

- [duckdb/duckdb](https://github.com/duckdb/duckdb)  [SQL/CLI/Python；★ 44,406；MIT]　适合直接查询本地CSV、Parquet等分析文件，Codex可编写SQL完成分组、连接及统计。
- [pola-rs/polars](https://github.com/pola-rs/polars)  [Python/Rust；★ 40,897；MIT]　高效的表格数据处理库，Codex可以编写数据清洗、聚合和连接的程序。
- [pandas-dev/pandas](https://github.com/pandas-dev/pandas)  [Python；★ 50,921；BSD-3-Clause]　常用数据分析库，适合读写表格、处理日期和缺失值、合并及分析数据，拥有丰富的Python生态。
- [motherduckdb/mcp-server-motherduck](https://github.com/motherduckdb/mcp-server-motherduck)  [MCP；★ 549；MIT]　提供DuckDB与MotherDuck相关的查询入口，让Codex通过MCP执行查询；本地与云端数据访问方式依实际配置而异。

## 执行分析程序并展示结果

- [datalayer/jupyter-mcp-server](https://github.com/datalayer/jupyter-mcp-server)  [MCP；★ 1,351；BSD-3-Clause]　将Jupyter笔记本环境连接到AI助手，Codex可编辑或执行代码单元，并读取实际输出。
- [plotly/plotly.py](https://github.com/plotly/plotly.py)  [Python；★ 19,002；MIT]　创建可交互的数据图表，例如收入趋势、分组对比和异常点。Codex可生成HTML图表或分析程序。
- [microsoft/data-formulator](https://github.com/microsoft/data-formulator)  [应用/代码；★ 17,847；MIT]　微软研究院的AI数据探索与可视化项目，适合研究和使用其交互式数据分析界面；并非全部功能都具有现成的Codex调用接口。

## 综合应用

想了解过去一年销售额变化时，Codex可以使用DuckDB直接查询订单文件，或者利用MotherDuck MCP访问相应的数据查询入口；需要清洗与复杂转换时可使用Pandas或Polars。Jupyter MCP能让分析程序和计算结果保存在同一本笔记本中，再由Plotly生成可交互图表。如果希望使用现成的AI可视化分析应用，还可以研究Data Formulator如何让读者在界面中逐步探索不同分析方向。
示例资源：在 GitHub 的 microsoft/data-formulator 仓库中，查看 Releases 中的 0.6 版本发布说明及分析演示。
