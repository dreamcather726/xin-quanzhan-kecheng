# 移动机械臂动态仿真

适用 ROS 2 Humble 和 Gazebo Classic 11。把本包与 `mobile_manipulator_description` 一起放进工作区的 `src/`。

构建时会从原 CAD 网格自动生成每个机械臂连杆的仿真显示网格。

## 启动

用当前仓库 `资料/models/` 下的两个包更新工作区 `src/`，再从工作区根目录运行。

```bash
source /opt/ros/humble/setup.bash
sudo apt install ros-humble-gazebo-ros ros-humble-gazebo-plugins ros-humble-gazebo-ros2-control \
  ros-humble-diff-drive-controller ros-humble-joint-trajectory-controller ros-humble-joint-state-broadcaster \
  python3-pyqt5 python3-yaml fonts-noto-cjk
export ROS_DOMAIN_ID=108 ROS_LOCALHOST_ONLY=1
export GAZEBO_MASTER_URI=http://127.0.0.1:11608
colcon build --packages-select mobile_manipulator_description mobile_manipulator_sim &&
  source install/setup.bash &&
  ros2 launch mobile_manipulator_sim bringup.launch.py rviz:=true teleop:=true
```

`teleop:=true` 打开上位机。`rviz:=true` 打开 RViz2。无桌面时用 `gui:=false rviz:=false teleop:=false`。

如果出现 `Entity [mobile_manipulator] already exists`，先在旧仿真终端按 `Ctrl+C`。用 `ss -ltnp 'sport = :11608'` 检查端口。需要并行运行时，给新仿真和它的控制终端一起换一组 `GAZEBO_MASTER_URI` 和 `ROS_DOMAIN_ID`。

## 上位机

按住方向按钮或 `W/A/S/D` 控制前进、左转、倒车和右转，松开或切走窗口即停车。拖动六个滑块，点「发送目标」执行，目标和反馈按舵机角度显示：仿真零位对应 90°，数值等于 90° 加关节角（度）。六个舵机的总行程均为 180°，滑块仍受各关节的仿真限位约束。「回零」直接执行零位轨迹，`Esc` 停车并取消上位机发出的当前轨迹。

仿真已启动时，也可在配置了相同环境变量的终端运行 `ros2 run mobile_manipulator_sim teleop`。

## 试运行

在第二个终端进入同一工作区，待三个控制器为 `active` 后试运行。

```bash
source /opt/ros/humble/setup.bash
source install/setup.bash
export ROS_DOMAIN_ID=108 ROS_LOCALHOST_ONLY=1
export GAZEBO_MASTER_URI=http://127.0.0.1:11608

ros2 service call /controller_manager/list_controllers controller_manager_msgs/srv/ListControllers '{}'
ros2 topic pub --rate 10 --times 15 /cmd_vel geometry_msgs/msg/Twist '{linear: {x: 0.08}}'
ros2 topic pub --rate 10 --times 15 /cmd_vel geometry_msgs/msg/Twist '{angular: {z: 0.4}}'
ros2 action send_goal /arm_controller/follow_joint_trajectory control_msgs/action/FollowJointTrajectory \
  '{trajectory: {joint_names: [arm_base_yaw_joint, arm_shoulder_pitch_joint, arm_elbow_pitch_joint, arm_wrist_pitch_joint, gripper_roll_joint, gripper_open_joint], points: [{positions: [0.04, 0, 0, 0, 0, 0], time_from_start: {sec: 2}}]}}'
ros2 topic echo /camera/depth/image_raw --field header --qos-reliability reliable --once
```

底盘用四轮差速近似，可前进、倒车和转向。停发速度后，控制器在 0.5 秒仿真时间内开始停车。机械臂只验证了小幅动作，传感器参数为仿真值。
