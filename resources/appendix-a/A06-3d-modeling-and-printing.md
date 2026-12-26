# A.6 用AI进行三维建模与3D打印
三维建模既包括制作具有美感的外形，也包括设计具有精确尺寸的零件。前者常用Blender等三维软件，后者通常需要参数化CAD。两类工具都有可编程的接口，可以让Codex从文字需求出发，生成可继续修改的模型。


## 参数化零件与打印模型

- [openscad/openscad](https://github.com/openscad/openscad)  [脚本/CLI；★ 10,995；GPL-2.0（含CGAL链接例外，见COPYING）] [许可说明](https://github.com/openscad/openscad/blob/master/COPYING)　以代码描述三维几何和尺寸，适合设计支架、盒子、转接件等零件。Codex可以修改代码和尺寸参数，生成STL打印模型。
- [build123d/build123d](https://github.com/build123d/build123d)  [Python；★ 4,283；Apache-2.0]　利用Python进行参数化CAD建模，能生成带孔、圆角等精确结构的零件，并导出可继续进行工程设计的STEP等文件。
- [FreeCAD/FreeCAD](https://github.com/FreeCAD/FreeCAD)  [Python/CAD；★ 36,912；LGPL-2.1]　提供参数化设计、工程图及Python操作接口。Codex可编写宏、创建和修改工程文件。
- [neka-nat/freecad-mcp](https://github.com/neka-nat/freecad-mcp)  [MCP；★ 3,864；MIT]　将此前需要用脚本控制的FreeCAD部分能力通过MCP提供给Codex，使AI可以操作正在运行的CAD文档和对象。

## 自由造型与三维美术

- [blender/blender](https://github.com/blender/blender)  [Python/CLI；★ 24,274；GPL-2.0-or-later；部分模块另有许可] [许可说明](https://www.blender.org/about/license/)　Codex可借助Blender脚本制作家具、装饰物和三维展示场景，生成渲染图或网格模型。当造型与装配精度都重要时，可结合参数化CAD建模。

## 综合应用

想为自己家中的某款设备制作一个定制支架时，Codex可以根据实际孔距和外形尺寸，用OpenSCAD生成可修改的参数模型；若需要复杂圆角、装配或工程图，可改用build123d或FreeCAD，配合FreeCAD MCP直接查看并调整模型。Blender适合在另一条路线中制作更具装饰性的外形或产品展示图。完成后的模型可以导出为STL，交给切片软件准备3D打印；具体安装尺寸与使用条件仍以实测为准。
