# A.13 用AI辅助科研与专题研究
科研和专题研究通常需要从许多论文中追踪某个问题，还要比较研究条件、核对引用和复现计算。文献管理、文档解析以及研究报告工具，可以将Codex获得的信息、执行的计算和最终结论组织起来。


## 文献管理及原文检索

- [zotero/zotero](https://github.com/zotero/zotero)  [API/文献管理；★ 16,296；AGPL-3.0；例外见源码] [许可说明](https://www.zotero.org/support/dev/source_code)　保存文献记录、附件及批注，Codex可通过相关API或导出的书目、笔记整理专题资料。
- [54yyyu/zotero-mcp](https://github.com/54yyyu/zotero-mcp)  [MCP；★ 6,569；MIT]　社区Zotero桥接，提供搜索、读取文献记录与相关资料的工具，让Codex在有权访问的文献库中查找内容。
- [docling-project/docling](https://github.com/docling-project/docling)  [Python；★ 72,420；MIT]　解析论文PDF中的正文和版面结构，方便Codex提取研究条件与结果，并与原始文档对照。

## 研究计算与可重复生成的报告

- [jupyterlab/jupyterlab](https://github.com/jupyterlab/jupyterlab)  [笔记本；★ 15,468；BSD-3-Clause]　将数据处理程序、计算过程及结果保存在一起，让Codex可以重新运行分析并检查实际输出。
- [quarto-dev/quarto-cli](https://github.com/quarto-dev/quarto-cli)  [CLI；★ 6,299；MIT（例外见COPYRIGHT）] [许可说明](https://github.com/quarto-dev/quarto-cli/blob/main/COPYRIGHT)　将研究说明、分析代码、图表与参考文献组织成可导出的研究报告、网页或文档。

## 综合应用

研究某项技术的发展时，可以让Codex先通过Zotero MCP查询自己收集的文献，利用Docling提取可访问论文的重要段落和表格，再比较不同研究的样本、方法及结论。对拥有开放数据的研究，还能在JupyterLab中尝试复现图表或计算，最后由Quarto将文献引用、研究说明和可重复执行的分析程序汇成报告。Zotero仍负责保存文献与原始出处。
