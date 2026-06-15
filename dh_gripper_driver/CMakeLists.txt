cmake_minimum_required(VERSION 3.8)
project(dh_gripper_driver)

if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 14)
endif()

add_compile_options(-Wall -Wextra -Wpedantic)

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)
find_package(sensor_msgs REQUIRED)

install(
  DIRECTORY launch
  DESTINATION share/${PROJECT_NAME}
)
# 安装可执行 python node
install(
  PROGRAMS
    scripts/dh_gripper_driver_node.py
  DESTINATION lib/${PROJECT_NAME}
)

# 安装 Python 模块目录
install(
  DIRECTORY scripts/dh_ag_95_driver
  DESTINATION lib/${PROJECT_NAME}
)

# 安装 launch 文件
install(
  DIRECTORY launch
  DESTINATION share/${PROJECT_NAME}
)

ament_package()

