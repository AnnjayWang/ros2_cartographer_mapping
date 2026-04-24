import launch
import launch_ros
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
      # 1. 获取机器人描述功能包的**共享目录路径**
    # 获取默认的路径
    package_path = get_package_share_directory('robot_description')
    default_urdf_path = os.path.join(package_path, 'urdf', 'first_robot.urdf')
    default_rviz_path = os.path.join(package_path, 'config', 'display_robot_model.rviz')

    # 2. 声明一个urdf目录的参数，让用户运行launch文件时可自定义URDF路径，便于修改
    action_declare_arg_model_path = launch.actions.DeclareLaunchArgument(
        name = 'model', # 启动参数的名称：model，后续通过LaunchConfiguration('model')调用
        default_value=default_urdf_path,
        description='加载的模型文件路径')

     # 3. 读取URDF文件内容并封装为ROS2参数格式
    # 通过文件路径，获取内容，并转换成参数值，以供传入robot_state_publisher
    # substitutions_command_result = launch.substitutions.Command(
    #     ['cat ',launch.substitutions.LaunchConfiguration('model') ])
    substitutions_command_result = launch.substitutions.Command(
        ['xacro ',launch.substitutions.LaunchConfiguration('model') ])
    # 将cat命令读取的URDF内容，封装为ROS2可识别的参数值
    robot_description_value = launch_ros.parameter_descriptions.ParameterValue(
        substitutions_command_result, value_type=str)

     # 4. 创建**robot_state_publisher节点**
     # 功能：解析URDF文件，发布机器人的TF坐标变换树、机器人描述参数(robot_description)
    action_robot_state_publisher = launch_ros.actions.Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': robot_description_value}])
    
     # 5. 创建**joint_state_publisher节点**
    # 功能：发布机器人的关节状态信息（joint_states话题），rviz2需要该话题才能显示机器人的关节位置
    action_joint_state_publisher = launch_ros.actions.Node(
        package='joint_state_publisher',
        executable='joint_state_publisher')
    
    # 6. 创建**rviz2节点**，启动机器人可视化工具
    action_rviz_node = launch_ros.actions.Node(
        package='rviz2',
        executable='rviz2',
        arguments=['-d', default_rviz_path])

    # 7. 组装并返回**启动描述对象**
    return  launch.LaunchDescription([
        action_declare_arg_model_path,
        action_robot_state_publisher,
        action_joint_state_publisher,
        action_rviz_node

    ])

