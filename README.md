# Codex进阶手册

从任务委托到构建 AI 工作系统

**2026-12-31 终稿 v4** · [按章找案例与启动命令](resources/appendix-d-lab-index.md) · [离线核对](Codex_Lab/verification/README.md)

本仓库汇集本书的连续实战、独立实验、作者积累的技能，以及附录中的开放资源，供读者配合纸质书使用。

## 读者从这里开始

| 要做什么 | 入口 |
|---|---|
| 跟着全书十章完成连续项目 | [Codex_Lab](Codex_Lab/README.md) |
| 下载作者使用的PPT设计及图片转可编辑PPT Skill | [skills](skills/README.md) |
| 查找附录的20个AI应用开发方向 | [附录A资源地图](resources/appendix-a/README.md) |
| 查名词、官方文档、延伸阅读和配套文件 | [resources](resources/README.md) |
| 查书稿勘误及配套更新 | [ERRATA.md](ERRATA.md) · [CHANGELOG.md](CHANGELOG.md) |

在Codex中打开准备存放学习资料的本地目录。没有使用过GitHub，也可以把这段话发给Codex：

> 请从 https://github.com/ewanyuan/Codex-Advanced-Handbook 获取本书配套资料，保存到当前目录下的 Codex-Advanced-Handbook 文件夹。优先使用Git克隆；如果本机没有Git，可下载仓库ZIP并解压。保留原有文件，不覆盖已有的学习成果。检查 Codex_Lab/my-project 和 Codex_Lab/ch02/materials 是否存在，告诉我 my-project 的完整路径。

获取后打开 `Codex_Lab/my-project` 作为工作目录。Codex无法联网时，可以在仓库页面选择 **Code → Download ZIP** 后解压，或通过Git自行克隆。各章在同一 my-project 中接续，章节资料可以通过 `../chNN/materials/` 与 `../chNN/checkpoint/` 读取。读者负责模型选择、环境授权及业务验收；文件准备、备份、测试和程序启动交给Codex。各章 [提示词及配套实验](Codex_Lab/README.md) 与终稿 v4 相对应，阶段参考程序统一读取本机API配置，使用虚构教学数据。

所有连续实验的业务数据均为虚构教学数据。第5至10章参考程序默认真实AI调用；没有API条件时明确使用--offline，仅验证规则与业务流程。实际模型结果受账号、环境及模型配置影响。

配套材料使用说明见 [Codex_Lab 中的授权说明](Codex_Lab/配套材料使用说明_待授权确认.md)。第三方项目适用各自许可；本次未另行指定仓库整体开源许可证。

第七章静态草图见[顾客页和员工页](Codex_Lab/ch07/checkpoint/docs/mockups/)，第八章的开发依据见[五份规格](Codex_Lab/ch08/specs/)。第十章需要从第九章已发布 S01 的数据库提取业务库和知识库，具体步骤见[附录 D](resources/appendix-d-lab-index.md)。
