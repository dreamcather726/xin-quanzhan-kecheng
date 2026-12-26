# M03-10 ROS2工程基础与功能包开发

**M03 ROS2 机器人软件系统开发｜3-2 · 5 章 · 26 页 · 约 55 分钟**

**贯穿任务：** 在 `~/robot_ws/src` 创建 Python 功能包 `robot_python_demo` 和 C++ 功能包 `robot_cpp_demo`，对比两种包的目录与配置。在同一个工作空间构建两个包，并在新终端验证安装位置。3-3 沿用 Python 功能包开发发布者与订阅者。

**统一开发环境：** Ubuntu 22.04 LTS、ROS 2 Humble、Bash。沿用 3-1 验证过的环境和 `~/robot_ws/src`。

## 第一章：ROS2 系统架构

| 页码 | PPT 标题 | 核心知识点 |
| --- | --- | --- |
| P01 | ROS2工程基础与功能包开发 | 课程封面 |
| P02 | 第一章：ROS2 系统架构 | 章节起始页，建议用时 11 分钟（含本章演示）。在新终端加载 Humble 环境，检查 ROS_DISTRO 和 ros2 命令 |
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

## 第四章：ROS2 功能包的创建与构建

| 页码 | PPT 标题 | 核心知识点 |
| --- | --- | --- |
| P20 | 第四章：ROS2 功能包的创建与构建 | 章节起始页，建议用时 16 分钟（含本章演示） |
| P21 | 创建 Python 功能包 | 在 `~/robot_ws/src` 用 `ros2 pkg create` 创建 `robot_python_demo`，查看生成的目录结构，说明 `--build-type ament_python` 和 `--dependencies rclpy` 的作用 |
| P22 | 创建 C++ 功能包 | 在 `~/robot_ws/src` 用 `ros2 pkg create` 创建 `robot_cpp_demo`，说明 `--build-type ament_cmake` 和 `--dependencies rclcpp` 的作用，查看 `src`、`include`、`package.xml` 和 `CMakeLists.txt` |
| P23 | Python 与 C++ 功能包的区别 | 对照两个包的构建类型、客户端库、配置文件及源码结构，识别共用的构建和运行命令 |
| P24 | 功能包的构建 | 回到 `~/robot_ws`，使用 `colcon list` 确认两个功能包，执行 `colcon build --packages-select robot_python_demo robot_cpp_demo`，查看构建结果 |
| P25 | 工作空间加载与功能包验证 | 在新终端依次用 `source` 加载 Humble 和 `~/robot_ws/install/setup.bash`，分别执行 `ros2 pkg prefix robot_python_demo` 和 `ros2 pkg prefix robot_cpp_demo` 验证安装位置 |

### P23 对比表

| 对比项 | Python 功能包 | C++ 功能包 |
| --- | --- | --- |
| 编程语言 | Python | C++ |
| 客户端库 | `rclpy` | `rclcpp` |
| 构建类型 | `ament_python` | `ament_cmake` |
| 功能包描述文件 | `package.xml` | `package.xml` |
| 构建与安装配置 | `setup.py`、`setup.cfg` | `CMakeLists.txt` |
| 源码文件 | `.py` | `.cpp`、`.hpp` |
| 构建命令 | `colcon build` | `colcon build` |
| 节点运行命令 | `ros2 run` | `ros2 run` |

节点入口或可执行目标安装后，两种功能包都可以用 `ros2 run <包名> <可执行名>` 启动节点。

## 第五章　实验：创建 Python 功能包

| 页码 | PPT 标题 | 核心知识点 |
| --- | --- | --- |
| P26 | 第五章　实验：创建 Python 功能包 | 整页只嵌入一个 4–5 分钟的终端录屏。开场先展示 Python 包的构建结果与安装路径，再从 `~/robot_ws/src` 演示创建、构建和新终端验证 |

## 课中实验

### 在同一工作空间创建并验证两个功能包（约 15 分钟）

**完成效果**　3-1 准备的 `~/robot_ws/src` 下有了 Python 和 C++ 两个功能包，构建摘要显示 `2 packages finished`。开场先展示生成的目录，再展示新终端能从 `install/` 找到两个包。3-3 可以直接打开这两个包编写节点。

```text
~/robot_ws/
├── src/
│   ├── robot_python_demo/
│   └── robot_cpp_demo/
├── build/
├── install/
└── log/
```

P21～P25 边讲边操作，P26 用录屏回顾 Python 包的步骤。教师提前确认 `ros2`、`colcon`、CMake 和 C++ 编译器可用。首次练习的学员从 3-1 留下的 `~/robot_ws/src` 开始。若同名包已存在，先核对它的 `package.xml` 和构建类型，再继续使用。

**第一步｜加载 Humble 并创建两个包**

```bash
source /opt/ros/humble/setup.bash
```

```bash
echo "$ROS_DISTRO"
```

```bash
cd ~/robot_ws/src
```

```bash
ros2 pkg create --build-type ament_python robot_python_demo --dependencies rclpy
```

```bash
ros2 pkg create --build-type ament_cmake robot_cpp_demo --dependencies rclcpp
```

预期 `ROS_DISTRO` 为 `humble`。对照两个包的 `package.xml`，找到 `rclpy` 或 `rclcpp` 依赖，再分别查看 `setup.py`、`setup.cfg` 和 `CMakeLists.txt`。

**第二步｜核对功能包并构建**

```bash
cd ~/robot_ws
```

```bash
colcon list --base-paths src
```

```bash
colcon build --packages-select robot_python_demo robot_cpp_demo
```

```bash
ls -d build install log
```

`colcon list` 应列出两个包，构建摘要应显示两者完成。`build`、`install` 和 `log` 由构建生成。

**第三步｜用新终端验证安装位置**

```bash
source /opt/ros/humble/setup.bash
```

```bash
source ~/robot_ws/install/setup.bash
```

```bash
ros2 pkg prefix robot_python_demo
```

```bash
ros2 pkg prefix robot_cpp_demo
```

默认安装布局下，两个结果分别以 `robot_ws/install/robot_python_demo` 和 `robot_ws/install/robot_cpp_demo` 结尾。若找不到包，按构建摘要、`ROS_DISTRO`、当前终端是否加载工作空间的顺序检查。

## 课后实验

### 复现一次局部构建和新终端验证（约 20 分钟）

1. 打开一个用于构建的新终端，加载 `/opt/ros/humble/setup.bash`，进入 `~/robot_ws`，执行 `colcon build --packages-select robot_python_demo`。从构建摘要确认本轮处理了 Python 包。
2. 再开一个独立终端，加载 Humble 后先试一次 `ros2 pkg prefix robot_python_demo`，记录结果。若 `.bashrc` 已自动加载工作空间，注明这一点。显式执行 `source ~/robot_ws/install/setup.bash` 后，分别查询两个功能包的安装位置。
3. 对比两个包的构建类型、客户端库和构建配置文件，说明 `src`、`build`、`install` 和 `log` 的用途。

## 实验验收

- 课中核对 `~/robot_ws/src` 下的两个包、构建摘要及新终端的安装路径。
- 课后提交局部构建摘要、两个包的安装路径和配置对照表。
- 3-3 沿用 `robot_python_demo` 编写第一个节点，并使用 `robot_cpp_demo` 做 C++ 对照。
