# M03-09 Linux 系统与 ROS2 开发环境

**M03 ROS2 机器人软件系统开发｜3-1 · 6 章 · 30 页 · 约 90 分钟**

**贯穿任务：** 从第八课的设备通信转入 Linux 开发。课中在教师准备的 Ubuntu 环境中练习命令，课后独立搭建虚拟机，用两个终端验证 ROS2 通信。

**统一开发环境：**

- 操作系统：Ubuntu 24.04 LTS（Noble）
- ROS2 版本：ROS 2 Jazzy Jalisco
- 命令行环境：Bash

## 第一章：Linux 操作系统基础

| 页码 | PPT 标题 | 核心知识点 |
| --- | --- | --- |
| P01 | Linux 系统与 ROS2 开发环境 | 课程封面 |
| P02 | 第一章：Linux 操作系统基础 | 章节起始页，建议用时 7 分钟（含本章演示） |
| P03 | 什么是 Linux 操作系统 | 操作系统定义、Linux 基本概念 |
| P04 | Linux 发行版与 Ubuntu | Linux 内核、常见发行版、Ubuntu |
| P05 | 机器人开发中的 Linux 系统 | 以传感器采集、驱动运行和远程调试说明 Linux 的用途 |

## 第二章：Linux 文件系统与常用命令

| 页码 | PPT 标题 | 核心知识点 |
| --- | --- | --- |
| P06 | 第二章：Linux 文件系统与常用命令 | 章节起始页，建议用时 16 分钟（含本章演示） |
| P07 | Linux 文件系统与目录结构 | 根目录、目录用途、Linux 与 Windows 对比 |
| P08 | 终端、Shell 与命令行 | 拆解 ttt@ttt:~$ 中的用户名、主机名、分隔符、家目录和普通用户提示符 |
| P09 | Linux 路径与目录操作 | 结合当前目录理解绝对路径、相对路径、`~`、`.` 和 `..`，练习 pwd、ls、cd 及查看隐藏文件 |
| P10 | 文件与目录管理命令 | 在练习目录中使用 mkdir、touch、cp、mv、rm，删除前核对路径 |
| P11 | 文件查看、搜索与管道 | 用 cat、less 查看日志，用 grep 过滤文本、find 定位文件，演示管道 \| 与 > 覆盖、>> 追加 |
| P12 | 用户、文件权限与 sudo | 普通用户、root、rwx、chmod、sudo |

## 第三章：Linux 软件与网络管理

| 页码 | PPT 标题 | 核心知识点 |
| --- | --- | --- |
| P13 | 第三章：Linux 软件与网络管理 | 章节起始页，建议用时 8 分钟（含本章演示） |
| P14 | apt 软件包管理 | 查询软件包、更新索引、安装工具并查看版本，区分 update 与 upgrade |
| P15 | IP 地址与网络连接检查 | 用 ip addr 查看网卡地址，用 ping 检查可达性，区分宿主机和虚拟机 |
| P16 | SSH 远程登录与文件传输 | 用 SSH 登录教师提供的局域网主机并核对主机名；用 SCP 上传或下载一份日志，辨认本地与远端路径 |


## 第四章：Shell 与环境变量

| 页码 | PPT 标题 | 核心知识点 |
| --- | --- | --- |
| P17 | 第四章：Shell 与环境变量 | 章节起始页，建议用时 12 分钟（含本章演示） |
| P18 | 什么是环境变量 | 环境变量的定义、作用、查看方式 |
| P19 | PATH 与命令查找机制 | PATH 的作用、可执行程序查找过程 |
| P20 | source、export 与 Bash 配置文件 | 临时配置、持久配置、`.bashrc` |

## 第五章：ROS2 开发环境配置

| 页码 | PPT 标题 | 核心知识点 |
| --- | --- | --- |
| P21 | 第五章：ROS2 开发环境配置 | 章节起始页，建议用时 22 分钟（含本章演示） |
| P22 | 什么是 ROS2 | ROS2 的定义、作用与基本架构 |
| P23 | Ubuntu 与 ROS2 版本选择 | 版本对应关系、LTS 长期支持版本 |
| P24 | 虚拟机与 Ubuntu 安装 | VMware Workstation/Fusion、Intel/AMD 与 Apple Silicon 架构、Ubuntu 24.04 镜像选择 |
| P25 | ROS2 安装流程 | 在 Ubuntu 中演示鱼香 ROS 一键安装，选择 Jazzy 桌面版并检查安装结果 |
| P26 | ROS2 环境变量配置与安装验证 | setup.bash、ROS_DISTRO、ros2 命令验证 |

## 第六章：上机实验

| 页码 | PPT 标题 | 核心知识点 |
| --- | --- | --- |
| P27 | 第六章：上机实验 | 章节起始页，建议用时 25 分钟（含本章演示） |
| P28 | 课中实验一：Linux 文件管理与常用命令 | 终端提示符、pwd、ls、cd、文件创建、复制、移动、查看与搜索 |
| P29 | 课中实验二：环境变量配置与验证 | export、PATH、source、.bashrc |
| P30 | 课后实验：Ubuntu 与 ROS2 开发环境搭建 | VMware Workstation/Fusion、Ubuntu 24.04、鱼香 ROS 一键安装 Jazzy、Talker 与 Listener 验证 |

## 课中实验

在预装环境中从 ttt@ttt:~$ 开始，创建练习目录，写入含 INFO 和 WARN 的日志，复制并改名，用 grep 提取 WARN 行。用 export 设置变量，比较新开终端与执行 source 后的结果。

## 课后实验

按电脑架构选择虚拟机与 Ubuntu 24.04 镜像，使用鱼香 ROS 一键安装 ROS 2 Jazzy 桌面版。在两个加载过环境的终端分别运行 demo_nodes_cpp 的 talker 和 demo_nodes_py 的 listener。

## 实验验收

- 课中能解释提示符各部分，展示文件路径、过滤结果和环境变量作用范围。
- 课后提交系统版本、ROS_DISTRO 与双终端截图，指出收发两端对应的同一条消息。
- 下一课从已安装的 Ubuntu 与 ROS 2 Jazzy 环境开始创建 robot_ws。
