import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, ExecuteProcess
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
import xacro

def generate_launch_description():
    pkg_path = get_package_share_directory('homecleaner_gazebo')
    desc_pkg_path = get_package_share_directory('homecleaner_description')
    
    # World Dosyası
    world_path = os.path.join(pkg_path, 'worlds', 'home.world')
    
    # Robot URDF İşleme
    xacro_file = os.path.join(desc_pkg_path, 'urdf', 'robot.urdf.xacro')
    robot_description_config = xacro.process_file(xacro_file)
    robot_desc = robot_description_config.toxml()

    return LaunchDescription([
        # Gazebo'yu Başlat
        ExecuteProcess(
            cmd=['gazebo', '--verbose', '-s', 'libgazebo_ros_init.so', '-s', 'libgazebo_ros_factory.so', world_path],
            output='screen'
        ),
        
        # Robot State Publisher (TF Yayınlar)
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='screen',
            parameters=[{'robot_description': robot_desc, 'use_sim_time': True}]
        ),

        # Robotu Gazebo'ya Spawn Et
        Node(
            package='gazebo_ros',
            executable='spawn_entity.py',
            arguments=['-topic', 'robot_description', '-entity', 'homecleaner_bot', '-x', '-0.5', '-y', '0.0', '-z', '0.1'],
            output='screen'
        )
    ])
