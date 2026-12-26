# A.17 用AI开展商业与市场研究
竞品研究往往需要不断查看公开产品信息、整理配置和价格、追踪变化，并形成可核对的比较资料。借助网页访问、公开API和数据分析工具，Codex可以管理一套随信息更新而持续变化的研究资料。


## 收集公开的产品和市场信息

- [unclecode/crawl4ai](https://github.com/unclecode/crawl4ai)  [Python/API；★ 89,393；Apache-2.0]　把可合法获取的网页内容转换成结构化文本，Codex可利用它从多篇资料中提取所需数据与来源。
- [microsoft/playwright-mcp](https://github.com/microsoft/playwright-mcp)  [MCP；★ 41,440；Apache-2.0]　在浏览器内实际查看产品页和公开信息，并获取页面状态或截图，适合探索和检查少量关键资料。
- [public-apis/public-apis](https://github.com/public-apis/public-apis)  [资源目录；★ 506,212；MIT]　收录众多领域公开API的线索，Codex可据此研究可适用的数据接口及其现行使用条件。

## 比较资料与制作图表

- [duckdb/duckdb](https://github.com/duckdb/duckdb)  [SQL；★ 44,406；MIT]　整理产品名称、规格、价格、币种和采集日期，利用一致的字段进行比较。
- [apache/echarts](https://github.com/apache/echarts)  [JavaScript；★ 68,037；Apache-2.0]　创建价格分布、配置对比、市场变化等交互式图表，Codex可让图表与实际数据记录相连。

## 综合应用

例如长期研究某类扫描仪的产品变化，可以让Codex从Public APIs中寻找适用数据接口，利用Crawl4AI整理经许可获取的产品公开资料，再通过Playwright MCP在浏览器中核对重点产品的规格和页面信息。将资料保存到DuckDB后，利用ECharts生成价格与规格对比页面。随着资料逐次更新，读者能看到不同型号参数及价格的实际变化，而不只是一次性的行业分析。
