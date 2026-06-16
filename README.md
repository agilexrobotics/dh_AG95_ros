# dh_AG95_ros

This project provides the 485 protocol support package for the DH_AG95 gripper.

The ROS component supports both Humble and Noetic.

## noetic

<https://github.com/agilexrobotics/dh_AG95_ros/tree/noetic>

```bash
mkdir catkin_ws
mkdir catkin_ws/src
cd catkin_ws/src
```

```bash
git clone -b noetic https://github.com/agilexrobotics/dh_AG95_ros.git
```

```bash
cd ..
```

```bash
catkin_make
```

## humble

<https://github.com/agilexrobotics/dh_AG95_ros/tree/humble>

```bash
mkdir colcon_ws
mkdir colcon_ws/src
cd colcon_ws/src
```

```bash
git clone -b humble https://github.com/agilexrobotics/dh_AG95_ros.git
```

```bash
cd ..
```

```bash
colcon build
```
