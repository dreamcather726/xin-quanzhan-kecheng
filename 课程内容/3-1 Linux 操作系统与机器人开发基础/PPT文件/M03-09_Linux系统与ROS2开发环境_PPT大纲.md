# M03-09 Linux 操作系统与机器人开发基础

**M03 ROS2 机器人软件系统开发｜3-1 · 5 章 · 20 页 · 约 55 分钟**

**贯穿任务：** 从第八课的设备通信转入 WheelBot 上位机开发。准备 `~/robot_ws/src`，练习日志管理、网络检查和终端环境加载，为 3-2 创建功能包做好准备。

**课堂环境：** Ubuntu 22.04 LTS、ROS 2 Humble、Bash。教师提前准备 Ubuntu 环境和用于课堂演示的局域网 SSH 主机。

## 课中实验手册

本课的课中实验使用 [Linux 命令实验手册](../课中实验/课中实验方案/实验前手册_Linux命令练习.md)。学员边看命令的用途和参数，边操作练习日志和两个 Bash 终端，最后按手册完成验收。

## 第一章：Linux 操作系统基础

| 页码 | PPT 标题 | 核心知识点 |
| --- | --- | --- |
| P01 | Linux 操作系统与机器人开发基础 | 课程封面 |
| P02 | 第一章：Linux 操作系统基础 | 章节起始页，建议用时 7 分钟（含本章演示） |
| P03 | 什么是 Linux 操作系统 | 操作系统定义、Linux 内核与系统资源管理 |
| P04 | Linux 发行版与 Ubuntu | 常见发行版、Ubuntu、LTS 长期支持版本 |
| P05 | 机器人开发中的 Linux 系统 | 结合上位机、下位机说明硬件驱动、算法运行与系统协同 |

## 第二章：Linux 文件系统与终端操作

| 页码 | PPT 标题 | 核心知识点 |
| --- | --- | --- |
| P06 | 第二章：Linux 文件系统与终端操作 | 章节起始页，建议用时 15 分钟（含本章演示） |
| P07 | Linux 文件系统与目录结构 | 根目录、/home、/etc、/opt、/dev、/usr 的用途及 Linux 与 Windows 对比 |
| P08 | 终端、Shell 与命令行 | 终端与 Shell、命令提示符、命令组成及常用快捷键 |
| P09 | Linux 路径与目录操作 | 绝对路径、相对路径、pwd、ls、cd |
| P10 | 文件与目录管理命令 | 使用 mkdir、touch、cp、mv、rm 在练习目录管理文件 |
| P11 | 机器人运行日志的查看与分析 | 使用 cat 查看日志、tail 查看末尾及跟踪变化、grep 筛选错误信息，结合管道定位近期错误 |

## 第三章：Linux 软件与网络管理

| 页码 | PPT 标题 | 核心知识点 |
| --- | --- | --- |
| P12 | 第三章：Linux 软件与网络管理 | 章节起始页，建议用时 9 分钟（含本章演示） |
| P13 | 用户权限与软件包管理 | 普通用户、root、文件权限和 sudo，演示 apt update、apt install tree 及验证工具 |
| P14 | Linux 网络与远程访问 | ip addr、ping 检查地址与连通性，演示 SSH 登录与 SCP 文件传输 |

## 第四章：Shell 与环境变量

| 页码 | PPT 标题 | 核心知识点 |
| --- | --- | --- |
| P15 | 第四章：Shell 与环境变量 | 章节起始页，建议用时 10 分钟（含本章演示） |
| P16 | 环境变量与 PATH | 环境变量定义、HOME、PATH、command -v 查看可执行程序来源 |
| P17 | export、source 与 Bash 配置 | 加载 WheelBot 配置和 `/opt/ros/humble/setup.bash`，核对环境变量作用范围 |

## 第五章：Linux 综合操作实验

| 页码 | PPT 标题 | 核心知识点 |
| --- | --- | --- |
| P18 | 第五章：Linux 综合操作实验 | 章节起始页，建议用时 14 分钟（含本章演示） |
| P19 | Linux 命令实验｜目录和日志 | 先展示日志备份和筛选结果，再按手册跟做目录、文件与日志命令 |
| P20 | Linux 命令实验｜环境变量和验收 | 按同一份手册在新终端加载练习变量，检查 Humble 并准备 `~/robot_ws/src` |

## 课中实验

### Linux 命令实验

**完成效果**　`practice_saved.log` 有 3 行，`practice_error.log` 只包含 1 行错误。终端 B 加载练习脚本后显示 `wheelbot`，并能确认 `ROS_DISTRO` 为 `humble`。`~/robot_ws/src` 已准备好，供 3-2 建包。

1. 在终端 A 确认目录，完成文件创建、复制、改名和错误日志筛选。
2. 在同一实验中打开终端 B，用练习脚本验证环境变量，再加载 Humble。
3. 按[手册](../课中实验/课中实验方案/实验前手册_Linux命令练习.md)核对结果，准备 3-2 要用的源码目录。

## 课后实验

### 双终端验证 ROS 2 Humble（约 20～30 分钟，安装另计）

1. 在 Ubuntu 22.04 LTS 上准备 `ros-humble-desktop`。已安装的环境可以直接验证。[ROS 2 Humble 官方安装指南](https://docs.ros.org/en/humble/Installation/Ubuntu-Install-Debs.html)
2. 打开终端 A，检查系统、加载 Humble 并运行发布端。

   ```bash
   grep '^PRETTY_NAME=' /etc/os-release
   ```

   ```bash
   ls -ld ~/robot_ws/src
   ```

   ```bash
   source /opt/ros/humble/setup.bash
   ```

   ```bash
   echo "$ROS_DISTRO"
   ```

   核对 Ubuntu 版本为 22.04、`src` 目录存在、`ROS_DISTRO` 输出 `humble`。确认后启动发布端，并保持终端 A 运行。

   ```bash
   ros2 run demo_nodes_cpp talker
   ```

   终端 A 应连续出现 `Publishing`，其中 `Hello World` 后的序号递增。

3. 打开同一 Ubuntu 环境中的独立终端 B，加载 Humble 并运行订阅端。

   ```bash
   source /opt/ros/humble/setup.bash
   ```

   ```bash
   echo "$ROS_DISTRO"
   ```

   ```bash
   ros2 run demo_nodes_py listener
   ```

   终端 B 应连续出现 `I heard`。如果只看到 A 在输出，先确认 A 仍在运行，再核对两个终端的 `ROS_DISTRO` 和 `ROS_DOMAIN_ID` 是否一致。

4. 在两个终端里挑同一个序号，比如 `Hello World: 2`，截图记录 `Publishing` 和 `I heard` 的对应输出。完成后，在两个终端各按 `Ctrl+C` 结束程序。

## 实验验收

- 课中展示 `~/robot_ws/src`、两份练习日志的行数及终端 B 加载脚本后输出的 `wheelbot` 和 `humble`。
- 课后提交 Ubuntu 22.04、`ROS_DISTRO=humble` 和对应消息的双终端记录。
- 3-2 从已经验证的 Humble 环境和 `~/robot_ws/src` 开始，创建 Python 与 C++ 功能包。
