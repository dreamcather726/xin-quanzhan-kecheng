# M03-10 Linux环境与ROS2工程开发 · PPT 教学大纲

M03 ROS2 机器人软件系统开发　｜　建议 **24 页，约 90 分钟**（含演示与练习）

**全课任务**　把第九课看到的轮速数据搬到 Ubuntu。先用现成程序看到一发一收，再在自己的工作空间运行一个打印右前轮速度的 Python 节点。

## 学习目标

- 用终端找到源码、构建入口和安装结果。
- 能从新终端启动自己创建的包并验证修改生效。
- 能对照 Python 与 C++ 工程指出节点入口和依赖声明。

**课前准备**　建议统一 Ubuntu 24.04、ROS 2 Jazzy、Bash，预装 colcon、demo_nodes_cpp、demo_nodes_py 和 Python 开发工具。备好一份可运行的 C++ 对照包和终端录屏。本课轮速为示例值。

## 逐页大纲

### 第一章｜从终端看到第一条消息

**P01–P06，15 分钟**

| 页码 | 建议标题 | 讲授与画面 |
|:---|:---|:---|
| 01 | Linux环境与ROS2工程开发 | 投影并排两个终端，左边不断发编号，右边出现相同编号。先让学员找到一对相同的数。 |
| 02 | 从串口到 ROS 2 | 左图回顾串口帧，右图画驱动、显示与记录三个程序。说明驱动可将读数交给多个程序，今天先解决程序如何跑起来。 |
| 03 | Ubuntu 的目录和路径 | 用文件管理器打开主目录，再用 `pwd`、`ls`、`cd ~` 对照。标出当前用户和家目录符号。 |
| 04 | 让终端找到 ROS 2 | 每个新终端执行 `source /opt/ros/jazzy/setup.bash`，用 `echo $ROS_DISTRO` 核对 jazzy。说明该设置只影响当前 shell 及其子进程。 |
| 05 | 启动两个示例 | 分别执行 `ros2 run demo_nodes_cpp talker` 和 `ros2 run demo_nodes_py listener`。圈出命令中包名与可执行程序名。 |
| 06 | 停止一个程序 | 在发送端按 Ctrl+C，观察接收端还在等待。重新启动发送端，让学员区分进程退出、等待数据和命令未找到。 |

### 第二章｜在工作空间创建功能包

**P07–P12，25 分钟**

| 页码 | 建议标题 | 讲授与画面 |
|:---|:---|:---|
| 07 | 工作空间的用途 | 展示 robot_ws 的构建前后目录树。先只看 src，构建后再认识 build、install 和 log。 |
| 08 | 创建源码目录 | 在加载基础环境的构建终端运行 `mkdir -p ~/robot_ws/src`，再 `cd ~/robot_ws/src`。用 pwd 确认位置。 |
| 09 | 创建 Python Package | 运行 `ros2 pkg create --build-type ament_python --node-name wheel_demo wheel_lab --dependencies rclpy`，展开自动生成的包。 |
| 10 | 包清单和入口 | 在 package.xml 找名称与依赖，在 setup.py 找 console_scripts，把 wheel_demo 连到 Python 文件的 main。 |
| 11 | 让节点报出右前轮速度 | 在生成的 main 中展示初始化 rclpy、创建 wheel_demo 节点、日志打印「FR 60 r/min」、销毁节点和关闭环境。标明这是单次打印。 |
| 12 | 第一次构建 | 回到 `cd ~/robot_ws`，先 `colcon list` 找 wheel_lab，再 `colcon build --packages-select wheel_lab`，从末尾总结判断是否成功。 |

### 第三章｜从源码到正在运行的程序

**P13–P18，25 分钟**

| 页码 | 建议标题 | 讲授与画面 |
|:---|:---|:---|
| 13 | 加载自己的工作空间 | 另开运行终端，先加载 ROS 2，再 `source ~/robot_ws/install/local_setup.bash`。画出系统包与自建包的叠放顺序。 |
| 14 | 核对运行结果 | 执行 `ros2 run wheel_lab wheel_demo`，找到 FR、60 和单位。正常打印一次后退出，和持续发送示例对比。 |
| 15 | 修改后的验证 | 改为 80，回构建终端重新构建，运行端重新加载后再试。把代码、输出与时间并排，判断运行的是哪一版。 |
| 16 | C++ 包的构建入口 | 打开 ament_cmake 示例，从 src 中的 main 找到 CMakeLists.txt 的 add_executable 和 install，再对应 package.xml。 |
| 17 | 两种语言的相同任务 | 对照 rclpy 与 rclcpp 的初始化、节点、日志和退出。让学员在两份示例中分别圈出轮速常量。 |
| 18 | 选择合适的语言 | 用快速画曲线和接入已有 C++ 驱动两个任务讨论依赖与团队经验。回看开场，两种语言也能交换消息。 |

### 第四章｜独立复现与排错

**P19–P24，25 分钟**

| 页码 | 建议标题 | 讲授与画面 |
|:---|:---|:---|
| 19 | 空终端挑战 | 关闭运行终端。只给包名和程序名，让学员按顺序恢复环境并输出带单位的轮速。 |
| 20 | 找不到包 | 演示只加载系统环境时的报错。对照 `colcon list` 和 `ros2 pkg prefix wheel_lab`，区分源码存在与当前终端可发现。 |
| 21 | 找不到可执行程序 | 故意写错入口名，用 `ros2 pkg executables wheel_lab` 找实际名称，再回查 setup.py。 |
| 22 | 构建失败的第一条线索 | 给一张拼写错误的构建日志，先定位出错包与文件，再修复、重建并重跑，保留前后输出。 |
| 23 | 独立交付 | 学员把 FR 改成 FL 并换一组速度，互换终端按对方的说明运行，核对轮位、数值和单位。 |
| 24 | 从打印到发布 | 在日志旁画一个空仪表。终端能读到 80，仪表还没有数据入口。下一课把轮速变成可订阅的消息。 |

## 课堂验收与课后练习

1. 从新终端运行 wheel_demo，输出自己指定的轮位与转速。
2. 在目录树指出源文件、依赖声明和运行入口，复现并修复一次环境遗漏。

**进阶选讲**　让同名包出现在两个练习工作空间，用 ros2 pkg prefix 判断当前解析到的路径，再换干净终端核对加载顺序。

**课后作业**　提交最短复现清单和一次报错前后的终端截图，解释改动源码后执行了哪些步骤。

## 讲师备课参考

[Ubuntu 安装说明](https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html)用于准备镜像，[创建 ROS 2 功能包](https://docs.ros.org/en/jazzy/Tutorials/Beginner-Client-Libraries/Creating-Your-First-ROS2-Package.html)用于核对两种包结构。
