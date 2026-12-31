# 附录 D　连续实战配套资源与 API 配置

## D.1　从哪一章开始

从仓库首页下载或克隆后，打开 [Codex_Lab/my-project](../Codex_Lab/my-project/)。原始资料放在同级的 `chNN/materials/`，`checkpoint/` 是该章结束时的参考成果。中途加入时，可以把上一章的参考成果复制到 `Codex_Lab` 下**另一个新目录**。不要覆盖自己的项目，也不要复制他人的密钥、虚拟环境或运行数据库。第十章需要先在自己的第九章数据库里发布 S01。

| 书中位置 | 开始练习 | 做完后怎么核对 |
|---|---|---|
| 1.3 | [功能地图与全书路线](../Codex_Lab/ch01/README.md) | 了解小明网店各阶段需要交付什么 |
| 2.5 | [顾客留言.csv](../Codex_Lab/ch02/materials/顾客留言.csv) | [整理与处理建议参考](../Codex_Lab/ch02/checkpoint/)保留 20 个编号和原文 |
| 3.5 | [订单与商品快照](../Codex_Lab/ch03/materials/fixtures.json)、[售后制度](../Codex_Lab/ch03/materials/policy.md) | [四条留言](../Codex_Lab/ch03/checkpoint/context_answers.md)中，004 无关联订单，B 批次配 G2 仍需核实 |
| 4.1–4.5 | [建模](../Codex_Lab/ch04/独立案例/)、[独立实验](../Codex_Lab/ch04/独立实验/)、[操作指引](../Codex_Lab/第四章独立实验操作指引.md) | 4.5.3 的[只读工具](../Codex_Lab/ch04/checkpoint/readtools.py)、[MCP](../Codex_Lab/ch04/checkpoint/mcp_server.py) 和 [售后 Skill](../Codex_Lab/ch04/checkpoint/.agents/skills/after-sales-review/SKILL.md) |
| 5.7 | [命令行咨询](../Codex_Lab/ch05/README.md) | A001、B001、C001 的建议应有依据，咨询不产生办理记录 |
| 6.7 | [本机只读网页](../Codex_Lab/ch06/README.md) | 独立启动，检查工具返回值与处理建议 |
| 7.4 | [原型试用记录](../Codex_Lab/ch07/checkpoint/docs/原型试用记录.md)、[方案](../Codex_Lab/ch07/checkpoint/docs/design.md) | 直接用浏览器打开[顾客页](../Codex_Lab/ch07/checkpoint/docs/mockups/customer.html)和[员工页](../Codex_Lab/ch07/checkpoint/docs/mockups/staff.html)的本地副本 |
| 8.6 | [五份开发规格](../Codex_Lab/ch08/specs/)、[分库验收](../Codex_Lab/ch08/README.md) | 分开验证正常办理、资格拦截及预留失败后的重新确认和审批 |
| 9.4 | [故障复现和巡检](../Codex_Lab/ch09/README.md)、[S01](../Codex_Lab/ch09/materials/S01.md) | L001 重试后从两条变为一条，B001 待预留，发布 S01 得到三条正式记录 |
| 10.4 | [提取双库](../Codex_Lab/ch10/README.md)、[K04](../Codex_Lab/ch10/checkpoint/docs/K04.md)、[兼容性 Skill](../Codex_Lab/ch10/checkpoint/.agents/skills/part-compatibility/SKILL.md) | 先单开售后，再开售前。S02 发布后，两边都能查到 B 批次配 G1 的新依据 |

[附录 A 的 20 个方向](appendix-a/README.md)和[离线验收脚本](../Codex_Lab/verification/README.md)可以单独使用。

## D.2　准备运行环境

以下命令从 **Codex_Lab** 执行。使用 Python 3.10 或更高版本。macOS 或 Linux 如果只有 `python3`，将每条命令开头的 `python` 换成 `python3`。不同步骤请使用同一个解释器。

仅体验确定性流程时直接读下面的离线命令。需要实际调用模型时，先核对 API 组织的可用额度、模型权限和费用。只在独立系统终端用配置程序输入自己的密钥，不要把它粘贴进会话、命令行参数或仓库文件。

```shell
python -m pip install -r requirements-api.txt
python configure_api.py
python configure_api.py --status
```

交互配置会查询可用模型，确认后进行连通性和工具调用测试。配置程序将密钥写入系统凭据管理器，用户目录下的 `.codex-handbook/api.json` 保存模型与凭据索引。`--status` 只检查本机状态。运行 `python verification/verify_live.py 5` 会调用真实模型并可能产生费用。

### 从参考程序开始

以下命令**每次选一条**。停止旧服务用 Ctrl+C。第六至九章在浏览器访问 `http://127.0.0.1:8765`。第七章启动的是可交互的只读原型，另附的两张静态草图要从 D.1 的本地文件打开。

```shell
python start.py --chapter 5 --offline
python start.py --chapter 6 --offline
python start.py --chapter 7 --offline
python start.py --chapter 8 --offline
python start.py --chapter 9 --offline
```

准备好 API 后去掉 `--offline` 即按真实模型模式运行。第八章可指定 `--db` 分别写入不同的空教学库。第九章完成 B001 到期待办和 S01 发布后，先停止服务。使用默认路径时可直接核查待办。

```shell
python ch09/checkpoint/scan_once.py --db ch09/checkpoint/data/chapter9.sqlite3
```

### 第十章先提取，再启动

确保第九章原库中 S01 已审核并发布为版本 1。提取命令只执行一次，两个输出文件必须尚不存在。如已有自己的双库，跳到启动步骤。下面每行都是一条完整命令，在 PowerShell 和常见 macOS、Linux 终端中都可以单独执行。

```shell
python ch10/checkpoint/extract_assets.py --source ch09/checkpoint/data/chapter9.sqlite3 --business-db ch10/checkpoint/data/business.sqlite3 --knowledge-db ch10/checkpoint/data/catalog.sqlite3
python start.py --chapter 10 --db ch10/checkpoint/data/business.sqlite3 --knowledge-db ch10/checkpoint/data/catalog.sqlite3 --customer-only --offline
```

先确认 A001 问 G2 得到 K02，B001 问 G2 得到 K03。按 Ctrl+C 停止单入口，再启动售后与售前两端。

```shell
python start.py --chapter 10 --db ch10/checkpoint/data/business.sqlite3 --knowledge-db ch10/checkpoint/data/catalog.sqlite3 --offline
```

用 `http://127.0.0.1:8766` 打开售前助手。按 10.4.3 先在副本预演，再在售后端正式发布 S02。此后 B 批次配 G1 应能查到 K04，知识版本为 2。

```shell
python ch10/checkpoint/query_knowledge.py --db ch10/checkpoint/data/catalog.sqlite3 --product C500 --batch B --part G1
```

只想验证流程时，可直接运行 `python verification/verify_ch09_ch10.py`。它会在临时目录独立完成第九、十章实验，不会替读者创建或更新上述运行库。
