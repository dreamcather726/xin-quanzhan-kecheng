# 3-3 实验一｜Python 节点与周期性状态更新

**先看结果**　节点名为 `/status_publisher`。启动时电量为 22%，一秒后打印 21%，随后依次打印 20%、19%。此时只检查日志。

**对应课件 P35**　先准备工作空间和源码备份，再完成第一个定时节点。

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

## 准备工作｜先打开终端 A

使用 Ubuntu 22.04、ROS 2 Humble 和 Bash。命令按顺序执行，每个 Bash 框完整复制一次。遇到 `cat > ... <<'EOF'` 时，从第一行复制到最后单独一行的 `EOF`，按 Enter 回到提示符。不要把终端显示的 `>` 提示符也粘进去。代码已经包含在手册内，无需额外下载模板。

**操作范围**　后续会改写两个示例包中的同名节点文件、C++ 构建配置及接口包配置。仅在课程示例包中操作。如果已经写了自己的功能，先备份并对照合并。课堂 25 分钟按已备好代码骨架估算，首次从空包跟做需另留构建时间。

| 终端 | 用途 | 使用时机 |
| --- | --- | --- |
| A | 写文件和构建 | 始终留在工作空间根目录，加载 Humble 即可 |
| B | 电量发布端 | 每次改完并构建后重新加载工作空间 |
| C | Python 记录端 | 实验二、三 |
| D | C++ 监控端 | 实验二、三 |
| E | 查询话题、发送测试值、查看连接图 | 三个实验共用 |

所有终端都在同一个 Ubuntu 下打开，保持相同的 ROS_DOMAIN_ID。多人共用网络时，可在每个终端加载环境前执行同一条 `export ROS_DOMAIN_ID=23`，不同小组选不同编号。运行中的节点会占用终端，按 **Ctrl+C** 停止当前命令。

### 0.1 检查环境和已有功能包

```bash
source /opt/ros/humble/setup.bash
```

```bash
echo "$ROS_DISTRO"
```

```bash
command -v ros2 colcon cmake g++
```

```bash
mkdir -p ~/robot_ws/src
```

```bash
cd ~/robot_ws
```

```bash
colcon list --base-paths src
```

应看到 `humble` 和四条工具路径。已有的包直接复用。下面两条命令只在对应目录不存在时创建包，已经完成 3-2 也可以执行。

```bash
test -d src/robot_python_demo || ros2 pkg create --destination-directory src --build-type ament_python robot_python_demo --dependencies rclpy
```

```bash
test -d src/robot_cpp_demo || ros2 pkg create --destination-directory src --build-type ament_cmake robot_cpp_demo --dependencies rclcpp
```

```bash
ls src/robot_python_demo/{setup.py,setup.cfg,package.xml}
```

```bash
ls src/robot_cpp_demo/{CMakeLists.txt,package.xml}
```

若文件缺失，先检查是否进入了正确的工作空间。默认许可证提示不影响课堂建包。

### 0.2 备份这次要用的源码

把整个 src 源码目录保存到家目录下的独立压缩包。备份放在工作空间外，避免 colcon 发现同名包。确认命令成功后再继续。

```bash
tar -czf "$HOME/robot_ws_before_33_$(date +%Y%m%d_%H%M%S).tar.gz" -C src .
```

```bash
ls -lt ~/robot_ws_before_33_*.tar.gz
```

## 操作步骤

### 1.1 终端 A，编写第一个节点

外层 `robot_python_demo` 是 ROS 2 功能包，内层同名目录是 Python 模块。下面将完整示例写到内层目录。

```bash
cat > src/robot_python_demo/robot_python_demo/status_publisher.py <<'EOF'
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
EOF
```

`self.battery_percent` 让电量在两次回调之间保留下来。传入 `self.on_timer` 后，执行器在定时器就绪时调用它。下限设为零，避免模拟值变成负数。

### 1.2 终端 A，注册入口并构建

下面按 3-2 默认生成的 setup.py 格式，在 console_scripts 列表中注册入口。它只替换本实验的同名入口。先查看修改结果，再构建。

```bash
sed -i "/'status_publisher = robot_python_demo\\.status_publisher:main'/d; /'console_scripts': \[ *$/a\            'status_publisher = robot_python_demo.status_publisher:main'," src/robot_python_demo/setup.py
```

```bash
grep -A4 console_scripts src/robot_python_demo/setup.py
```

应看到下列映射。若自定义过 setup.py，未出现这行时，请把它放入 console_scripts 列表再构建。

```text
    'status_publisher = robot_python_demo.status_publisher:main',
```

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
