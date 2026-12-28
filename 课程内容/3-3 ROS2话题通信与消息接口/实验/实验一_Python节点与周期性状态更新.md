# 3-3 实验一｜Python 节点与周期性状态更新

**先看结果**　节点名为 `/status_publisher`。启动时电量为 22%，一秒后打印 21%，随后依次打印 20%、19%。此时只检查日志。

**对应课件 P35**　沿用 3-2 的 `~/robot_ws` 和两个示例包，在 `robot_python_demo` 中编写第一个定时节点。

## 三个实验的最终效果

同一台模拟机器人每秒降低一个百分点。Python 发布电量，Python 记录端保留最新有效样本，C++ 监控端只对低于 20% 的有效读数告警。最后对照三个终端，同一条样本的序号、采样时间和电量应完全相同。

```text
status_publisher ── /robot_status ──┬── status_recorder  缓存
                                    └── status_monitor   告警
```

| 对应课件 | 本次操作 | 成功标志 |
| --- | --- | --- |
| P35 · 实验一 | 从节点启动日志改为定时回调 | 连续看到 21%、20%、19% |
| P36 · 实验二 | 用 Float32 发布并接入两个订阅端 | 约 1 Hz，异常值不会覆盖缓存 |
| P37 · 实验三 | 生成 RobotStatus，切换三端 | 第 3 条样本为 19%，C++ 首次告警 |

## 准备工作｜用 VS Code 连接远程 Ubuntu

1. 在 VS Code 按 Ctrl+Shift+P，执行 `Remote-SSH: Connect to Host...`，选择上课使用的 Ubuntu 22.04 主机。已经连接时，核对左下角的 `SSH: 主机名`。
2. 选择“文件 → 打开文件夹”，打开远程账号家目录下已有的 `robot_ws`。例如账号为 ttt 时选择 `/home/ttt/robot_ws`。左侧应直接看到 `src`。
3. 文件路径都从 `robot_ws` 开始。在左侧资源管理器展开对应目录，右键新建文件或打开已有文件。源码放在编辑器里，按 Ctrl+S 保存后再构建。
4. 选择“终端 → 新建终端”打开远程 Bash，右键终端标签重命名为 A。后续按需点加号创建 B～E。所有 Bash 命令都在这个 SSH 窗口的远程终端执行。

**操作范围**　后续会改写两个示例包中的同名节点文件、C++ 构建配置及接口包配置。仅在课程示例包中操作。如果已经写了自己的功能，先备份并对照合并。课堂 25 分钟按已备好代码骨架估算，首次从空包跟做需另留构建时间。

| 终端 | 用途 | 使用时机 |
| --- | --- | --- |
| A | 构建与检查 | 始终留在工作空间根目录，加载 Humble 即可 |
| B | 电量发布端 | 每次改完并构建后重新加载工作空间 |
| C | Python 记录端 | 实验二、三 |
| D | C++ 监控端 | 实验二、三 |
| E | 查询话题、发送测试值、查看连接图 | 三个实验共用 |

所有终端都在同一个 Ubuntu 下打开，保持相同的 ROS_DOMAIN_ID。多人共用网络时，可在每个终端加载环境前执行同一条 `export ROS_DOMAIN_ID=23`，不同小组选不同编号。运行中的节点会占用终端，按 **Ctrl+C** 停止当前命令。

### 终端 A，进入 3-2 的工作空间

```bash
source /opt/ros/humble/setup.bash
```

```bash
cd ~/robot_ws
```

沿用 3-2 已创建的 `src/robot_python_demo` 和 `src/robot_cpp_demo`。如果左侧找不到它们，先核对 SSH 主机、登录账号和打开的目录。

## 操作步骤

### 1.1 VS Code，编写第一个节点

外层 `robot_python_demo` 是 ROS 2 功能包，内层同名目录是 Python 模块。下面将完整示例写到内层目录。

**新建或打开** `src/robot_python_demo/robot_python_demo/status_publisher.py`。以下是完整示例，编辑后按 Ctrl+S 保存。

```python
import rclpy
from rclpy.node import Node


class StatusPublisher(Node):
    def __init__(self):
        super().__init__('status_publisher')
        self.battery_percent = 22.0
        self.timer = self.create_timer(1.0, self.on_timer)

    def on_timer(self):
        self.battery_percent = max(0.0, self.battery_percent - 1.0)
        self.get_logger().info(f'battery={self.battery_percent:.0f}%')


def main(args=None):
    rclpy.init(args=args)
    node = StatusPublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
```

`self.battery_percent` 让电量在两次回调之间保留下来。传入 `self.on_timer` 后，执行器在定时器就绪时调用它。下限设为零，避免模拟值变成负数。

### 1.2 终端 A，注册入口并构建

打开 `src/robot_python_demo/setup.py`，在 `setup(...)` 中找到 `entry_points`。只修改这一项，保留其余配置和已有的其他入口。保存后应包含以下内容。

```python
    entry_points={
        'console_scripts': [
        'status_publisher = robot_python_demo.status_publisher:main',
        ],
    },
```

回到终端 A 检查入口。

```bash
grep -A4 console_scripts src/robot_python_demo/setup.py
```

确认出现 `status_publisher` 入口后，在终端 A 构建。

```bash
colcon build --packages-select robot_python_demo
```

确认摘要为 `1 package finished`。构建失败时先看第一个报错，暂不启动节点。

### 1.3 新终端 B，启动发布节点

```bash
source /opt/ros/humble/setup.bash
```

```bash
source ~/robot_ws/install/setup.bash
```

```bash
ros2 run robot_python_demo status_publisher
```

前三条日志的末尾如下。

```text
battery=21%
battery=20%
battery=19%
```

### 1.4 新终端 E，确认节点在线

```bash
source /opt/ros/humble/setup.bash
```

```bash
source ~/robot_ws/install/setup.bash
```

```bash
ros2 node list
```

```bash
ros2 node info /status_publisher
```

看到 `/status_publisher` 后，回到 **B 按 Ctrl+C**。保留 A、B、E，下一步把日志中的数字发给其他节点。

## 故障排查

| 现象 | 下一步 |
| --- | --- |
| 找不到包或入口 | 确认 A 构建成功，运行终端加载 install/setup.bash。检查 setup.py 的 console_scripts 和 CMake 的 install 目标 |

## 实验验收

- [ ] 实验一能看到节点名称和每秒一次的电量日志。

下一步，继续完成[实验二](实验二_标准消息与话题发布.md)。
