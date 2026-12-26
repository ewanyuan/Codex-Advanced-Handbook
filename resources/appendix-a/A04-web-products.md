# A.4 用AI建设网站和互联网产品
网上可以找到大量成熟的网页组件、数据库服务和用户管理工具。Codex可以把这些现成能力组合起来，建设具备真实业务功能的网站，并借助浏览器自动化工具检查产品的实际使用效果。


## 网站框架、组件及数据服务

- [vercel/next.js](https://github.com/vercel/next.js)  [框架/CLI；★ 144,024；MIT]　基于React的网站与应用框架，Codex可编写页面、服务端逻辑并构建部署。
- [shadcn-ui/ui](https://github.com/shadcn-ui/ui)  [CLI/组件；★ 131,543；MIT]　将按钮、表单、弹窗、数据表格等界面组件引入项目源代码，方便Codex开发并按需修改。
- [supabase/supabase](https://github.com/supabase/supabase)  [API/CLI；★ 116,333；Apache-2.0]　提供基于PostgreSQL的数据服务、用户身份验证及文件存储等能力；不同组件和托管服务按各自条款使用。

## 让Codex查文档、预览组件和操作网页

- [upstash/context7](https://github.com/upstash/context7)  [MCP；★ 66,925；MIT]　查询技术库的文档与代码示例，帮助Codex了解项目中实际使用的开发接口。
- [storybookjs/storybook](https://github.com/storybookjs/storybook)  [CLI/组件预览；★ 92,091；MIT]　单独展示网页组件及不同状态，便于Codex检查复杂界面中的局部效果。
- [microsoft/playwright-mcp](https://github.com/microsoft/playwright-mcp)  [MCP；★ 41,440；Apache-2.0]　让Codex打开网页、操作真实控件、查看运行结果并截图，还可以将发现的问题转化为自动化测试。

## 综合应用

例如建设一个社团活动报名网站，Codex可以利用Next.js开发网站，使用shadcn/ui构建报名表单和管理页面，通过Supabase保存报名记录并实现登录功能；遇到API使用问题时用Context7查询文档。Storybook适合检查报名表单、名单和提示信息的各种界面状态，Playwright MCP则可以让Codex真正走一遍报名流程，检查访客与管理员的操作结果。
