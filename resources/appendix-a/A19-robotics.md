# A.19 用AI参与机器人开发与仿真
机器人开发涉及传感器、控制程序、运动规划、物理模型和仿真环境。借助现成的机器人框架、模拟器和学习工具，Codex可以参与软件建设，并在可观察和可重复的虚拟环境中检查运行结果。


## 机器人软件框架及物理仿真

- [ros2/ros2](https://github.com/ros2/ros2)  [SDK/CLI；★ 6,534；元仓库未统一标注；各软件包许可证分别核查]　ROS 2提供机器人节点、通信及开发工具生态，Codex可编写节点、记录传感器信息和维护启动文件。元仓库的具体组件按各自许可证使用。
- [gazebosim/gz-sim](https://github.com/gazebosim/gz-sim)  [CLI/API；★ 1,638；Apache-2.0]　可在虚拟环境加载机器人、场景及传感器，执行物理模拟并输出运行数据。
- [google-deepmind/mujoco](https://github.com/google-deepmind/mujoco)  [Python/引擎；★ 19,250；Apache-2.0]　用于关节、接触和运动的物理仿真，可由Codex编写实验模型、调用模拟器并分析运动数据。

## 运动规划与机器人学习

- [moveit/moveit2](https://github.com/moveit/moveit2)  [ROS 2/规划；★ 2,181；BSD-3-Clause]　提供机械臂等机器人的运动规划工具，支持在仿真中检查可达性、路径和碰撞。
- [huggingface/lerobot](https://github.com/huggingface/lerobot)  [Python；★ 29,668；Apache-2.0]　提供机器人学习相关的数据、策略训练与评估工具，Codex可组织授权示范数据并运行适用的离线或模拟评估。

## 综合应用

如果想研究能够自动搬运物品的桌面机械臂，可以让Codex利用ROS 2组织控制程序，用Gazebo建立机器人及工作环境的仿真场景，再由MoveIt 2规划机械臂的移动路径；MuJoCo可用于另一类需要分析关节与接触运动的仿真实验。如果进一步研究机器人通过示范学习动作，还可利用LeRobot整理数据与评估策略。这些环境可以帮助读者先在仿真中理解和验证机器人行为，真机控制需满足相应的工程及现场安全条件。
