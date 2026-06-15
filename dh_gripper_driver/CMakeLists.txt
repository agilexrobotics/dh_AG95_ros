cmake_minimum_required(VERSION 3.0.2)
project(dh_gripper_driver)

find_package(catkin REQUIRED COMPONENTS
  rospy
  sensor_msgs
)

catkin_package()

catkin_install_python(PROGRAMS
  scripts/dh_gripper_driver_node.py
  DESTINATION lib/${PROJECT_NAME}
)

install(DIRECTORY
  scripts/dh_ag_95_driver
  DESTINATION lib/${PROJECT_NAME}
  PATTERN "__pycache__" EXCLUDE
  PATTERN "*.pyc" EXCLUDE
)

install(FILES
  launch/dh_gripper.launch
  DESTINATION ${CATKIN_PACKAGE_SHARE_DESTINATION}/launch
)
