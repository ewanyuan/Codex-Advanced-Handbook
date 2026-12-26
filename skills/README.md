# 本书配套 Skill

| Skill | 用途 | 对应章节 |
|---|---|---|
| [PPT信息架构与结构化表达](ppt-information-architecture/README.md) | 明确汇报目的、组织论证主线、设计页面逻辑及视觉框架 | 1.1.1 第二阶段 |
| [Image to Editable PPT](image-to-editable-ppt/SKILL.md) | 将设计图、PDF或图片型PPT重建为对象级可编辑PPTX | 1.1.1 第三阶段 |

第二个 Skill 包含作者提供的完整源码、CLI、工作流提示词和参考文档（不含Python运行缓存）。按其 [CLI说明](image-to-editable-ppt/references/cli-helper.md) 安装依赖；实际转换可能需要OCR、图像生成能力和适当的权限，使用者自行配置授权。图片转PPT的在线处理未在本次仓库整理中重新运行。

## 实战内嵌的教学 Skill

本书后续章节的示例保留在 Codex_Lab，避免同一份代码出现两个维护位置。

- [第四章：经营分析 Skill](../Codex_Lab/ch04/独立实验/03_经营分析Skill/.agents/skills/retail-analysis/SKILL.md)
- [第四章：软件交付 Skill](../Codex_Lab/ch04/独立实验/05_软件调用Codex/.agents/skills/software-delivery/SKILL.md)
- [第四至十章：售后咨询 Skill（第十章快照）](../Codex_Lab/ch10/checkpoint/.agents/skills/after-sales-review/SKILL.md)
- [第十章：配件兼容性 Skill](../Codex_Lab/ch10/checkpoint/.agents/skills/part-compatibility/SKILL.md) 与 [插件示例](../Codex_Lab/ch10/checkpoint/part-compatibility-plugin/)
