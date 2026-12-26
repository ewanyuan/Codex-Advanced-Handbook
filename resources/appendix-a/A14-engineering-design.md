# A.14 用AI辅助工程设计
与普通三维绘图不同，工程设计要同时考虑尺寸、材料和装配关系，还可能涉及电路、机械结构及设计检查。将CAD与电子设计工具连接起来，可以帮助Codex利用真实的工程文件开展辅助设计。


## 机械设计与电子设计

- [FreeCAD/FreeCAD](https://github.com/FreeCAD/FreeCAD)  [Python/CAD；★ 36,912；LGPL-2.1]　提供参数化零件、装配及工程图能力。Codex可以编写宏，在已有设计尺寸的基础上修改零件并输出文件。
- [build123d/build123d](https://github.com/build123d/build123d)  [Python/CAD；★ 4,283；Apache-2.0]　利用Python生成CAD模型，特别适合尺寸不同、结构类似的零件批量设计和参数变更。
- [KiCad/kicad-source-mirror](https://github.com/KiCad/kicad-source-mirror)  [CLI/电子设计；★ 3,355；GPL-3.0]　KiCad源代码的GitHub镜像。通过官方KiCad及配套的kicad-cli，Codex可以输出网表、物料清单与设计检查结果；星数反映此镜像。
- [neka-nat/freecad-mcp](https://github.com/neka-nat/freecad-mcp)  [MCP；★ 3,864；MIT]　将FreeCAD的文档与模型对象操作提供给AI助手，适合让Codex在可见的CAD工程中完成设计修改。

## 综合应用

例如给自行设计的低压电子开发板制作外壳，Codex可先利用KiCad工程文件取得电路板外形与设计信息，再用build123d生成不同尺寸的外壳变型，或利用FreeCAD及FreeCAD MCP直接创建和调整三维模型。电路板和外壳采用同一份尺寸依据，可以在设计阶段检查接口开孔和安装位置是否一致，并生成装配预览和工程文件供专业人员复核。
