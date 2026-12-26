# A.8 用AI建设个人助理与日常自动化
定时汇总待办、整理文件、生成简报、跟踪网页信息等工作，可以交由自动化平台持续运行。Codex既能帮助设计和创建自动化流程，也能利用MCP访问原来缺少直接连接方式的工具。


## 建设日常自动化流程

- [activepieces/activepieces](https://github.com/activepieces/activepieces)  [工作流/API/MCP；★ 26,292；核心MIT；企业/云功能商业许可] [许可说明](https://github.com/activepieces/activepieces/blob/main/LICENSE)　可连接日常应用、触发任务并串联操作，官方提供MCP接口，社区核心与部分功能开放，企业模块许可另行区分。
- [node-red/node-red](https://github.com/node-red/node-red)  [工作流/API；★ 24,021；Apache-2.0]　通过节点和事件构建工作流，适合本地服务、定时任务及设备信息处理。Codex可以编辑流程JSON及函数节点。
- [czlonkowski/n8n-mcp](https://github.com/czlonkowski/n8n-mcp)  [MCP；★ 23,452；MIT]　为Codex等助手提供n8n节点文档、工作流构建与验证能力。需配套部署n8n；n8n本体采用fair-code许可，而不是OSI标准开源许可。

## 连接网页操作

- [microsoft/playwright-mcp](https://github.com/microsoft/playwright-mcp)  [MCP；★ 41,440；Apache-2.0]　使Codex能够读取网页中的信息、操作表单和截图，扩展对没有专门API的网页应用的访问能力。

## 综合应用

例如想建设个人每周简报助手，Codex可利用Activepieces或Node-RED配置定时任务，收集来自不同应用和本地文件的信息，生成待阅读的周报；使用n8n时，可通过n8n MCP协助查找节点和建设流程。假如某个授权网站没有现成的连接器，还可以通过Playwright MCP读取相关页面，并将已取得的信息纳入简报。持续运行由自动化平台承担，Codex负责配置、修改和检查流程。
