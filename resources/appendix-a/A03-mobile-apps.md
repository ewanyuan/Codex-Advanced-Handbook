# A.3 用AI开发手机应用
AI能够编写手机应用程序，但如果它还能打开模拟器，看到手机屏幕，并亲自点击、输入和滑动，就可以发现许多只看代码时看不出来的界面问题。本方向推荐的工具既能开发手机应用，也能让Codex检查应用实际运行的效果。


## 开发跨平台应用

- [flutter/flutter](https://github.com/flutter/flutter)  [SDK/CLI；★ 181,762；BSD-3-Clause]　使用Dart开发跨平台应用，Codex可编写页面与业务逻辑、调用Flutter运行、测试和构建应用。iOS构建需要相应的Apple开发环境。
- [expo/expo](https://github.com/expo/expo)  [SDK/CLI；★ 54,282；MIT]　基于React Native开发手机应用，支持开发服务器、模拟器及开发构建。熟悉JavaScript和网页开发的读者可研究这条路线。

## 让Codex操作手机并自动测试

- [mobile-next/mobile-mcp](https://github.com/mobile-next/mobile-mcp)  [MCP；★ 11,567；Apache-2.0]　让Codex通过可访问性信息或截图操作Android、iOS设备及模拟器，执行点击、滑动、输入和截图等动作。
- [appium/appium-mcp](https://github.com/appium/appium-mcp)  [MCP；★ 529；Apache-2.0]　将Appium的设备自动化能力提供给AI，适用于需要深入检查原生应用的项目。
- [mobile-dev-inc/Maestro](https://github.com/mobile-dev-inc/Maestro)  [CLI/MCP；★ 16,852；Apache-2.0]　通过可读的流程文件描述应用测试操作和预期结果，Codex可编写并反复执行这些测试流程。

## 综合应用

如果想开发一款随身阅读笔记应用，可让Codex使用Flutter或Expo编写软件，再通过Mobile MCP或Appium MCP打开模拟器，实际检查录入笔记、键盘弹出、保存和再次打开时的效果。Maestro可以把这些操作保存为自动化测试，以后每次修改应用后重新执行。AI不仅能够开发界面，还能逐渐形成自己检查应用的能力。
