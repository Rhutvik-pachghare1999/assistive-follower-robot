# Physical TurtleBot 4 assistive follower

ASU RAS 598, Spring 2025. Our team integrated an OAK-D camera, Raspberry Pi 4 and RPLiDAR on a TurtleBot 4 to follow a person around indoor obstacles. Rhutvik Pachghare developed the shoe-tracking model, integrated its predictions with the ROS 2 controller and deployed the software. Mohammad Nasr contributed sensor fusion and Shashank Sing Deo contributed mechanical integration.

[Camera capture](docs/results/real_image_0.png) · [LiDAR visualization](docs/results/lidar_gap_real.png) · [Perception node](my_nodes/scripts/predict_publisher_node.py) · [Controller](my_nodes/scripts/gap_finder.py)

The perception node reads RGB frames and publishes a Path on /rpi_11/prediction_topic. Its pose carries horizontal offset in pixels, depth in metres and heading as a quaternion. The controller uses heading and /rpi_11/scan to publish Twist on /rpi_11/cmd_vel. Empty or blocked scans and missing or expired observations command a full stop. Current controller checks are software tests. Historical hardware success rates and inference latency require original trial and timing logs.

### Hardware Requirements
- TurtleBot 4 (or Create 3 + RPLiDAR)
- OAK-D Camera (DepthAI)
- Raspberry Pi 4 (4 GB+ recommended)
- Ubuntu 22.04 + ROS 2 Humble

### Installation
```bash
# 1. Clone & setup
git clone https://github.com/Rhutvik-pachghare1999/assistive-follower-robot.git
cd assistive-follower-robot

# 2. Install dependencies
pip install -r requirements.txt
# Or conda env create -f environment.yml

# 3. Build from the package in this checkout (do not copy from ~/ros2_ws)
source /opt/ros/humble/setup.bash
mkdir -p ~/ros2_ws/src
ln -s "$(pwd)/my_nodes" ~/ros2_ws/src/my_nodes  # first-time setup
cd ~/ros2_ws
colcon build --packages-select my_nodes --symlink-install
source install/setup.bash

# 4. Confirm that the tracked shoe detector is present
test -f ~/ros2_ws/src/my_nodes/models/shoe_model.pth
```

### Running
```bash
# Terminal 1: Shoe detection + pose estimation
ros2 run my_nodes predict_publisher_node

# Terminal 2: Gap-following navigation
ros2 run my_nodes gap_finder

# Terminal 3 (optional): GUI
python3 ~/assistive-follower-robot/gui/ros2_gui.py  # or use the checkout path
```
