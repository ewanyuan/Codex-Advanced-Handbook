# A.5 用AI制作PPT、信息图和知识图示
第一章已介绍过制作PPT的不同方式。借助以下开源项目，Codex既可以生成可继续编辑的演示文件，又可以根据数据和文字描述创建可重复更新的图形。


## 生成演示文件

- [gitbrent/PptxGenJS](https://github.com/gitbrent/PptxGenJS)  [JavaScript；★ 6,498；MIT]　用代码生成PPTX中的文本、形状、表格、图表等可编辑对象，Codex可按已有演示模板批量制作页面。
- [marp-team/marp-cli](https://github.com/marp-team/marp-cli)  [CLI；★ 3,979；MIT]　将Markdown转为幻灯片并导出PDF等格式，适合结构统一、需要周期更新的技术讲义和汇报。

## 制作知识图示与数据图表

- [mermaid-js/mermaid](https://github.com/mermaid-js/mermaid)  [文本/CLI生态；★ 91,633；MIT]　使用文本描述流程图、时序图、状态图和关系图。Codex可以根据业务或系统描述生成这些图的源文件。
- [jgraph/drawio](https://github.com/jgraph/drawio)  [文件格式/编辑器；★ 10,028；Apache-2.0]　适合制作复杂的架构图和自由布局的流程图，Codex可生成或修改图文档，读者也可以继续在编辑器中调整。
- [vega/vega-lite](https://github.com/vega/vega-lite)  [JSON/绘图；★ 5,595；BSD-3-Clause]　按数据与可视化语法生成统计图，Codex可将实际数据转换成图表配置，数据更新时重新绘制。

## 综合应用

如果需要每月制作一份经营汇报，可让Codex读取新的业务数据，调用Vega-Lite生成趋势图和对比图；需要解释业务流程时，可用Mermaid生成关系图，复杂的架构图则用draw.io制作。最后通过PptxGenJS把文字、表格和图形组织成可编辑的PPT。如果汇报更像固定格式的课程讲义或技术简报，也可以采用Marp从Markdown直接生成幻灯片。
示例资源：PptxGenJS 官方 Browser Demo（gitbrent.github.io/PptxGenJS/demo/browser/index.html），可查看可编辑的幻灯片对象及图表。
