from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    gripper_id = LaunchConfiguration("GripperID")
    gripper_model = LaunchConfiguration("GripperModel")
    connect_port = LaunchConfiguration("Connectport")
    baudrate = LaunchConfiguration("Baudrate")
    serial_data_timout = LaunchConfiguration("Serial_data_timout")
    namespace = LaunchConfiguration("namespace")

    driver = Node(
        package="dh_gripper_driver",
        executable="dh_gripper_driver_node.py",
        namespace=namespace,
        output="screen",
        parameters=[
            {
                "Gripper_ID": ParameterValue(gripper_id, value_type=str),
                "Gripper_Model": ParameterValue(gripper_model, value_type=str),
                "Connect_port": ParameterValue(connect_port, value_type=str),
                "BaudRate": ParameterValue(baudrate, value_type=str),
                "Serial_data_timout": ParameterValue(serial_data_timout, value_type=float),
            }
        ],
    )

    return LaunchDescription(
        [
            DeclareLaunchArgument("GripperID", default_value="1"),
            DeclareLaunchArgument("GripperModel", default_value="AG95_MB"),
            DeclareLaunchArgument("Connectport", default_value="/dev/ttyUSB0"),
            DeclareLaunchArgument("Baudrate", default_value="115200"),
            DeclareLaunchArgument("Serial_data_timout", default_value="0.005"),
            DeclareLaunchArgument("namespace", default_value=""),
            driver,
        ]
    )

