# M03-09 Linux 操作系统与机器人开发基础

**M03 ROS2 机器人软件系统开发｜3-1 · 5 章 · 20 页 · 约 55 分钟**

**贯穿任务：** 从第八课的设备通信转入 Linux 上位机开发。建立机器人项目目录，管理运行日志，检查网络并配置程序运行环境，为下一课开发 ROS2 功能包做好准备。

**课堂环境：** Ubuntu 24.04 LTS、Bash。使用教师提前准备的 Ubuntu 环境和局域网 SSH 主机。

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
| P17 | export、source 与 Bash 配置 | 设置并导出环境变量，加载配置脚本，理解 .bashrc、临时配置和持久配置 |

## 第五章：Linux 综合操作实验

| 页码 | PPT 标题 | 核心知识点 |
| --- | --- | --- |
| P18 | 第五章：Linux 综合操作实验 | 章节起始页，建议用时 14 分钟（含本章演示） |
| P19 | 实验一：机器人开发目录与日志管理 | 创建机器人项目目录、写入日志、备份、筛选错误信息，使用 tree 检查目录 |
| P20 | 实验二：机器人运行环境配置 | 编写环境配置脚本、加载并验证环境变量，观察新终端中的作用范围 |

## 课中实验

在预装 Ubuntu 环境中依次完成两项实验。

### 实验一：机器人开发目录与日志管理（7 分钟）

建立 ~/robot_project 下的 config、logs 和 scripts 目录。使用 printf 写入包含 INFO、WARN 和 ERROR 的模拟机器人运行日志，复制为 backup.log，使用 grep 筛选 ERROR，使用 tail 配合管道查看最近的错误，通过 tree 检查目录。

### 实验二：机器人运行环境配置（6 分钟）

在项目的 config 目录创建 robot_env.sh，设置以下教学示例变量。

~~~bash
export ROBOT_NAME=wheelbot
export ROBOT_MODEL=mecanum
export ROBOT_PORT=/dev/ttyUSB0
~~~

在 Bash 终端中执行 source ~/robot_project/config/robot_env.sh，使用 echo 检查三个变量，在独立的新终端中观察变量是否存在并重新加载脚本。理解 .bashrc 自动加载的作用。串口名称仅作为配置示例，实验无需连接真实硬件。

## 课后实验

按电脑架构选择虚拟机与 Ubuntu 24.04 镜像，使用鱼香 ROS 一键安装 ROS 2 Jazzy 桌面版。在两个加载过环境的终端分别运行 demo_nodes_cpp 的 talker 和 demo_nodes_py 的 listener。

## 实验验收

- 课中展示机器人项目目录、日志备份和错误筛选结果。
- 能加载机器人环境脚本并说明环境变量的作用范围。
- 课后提交系统版本、ROS_DISTRO 与双终端截图，指出收发两端对应的同一条消息。
- 下一课从已安装的 Ubuntu 与 ROS 2 Jazzy 环境开始，学习 ROS2 的定义、系统架构和功能包开发。
