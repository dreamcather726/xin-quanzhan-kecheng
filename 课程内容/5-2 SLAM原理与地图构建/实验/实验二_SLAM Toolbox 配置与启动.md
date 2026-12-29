# 5-2 实验二｜SLAM Toolbox 配置与启动

**先看结果**　启动 SLAM Toolbox，看到地图开始更新，并能查询 map 到 odom 的变换。

**接上个实验**　完成[实验一 · SLAM 建图环境与数据检查](<实验一_SLAM 建图环境与数据检查.md>)，沿用同一台机器人和 ROS 2 环境。

## 准备工作

保留底盘、雷达、里程计和 RViz2。使用真实机器人时间。确认当前环境可找到 SLAM Toolbox，且没有其他定位节点同时发布 `map → odom`。

## 操作步骤

### 1. 确认功能包和参数

在 C 执行。

```bash
ros2 pkg prefix slam_toolbox
```

```bash
ros2 launch slam_toolbox online_async_launch.py --show-args
```

对照机器人实际话题和坐标系检查 YAML。核对 `mode: mapping`、`scan_topic: /scan`、`map_frame: map`、`odom_frame: odom` 和 `base_frame`。车体坐标系应在实验一的 TF 链中。

### 2. 选择一种方式启动在线异步建图

**方式一**　当默认参数与机器人匹配时，在 C 执行。

```bash
ros2 launch slam_toolbox online_async_launch.py use_sim_time:=false
```

**方式二**　已准备适配机器人的 YAML 时，在 C 使用下面的命令。示例使用 `robot_slam` 配置包。先确认参数文件存在，路径不同请按实际位置调整。两种方式只启动一个实例。

```bash
ros2 launch slam_toolbox online_async_launch.py use_sim_time:=false slam_params_file:=$HOME/robot_ws/src/robot_slam/config/slam.yaml
```

### 3. 检查地图与 TF

C 保持运行，B 检查地图和变换。观察后按 Ctrl+C 停止 tf2_echo。

```bash
ros2 topic info /map
```

```bash
ros2 run tf2_ros tf2_echo map odom
```

在 RViz2 中将 Fixed Frame 切换到 `map`，添加 Map 并选择 `/map`，保留 LaserScan、RobotModel、TF。

## 实验验收

- [ ] 记录实际使用的雷达话题和车体坐标系。
- [ ] 确认有地图发布者，RViz2 能显示机器人附近的地图和扫描点。
