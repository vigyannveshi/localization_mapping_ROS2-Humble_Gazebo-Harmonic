import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from bumperbot_msgs.action import Fibonacci

class SimpleActionClient(Node):
    def __init__(self):
        super().__init__("simple_action_client")
        # Action Client needs:
        # --> node
        # --> interface
        # --> action server name where we want to send our goal
        self.action_client = ActionClient(self, Fibonacci, 'fibonacci' )

        # verify that server is up and running 
        self.action_client.wait_for_server()

        self.goal = Fibonacci.Goal()
        self.goal.order = 10
        self.future = self.action_client.send_goal_async(self.goal, feedback_callback = self.feedbackCallback)

        # setting a callback for the future variable returned by action-server (received by action client) --> tracks whether server has or not accepted our request.
        self.future.add_done_callback(self.responseCallback)

    # executed after goal is sent to action server
    def responseCallback(self, future):
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().info('Goal Rejected')
            return
        self.get_logger().info('Goal Accepted')

        self.future = goal_handle.get_result_async()
        self.future.add_done_callback(self.resultCallback)
        
    # called when action server has executed our goal, to show result
    def resultCallback(self,future):
        result = future.result().result
        self.get_logger().info(f"Result: {result.sequence}")
        rclpy.shutdown()
    
    # executed repeatedly each time we get a feedback msg from action server.
    def feedbackCallback(self,feedback_msg): 
        self.get_logger().info(f"Received feedback:\n{feedback_msg.feedback.partial_sequence}")


def main():
    rclpy.init()

    sac = SimpleActionClient() 

    # spin the node
    rclpy.spin(sac)

if  __name__ == "__main__":
    main()