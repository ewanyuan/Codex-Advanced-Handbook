# A.2 用AI制作短剧、动画和视频
生成几个漂亮的画面，不等于制作一部完整短片。编写剧本、准备分镜、生成画面、配音或识别语音、处理字幕和剪辑是不同的工作。Codex可以管理整个制作项目，再调用擅长相应工作的工具。


## 镜头与动画制作

- [Comfy-Org/ComfyUI](https://github.com/Comfy-Org/ComfyUI)  [API/工作流；★ 152,909；GPL-3.0]　组织图像和视频生成过程的节点式工具。Codex可以管理工作流JSON、提交生成任务、读取输出文件，利用兼容的模型制作分镜素材。
- [Comfy-Org/comfy-skills](https://github.com/Comfy-Org/comfy-skills)  [Skill/MCP；★ 290；MIT]　Comfy官方技能库，可用于研究通过AI调用Comfy Cloud工作流的方式。云服务、模型和费用按实际选用的方案确定。
- [ManimCommunity/manim](https://github.com/ManimCommunity/manim)  [Python/CLI；★ 44,858；MIT]　用代码制作精确的数学、科学、流程及数据动画。Codex可编写场景脚本，并让Manim渲染动画。

## 语音转写与视频合成

- [FFmpeg/FFmpeg](https://github.com/FFmpeg/FFmpeg)  [CLI；★ 70,382；LGPL-2.1-or-later；部分构建GPL-2.0-or-later] [许可说明](https://www.ffmpeg.org/legal.html)　视频与音频处理工具。Codex可利用它拼接镜头、调整分辨率、添加字幕、混合音轨并导出成片；所用编译组件可能有不同许可证。
- [SYSTRAN/faster-whisper](https://github.com/SYSTRAN/faster-whisper)  [Python；★ 27,780；MIT]　将录音转写为带时间位置的文字，Codex可进一步整理专有名词、剪辑点及字幕。

## 综合应用

以制作一条产品介绍短片为例，Codex可以先编写剧本和分镜，利用ComfyUI生成对应的镜头素材；如果使用Comfy Cloud，可通过官方comfy-skills研究并连接相关工作流。它还可以调用faster-whisper，把已经录好的讲解转成字幕，最后利用FFmpeg把各段视频、旁白和字幕合成为成片。若制作的是知识讲解视频，Manim可以代替部分图像生成工作，负责公式、数据和原理动画。
