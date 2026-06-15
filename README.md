# Gripper controller

## Description

This is the ROS 2 control interface for the gripper.

------

------

## Installation

1. Make sure you have already installed and configured your ROS 2 environment.

   ```bash
   source /opt/ros/<ros2-distro>/setup.bash
   sudo apt install python3-colcon-common-extensions python3-serial python3-typing-extensions
   ```

2. Create a colcon workspace: (you can skip this step, if you have already created it)

   ```bash
   mkdir -p ~/ros2_ws/src
   cd ~/ros2_ws/
   ```

3. Clone the whole directory (`dh_gripper_ros`) to your colcon workspace `src` folder.

4. Compile the code

   ```bash
   cd ~/ros2_ws/
   colcon build --symlink-install
   ```

5. Source the workspace. Open `~/.bashrc` file and add at the end the following line.

   ```bash
   source ~/ros2_ws/install/setup.bash
   ```

------

## Instructions

1. #### Connect all hardware and Turn on the power

2. #### Modify launch file and Running controller

   First, modify the launch arguments in `dh_gripper_driver/launch/dh_gripper.launch.py` according to the product model and serial port.

      ```python
      # gripper ID, default 1
      DeclareLaunchArgument("GripperID", default_value="1")
      # gripper model
      DeclareLaunchArgument("GripperModel", default_value="AG95_MB")
      # gripper USB port name or udev symlink
      DeclareLaunchArgument("Connectport", default_value="/dev/ttyUSB0")
      # gripper baudrate, default 115200
      DeclareLaunchArgument("Baudrate", default_value="115200")
      DeclareLaunchArgument("Serial_data_timout", default_value="0.005")
      DeclareLaunchArgument("namespace", default_value="")
      ```

   You can also override these arguments from the command line.

   Now, you can run the controller

   ```bash
   ros2 launch dh_gripper_driver dh_gripper.launch.py
   ```

   Example with a fixed udev device name:

   ```bash
   ros2 launch dh_gripper_driver dh_gripper.launch.py Connectport:=/dev/DH_hand_right
   ```

   > If it runs successfully, the node will initialize the gripper and print the configured parameters.

3. ##### Use topic

   The driver node subscribes to `sensor_msgs/msg/JointState` on `gripper/joint_states_ctrl`.
   With the default namespace, the full control topic is `/gripper/joint_states_ctrl`.

   ```bash
   ros2 topic pub --once /gripper/joint_states_ctrl sensor_msgs/msg/JointState \
     "{header: {stamp: {sec: 0, nanosec: 0}, frame_id: ''}, name: ['gripper_finger1_joint'], position: [0.0], velocity: [100.0], effort: [100.0]}"
   ```

   `position[0]` is the target gripper joint position. The node maps `0.0 ~ 0.95` to the gripper internal position range `0 ~ 1000`.
   `velocity[0]` is used as speed and `effort[0]` is used as force. If `velocity` or `effort` is empty, the node uses `100` by default.
   There is no `initialize` field in this topic message; the node initializes the gripper when it starts.

   The driver publishes the current gripper state to `/gripper/joint_states`.
   If the launch file uses a namespace, include it in the topic name. For example, `namespace:=dh_right` uses `/dh_right/gripper/joint_states_ctrl` and `/dh_right/gripper/joint_states`.

   You can check the current state with:

   ```bash
   ros2 topic echo /gripper/joint_states
   ```

4. ##### Serial port rules

   `dh_hand.rules` creates stable serial port names for the grippers:

   - `/dev/DH_hand_right`
   - `/dev/DH_hand_left`

   Install the udev rule:

   ```bash
   sudo cp dh_hand.rules /etc/udev/rules.d/dh_hand.rules
   sudo udevadm control --reload-rules
   sudo udevadm trigger
   ```

   Then unplug and reconnect the USB serial devices, and check the symlinks:

   ```bash
   ls -l /dev/DH_hand_right /dev/DH_hand_left
   ```

   Make sure the launch file `Connectport` value matches the device name you use. For example:

   ```bash
   ros2 launch dh_gripper_driver dh_gripper.launch.py Connectport:=/dev/DH_hand_right
   ```

   The current rules match FTDI USB serial devices with `idVendor=0403`, `idProduct=6001`, and the serial numbers written in `dh_hand.rules`.
   If your USB serial adapter has a different serial number, first query it:

   ```bash
   udevadm info -a -n /dev/ttyUSB0 | grep -E "idVendor|idProduct|serial"
   ```

   Then update the corresponding `ATTRS{serial}` value in `dh_hand.rules`, reinstall the rule, and reload udev again.
