# A.20 建设本地化的个人AI环境
借助Codex工作，并不意味着每个任务都必须由同一个模型完成。可以将一些文件转换、分类、摘要及检索任务安排给自己的本地模型和工具，让Codex负责搭建、连接和维护这样的个人AI环境。


## 本地模型运行

- [ollama/ollama](https://github.com/ollama/ollama)  [CLI/API；★ 191,314；MIT]　提供兼容本地模型的下载、管理及调用接口，Codex可编写程序，比较不同模型处理本地任务的表现。
- [ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp)  [CLI/API；★ 140,605；MIT]　开放权重模型的高效推理实现，适合研究量化、硬件适配及本地模型服务；模型权重有各自的使用许可。

## 个人资料与独立运行服务

- [microsoft/markitdown](https://github.com/microsoft/markitdown)  [Python/CLI；★ 204,291；MIT]　将办公资料转换成容易被模型处理的文本形式，可根据需要采用不同转换方式。
- [qdrant/qdrant](https://github.com/qdrant/qdrant)  [API；★ 36,182；Apache-2.0]　建设本地文档向量索引，保存内容的来源信息，向多个应用提供知识检索能力。
- [docker/compose](https://github.com/docker/compose)  [CLI；★ 39,445；Apache-2.0]　使用配置文件启动和管理多个服务，Codex可以用它组织模型服务、文档转换以及数据服务的部署和运行。

## 综合应用

如果希望在自己的电脑上建立一个个人资料问答助手，Codex可以使用MarkItDown转换文档，将文档内容和出处建立在Qdrant中，再调用Ollama或llama.cpp运行的本地模型处理检索结果。Docker Compose可以将需要长期运行的相关服务组织起来，便于统一启动和维护。这些组件都可以根据任务需要独立替换；本地部署的系统实际是否将数据传给外部模型，还取决于选用的模型、客户端和工具配置。
