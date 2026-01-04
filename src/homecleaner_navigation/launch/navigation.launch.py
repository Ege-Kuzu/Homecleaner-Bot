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
    nav2_bringup_pkg = get_package_share_directory('nav2_bringup')
    
    # Harita dosyasının yolu (Az önce kaydettiğimiz harita)
    map_file_path = os.path.join(nav_pkg, 'maps', 'my_home.yaml')
    
    # Nav2 Parametreleri (Standart Nav2 ayarları)
    params_file_path = os.path.join(nav2_bringup_pkg, 'params', 'nav2_params.yaml')
    
    # Gazebo Launch
    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(gazebo_pkg, 'launch', 'gazebo.launch.py')
        )
    )

    # Nav2 Bringup (Harita sunucusu + Planlayıcı + Kontrolcü)
    nav2_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(nav2_bringup_pkg, 'launch', 'bringup_launch.py')
        ),
        launch_arguments={
            'map': map_file_path,
            'use_sim_time': 'true',
            'params_file': params_file_path,
            'autostart': 'true'  # Otomatik başlat
        }.items()
    )

    # RViz (Navigasyon ayarlı)
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', os.path.join(nav2_bringup_pkg, 'rviz', 'nav2_default_view.rviz')],
        output='screen'
    )

    return LaunchDescription([
        gazebo_launch,
        nav2_launch,
        rviz_node
    ])
