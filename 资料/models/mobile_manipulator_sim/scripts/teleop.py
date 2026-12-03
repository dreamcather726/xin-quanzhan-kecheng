#!/usr/bin/env python3
"""Operate the Gazebo mobile manipulator through its ROS 2 controllers."""

from functools import partial
from math import ceil, degrees, floor, isfinite
from pathlib import Path
import signal
from time import monotonic
import xml.etree.ElementTree as ET

from action_msgs.msg import GoalStatus
from ament_index_python.packages import get_package_share_directory
from control_msgs.action import FollowJointTrajectory
from control_msgs.msg import JointTolerance
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from PyQt5.QtCore import QEvent, Qt, QTimer
from PyQt5.QtWidgets import (
    QApplication, QDoubleSpinBox, QFormLayout, QGridLayout, QGroupBox,
    QHBoxLayout, QLabel, QMainWindow, QPushButton, QSlider, QVBoxLayout, QWidget,
)
import rclpy
from rclpy.action import ActionClient
from rclpy.duration import Duration
from rclpy.executors import SingleThreadedExecutor
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from rclpy.signals import SignalHandlerOptions
from sensor_msgs.msg import JointState
from std_msgs.msg import String
from trajectory_msgs.msg import JointTrajectoryPoint
import yaml


JOINT_LABELS = {
    'arm_base_yaw_joint': '底座旋转',
    'arm_shoulder_pitch_joint': '肩部俯仰',
    'arm_elbow_pitch_joint': '肘部俯仰',
    'arm_wrist_pitch_joint': '腕部俯仰',
    'gripper_roll_joint': '夹爪滚转',
    'gripper_open_joint': '夹爪开合',
}
DIRECTIONS = {
    Qt.Key_W: ('↑  前进  W', 1, 0, 0, 1),
    Qt.Key_A: ('←  左转  A', 0, 1, 1, 0),
    Qt.Key_S: ('↓  倒车  S', -1, 0, 1, 1),
    Qt.Key_D: ('→  右转  D', 0, -1, 1, 2),
}
FRESHNESS = 1.5
ANGLE_SCALE = 1000
SERVO_CENTER_DEGREES = 90.0


def servo_angle_text(joint_position):
    return f'{SERVO_CENTER_DEGREES + degrees(joint_position):.1f}'


class TeleopWindow(QMainWindow):
    def __init__(self, app, node, controllers):
        super().__init__()
        self.node = node
        self.joints = controllers['arm_controller']['ros__parameters']['joints']
        self.base_params = controllers['base_controller']['ros__parameters']
        self.limits = {}
        self.feedback = {}
        self.joint_time = self.odom_time = float('-inf')
        self.odom_twist = Twist()
        self.targets_initialized = False
        self.held_directions = {}
        self.arm_busy = False
        self.arm_goal = None
        self.cancel_requested = False

        self.velocity = node.create_publisher(Twist, '/cmd_vel', 10)
        self.trajectory = ActionClient(node, FollowJointTrajectory,
                                       '/arm_controller/follow_joint_trajectory')
        latest = QoSProfile(depth=1, reliability=ReliabilityPolicy.BEST_EFFORT)
        description = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        node.create_subscription(String, '/robot_description', self.read_description, description)
        node.create_subscription(JointState, '/joint_states', self.read_joints, latest)
        node.create_subscription(Odometry, '/odom', self.read_odometry, latest)

        self.setWindowTitle('移动机械臂遥控台')
        self.setMinimumSize(800, 450)
        self.build_view()
        app.installEventFilter(self)
        self.refresh()

    def build_view(self):
        contents = QWidget()
        self.setCentralWidget(contents)
        layout = QVBoxLayout(contents)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(16)
        title = QLabel('移动机械臂遥控台')
        title.setObjectName('title')
        layout.addWidget(title)

        panels = QHBoxLayout()
        panels.setSpacing(16)
        panels.addWidget(self.build_base_panel(), 2)
        panels.addWidget(self.build_arm_panel(), 3)
        layout.addLayout(panels, 1)

        self.setStyleSheet("""
            QWidget { background: #f2f5f8; color: #18324a; font-size: 14px; }
            QLabel#title { font-size: 24px; font-weight: bold; }
            QGroupBox { border: 1px solid #c3d0dc; border-radius: 8px;
                        margin-top: 11px; padding: 12px; font-weight: bold; }
            QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0px 5px; }
            QPushButton { background: #ffffff; border: 1px solid #a6bbce;
                          border-radius: 5px; padding: 6px 9px; }
            QPushButton:pressed { background: #d3e7f8; }
            QPushButton:disabled { color: #788795; background: #e5ebf1; }
            QPushButton#send { color: white; background: #1d5f91; font-weight: bold; }
            QPushButton#send:disabled { color: #788795; background: #e5ebf1; }
            QPushButton#stop { color: #8a2228; border-color: #c98689; font-weight: bold; }
            QDoubleSpinBox { background: white; padding: 3px; }
        """)

    def build_base_panel(self):
        panel = QGroupBox('底盘')
        layout = QVBoxLayout(panel)
        self.base_status = QLabel()
        self.base_feedback = QLabel()
        layout.addWidget(self.base_status)
        layout.addWidget(self.base_feedback)

        speeds = QFormLayout()
        self.linear_speed = self.speed_input('linear.x', 0.08, ' m/s')
        self.angular_speed = self.speed_input('angular.z', 0.40, ' rad/s')
        speeds.addRow('直行速度', self.linear_speed)
        speeds.addRow('转向速度', self.angular_speed)
        layout.addLayout(speeds)

        pad = QGridLayout()
        self.drive_buttons = {}
        for key, (label, linear, angular, row, column) in DIRECTIONS.items():
            button = QPushButton(label)
            button.pressed.connect(partial(self.start_drive, button, linear, angular))
            button.released.connect(partial(self.release_drive, button))
            pad.addWidget(button, row, column)
            self.drive_buttons[key] = button
        layout.addLayout(pad)
        layout.addWidget(QLabel('长按按钮或 W/A/S/D，松开停车'))
        layout.addStretch()

        stop = QPushButton('停车 / 停臂  Esc')
        stop.setObjectName('stop')
        stop.clicked.connect(self.stop_all)
        layout.addWidget(stop)
        return panel

    def speed_input(self, axis, initial, unit):
        field = QDoubleSpinBox()
        field.setRange(0.01, self.base_params[f'{axis}.max_velocity'])
        field.setSingleStep(0.01 if axis == 'linear.x' else 0.05)
        field.setValue(initial)
        field.setSuffix(unit)
        return field

    def build_arm_panel(self):
        panel = QGroupBox('机械臂和夹爪')
        layout = QVBoxLayout(panel)
        self.arm_status = QLabel('等待仿真连接')
        layout.addWidget(self.arm_status)

        angles = QGridLayout()
        angles.addWidget(QLabel('关节'), 0, 0)
        angles.addWidget(QLabel('目标舵机角（°）'), 0, 1, 1, 2)
        angles.addWidget(QLabel('反馈（°）'), 0, 3)
        angles.setColumnStretch(1, 1)
        self.sliders = {}
        self.actual_labels = {}
        for row, joint in enumerate(self.joints, start=1):
            slider = QSlider(Qt.Horizontal)
            slider.setAccessibleName(JOINT_LABELS.get(joint, joint))
            target = QLabel(servo_angle_text(0.0))
            actual = QLabel('—')
            for label in (target, actual):
                label.setMinimumWidth(58)
                label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            slider.valueChanged.connect(lambda value, label=target: label.setText(
                servo_angle_text(value / ANGLE_SCALE)))
            angles.addWidget(QLabel(JOINT_LABELS.get(joint, joint)), row, 0)
            angles.addWidget(slider, row, 1)
            angles.addWidget(target, row, 2)
            angles.addWidget(actual, row, 3)
            self.sliders[joint] = slider
            self.actual_labels[joint] = actual
        layout.addLayout(angles, 1)
        layout.addWidget(QLabel('舵机中位 90°，滑块按仿真关节限位。'))

        actions = QHBoxLayout()
        self.sync_button = QPushButton('读取当前位置')
        self.sync_button.clicked.connect(self.sync_targets)
        self.home_button = QPushButton('回零')
        self.home_button.clicked.connect(self.send_home)
        self.send_button = QPushButton('发送目标')
        self.send_button.setObjectName('send')
        self.send_button.clicked.connect(self.send_targets)
        for button in (self.sync_button, self.home_button, self.send_button):
            actions.addWidget(button)
        layout.addLayout(actions)
        return panel

    def read_description(self, message):
        try:
            root = ET.fromstring(message.data)
            if root.find("./link[@name='base_drive_link']") is None:
                return
            joints = {joint.get('name'): joint for joint in root.findall('joint')}
            limits = {}
            for name in self.joints:
                limit = joints[name].find('limit')
                if limit is None:
                    return
                low, high, speed = (float(limit.attrib[key]) for key in ('lower', 'upper', 'velocity'))
                if not all(map(isfinite, (low, high, speed))) or low >= high or speed <= 0:
                    return
                limits[name] = (ceil(low * ANGLE_SCALE), floor(high * ANGLE_SCALE), speed)
        except (ET.ParseError, KeyError, ValueError):
            return
        self.limits = limits
        for name, (low, high, _speed) in limits.items():
            self.sliders[name].setRange(low, high)

    def read_joints(self, message):
        positions = dict(zip(message.name, message.position))
        if all(name in positions and isfinite(positions[name]) for name in self.joints):
            self.feedback = positions
            self.joint_time = monotonic()

    def read_odometry(self, message):
        if message.child_frame_id == 'base_drive_link':
            self.odom_twist = message.twist.twist
            self.odom_time = monotonic()

    def base_ready(self):
        return monotonic() - self.odom_time < FRESHNESS

    def arm_ready(self):
        return (self.base_ready() and bool(self.limits)
                and monotonic() - self.joint_time < FRESHNESS
                and self.trajectory.server_is_ready())

    def refresh(self):
        base_ready = self.base_ready()
        arm_ready = self.arm_ready()
        self.base_status.setText('●  底盘已连接' if base_ready else '○  等待底盘里程计')
        self.base_feedback.setText(
            f'里程计反馈  {self.odom_twist.linear.x:+.2f} m/s  /  '
            f'{self.odom_twist.angular.z:+.2f} rad/s' if base_ready else '里程计反馈  —')
        for button in self.drive_buttons.values():
            button.setEnabled(base_ready)
        if self.held_directions:
            self.publish_drive()
        fresh_joints = monotonic() - self.joint_time < FRESHNESS
        for name, label in self.actual_labels.items():
            label.setText(servo_angle_text(self.feedback[name]) if fresh_joints else '—')
        if not arm_ready and self.targets_initialized and not self.arm_busy:
            self.targets_initialized = False
            self.arm_status.setText('连接中断，等待关节反馈')
        if arm_ready and not self.targets_initialized and not self.arm_busy:
            self.sync_targets()
            self.arm_status.setText('●  机械臂已连接')
        editable = arm_ready and not self.arm_busy
        for control in (*self.sliders.values(), self.sync_button, self.home_button, self.send_button):
            control.setEnabled(editable)

    def eventFilter(self, watched, event):
        kind = event.type()
        if watched is self and kind == QEvent.WindowDeactivate:
            self.stop_drive()
        if kind not in (QEvent.KeyPress, QEvent.KeyRelease) or not self.isActiveWindow():
            return False
        key = event.key()
        if key == Qt.Key_Escape and kind == QEvent.KeyPress:
            self.stop_all()
            return True
        forbidden = Qt.ControlModifier | Qt.AltModifier | Qt.MetaModifier
        if key not in DIRECTIONS:
            return False
        if kind == QEvent.KeyRelease:
            if not event.isAutoRepeat():
                self.release_drive(key)
            return True
        if not event.isAutoRepeat() and not (event.modifiers() & forbidden):
            _, linear, angular, _, _ = DIRECTIONS[key]
            self.start_drive(key, linear, angular)
        return True

    def start_drive(self, source, linear, angular):
        if self.base_ready():
            self.held_directions[source] = (linear, angular)
            self.publish_drive()

    def release_drive(self, source):
        if self.held_directions.pop(source, None) is not None:
            self.publish_drive()

    def publish_drive(self):
        if not self.base_ready():
            self.held_directions.clear()
        command = Twist()
        if self.held_directions:
            linear, angular = self.held_directions[next(reversed(self.held_directions))]
            command.linear.x = linear * self.linear_speed.value()
            command.angular.z = angular * self.angular_speed.value()
        self.velocity.publish(command)

    def stop_drive(self):
        if self.held_directions:
            self.held_directions.clear()
            self.velocity.publish(Twist())

    def stop_all(self):
        self.held_directions.clear()
        self.velocity.publish(Twist())
        if self.arm_busy and not self.cancel_requested:
            self.cancel_requested = True
            self.arm_status.setText('正在停止机械臂')
            if self.arm_goal is not None:
                self.arm_goal.cancel_goal_async()

    def sync_targets(self):
        for name, slider in self.sliders.items():
            slider.setValue(round(self.feedback[name] * ANGLE_SCALE))
        self.targets_initialized = True

    def send_home(self):
        for slider in self.sliders.values():
            slider.setValue(0)
        self.send_targets()

    def send_targets(self):
        if self.arm_busy or not self.arm_ready():
            return
        positions = [self.sliders[name].value() / ANGLE_SCALE for name in self.joints]
        duration = max(2.0, 1.25 * max(
            abs(position - self.feedback[name]) / self.limits[name][2]
            for name, position in zip(self.joints, positions)
        ))
        goal = FollowJointTrajectory.Goal()
        goal.trajectory.joint_names = self.joints
        goal.trajectory.points = [JointTrajectoryPoint(
            positions=positions, time_from_start=Duration(seconds=duration).to_msg())]
        goal.goal_tolerance = [JointTolerance(name=name, position=0.02) for name in self.joints]
        self.arm_busy = True
        self.arm_status.setText('正在执行目标姿态')
        self.trajectory.send_goal_async(goal).add_done_callback(self.goal_accepted)
        self.refresh()

    def goal_accepted(self, future):
        handle = future.result()
        if not handle.accepted:
            self.finish_goal('控制器拒绝了目标')
            return
        self.arm_goal = handle
        handle.get_result_async().add_done_callback(self.goal_finished)
        if self.cancel_requested:
            handle.cancel_goal_async()

    def goal_finished(self, future):
        reply = future.result()
        if reply.status == GoalStatus.STATUS_SUCCEEDED and reply.result.error_code == 0:
            self.finish_goal('已到达目标姿态')
        elif reply.status == GoalStatus.STATUS_CANCELED:
            self.finish_goal('机械臂已停止')
        else:
            self.finish_goal(f'轨迹执行异常（{reply.result.error_code}）')

    def finish_goal(self, status):
        self.arm_busy = False
        self.arm_goal = None
        self.cancel_requested = False
        self.arm_status.setText(status)
        self.refresh()

    def closeEvent(self, event):
        self.stop_all()
        super().closeEvent(event)


def main():
    package = Path(get_package_share_directory('mobile_manipulator_sim'))
    with (package / 'config' / 'controllers.yaml').open(encoding='utf-8') as stream:
        controllers = yaml.safe_load(stream)

    app = QApplication([])
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    node = rclpy.create_node('mobile_manipulator_teleop')
    executor = SingleThreadedExecutor()
    executor.add_node(node)
    window = TeleopWindow(app, node, controllers)

    def poll_ros():
        for _ in range(6):
            executor.spin_once(timeout_sec=0.0)

    ros_timer = QTimer(window)
    ros_timer.timeout.connect(poll_ros)
    ros_timer.start(20)
    view_timer = QTimer(window)
    view_timer.timeout.connect(window.refresh)
    view_timer.start(100)
    signal.signal(signal.SIGINT, lambda *_args: window.close())
    signal.signal(signal.SIGTERM, lambda *_args: window.close())
    window.show()
    try:
        return app.exec_()
    finally:
        deadline = monotonic() + 1.0
        while window.arm_busy and monotonic() < deadline:
            executor.spin_once(timeout_sec=0.05)
        executor.shutdown()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    raise SystemExit(main())
