# M03-10 ROS2工程基础与功能包开发

**M03 ROS2 机器人软件系统开发｜3-2 · 5 章 · 30 页 · 约 55 分钟**

**贯穿任务：** 在 `~/robot_ws/src` 创建 Python 功能包 `robot_python_demo`，完成构建，并在新终端加载工作空间后验证包的安装位置。3-3 沿用这个包开发 Python 发布者与订阅者。

**统一开发环境：** Ubuntu 24.04 LTS、ROS 2 Jazzy Jalisco、Bash。

## 第一章：ROS2 系统架构

| 页码 | PPT 标题 | 核心知识点 |
| --- | --- | --- |
| P01 | ROS2工程基础与功能包开发 | 课程封面 |
| P02 | 第一章：ROS2 系统架构 | 章节起始页，建议用时 11 分钟（含本章演示）。在新终端加载 Jazzy 环境，检查 ROS_DISTRO 和 ros2 命令 |
| P03 | 什么是 ROS2 | ROS2 的定义、作用及在机器人感知、控制、决策和软件模块协作中的应用 |
| P04 | ROS2 系统架构 | 应用层、客户端库 rclpy/rclcpp、RMW、DDS |
| P05 | DDS 与 RMW 通信中间件 | DDS 发布订阅机制、节点发现、RMW 抽象层 |
| P06 | rclpy 与 rclcpp 客户端库 | 认识 Python 和 C++ 的 ROS 2 客户端库及其用途 |
| P07 | 节点、进程与分布式协作 | 以状态采集和监控为例，说明同一进程内多个节点与多台主机上节点的分工 |

## 第二章：工作空间与功能包

| 页码 | PPT 标题 | 核心知识点 |
| --- | --- | --- |
| P08 | 第二章：工作空间与功能包 | 章节起始页，建议用时 11 分钟（含本章演示） |
| P09 | Workspace、Package 与 Node | 在 robot_ws 中定位功能包、可执行程序和运行中的节点 |
| P10 | ROS2 工作空间目录结构 | src、build、install、log |
| P11 | package.xml 文件详解 | 包名、版本、构建类型、构建依赖和运行依赖分别由谁使用 |
| P12 | CMakeLists.txt 文件详解 | 通过现有示例认识依赖查找、可执行目标和安装规则 |
| P13 | rosdep 功能包依赖管理 | 从 package.xml 解析依赖，使用 rosdep check 和 install，区分工作空间内外的包 |

## 第三章：ROS2 编译与构建机制

| 页码 | PPT 标题 | 核心知识点 |
| --- | --- | --- |
| P14 | 第三章：ROS2 编译与构建机制 | 章节起始页，建议用时 12 分钟（含本章演示） |
| P15 | colcon 与 ament 的分工 | colcon 按依赖组织构建，ament_python 与 ament_cmake 描述包的构建和安装 |
| P16 | 编译、链接与安装的工作原理 | 通过现有示例从源文件追踪到安装目录 |
| P17 | ROS 2 功能包的构建与运行 | 概览构建、加载工作空间环境和启动节点的顺序 |
| P18 | 局部编译与增量构建 | 比较 --packages-select、--packages-up-to 和 --symlink-install 的用途与限制 |
| P19 | 编译错误与问题排查 | 从首个失败包和日志区分依赖缺失、链接错误与环境未加载 |

## 第四章　功能包的创建与构建

| 页码 | PPT 标题 | 核心知识点 |
| --- | --- | --- |
| P20 | 第四章　功能包的创建与构建 | 章节起始页，建议用时 16 分钟（含本章演示） |
| P21 | 创建 Python 功能包 | 在 `~/robot_ws/src` 创建 `ament_python` 包 `robot_python_demo`，认识 Python 模块目录、`package.xml`、`setup.py` 和 `setup.cfg` |
| P22 | 用类组织节点状态 | 用现有的 `RobotStatusNode` 示例说明节点类如何保存电量和速度，认识功能包中会放什么节点代码 |
| P23 | 构建前确认 colcon 能找到功能包 | 从 P21 的目录回到 `~/robot_ws`，运行 `colcon list`，核对包名 `robot_python_demo` 与源码路径 `src/robot_python_demo` |
| P24 | 构建 Python 功能包 | 在 `~/robot_ws` 执行 `colcon build --packages-select robot_python_demo`，说明 `--packages-select` 的作用 |
| P25 | 查看构建结果 | 从终端中的 `Finished` 和 `Summary` 确认构建结果，定位 `install` 中的产物和 `log` 中的日志 |
| P26 | 在新终端加载工作空间 | 依次执行 `source /opt/ros/jazzy/setup.bash` 和 `source ~/robot_ws/install/setup.bash` |
| P27 | 验证功能包的安装位置 | 执行 `ros2 pkg prefix robot_python_demo`，确认包来自当前工作空间的 `install` 目录 |
| P28 | 构建成功后，为什么还找不到包？ | 在新终端先只加载 Jazzy，再加载工作空间，对比两次 `ros2 pkg prefix robot_python_demo` 的结果 |
| P29 | 本章小结 | 串联创建、发现、构建、加载和验证，引出完整录屏。预告 3-3 复用这个包实现话题收发，口头带过 Python 与 C++ 可通过同一话题通信 |

## 第五章　实验：创建 Python 功能包

| 页码 | PPT 标题 | 核心知识点 |
| --- | --- | --- |
| P30 | 第五章　实验：创建 Python 功能包 | 整页只嵌入一个 4–5 分钟的终端录屏。从在 `~/robot_ws/src` 创建 `robot_python_demo` 开始，查看生成的文件，回到工作空间根目录构建，再在新终端加载工作空间并用 `ros2 pkg prefix robot_python_demo` 验证安装位置 |
