# Robot Cartographer SLAM 项目（基于鱼香ROS进行整理）

本项目是基于 ROS2 的 Cartographer SLAM（同步定位与地图构建）系统，用于机器人的实时 2D 和 3D 定位与建图。

## 项目结构

```
src/
├── cartographer_code/          # Cartographer 官方代码
│   ├── cartographer/           # Cartographer 核心库 (C++)
│   └── cartographer_ros/       # Cartographer ROS2 接口
│       ├── cartographer_ros/       # ROS2 节点实现
│       ├── cartographer_ros_msgs/  # 自定义消息类型
│       └── cartographer_rviz/      # RViz 可视化插件
├── robot_cartographer/         # 机器人 Cartographer 配置包
└── robot_description/          # 机器人描述文件 (URDF/Xacro)
```

## 系统依赖安装

### 1. 安装ROS2
```bash
wget http://fishros.com/install -O fishros && . fishros
```

### 2. 一键安装所有依赖

```bash
# 使用 rosdepc 自动安装所有依赖
sudo pip3 install rosdepc
sudo rosdepc init
rosdepc update

rosdepc install --from-paths src --ignore-src --rosdistro=${ROS_DISTRO} -y
```


## 使用方法

### 1. 配置环境

```bash
# 编译
colcon build

source install/setup.bash
```

### 2. 启动 gazebo仿真与Cartographer 节点

```bash
# 启动仿真环境,加载机器人
ros2 launch robot_description gazebo_sim.launch.py
# 启动 Cartographer SLAM 节点
ros2 launch robot_cartographer cartographer.launch.py

```
rviz2中自行添加Map话题与RobotModel模型，并且选择机器人模型的话题

### 3. 保存地图

```bash
# 安装 nav2_map_server 包
sudo apt install ros-humble-nav2-map-server

# 调用服务保存地图
ros2 run nav2_map_server map_saver_cli -f map
```

## 功能包说明

| 功能包 | 描述 |
|--------|------|
| cartographer | Cartographer 核心 SLAM 库，提供 2D/3D 建图算法 |
| cartographer_ros | ROS2 接口节点，包括 cartographer_node、occupancy_grid_node 等 |
| cartographer_ros_msgs | 自定义 ROS2 消息和服务定义 |
| cartographer_rviz | RViz 可视化插件，用于显示子地图和轨迹 |
| robot_cartographer | 针对特定机器人的 Cartographer 配置和启动文件 |
| robot_description | 机器人 URDF 描述和模型文件 |

