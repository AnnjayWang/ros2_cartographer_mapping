import launch
import launch_ros
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
      # 1. 获取机器人描述功能包的**共享目录路径**
    # 获取功能包路径 & 定义默认文件路径
    package_path = get_package_share_directory('robot_description')
    default_xacro_path = os.path.join(package_path, 'urdf', 'robot/robot.urdf.xacro')
    default_gazebo_world_path = os.path.join(package_path, 'world', 'custom_room.world')

    # 2. 声明一个urdf目录的参数，让用户运行launch文件时可自定义URDF路径，便于修改
    action_declare_arg_model_path = launch.actions.DeclareLaunchArgument(
        name = 'model', # 启动参数的名称：model，后续通过LaunchConfiguration('model')调用
        default_value=default_xacro_path,
        description='加载的模型文件路径')

    # 3. 解析 xacro 文件为 urdf 格式
    # ROS2 Launch 的 “命令替换” 功能，相当于在终端执行命令并获取输出。
    substitutions_command_result = launch.substitutions.Command(
        ['xacro ',launch.substitutions.LaunchConfiguration('model') ]) # 价于在终端执行：xacro+模型路径
    # 将解析后的 URDF 文本内容封装为 ROS2 的参数值。
    robot_description_value = launch_ros.parameter_descriptions.ParameterValue(
        substitutions_command_result, value_type=str)

     # 4. 创建**robot_state_publisher节点**
     # 功能：解析URDF文件，发布机器人的TF坐标变换树、机器人描述参数(robot_description)
    action_robot_state_publisher = launch_ros.actions.Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': robot_description_value}])
    

    # 5. 启动 Gazebo 仿真环境
    action_launch_gazebo = launch.actions.IncludeLaunchDescription(     # 用于复用其他 launch 文件
        launch.launch_description_sources.PythonLaunchDescriptionSource(
            [os.path.join(get_package_share_directory('gazebo_ros'), 'launch', 'gazebo.launch.py')]),
            launch_arguments={'world': default_gazebo_world_path, 'verbose': 'true'}.items())

    # 6. 创建 spawn_entity 节点（将模型放入 Gazebo）
    action_spawn_entity = launch_ros.actions.Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=['-topic', 'robot_description',
                   '-entity', 'robot'],
    )

    action_load_joint_state_controller = launch.actions.ExecuteProcess(
        cmd=['ros2', 'control', 'load_controller', 'robot_joint_state_broadcaster', '--set-state', 'active'],
        output='screen',
        shell=True  # 必须开启，否则无法正确解析ros2命令
    )

    action_load_effort_controller = launch.actions.ExecuteProcess(
        cmd=['ros2', 'control', 'load_controller', 'robot_effort_controller', '--set-state', 'active'],
        output='screen',
        shell=True  # 必须开启，否则无法正确解析ros2命令
    )

    action_load_diff_driver_controller = launch.actions.ExecuteProcess(
        cmd=['ros2', 'control', 'load_controller', 'robot_diff_drive_controller', '--set-state', 'active'],
        output='screen',
        shell=True  # 必须开启，否则无法正确解析ros2命令 
    )

    # 7. 组装并返回**启动描述对象**
    return  launch.LaunchDescription([
        action_declare_arg_model_path,
        action_robot_state_publisher,
        action_launch_gazebo,
        action_spawn_entity,
        launch.actions.RegisterEventHandler(
            event_handler=launch.event_handlers.OnProcessExit(
                target_action=action_spawn_entity,
                on_exit=[action_load_joint_state_controller]
            )
        ),
        
        launch.actions.RegisterEventHandler(
            event_handler=launch.event_handlers.OnProcessExit(
                target_action=action_load_joint_state_controller,
                on_exit=[action_load_diff_driver_controller]

            )
        )

    ])


