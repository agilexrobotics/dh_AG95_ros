#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import rospy
import sys
import threading
from pathlib import Path
from sensor_msgs.msg import JointState

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from dh_ag_95_driver import DHAG95Driver

class DhGripperDriverNode(object):

    def __init__(self):
        # -------------------------------
        # Parameters
        # -------------------------------
        self.gripper_id = int(rospy.get_param("~Gripper_ID", "1"))
        self.gripper_model = rospy.get_param("~Gripper_Model", "AG95_MB")
        self.connect_port = rospy.get_param(
            "~Connect_port", "/dev/dh_ag95_gripper_right"
        )
        self.baudrate = int(rospy.get_param("~BaudRate", "115200"))
        self.serial_data_timout = float(rospy.get_param("~Serial_data_timout", 0.01))
        self.topicHz = float(rospy.get_param("~topicHz", 50))
        self.state_read_hz = float(rospy.get_param("~StateReadHz", 20))
        self.read_pause_after_command = float(
            rospy.get_param("~ReadPauseAfterCommand", 0.05)
        )

        rospy.loginfo("Gripper_ID: %s", self.gripper_id)
        rospy.loginfo("Gripper_Model: %s", self.gripper_model)
        rospy.loginfo("Connect_port: %s", self.connect_port)
        rospy.loginfo("BaudRate: %s", self.baudrate)
        rospy.loginfo("Serial_data_timout: %s", self.serial_data_timout)
        rospy.loginfo("topicHz: %s", self.topicHz)
        rospy.loginfo("StateReadHz: %s", self.state_read_hz)
        rospy.loginfo("ReadPauseAfterCommand: %s", self.read_pause_after_command)
        if self.topicHz <= 0:
            self.topicPubDuration = 0.02
        else:
            self.topicPubDuration = 1.0 / self.topicHz
        rospy.loginfo("topicPubDuration: %s", self.topicPubDuration)
        self.pos = 0.0
        self.serial_lock = threading.Lock()
        self.last_command_time = rospy.Time(0)
        # -------------------------------
        # Init Python Driver
        # -------------------------------
        try:
            self.gripper = DHAG95Driver(self.gripper_id,
                                        self.connect_port,
                                        self.baudrate,
                                        self.serial_data_timout)
            self.gripper.init_gripper(0x01)
            rospy.loginfo("Gripper driver initialized")
        except Exception as e:
            rospy.logerr("Failed to init gripper: %s", e)
            raise

        # -------------------------------
        # Subscribers
        # -------------------------------

        self.sub_joint_ctrl = rospy.Subscriber(
            "gripper/joint_states_ctrl",
            JointState,
            self.on_gripper_joint_states_ctrl,
            queue_size=1
        )

        # -------------------------------
        # Publisher
        # -------------------------------
        self.joint_state_pub = rospy.Publisher(
            "gripper/joint_states",
            JointState,
            queue_size=1
        )

        # -------------------------------
        # Timers
        # -------------------------------
        if self.state_read_hz > 0:
            self.update_timer = rospy.Timer(
                rospy.Duration(1.0 / self.state_read_hz),
                self.update_pos
            )
        self.pub_timer = rospy.Timer(
            rospy.Duration(self.topicPubDuration),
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

        rospy.loginfo("speed:[%s], force:[%s], position:[%s]",
                      speed, force, position)
        position = round((position / 0.95) * 1000)
        with self.serial_lock:
            self.gripper.set_speed(int(speed))
            self.gripper.set_force(int(force))
            self.gripper.ctrl_pos(int(position))
            self.last_command_time = rospy.Time.now()

    def update_pos(self, _event):
        if (
            self.read_pause_after_command > 0
            and (rospy.Time.now() - self.last_command_time).to_sec()
            < self.read_pause_after_command
        ):
            return

        if not self.serial_lock.acquire(False):
            return

        try:
            self.pos = self.gripper.read_pos()
        except Exception:
            rospy.logwarn_throttle(1.0, f"{self.connect_port} read err")
        finally:
            self.serial_lock.release()
    # ==========================================================
    # Publish State
    # ==========================================================
    def publish_states(self, _event):
        msg = JointState()
        msg.header.stamp = rospy.Time.now()
        msg.name = ["gripper_finger1_joint"]

        msg.position = [self.pos / 1000.0 * 0.95]
        self.joint_state_pub.publish(msg)


def main():
    rospy.init_node("dh_gripper_driver")
    DhGripperDriverNode()

    try:
        rospy.spin()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
