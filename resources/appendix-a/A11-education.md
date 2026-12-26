# A.11 用AI建设自己的教学与学习工具
过去，制作一份可以让学生亲自操作的教学材料，往往需要额外的编程和美术工作。现在可以让Codex利用动画引擎、交互式笔记本和复习软件，把抽象知识转成可以观察、试验和反复使用的学习资源。


## 制作教学动画与交互实验

- [ManimCommunity/manim](https://github.com/ManimCommunity/manim)  [Python/CLI；★ 44,858；MIT]　用代码生成数学、科学与数据关系的动画，Codex可以制作函数变化、几何关系等知识的动态讲解。
- [jupyter-book/jupyter-book](https://github.com/jupyter-book/jupyter-book)  [文档构建/CLI；★ 4,300；BSD-3-Clause]　将讲解、代码、运行结果和图表组织成可阅读的教材或课程，适合将一批实验长期维护为学习资料。
- [jupyterlab/jupyterlab](https://github.com/jupyterlab/jupyterlab)  [笔记本；★ 15,468；BSD-3-Clause]　提供可以直接编写和执行代码的笔记本环境。Codex可制作可变参数的教学实验，让学习者亲自观察结果。

## 生成可以反复复习的知识卡

- [kerrickstaley/genanki](https://github.com/kerrickstaley/genanki)  [Python；★ 2,846；MIT]　用程序生成Anki牌组，Codex可从教学资料中整理问题、答案、标签并输出牌组文件。
- [ankitects/anki](https://github.com/ankitects/anki)  [应用/导入；★ 33,716；AGPL-3.0-or-later；部分BSD等] [许可说明](https://github.com/ankitects/anki/blob/main/LICENSE)　使用间隔复习安排知识卡片的学习。通过导入Codex生成的牌组，将一次性学习内容变为可持续复习的材料。

## 综合应用

比如想学习概率和统计，可以让Codex用Manim制作概率分布的讲解动画，在JupyterLab中制作可调整样本数量的交互实验，再利用Jupyter Book将讲解与多个实验组成一本学习手册。对于需要反复记忆的知识点，还能让Codex用genanki生成复习牌组，再导入Anki中学习。这样，动画、可操作实验和复习材料可以来自同一套经过校对的学习资料。
示例资源：Manim Community 官方文档的 Example Gallery（docs.manim.community/en/stable/examples.html），提供示例代码与动画效果。
