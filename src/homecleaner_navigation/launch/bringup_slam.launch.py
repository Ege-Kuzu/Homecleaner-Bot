import os
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    nav_pkg = get_package_share_directory('homecleaner_navigation')
    gazebo_pkg = get_package_share_directory('homecleaner_gazebo')
    
    # Dosya yolları
    slam_launch_file = os.path.join(nav_pkg, 'launch', 'slam.launch.py')
    gazebo_launch_file = os.path.join(gazebo_pkg, 'launch', 'gazebo.launch.py')
    rviz_config_file = os.path.join(nav_pkg, 'rviz', 'slam.rviz')

    return LaunchDescription([
        # 1. Gazebo'yu Başlat
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(gazebo_launch_file)
        ),

        # 2. SLAM Toolbox'ı Başlat
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(slam_launch_file),
            launch_arguments={'use_sim_time': 'true'}.items()
        ),

        # 3. RViz'i Başlat
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            arguments=['-d', rviz_config_file],
            output='screen'
        )
    ])
