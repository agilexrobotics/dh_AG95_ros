# Gripper controller

## Description

This is the control interface for the  gripper.

------

------

## Installation

1. Make sure you have already installed and Configured Your [ROS](http://wiki.ros.org/ROS/Tutorials/InstallingandConfiguringROSEnvironment)  Environment

2. Create and build a [catkin workspace](http://wiki.ros.org/catkin/workspaces): (you can skip this step , if you have already created it)

   ```bash
   mkdir -p ~/catkin_ws/src/dh_gripper_ros
   cd ~/catkin_ws/dh_gripper_ros
   catkin_make
   ```

3. Clone the whole directory( `dh_gripper_driver_ros` ) to  your catkin's workspace src folder

4. Compile the code

   ```bash
   cd ~/catkin_ws/
   catkin_make
   ```

5. Add the path including to the `ROS_PACKAGE_PATH` environment variable. Open `~/.bashrc` file and add at the end the following line.

   ```bash
   source ~/catkin_ws/devel/setup.bash
   ```

------

## Instructions

1. #### Connect all hardware and Turn on the power

2. #### Modify launch file and Running controller

   First , Modify the  `dh_gripper.launch` file in according to the product model

      ```xml
       <!-- gripper ID, default 1 -->
       <arg name="GripperID" default="1"/>
       <!-- gripper model -->
       <arg name="GripperModel" default="AG95_MB"/>
       <!-- gripper USB port name or udev symlink -->
       <arg name="Connectport" default="/dev/dh_ag95_gripper_right"/>
       <!-- gripper baudrate, default 115200 -->
       <arg name="Baudrate" default="115200"/>
      ```

   Now , you can running controller

   ```bash
   roslaunch dh_gripper_driver dh_gripper.launch
   ```

   > If If it runs successfully , you will see the initialization of the gripper,and then auto close and open

3. ##### Use topic

   The driver node subscribes to `sensor_msgs/JointState` on `gripper/joint_states_ctrl`.
   With the default namespace, the full control topic is `/gripper/joint_states_ctrl`.

   ```bash
   rostopic pub -1 /gripper/joint_states_ctrl sensor_msgs/JointState \
     "{header: auto, name: ['gripper_finger1_joint'], position: [0.0], velocity: [100.0], effort: [100.0]}"
   ```

   `position[0]` is the target gripper joint position. The node maps `0.0 ~ 0.95` to the gripper internal position range `0 ~ 1000`.
   `velocity[0]` is used as speed and `effort[0]` is used as force. If `velocity` or `effort` is empty, the node uses `100` by default.
   There is no `initialize` field in this topic message; the node initializes the gripper when it starts.

   The driver publishes the current gripper state to `/gripper/joint_states`.
   If the launch file uses a namespace, include it in the topic name. For example, `dh_gripper_right.launch` uses `/dh_right/gripper/joint_states_ctrl` and `/dh_right/gripper/joint_states`; `dh_gripper_left.launch` uses `/dh_left/gripper/joint_states_ctrl` and `/dh_left/gripper/joint_states`.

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
   roslaunch dh_gripper_driver dh_gripper.launch Connectport:=/dev/DH_hand_right
   ```

   The current rules match FTDI USB serial devices with `idVendor=0403`, `idProduct=6001`, and the serial numbers written in `dh_hand.rules`.
   If your USB serial adapter has a different serial number, first query it:

   ```bash
   udevadm info -a -n /dev/ttyUSB0 | grep -E "idVendor|idProduct|serial"
   ```

   Then update the corresponding `ATTRS{serial}` value in `dh_hand.rules`, reinstall the rule, and reload udev again.

5. ##### Enjoy it

### gazebo7

   ```bash
   sudo apt-get install ros-kinetic-gazebo-ros-pkgs ros-kinetic-gazebo-ros-control
   ```

   ```bash
   catkin_make
   ```
