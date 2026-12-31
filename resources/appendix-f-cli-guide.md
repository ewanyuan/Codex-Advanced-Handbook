# Codex CLI 分步说明（保留旧版 F 编号）

新版对应[附录 E](appendix-e-cli-guide.md)。

Codex CLI让我们直接在终端中启动项目会话，也能由程序以非交互方式调用Codex。本附录集中介绍从安装、登录到常用命令的操作方式。Windows、macOS和Linux的操作略有差异，命令选项以本机codex --help及官方文档为准。

<a id="install"></a>

## F.1　安装与更新

先打开系统终端（Windows可在开始菜单搜索PowerShell；macOS/Linux打开终端），运行以下命令。能显示版本号直接进入F.2。

```text
codex --version
```

如果没有安装，先从nodejs.org安装受支持的Node.js长期支持版本，重新打开终端。分别运行：

```text
node --version
npm --version
```

两条均能显示版本号后，运行：

```text
npm install -g @openai/codex
```

完成后运行：

```text
codex --version
```

显示版本号即可。找不到命令或PowerShell限制脚本执行，参见F.8。不必重复安装。以后升级时运行：

```text
npm install -g @openai/codex@latest
```

官方CLI安装说明也提供其他方式。[F-1]

<a id="login"></a>

## F.2　登录与检查账号状态

先运行：

```text
codex login
```

在浏览器完成官方登录，再回到原终端运行：

```text
codex login status
```

可使用得到授权的ChatGPT账号；选择API密钥方式的读者则应按官方说明配置密钥与计费，不要把密钥放到提示词或项目文件中。

如果本机浏览器回调无法使用，且账号或组织已启用设备码认证，可尝试：

```text
codex login --device-auth
```

按终端给出的官方地址和设备码完成认证，再运行：

```text
codex login status
```

设备码仅自行使用。若出现Windows套接字访问错误10013，参见F.8；不要为了登录而关闭系统安全防护。[F-2]

<a id="project"></a>

## F.3　打开项目并进行第一次操作

Windows：在资源管理器打开已下载的Codex_Lab/my-project，在地址栏输入powershell并回车。分别执行下列命令：

```text
Get-Location
Get-Command codex
```

macOS/Linux：打开终端，输入cd和一个空格，再将my-project文件夹拖入终端或输入实际路径，回车后分别运行：

```text
pwd
command -v codex
```

只有确认路径是my-project且CLI可用才启动：

```text
codex --sandbox workspace-write --ask-for-approval on-request
```

若本版本参数不同，以本机codex --help核对；也可按默认授权方式运行codex，只授予项目需要的权限。

出现交互输入区后发送：

> **发给 Codex 的提示词**

> 请只读取当前项目中的README.md（如不存在，列出当前目录的文件），告诉我项目的用途和你实际读取的文件。不要修改文件。

预期看到Codex对当前目录的读取记录和回答。若当前目录并非my-project，输入/exit退出后改到正确目录再启动。新建独立项目时，可以在新会话输入/init，请Codex形成初始AGENTS.md；已有项目指引时先阅读，不覆盖原有规则。

<a id="session"></a>

## F.4　继续会话及创建分支

退出交互会话后，在终端执行下列命令，可选择原会话继续，也可从历史会话分出新的讨论。第3章已经安排了一次完整的实际体验。

CLI会话操作速查

| 目的 | 终端命令 | 预期界面或结果 |
| --- | --- | --- |
| 新建会话 | codex | 进入新的交互会话 |
| 选择历史会话继续 | codex resume | 出现历史会话选择入口 |
| 接续最近会话 | codex resume --last | 打开最近的相应会话 |
| 从旧会话创建分支 | codex fork | 选择会话并建立新的讨论分支 |

交互区中输入/exit退出后再运行这些终端命令。会话的分支不是文件的分支，若需要隔离代码修改，应另行使用独立目录或Git工作树。

<a id="commands"></a>

## F.5　交互会话常用命令

下列命令在支持它们的CLI版本中可直接输入交互区。输入/可以查看当前版本提供的命令；不要在PowerShell或普通终端中直接输入这些斜杠命令。

交互命令速查

| 命令 | 用途 |
| --- | --- |
| /model | 查看或选择可用模型及推理配置 |
| /status | 查看当前会话状态 |
| /permissions | 查看或调整本次会话的权限（以实际版本为准） |
| /plan | 进入规划工作方式 |
| /review | 发起代码审阅 |
| /mcp | 查看MCP连接与工具 |
| /subagents | 查看子智能体活动（支持时） |
| /compact | 压缩长会话上下文 |
| /init | 在新项目中形成AGENTS.md初始指引 |
| /exit | 退出交互会话 |

如果某条命令不存在，先查看交互区的命令列表以及codex --help，不需要为了书中的命令强行修改安装环境。[F-3][F-4]

<a id="config"></a>

## F.6　配置与扩展

CLI用户级配置通常位于 ~/.codex/config.toml（Windows中~代表当前用户主目录），受信任的项目还可采用项目内.codex/config.toml。项目规则、Skill则分别保存在AGENTS.md及项目的.agents/skills等目录；这些是不同用途的文件。

常用配置的位置

| 位置 | 主要用途 |
| --- | --- |
| ~/.codex/config.toml | 用户级模型、权限或MCP等配置 |
| .codex/config.toml | 受信任项目范围内的配置 |
| AGENTS.md | 项目工作指引 |
| .agents/skills/ | 当前项目的可复用技能 |

例如，按照第4章接入MCP后，用以下命令查看已经登记的服务。

```text
codex mcp list
codex mcp --help
```

不必手改配置文件来完成每一项设置。需要修改时，先请Codex读取当前配置、说明影响，核对后再修改指定项，并保留备份。[F-4][F-5][F-6]

<a id="exec"></a>

## F.7　由程序非交互调用Codex

为了验证程序能否直接启动Codex并取得结果，先请Codex从my-project准备只含教学说明的独立测试副本，避免覆盖已有日志。在该测试目录打开系统终端，先通过CLI会话确认登录和读文件能力，然后输入/exit退出交互会话。

```text
codex exec --sandbox read-only --skip-git-repo-check --json --output-last-message result.md "只列出当前目录中的文件，不修改文件。" > events.jsonl
```

命令结束后，先不要执行其他命令。Windows PowerShell中执行：

```text
$LASTEXITCODE
```

macOS/Linux中执行：

```text
echo $?
```

输出0表示命令正常退出，其他数值表示失败；再到当前项目目录打开result.md和events.jsonl。前者是最后的答复，后者是JSON Lines事件流，可检查回合、工具及错误事件。仅有输出文件并不代表任务成功，应同时核对退出状态、事件以及答复。 如果退出码不为0、有错误事件或没有有效答复，按F.8排查。

```text
codex exec --help
```

第4章的软件调用实验进一步展示了如何把真实事件与结构化报告放到应用页面。若账号或环境不允许调用，则保留错误并完成离线参考验证，不将模拟结果视作真实模型输出。[F-4]

<a id="help"></a>

## F.8　常见问题

CLI排障速查

| 遇到的问题 | 处理方式 |
| --- | --- |
| 找不到codex命令 | 重新打开终端，检查codex --version；Windows用Get-Command codex，macOS/Linux用command -v codex。确认安装位置在PATH中。 |
| PowerShell阻止脚本执行 | 先检查是否可用codex.cmd或npm.cmd；不为此降低整台计算机的执行策略。 |
| 登录失败（Windows错误10013） | 使用下方命令检查端口；如1455处于系统保留范围，优先尝试获准的设备码认证或联系管理员。 |
| 登录成功但任务报错 | 运行codex login status；检查连接、账号权限、工作目录和实际错误日志。不要提交完整密钥或身份凭据。 |
| MCP未加载 | 运行codex mcp list及会话内/mcp；核对服务器绝对路径、解释器和服务启动错误。 |
| 找不到Python | 输入python --version；macOS/Linux也可检查python3 --version，请Codex选用实际可用的解释器。 |
| 中文日志显示乱码 | 先核实日志文件原本的编码；在Windows PowerShell尝试Get-Content -Encoding UTF8 文件名。不要把显示乱码当作模型答复错误。 |

Windows登录端口排查可在PowerShell运行：

```text
netstat -ano | findstr :1455
netsh interface ipv4 show excludedportrange protocol=tcp
```

第一条用于查看当前连接或监听，第二条列出系统保留范围。没有监听记录不代表端口一定可用。如果1455被系统保留，不要随意删除保留端口或停用网络系统服务。 若账号已启用设备码登录，回到F.2尝试；否则将诊断结果交管理员。

**登录正常但调用失败**

重新运行codex login status；若已登录，读取本次events.jsonl中实际错误，与4.5.2项目检查排障提示词配合。

**MCP未加载**

按4.3.4区分已登记、当前会话已加载及真实调用三个阶段，核对程序和实际路径。

**本机找不到codex**

先在系统终端执行codex --version，确认不在Codex交互区。按F.3对应系统的命令检查路径。若已安装仍找不到，可在正常工作的桌面Codex中发送：

> **发给 Codex 的提示词**

> 请检查本机Codex CLI安装及PATH，提供具体修复步骤，先不修改系统安全设置。

若桌面Codex也不工作，在系统终端完成能操作的只读检查，将错误文字（隐去密钥及身份信息）交技术支持。

查阅官方说明时，可在learn.chatgpt.com的Codex文档中搜索CLI、Authentication、CLI reference、Slash commands、Configuration等标题。本附录的电子版和配套入口位于GitHub仓库resources/appendix-f-cli-guide.md。

## 官方出处

[F-1] OpenAI, Codex CLI. learn.chatgpt.com/docs/codex/cli。

[F-2] OpenAI, Authentication. learn.chatgpt.com/docs/auth?surface=cli。

[F-3] OpenAI, Developer commands. learn.chatgpt.com/docs/developer-commands?surface=cli。

[F-4] OpenAI, CLI reference. learn.chatgpt.com/docs/cli/reference。

[F-5] OpenAI, Configuration basics. learn.chatgpt.com/docs/config-file/config-basic。

[F-6] OpenAI, AGENTS.md. learn.chatgpt.com/docs/agent-configuration/agents-md。

第4章公开资料练习来源：OpenAI, Research index（openai.com/research/index/，核对日期2026-12-26）。
