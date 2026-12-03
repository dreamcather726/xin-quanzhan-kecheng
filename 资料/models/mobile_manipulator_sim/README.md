# 启动移动机械臂仿真

在 Ubuntu 22.04 或 WSL2 的 ROS 2 Humble 环境中运行。先把 `mobile_manipulator_description` 和 `mobile_manipulator_sim` 放到 `~/mobile_manipulator_ws/src/`。如果旧仿真还在运行，先在旧终端按 `Ctrl+C`。

```bash
cd ~/mobile_manipulator_ws
source /opt/ros/humble/setup.bash
sudo apt install ros-humble-gazebo-ros ros-humble-gazebo-plugins ros-humble-gazebo-ros2-control \
  ros-humble-diff-drive-controller ros-humble-joint-trajectory-controller \
  ros-humble-joint-state-broadcaster python3-pyqt5 python3-yaml fonts-noto-cjk &&
  colcon build --packages-select mobile_manipulator_description mobile_manipulator_sim &&
  source install/setup.bash &&
  ROS_DOMAIN_ID=108 ROS_LOCALHOST_ONLY=1 GAZEBO_MASTER_URI=http://127.0.0.1:11608 \
  ALSOFT_DRIVERS=null ros2 launch mobile_manipulator_sim bringup.launch.py rviz:=true teleop:=true
```
