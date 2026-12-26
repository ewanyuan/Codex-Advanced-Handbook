# 工具
基于 fixtures.json 建立 readtools.py，提供 query_order(order_id)、query_compat(product,batch,part) 并允许命令行查询订单。查无记录明确返回未知或不存在，不写数据。
# MCP
将查询开放为本机STDIO MCP。先验证 initialize、tools/list 和 tools/call，确认stdout只输出协议。实际使用Codex时，选择可信本地目录和对应解释器，配置路径为自己的 mcp_server.py 绝对路径，再调用服务；验证访问的确是自己的文件。没有启用MCP时可继续直接命令行。
# Skill
提炼售后核查方法为 .agents/skills/after-sales-review/SKILL.md。使用客户端技能入口或CLI中的 $after-sales-review，检查三笔订单。保留实际工具轨迹。
