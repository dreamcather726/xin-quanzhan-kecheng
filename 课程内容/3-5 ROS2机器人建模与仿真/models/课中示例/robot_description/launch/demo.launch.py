"""Show the classroom robot or measure a fixed wall in Gazebo Classic."""
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
import xacro


def start(context):
    share = Path(get_package_share_directory('robot_description'))
    sim = LaunchConfiguration('sim').perform(context) == 'true'
    sliders = LaunchConfiguration('sliders').perform(context) == 'true' and not sim
    x = float(LaunchConfiguration('laser_x').perform(context))
    if not -0.115 <= x <= 0.115:
        raise ValueError('laser_x must be between -0.115 and 0.115 metres')
    model = xacro.process_file(
        str(share / 'urdf/demo_robot.urdf.xacro'),
        mappings={'laser_x': str(x), 'sim': str(sim).lower()})
    description = ParameterValue(model.toxml(), value_type=str)
    publisher = 'joint_state_publisher_gui' if sliders else 'joint_state_publisher'
    clock = {'use_sim_time': sim}
    nodes = [
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[clock, {'robot_description': description}]),
        Node(package=publisher, executable=publisher, parameters=[clock]),
        Node(package='rviz2', executable='rviz2', parameters=[clock],
             arguments=['-d', str(share / 'rviz/demo.rviz')],
             condition=IfCondition(LaunchConfiguration('rviz'))),
    ]
    if sim:
        gazebo = Path(get_package_share_directory('gazebo_ros'))
        nodes.extend([
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(str(gazebo / 'launch/gazebo.launch.py')),
                launch_arguments={'world': str(share / 'worlds/wall.world'),
                                  'gui': LaunchConfiguration('gui')}.items()),
            Node(package='gazebo_ros', executable='spawn_entity.py',
                 arguments=['-topic', '/robot_description', '-entity', 'classroom_robot'],
                 output='screen'),
        ])
    return nodes


def generate_launch_description():
    boolean = ['true', 'false']
    return LaunchDescription([
        DeclareLaunchArgument('laser_x', default_value='0.0', description='Forward offset in metres'),
        DeclareLaunchArgument('sim', default_value='false', choices=boolean),
        DeclareLaunchArgument('sliders', default_value='true', choices=boolean),
        DeclareLaunchArgument('rviz', default_value='true', choices=boolean),
        DeclareLaunchArgument('gui', default_value='true', choices=boolean),
        OpaqueFunction(function=start),
    ])
