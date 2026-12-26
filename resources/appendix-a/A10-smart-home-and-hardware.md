# A.10 用AI管理智能家居与开发小型硬件
AI除了处理电脑里的文件，还可以在获得工具支持后读取传感器数据、开发硬件配置，并参与家庭自动化系统的建设。以下项目既提供成熟的智能家居平台，也提供微控制器开发工具。


## 智能家居连接与自动化

- [home-assistant/core](https://github.com/home-assistant/core)  [API/MCP；★ 93,226；Apache-2.0]　Home Assistant提供设备状态、自动化及服务接口，并有官方MCP服务器集成，可将指定设备及工具连接给支持MCP的客户端。
- [node-red/node-red](https://github.com/node-red/node-red)  [工作流；★ 24,021；Apache-2.0]　以流程方式连接家庭传感器、消息和服务。Codex可以建立根据设备状态产生提醒或定时生成报告的自动化。

## 小型硬件程序与固件

- [esphome/esphome](https://github.com/esphome/esphome)  [YAML/CLI；★ 12,354；运行时代码MIT；其他部分GPL，见LICENSE] [许可说明](https://github.com/esphome/esphome/blob/dev/LICENSE)　使用配置文件描述兼容的微控制器及传感器功能，适合让Codex生成和维护配置，并验证或编译固件。
- [platformio/platformio-core](https://github.com/platformio/platformio-core)  [CLI；★ 9,729；Apache-2.0]　面向嵌入式开发的构建及依赖管理工具，Codex可用它创建工程、编译程序并管理板型配置。

## 综合应用

如果想记录家中各房间的温湿度，Codex可以通过ESPHome编写并编译传感器配置，或者使用PlatformIO开发定制的硬件程序；真实设备的板型与接线参数由实际硬件说明决定。传感器接入Home Assistant后，Codex可利用其MCP能力查询设备读数，Node-RED则可将这些读数组织为定时提醒或每周温湿度报告。硬件编程、设备管理以及日常自动化便能由不同工具分工完成。
