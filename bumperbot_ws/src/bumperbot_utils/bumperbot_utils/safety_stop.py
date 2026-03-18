#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from std_msgs.msg import Bool
import math
from enum import Enum
from rclpy.action import ActionClient
from twist_mux_msgs.action import JoyTurbo
from visualization_msgs.msg import Marker, MarkerArray

class State(Enum):
    FREE = 0 # no-obstacles detected in any of the set thresholds
    WARNING = 1 
    DANGER = 2

class SafetyStop(Node):
    def __init__(self):
        super().__init__("safety_stop_node")

        self.declare_parameter("danger_distance",0.2)
        self.declare_parameter("warning_distance",0.6) # to slow down velocity of robot when warned
        self.declare_parameter("scan_topic","scan")
        self.declare_parameter("safety_stop_topic","safety_stop")

        self.danger_distance = self.get_parameter("danger_distance").get_parameter_value().double_value
        self.scan_topic = self.get_parameter("scan_topic").get_parameter_value().string_value
        self.safety_stop_topic = self.get_parameter("safety_stop_topic").get_parameter_value().string_value
        self.warning_distance = self.get_parameter("warning_distance").get_parameter_value().double_value

        # publisher/subscriber
        self.laser_sub = self.create_subscription(LaserScan, self.scan_topic, self.laser_callback,10)
        self.safety_stop_pub = self.create_publisher(Bool, self.safety_stop_topic, 10)
        self.zones_pub = self.create_publisher(MarkerArray, "zones", 10)

        # creating action client to communicate with the turbo action server of TwistMux
        self.decrease_speed_client = ActionClient(self, JoyTurbo,"joy_turbo_decrease")
        self.increase_speed_client = ActionClient(self, JoyTurbo,"joy_turbo_increase")

        while not self.decrease_speed_client.wait_for_server(timeout_sec = 1.0) and rclpy.ok():
            self.get_logger().warn("Action /joy_turbo_decrease not available! Waiting...")

        while not self.increase_speed_client.wait_for_server(timeout_sec = 1.0) and rclpy.ok():
            self.get_logger().warn("Action /joy_turbo_increase not available! Waiting...")

        self.state = State.FREE
        self.prev_state = State.FREE
        self.is_first_msg = True

        # creating marker zones
        self.zones = MarkerArray()

        ### warning zone marker
        warning_zone = Marker()
        # marker id:
        warning_zone.id = 0
        # visualize the marker
        warning_zone.action = Marker.ADD
        # marker type: flattend cylinder
        warning_zone.type = Marker.CYLINDER
        warning_zone.scale.z = 0.001 # flattening the cylinder
        warning_zone.scale.x = self.warning_distance * 2 # warning-zone diameter  
        warning_zone.scale.y = self.warning_distance * 2 # warning-zone diameter
        warning_zone.color.r = 1.0
        warning_zone.color.g = 0.984
        warning_zone.color.b = 0.0
        warning_zone.color.a = 0.5
        
        ### danger zone marker
        danger_zone = Marker()
        # marker id:
        danger_zone.id = 1
        # visualize the marker
        danger_zone.action = Marker.ADD
        # marker type: flattend cylinder
        danger_zone.type = Marker.CYLINDER
        danger_zone.scale.z = 0.001 # flattening the cylinder
        danger_zone.scale.x = self.danger_distance * 2 # warning-zone diameter  
        danger_zone.scale.y = self.danger_distance * 2 # warning-zone diameter
        danger_zone.color.r = 1.0
        danger_zone.color.g = 0.0
        danger_zone.color.b = 0.0
        danger_zone.color.a = 0.5
        danger_zone.pose.position.z = 0.01 # to avoid overlapping of warning and danger zone markers
        self.zones.markers = [warning_zone, danger_zone]


    def laser_callback(self, msg:LaserScan):
        self.state = State.FREE

        for range_value in msg.ranges:
            # ignore un-reflected beams (consider only reflected beams)
            if not math.isinf(range_value) and range_value <= self.warning_distance:
                self.state = State.WARNING
                if range_value<=self.danger_distance:
                    self.state = State.DANGER
                    break
                    
        if self.state != self.prev_state:
            is_safety_stop = Bool()
            if self.state == State.WARNING:
                is_safety_stop.data = False

                # change transparency of markers
                self.zones.markers[0].color.a = 1.0
                self.zones.markers[1].color.a = 0.5

                # slowing down the robot
                self.decrease_speed_client.send_goal_async(JoyTurbo.Goal())

            elif self.state == State.DANGER:
                # change transparency of markers
                self.zones.markers[0].color.a = 1.0
                self.zones.markers[1].color.a = 1.0

                is_safety_stop.data = True

            elif self.state == State.FREE:
                # change transparency of markers
                self.zones.markers[0].color.a = 0.5
                self.zones.markers[1].color.a = 0.5

                is_safety_stop.data = False
                self.increase_speed_client.send_goal_async(JoyTurbo.Goal())

            self.prev_state = self.state
            self.safety_stop_pub.publish(is_safety_stop)
        
        # if this is the first scan message
        if self.is_first_msg:
            for zone in self.zones.markers:
                zone.header.frame_id = msg.header.frame_id # set the frame-id of the laser-scan message
            
            self.is_first_msg = False

        self.zones_pub.publish(self.zones)



def main():
    rclpy.init()
    node = SafetyStop()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == "__main__":
    main()
                

                
