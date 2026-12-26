# A.15 用AI建设企业业务应用
许多企业内部应用都有相似的需要：保存业务对象、提供表单、管理用户权限、形成台账。如果能利用成熟业务框架与已有系统接口，Codex就可以把精力集中在企业特有的业务需求上。


## 业务框架与数据服务

- [frappe/frappe](https://github.com/frappe/frappe)  [Python/JavaScript/API；★ 11,298；MIT]　提供业务数据对象、表单、权限及Web开发基础，Codex可以利用它建设具有自定义业务对象和操作的应用。
- [frappe/erpnext](https://github.com/frappe/erpnext)  [应用/API；★ 42,460；GPL-3.0]　基于Frappe提供采购、库存、订单等现成业务模块，Codex可利用已有数据结构及接口增加与企业流程相关的功能。
- [supabase/supabase](https://github.com/supabase/supabase)  [API/数据库；★ 116,333；Apache-2.0]　为相对独立的业务应用提供数据、身份验证及文件服务，Codex可创建数据表、访问策略和接口。

## 业务规则与开发协作

- [open-policy-agent/opa](https://github.com/open-policy-agent/opa)  [CLI/API；★ 12,636；Apache-2.0]　将访问规则和决策条件写为独立的策略程序，Codex可以编写并测试这些规则，供业务应用调用。
- [github/github-mcp-server](https://github.com/github/github-mcp-server)  [MCP；★ 35,531；MIT]　GitHub官方桥接。Codex在获得授权后可查询项目仓库、问题及代码协作信息，辅助跟踪企业应用的开发与迭代。

## 综合应用

例如建设企业设备维护应用，可让Codex利用Frappe创建设备台账、维护工单和表单；如果企业已有ERPNext，则可以基于现有设备或库存相关模块来扩展。对于规模较小的独立应用，也可以选择Supabase作为数据库及身份验证服务。OPA可用于实现谁能查看、办理和审批工单等规则；GitHub MCP则能帮助Codex关联开发需求、代码修改与问题记录，使业务应用更容易持续完善。
