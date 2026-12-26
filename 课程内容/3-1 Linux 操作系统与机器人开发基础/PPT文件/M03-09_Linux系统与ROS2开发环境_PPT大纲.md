# M03-09 Linux 操作系统与机器人开发基础

**M03 ROS2 机器人软件系统开发｜3-1 · 5 章 · 20 页 · 约 55 分钟**

**贯穿任务：** 从第八课的设备通信转入 WheelBot 上位机开发。准备 `~/robot_ws/src`，练习日志管理、网络检查和终端环境加载，为 3-2 创建功能包做好准备。

**课堂环境：** Ubuntu 22.04 LTS、ROS 2 Humble、Bash。教师提前准备 Ubuntu 环境和用于课堂演示的局域网 SSH 主机。

## 实验前先认识命令

实验一要准备 WheelBot 的工作空间，备份运行日志并找出错误。实验二要把机器人参数和 Humble 环境加载到 Bash。先看每条命令解决什么问题、参数怎么填、执行后怎么检查。理解后进入[课中实验](#课中实验)，按步骤执行相应命令。文件操作以实验中的 `~/robot_ws/linux_lab` 为例。

### 确认位置和准备文件

**`pwd` 查看当前目录**　输出当前目录的完整路径。进入 `linux_lab` 后，`ttt` 账号下会显示 `/home/ttt/robot_ws/linux_lab`。

```bash
pwd
```

**`ls` 查看目录内容**　进入 `linux_lab` 后，列出当前目录中的文件和子目录。日志实验结束后，用它检查 `robot.log`、`backup.log` 和 `error.log`。`-l` 可以显示权限、大小和修改时间，`-a` 可以显示隐藏项。

```bash
ls
```

**`cd` 切换目录**　`~` 指当前用户的家目录，`..` 指上一级目录。下例进入已创建的练习目录，切换后可以再用 `pwd` 确认位置。

```bash
cd ~/robot_ws/linux_lab
```

**`mkdir` 创建目录**　`-p` 会同时创建缺少的父目录，已有目录可以继续使用。下例准备下一课放置功能包的 `src`。

```bash
mkdir -p ~/robot_ws/src
```

**`touch` 创建空文件**　下例在当前练习目录创建 `robot.log`。文件已存在时，`touch` 更新它的时间戳。

```bash
touch robot.log
```

**`cp` 复制文件**　第一个参数是源文件，第二个参数是副本的名称。执行后，目录里应同时有 `robot.log` 和 `backup.log`。

```bash
cp robot.log backup.log
```

**`mv` 移动或重命名文件**　第一个参数是当前路径，第二个参数是目标路径。下例在同一目录改名。执行后，用 `ls` 检查 `robot_backup.log` 是否出现。

```bash
mv backup.log robot_backup.log
```

**`rm` 删除文件**　下例删除实验里专门创建的 `temp.txt`。执行前用 `ls` 确认文件名，执行后再次检查目录。

```bash
rm temp.txt
```

### 查看和筛选日志

**`printf` 和 `>` 写入模拟日志**　`printf` 输出文本，`\n` 让每条日志单独占一行。`>` 把输出写入指定文件，有同名文件时会覆盖其原有内容。实时跟踪练习使用 `>>` 在文件末尾追加一行。

```bash
printf 'INFO Robot started\nINFO Sensor connected\nWARN Low battery\nERROR Motor timeout\nERROR Communication lost\n' > robot.log
```

**`cat` 读取整个文件**　下例打印 `robot.log` 的全部内容，初始日志应有五行。

```bash
cat robot.log
```

**`tail` 查看文件末尾**　`-n 2` 显示最后两行。本例的两行都以 `ERROR` 开头。实时跟踪练习用 `-f` 等待新日志，按 `Ctrl+C` 结束跟踪。

```bash
tail -n 2 robot.log
```

**`grep` 按内容筛选行**　第一个参数是匹配内容，第二个参数是文件。下例应筛出电机超时和通信中断两条日志。

```bash
grep "ERROR" robot.log
```

**`|` 把两条命令连起来**　下例先取最后三行，再让 `grep` 从这三行中保留 `ERROR` 行。

```bash
tail -n 3 robot.log | grep "ERROR"
```

**`grep` 配合 `>` 保存筛选结果**　把筛出的行写入 `error.log`，可以用 `cat` 打开文件核对两条错误。

```bash
grep "ERROR" robot.log > error.log
```

**`wc` 统计行数**　`-l` 统计每个文件的行数。下例应显示备份 5 行、错误 2 行，合计 7 行。

```bash
wc -l ~/robot_ws/linux_lab/backup.log ~/robot_ws/linux_lab/error.log
```

### 设置和验证终端环境

**`nano` 编辑配置文件**　进入 `linux_lab` 后，打开或新建 `robot_env.sh`。填写脚本时用 `Ctrl+O` 保存、`Enter` 确认文件名、`Ctrl+X` 退回终端。

```bash
nano robot_env.sh
```

**`export` 设置并导出变量**　等号左边是变量名，右边是值。下例把机器人名称设为 `wheelbot`，当前终端启动的子进程可以读到它。

```bash
export ROBOT_NAME=wheelbot
```

**`echo` 查看变量当前的值**　`$ROBOT_NAME` 展开为变量的值，双引号保留值中的空格。设置或加载配置后，下例应输出 `wheelbot`。

```bash
echo "$ROBOT_NAME"
```

**`printenv` 查看已导出的环境变量**　下例显示 `PATH`。其中以冒号分隔的目录是 Bash 查找外部命令时使用的搜索路径。

```bash
printenv PATH
```

**`source` 在当前终端加载脚本**　下例将 WheelBot 配置应用到当前 Bash。独立打开的终端可以用同一条命令加载同一份配置。加载 Humble 时，脚本路径改用 `/opt/ros/humble/setup.bash`。

```bash
source ~/robot_ws/linux_lab/robot_env.sh
```

**`bash` 启动子进程执行脚本**　进入 `linux_lab` 并加载配置后，执行 `start.sh`。脚本应打印机器人名称、底盘类型和串口路径，用来验证环境变量能传给子进程。

```bash
bash start.sh
```

**`command -v` 核对命令位置**　加载 Humble 后，用下例检查 Bash 实际找到的 `ros2`。预期显示 `/opt/ros/humble/bin/ros2`。

```bash
command -v ros2
```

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
| P19 | 实验一：机器人开发目录与日志管理 | 先展示 `~/robot_ws/src` 和两条筛选出的错误，再讲目录、日志备份和筛选操作 |
| P20 | 实验二：机器人运行环境配置 | 先展示独立终端加载前后的变量和 `ROS_DISTRO=humble`，再演示脚本的编写与加载 |

## 课中实验

在预装 Ubuntu 22.04 和 ROS 2 Humble 的环境中依次完成两项实验。日志和脚本集中放在 `~/robot_ws/linux_lab`，`src` 供下一课创建功能包。

### 实验一：机器人开发目录与日志管理（7 分钟）

**完成效果**　`~/robot_ws/src` 已准备好。`backup.log` 保留五条原始日志，`error.log` 只包含 `ERROR Motor timeout` 和 `ERROR Communication lost`。

1. 在终端 A 建立 `~/robot_ws/src`，用 `pwd` 和 `ls` 确认位置。
2. 在同一工作空间创建并进入 `linux_lab`，用 `pwd` 核对路径。
3. 写入五条日志并复制备份，用 `tail` 和 `grep` 定位错误，再保存到 `error.log`。
4. 核对 `backup.log` 为 5 行、`error.log` 为 2 行，保留终端 A 继续实验二。逐条命令见[实验一方案](../课中实验/课中实验方案/实验一_机器人开发目录与日志管理.md)。

### 实验二：机器人运行环境配置（6 分钟）

**完成效果**　新终端加载同一份 WheelBot 配置后，显示 `wheelbot`、`mecanum` 和 `/dev/ttyUSB0`。再加载 ROS 2 后，能确认 `ROS_DISTRO=humble`。

1. 在终端 A 进入 `~/robot_ws/linux_lab`，编辑 `robot_env.sh`，填入机器人名称、底盘类型和模拟串口路径。
2. 在终端 A 加载脚本，核对三个变量，再运行 `start.sh` 验证子进程能读到这些值。
3. 在独立终端 B 先查看变量，再用完整路径 `~/robot_ws/linux_lab/robot_env.sh` 加载脚本，核对加载前后的差异。
4. 在终端 B 加载 `/opt/ros/humble/setup.bash`，检查 `ROS_DISTRO` 为 `humble`。逐条命令见[实验二方案](../课中实验/课中实验方案/实验二_机器人运行环境配置.md)。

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

- 课中展示 `~/robot_ws/src`、日志备份和错误筛选结果。
- 能加载机器人环境脚本并说明环境变量的作用范围。
- 课后提交 Ubuntu 22.04、`ROS_DISTRO=humble` 和对应消息的双终端记录。
- 3-2 从已经验证的 Humble 环境和 `~/robot_ws/src` 开始，创建 Python 与 C++ 功能包。
