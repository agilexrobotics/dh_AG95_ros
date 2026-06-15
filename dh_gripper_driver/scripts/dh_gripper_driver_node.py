#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState

from dh_ag_95_driver import DHAG95Driver

class DhGripperDriverNode(Node):

    def __init__(self):
        super().__init__("dh_gripper_driver")

        # -------------------------------
        # Parameters
        # -------------------------------
        self.declare_parameter("Gripper_ID", "1")
        self.declare_parameter("Gripper_Model", "AG95_MB")
        self.declare_parameter("Connect_port", "/dev/dh_ag95_gripper_right")
        self.declare_parameter("BaudRate", "115200")
        self.declare_parameter("Serial_data_timout", 0.01)

        self.gripper_id = int(self.get_parameter("Gripper_ID").value)
        self.gripper_model = self.get_parameter("Gripper_Model").value
        self.connect_port = self.get_parameter("Connect_port").value
        self.baudrate = int(self.get_parameter("BaudRate").value)
        self.serial_data_timout = self.get_parameter("Serial_data_timout").get_parameter_value().double_value

        self.get_logger().info(f"Gripper_ID: {self.gripper_id}")
        self.get_logger().info(f"Gripper_Model: {self.gripper_model}")
        self.get_logger().info(f"Connect_port: {self.connect_port}")
        self.get_logger().info(f"BaudRate: {self.baudrate}")
        self.get_logger().info(f"Serial_data_timout: {self.serial_data_timout}")

        # -------------------------------
        # Init Python Driver
        # -------------------------------
        try:
            self.gripper = DHAG95Driver(self.gripper_id,
                                        self.connect_port,
                                        self.baudrate,
                                        self.serial_data_timout)
            self.gripper.init_gripper(0x01)
            self.get_logger().info("Gripper driver initialized")
        except Exception as e:
            self.get_logger().error(f"Failed to init gripper: {e}")
            raise

        # -------------------------------
        # Subscribers
        # -------------------------------

        self.sub_joint_ctrl = self.create_subscription(
            JointState,
            "gripper/joint_states_ctrl",
            self.on_gripper_joint_states_ctrl,
            1
        )

        # -------------------------------
        # Publisher
        # -------------------------------
        self.joint_state_pub = self.create_publisher(
            JointState,
            "gripper/joint_states",
            1
        )

        # -------------------------------
        # Timer (50Hz = 20ms)
        # -------------------------------
        self.timer = self.create_timer(
            0.001,
            self.publish_states
        )

    # ==========================================================
    # Callback: JointState Control
    # ==========================================================
    def on_gripper_joint_states_ctrl(self, msg: JointState):

        if not msg.position:
            return

        position = msg.position[0]
        speed = 100
        force = 100

        if msg.velocity:
            speed = msg.velocity[0]

        if msg.effort:
            force = msg.effort[0]

        self.get_logger().info(
            f"speed:[{speed}], force:[{force}], position:[{position}]"
        )
        position = round((position / 0.95) * 1000)
        self.gripper.set_speed(int(speed))
        self.gripper.set_force(int(force))
        self.gripper.ctrl_pos(int(position))

    # ==========================================================
    # Publish State
    # ==========================================================
    def publish_states(self):

        try:
            pos = self.gripper.read_pos()
        except Exception:
            print("read err")
            return

        msg = JointState()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.name = ["gripper_finger1_joint"]

        msg.position = [pos / 1000.0 * 0.95]
        self.joint_state_pub.publish(msg)


def main(args=None):
    rclpy.init(args=args)

    node = DhGripperDriverNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()