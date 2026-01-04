FROM osrf/ros:humble-desktop-full

# Gerekli paketleri yükle (Nav2, SLAM Toolbox, Simple Commander eklendi)
RUN apt-get update && apt-get install -y \
    ros-humble-navigation2 \
    ros-humble-nav2-bringup \
    ros-humble-slam-toolbox \
    ros-humble-xacro \
    ros-humble-robot-localization \
    ros-humble-gazebo-ros-pkgs \
    ros-humble-rmw-cyclonedds-cpp \
    ros-humble-teleop-twist-keyboard \
    ros-humble-nav2-simple-commander \
    python3-colcon-common-extensions \
    git \
    nano \
    && rm -rf /var/lib/apt/lists/*

# Workspace oluştur
WORKDIR /root/ros2_ws

# Kaynak dosyaları kopyala
COPY ./src /root/ros2_ws/src

# Entrypoint scriptini ayarla
COPY ./docker/entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh
ENTRYPOINT ["/entrypoint.sh"]

CMD ["bash"]
