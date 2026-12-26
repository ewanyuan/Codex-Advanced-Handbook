# A.7 用AI建设个人知识库和阅读工具
许多个人资料分散在PDF、Word、演示文稿和读书笔记中。给Codex配备文档解析、检索和来源追溯能力，就可以进一步建设能够跨文档查找资料的知识库。


## 读取和转换文档

- [microsoft/markitdown](https://github.com/microsoft/markitdown)  [Python/CLI/MCP组件；★ 204,291；MIT]　将常见办公文档等转成便于AI阅读的Markdown；仓库还提供MCP相关组件，适合直接处理多种文件格式。
- [docling-project/docling](https://github.com/docling-project/docling)  [Python/CLI；★ 72,420；MIT]　面向复杂文档的解析工具，能够提取版面结构、表格等内容，帮助Codex处理普通文本转换难以保留的结构。
- [docling-project/docling-serve](https://github.com/docling-project/docling-serve)  [API；★ 1,983；MIT]　将Docling的文档解析功能部署为服务，方便反复调用或供多个应用使用。

## 让Codex从大量资料中找到相关内容

- [qdrant/qdrant](https://github.com/qdrant/qdrant)  [API/向量数据库；★ 36,182；Apache-2.0]　保存文档的向量及来源等信息，支持相似度和条件检索，需另配嵌入模型。
- [qdrant/mcp-server-qdrant](https://github.com/qdrant/mcp-server-qdrant)  [MCP；★ 1,590；Apache-2.0]　Qdrant官方MCP服务器，让Codex利用其提供的存储与搜索工具访问知识索引。
- [infiniflow/ragflow](https://github.com/infiniflow/ragflow)  [API/平台；★ 95,869；Apache-2.0]　集成文档解析、检索及基于证据问答的知识库环境，适合希望直接利用较完整平台的读者。

## 综合应用

如果想将自己的电子书、报告和笔记组成一个个人研究库，Codex可以使用MarkItDown处理常规文档，用Docling处理版面和表格较复杂的PDF，并将经常使用的解析能力部署为Docling Serve。随后可以把文档内容及原文位置保存到Qdrant，通过Qdrant MCP查询相关资料。也可让Codex利用RAGFlow已有的解析、入库和检索功能建设一套知识库应用，减少自己编写基础设施代码的工作量。
