# HomeCleaner Bot - CSE412 Robotics Project

Team Members:
* Ege Kuzu - 220611021
* Tuna Bahadır - 220610018

Project Description:
This project implements an sutonomous indoor cleaning robot simulation using ROS 2 Humble and Gazebo. The robot navigates a custom 2+1 apartment layout, generates a map using SLAM, and performs full coverage cleaning using a custom Waypoint-based planner.

Docker Installation (Quick Start)

This project is fully containerized. You can run the entire simulation with a single command.

1. Build the Image

docker build -t homecleanerbot -f docker/Dockerfile .

2. Run the Container
xhost +
docker run -it --rm --name temizlik_robotu \
    -v $(pwd)/src:/root/ros2_ws/src \
    --net=host \
    -e DISPLAY=$DISPLAY \
    -v /tmp/.X11-unix:/tmp/.X11-unix \
    homecleanerbot bash

How to Run:

Step 1: Launch Simulation & Navigation (Terminal 1)

ros2 launch homecleaner_navigation navigation.launch.py

Step 2: Start Cleaning Task (Terminal 2)
Open a new terminal attached to the container:

docker exec -it temizlik_robotu bash
python3 src/homecleaner_behaviors/homecleaner_behaviors/cleaning_node.py

Step 3: RViz Control

Start Cleaning: Click "Publish Point" in RViz.

Stop & Dock: Click "Publish Point" in RViz.

Project Structure:

docker: Contains the build configuration (`Dockerfile`) and the environment setup script (`entrypoint.sh`) for containerization.

homecleaner_description: Robot URDF/Xacro models.

homecleaner_gazebo: World files and Gazebo launch configurations.

homecleaner_navigation: Nav2 parameters, SLAM maps, and RViz config.

homecleaner_behaviors: Custom Python coverage scripts.
