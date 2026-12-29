from pathlib import Path
import xacro
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node


# 1. 声明启动参数。课堂上只需要改 sim 和 laser_x。
def generate_launch_description():
    switches = ['true', 'false']
    return LaunchDescription([
        DeclareLaunchArgument('sim', default_value='false', choices=switches),
        DeclareLaunchArgument('laser_x', default_value='0.0'),
        DeclareLaunchArgument('rviz', default_value='true', choices=switches),
        DeclareLaunchArgument('gui', default_value='true', choices=switches),
        DeclareLaunchArgument('sliders', default_value='true', choices=switches),
        OpaqueFunction(function=start),
    ])


# 参数就绪后，ROS 2 调用 start。
def start(context):
    args = context.launch_configurations
    sim = args['sim'] == 'true'
    x = float(args['laser_x'])
    if not -0.115 <= x <= 0.115:
        raise ValueError('雷达中心的 X 坐标应在 -0.115 到 0.115 米之间')

    # 2. 把雷达位置传给 Xacro，生成机器人描述。
    share = Path(get_package_share_directory('robot_description'))
    model_file = share / 'urdf/demo_robot.urdf.xacro'
    values = {'laser_x': str(x), 'sim': args['sim']}
    model = xacro.process_file(str(model_file), mappings=values)
    clock = {'use_sim_time': sim}

    # 3. 关节节点发布车轮角度，状态节点根据角度和模型发布 TF。
    publisher = 'joint_state_publisher'
    if not sim and args['sliders'] == 'true':
        publisher = 'joint_state_publisher_gui'

    joints = Node(package=publisher, executable=publisher, parameters=[clock])
    state = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[clock, {'robot_description': model.toxml()}],
    )
    actions = [state, joints]

    # 4. RViz2 显示模型。
    if args['rviz'] == 'true':
        rviz = Node(
            package='rviz2',
            executable='rviz2',
            arguments=['-d', str(share / 'rviz/demo.rviz')],
            parameters=[clock],
        )
        actions.append(rviz)

    # 5. 仿真时先启动墙面场景，再把机器人放进场景。
    if sim:
        gazebo = Path(get_package_share_directory('gazebo_ros'))
        launch_file = gazebo / 'launch/gazebo.launch.py'
        world = str(share / 'worlds/wall.world')
        scene = IncludeLaunchDescription(
            PythonLaunchDescriptionSource(str(launch_file)),
            launch_arguments={'world': world, 'gui': args['gui']}.items(),
        )
        spawn = Node(
            package='gazebo_ros',
            executable='spawn_entity.py',
            arguments=['-topic', '/robot_description', '-entity', 'classroom_robot'],
        )
        actions.append(scene)
        actions.append(spawn)

    return actions
