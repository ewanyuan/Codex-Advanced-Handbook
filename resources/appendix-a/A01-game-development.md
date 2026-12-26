# A.1 用AI开发游戏
用同样的AI模型开发游戏，有人只能做出简单的网页小游戏，有人却可以制作带有三维角色、复杂场景和丰富交互的游戏。差别不仅在于提示词，更在于AI是否能够参与专业游戏工具的工作。下面的项目分别提供游戏开发知识、引擎操作、三维美术和自动试玩能力。


## 游戏开发知识与运行环境

- [gamedev-skills/awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills)  [Skill；★ 17,886；Apache-2.0]　游戏开发技能集合，覆盖多种游戏引擎和开发工种。Codex可读取适合项目的技能，获得有关场景、输入、动画、测试等方面的开发指导。
- [godotengine/godot](https://github.com/godotengine/godot)  [CLI/引擎；★ 122,754；MIT]　开源的2D及3D游戏引擎。Codex可以编写GDScript、制作场景，并通过引擎的命令行运行游戏、读取调试信息。

## 直接操作游戏引擎与三维建模软件

- [CoplayDev/unity-mcp](https://github.com/CoplayDev/unity-mcp)  [MCP；★ 16,963；MIT]　让Codex连接正在运行的Unity编辑器，查看与编辑场景、资源和脚本，从单纯写代码扩展到操作真正的游戏工程。
- [Coding-Solo/godot-mcp](https://github.com/Coding-Solo/godot-mcp)  [MCP；★ 7,322；MIT]　让Codex启动Godot、操作项目与场景、运行游戏并读取调试信息，适合使用Godot开发游戏。
- [ahujasid/mcp-for-blender](https://github.com/ahujasid/mcp-for-blender)  [MCP/插件；★ 41,213；GPL-3.0-or-later（2.4.0起；旧版本MIT）] [许可说明](https://github.com/ahujasid/mcp-for-blender/blob/main/README.md)　原Blender MCP项目，提供Codex插件配置。Codex能够查看Blender场景，编辑三维对象、材质与光照，帮助制作游戏道具和环境模型。
- [blender/blender](https://github.com/blender/blender)  [Python/CLI；★ 24,274；GPL-2.0-or-later；部分模块另有许可] [许可说明](https://www.blender.org/about/license/)　Blender本身也提供Python与命令行接口。Codex可以批量制作模型、渲染预览，并导出供游戏引擎使用的GLB等文件。

## 自动试玩

- [microsoft/playwright-mcp](https://github.com/microsoft/playwright-mcp)  [MCP；★ 41,440；Apache-2.0]　让Codex打开网页游戏，操作页面控件、检查界面和截图，适合验证网页游戏的交互。原生引擎的调试则主要由各自的引擎工具完成。

## 综合应用

例如，你想制作一款有三维角色、可探索场景和任务系统的冒险游戏，可以把游戏开发Skill、Blender MCP和Unity MCP的链接交给Codex，由它使用Skill获取游戏开发知识，在Blender中制作角色和道具，再通过Unity MCP将模型放入场景、调整灯光并实现游戏逻辑。如果使用Godot开发，则可以让Godot MCP承担引擎操作和运行调试。对于网页游戏，还可以配合Playwright MCP，让Codex自行打开游戏检查页面与交互。Unity MCP的仓库展示了AI创建场景的实际过程。
