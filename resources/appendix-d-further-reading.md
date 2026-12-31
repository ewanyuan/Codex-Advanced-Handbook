# 附录 C.3　进一步学习的公开资料

以下资料可用于追溯正文中的技术原理，或在实际开发中查阅。论文保留英文题名和arXiv编号：在arxiv.org搜索编号即可找到原文。


## D.1 模型原理与能力

- Transformer与注意力　[Attention Is All You Need（2017）](https://arxiv.org/abs/1706.03762)　结合2.1阅读，了解注意力机制及Transformer的原始设计。（arXiv:1706.03762）
- 上下文示例与模型能力　[Language Models are Few-Shot Learners（2020）](https://arxiv.org/abs/2005.14165)　结合第二、三章，理解模型如何利用输入中的示例完成任务。（arXiv:2005.14165）
- 检索增强生成（RAG）　[Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks（2020）](https://arxiv.org/abs/2005.11401)　结合第三章的知识检索讨论，了解早期RAG研究。（arXiv:2005.11401）
- 模型微调（LoRA）　[LoRA: Low-Rank Adaptation of Large Language Models（2021）](https://arxiv.org/abs/2106.09685)　结合第二章，理解调整模型参数与补充上下文的区别。（arXiv:2106.09685）
- 智能体中的推理与行动　[ReAct: Synergizing Reasoning and Acting in Language Models（2022）](https://arxiv.org/abs/2210.03629)　结合第五章，了解将推理与工具行动结合的研究。（arXiv:2210.03629）

## D.2 开发、协议和系统实践

- 开发MCP服务　[modelcontextprotocol/python-sdk](https://github.com/modelcontextprotocol/python-sdk)　MCP官方Python SDK，包含服务器和客户端的使用示例。
- 研究Skill规范源码　[agentskills/agentskills](https://github.com/agentskills/agentskills)　GitHub上的规范和文档源码，便于查看格式、文档变更及讨论。
- 用代码建设智能体　[openai/openai-agents-python](https://github.com/openai/openai-agents-python)　OpenAI官方Agents SDK，包含智能体、工具和追踪等使用示例。
- 调用OpenAI模型接口　[openai/openai-python](https://github.com/openai/openai-python)　OpenAI官方Python SDK，包含模型接口调用及版本说明。
- 学习Git　[Pro Git](https://git-scm.com/book/zh/v2)　中文在线版，可查分支、版本回退及合并。（git-scm.com/book/zh/v2）
- 查Python语法与标准库　[Python官方文档](https://docs.python.org/zh-cn/3/)　选择与本机Python对应的版本，查阅教程、虚拟环境和标准库。（docs.python.org/zh-cn/3/）
- 查SQLite　[SQLite官方文档](https://sqlite.org/docs.html)　查阅本书教学系统涉及的事务、索引和SQL。（sqlite.org/docs.html）
- 测试网页应用　[Playwright](https://playwright.dev/)　在官方站点按使用的编程语言选择文档，查阅页面操作和测试示例。（playwright.dev）
- 了解Web安全风险　[OWASP Top 10](https://owasp.org/projects/top-ten)　Web应用常见安全风险及学习材料。（owasp.org/projects/top-ten）
