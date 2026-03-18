# Creating an action server to generate the fibonacci sequence

import rclpy
from rclpy.node import Node
from rclpy.action import ActionServer
from bumperbot_msgs.action import Fibonacci

# to simulate that the server is doing a slow action
import time


class SimpleActionServer(Node):
    def __init__(self):
        super().__init__("simple_action_server")

        # ActionServer needs 
        # --> node
        # --> communication interface that we want to use.
        # --> action_name
        # --> callback for calculating the goal 
        self.action_server = ActionServer(self, Fibonacci,"fibonacci", self.goalCallback)
        self.get_logger().info("Starting the Action Server")
    
    def goalCallback(self, goal_handle):
        # logging info about the recieved request
        self.get_logger().info(f"Received goal request with order {goal_handle.request.order}")

        # periodic feedback to be provided to client
        feedback_msg = Fibonacci.Feedback() 
        feedback_msg.partial_sequence = [0 , 1]

        # actual logic for fibonacci sequence
        for i in range(1,goal_handle.request.order):
            feedback_msg.partial_sequence.append(feedback_msg.partial_sequence[i]+feedback_msg.partial_sequence[i-1])
            self.get_logger().info(f"feedback:{feedback_msg.partial_sequence}")
            goal_handle.publish_feedback(feedback_msg)
            time.sleep(1)

        goal_handle.succeed()
        result = Fibonacci.Result()
        result.sequence = feedback_msg.partial_sequence
        return result

def main():
    rclpy.init()
    sas = SimpleActionServer()
    
    # keeping the server up and running
    rclpy.spin(sas)

    # shutting downing the node on termination
    rclpy.shutdown()

if __name__ == "__main__":
    main()


