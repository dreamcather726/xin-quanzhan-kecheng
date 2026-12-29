# 5-2 实验一｜SLAM 建图环境与数据检查

**先看结果**　在 RViz2 中看到与机器人朝向一致的扫描点，确认里程计到车体、车体到雷达的 TF 链连续。

本课的4个实验按顺序进行，共约 26 分钟。沿用 Ubuntu 22.04、ROS 2 Humble 和工作空间 `~/robot_ws`。通过 VS Code Remote SSH 操作机器人，RViz2 在有图形显示且能接收机器人话题的环境中运行。

## 准备工作

沿用 5-1 的检查结果，启动底盘、里程计、激光雷达和机器人模型发布节点。A 保留驱动，B 查询数据，C 用于建图，D 用于 RViz2。预留遥控终端，先保持车体静止。

## 操作步骤

### 1. 核对话题与消息

在 B 检查扫描数据和里程计名称、时间戳、坐标系。

```bash
ros2 topic list
```

```bash
ros2 topic echo /scan --once
```

```bash
ros2 topic echo /odom --once
```

### 2. 测量接收频率

每条命令观察数秒后按 Ctrl+C，再执行下一条。与 5-1 的稳定读数对照，记录明显断流。

```bash
ros2 topic hz /scan
```

```bash
ros2 topic hz /odom
```

### 3. 检查 TF 链

下方以 `base_footprint`、`base_link`、`laser_frame` 为例，按实际车体坐标系和扫描消息中的 `header.frame_id` 替换。每个 tf2_echo 观察后按 Ctrl+C。

```bash
ros2 run tf2_ros tf2_echo odom base_footprint
```

```bash
ros2 run tf2_ros tf2_echo base_link laser_frame
```

```bash
ros2 run tf2_tools view_frames
```

| TF 关系 | 发布来源 | 作用 |
|---|---|---|
| `map → odom` | SLAM Toolbox | 表达建图结果对里程计坐标系的修正 |
| `odom → base_footprint` | 底盘驱动或状态估计节点 | 描述机器人的连续运动 |
| `base_footprint → base_link` | robot_state_publisher | 描述底盘本体与地面参考系的关系 |
| `base_link → laser_frame` | robot_state_publisher | 描述雷达安装位置和方向 |
| `base_link → imu_link` | robot_state_publisher | 描述 IMU 安装位置和方向 |

具体坐标系名称以实际机器人工程为准。

建图尚未启动时，暂不要求出现 `map → odom`。

### 4. 在 RViz2 验证方向

D 运行 RViz2。先将 Fixed Frame 设为 `odom`，添加 TF、RobotModel 和 LaserScan，选择 `/scan`。核对前方墙面与左侧障碍物的显示方向。

```bash
rviz2
```

## 实验验收

- [ ] 记录两个话题的频率和坐标系。
- [ ] 确认从 odom 到雷达的变换能查询到，现场方向与扫描显示一致。
