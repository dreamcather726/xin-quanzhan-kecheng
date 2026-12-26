# 3-1 课中实验手册｜Linux 命令实验

## 练完能做什么

本次课中实验用一份练习日志和一个练习变量，完成目录定位、日志备份和筛选、双终端环境加载。完成后，备份文件有 3 行，错误文件有 1 行，新终端能打印 `wheelbot` 并找到 Humble 的 `ros2`。每条命令都有用途和检查结果，可以边做边对照。

打开 Ubuntu 22.04 的 Bash 作为终端 A。每次执行一个代码框，练习文件放在 `~/robot_ws/linux_lab`。路径以 `ttt` 教学账号为例。

看到提示符 `ttt@ttt:~$` 时，第一个 `ttt` 是用户名，第二个 `ttt` 是主机名，`~` 表示位于家目录，`$` 表示普通用户的终端正在等候输入。把代码框里的命令输入到提示符后，再按 `Enter` 执行。`Tab` 可以补全路径，上下方向键可以找回历史命令。

## 一、创建练习目录并确认位置

**`mkdir` 创建目录。** `-p` 会连同缺少的父目录一起创建，已有目录可以继续使用。

```bash
mkdir -p ~/robot_ws/linux_lab
```

**`cd` 切换目录。** `~` 代表当前用户的家目录，`..` 代表上一级目录。绝对路径从 `/` 开始，像 `practice.log` 这样的相对路径从当前目录开始查找。

```bash
cd ~/robot_ws/linux_lab
```

**`pwd` 查看当前目录。** 核对输出是否以 `/robot_ws/linux_lab` 结尾。

```bash
pwd
```

**`ls` 查看目录内容。** 默认列出可见文件和子目录。`-l` 会显示权限、大小和修改时间，`-a` 会显示隐藏项。

```bash
ls
```

## 二、创建、备份和改名

**`touch` 创建空文件。** 如果文件已存在，`touch` 更新它的时间戳。

```bash
touch practice.log
```

**`printf` 配合 `>` 写文件。** `\n` 换行，`>` 把输出写入文件，并覆盖同名文件的原有内容。想在末尾增加内容时使用 `>>`。

```bash
printf 'INFO Practice started\nWARN Low battery\nERROR Motor timeout\n' > practice.log
```

**`cat` 显示文件内容。** 应看到上一步写入的三条日志。

```bash
cat practice.log
```

**`cp` 复制文件。** 第一个参数是源文件，第二个参数是副本的路径。

```bash
cp practice.log practice_backup.log
```

**`mv` 移动或重命名。** 第一个参数是当前路径，第二个参数是目标路径。下面两个文件名在同一目录，因此这次操作是改名。

```bash
mv practice_backup.log practice_saved.log
```

**用 `ls -l` 核对。** 应同时看到原日志 `practice.log` 和改名后的备份 `practice_saved.log`。

```bash
ls -l practice.log practice_saved.log
```

**`rm` 删除指定文件。** 先用下面的命令创建专门用于删除练习的文件。

```bash
touch practice_tmp.txt
```

核对要删除的文件名。

```bash
ls -l practice_tmp.txt
```

删除后用 `ls` 检查 `practice_tmp.txt` 是否已从列表中消失。

```bash
rm practice_tmp.txt
```

## 三、找出错误并保存结果

**`tail` 查看文件末尾。** `-n 2` 显示最后两行。本例会看到一条 `WARN` 和一条 `ERROR`。

```bash
tail -n 2 practice.log
```

**`grep` 按内容筛选行。** 第一个参数是匹配内容，第二个参数是文件。下例应输出 `ERROR Motor timeout`。

```bash
grep "ERROR" practice.log
```

**`|` 把前一条命令的输出交给后一条。** 下例先取最后两行，再由 `grep` 从中找出错误行。

```bash
tail -n 2 practice.log | grep "ERROR"
```

**把筛选结果写入文件。** 用 `>` 将 `grep` 筛出的内容保存到 `practice_error.log`，方便之后查看。

```bash
grep "ERROR" practice.log > practice_error.log
```

**`wc -l` 统计行数。** 备份应有 3 行，筛选结果应有 1 行，合计 4 行。

```bash
wc -l practice_saved.log practice_error.log
```

## 四、在两个终端检查环境变量

**`export` 设置并导出变量。** 在终端 A 把练习变量设为 `wheelbot`。等号两侧紧贴变量名和值。

```bash
export M03_PRACTICE_NAME=wheelbot
```

**`echo` 查看变量值。** `$` 取变量的值，下例应输出 `wheelbot`。

```bash
echo "$M03_PRACTICE_NAME"
```

**`bash -c` 在子进程中执行命令。** 终端 A 启动的子 Bash 能继承已导出的变量，同样应输出 `wheelbot`。

```bash
bash -c 'echo "$M03_PRACTICE_NAME"'
```

**`nano` 编辑配置脚本。** 在终端 A 打开下列文件。

```bash
nano practice_env.sh
```

将下一行写入编辑器。按 `Ctrl+O`、`Enter` 保存，再按 `Ctrl+X` 回到终端。

```bash
export M03_PRACTICE_NAME=wheelbot
```

打开同一 Ubuntu 环境中的独立终端 B，先检查变量。第一次做这项练习时应显示空行。

```bash
echo "$M03_PRACTICE_NAME"
```

**`source` 在当前终端加载脚本。** 终端 B 可以从任意目录用下面的路径加载同一份配置。

```bash
source ~/robot_ws/linux_lab/practice_env.sh
```

再次检查，终端 B 应显示 `wheelbot`。

```bash
echo "$M03_PRACTICE_NAME"
```

**用相同方法加载 ROS 2 Humble。** 课堂环境已预装 Humble，加载后可以核对其命令位置。

```bash
source /opt/ros/humble/setup.bash
```

**`printenv` 查看已导出的环境变量。** `PATH` 是一组用冒号分隔的命令搜索目录，加载后应包含 `/opt/ros/humble/bin`。

```bash
printenv PATH
```

**`command -v` 确认命令位置。** 下例应显示 `/opt/ros/humble/bin/ros2`。

```bash
command -v ros2
```

再查看 ROS 2 发行版，预期输出 `humble`。

```bash
echo "$ROS_DISTRO"
```

## 五、准备下一课的源码目录

创建 3-2 要用的 `src`，再核对位置。

```bash
mkdir -p ~/robot_ws/src
```

```bash
ls -ld ~/robot_ws/src
```

`ttt` 账号下会显示 `/home/ttt/robot_ws/src`。3-2 会在这里创建 Python 和 C++ 功能包。

## 实验验收

先把上面的命令示例放到一边，再独立完成下面的检查。

1. 从任意目录进入 `~/robot_ws/linux_lab`，确认当前位置，复制并改名一份练习日志。
2. 从 `practice.log` 找出 `ERROR` 并保存到文件，确认筛选结果只有 1 行。
3. 在另一个终端加载 `practice_env.sh`，确认变量输出 `wheelbot`，并核对 `ROS_DISTRO` 为 `humble`。

4. 确认 `~/robot_ws/src` 已建立。记录错误文件的行数和终端 B 的两个输出，完成本次课中实验。
