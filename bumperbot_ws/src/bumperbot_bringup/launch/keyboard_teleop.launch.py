from launch import LaunchDescription
from launch_ros.actions import Node
import math

# additional changes made to encorporate twist-mux
import os
from launch.actions import IncludeLaunchDescription
from ament_index_python.packages import get_package_share_directory
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration

def generate_launch_description():

    bumperbot_bringup_pkg = get_package_share_directory("bumperbot_bringup")

    use_sim_time_arg = DeclareLaunchArgument(name="use_sim_time", default_value="True",
                                      description="Use simulated time"
    )

    # Keyboard teleop node
    teleop_keyboard = Node(
        package="key_teleop",
        executable="key_teleop",
        name="keyboard_teleop",
        prefix="xterm -e",
        parameters=[{
            "forward_rate": 0.3,
            "backward_rate": 0.3,
            "rotation_rate": math.pi/6
        }],
        remappings=[
            ("/key_vel", "/input/keyboard")
        ],
        output="screen"
    )

    # teleop_keyboard = Node(
    #     package="teleop_twist_keyboard",
    #     executable="teleop_twist_keyboard",
    #     name="keyboard_teleop",
    #     prefix="xterm -e",
    #     remappings=[
    #         ("/cmd_vel", "/input/keyboard")
    #     ],
    #     output="screen"
    # )


    ## Relay from /input/keyboard -> /cmd_vel
    # keyboard_cmd_relay = Node(
    #     package="topic_tools",
    #     executable="relay",
    #     name="keyboard_cmd_relay",
    #     arguments=[
    #         "/input/keyboard",
    #         "/cmd_vel"
    #     ],
    #     output="screen"
    # )

    twist_mux_launch = IncludeLaunchDescription(
        os.path.join(
            get_package_share_directory("twist_mux"),
            "launch",
            "twist_mux_launch.py"
        ),
        launch_arguments={
            "cmd_vel_out": "/cmd_vel", # topic on which twist-mux should publish
            "config_topics": os.path.join(bumperbot_bringup_pkg,"config","twist_mux_topics.yaml"),
            
            # used to start or stop robot incase of obstacle
            "config_locks": os.path.join(bumperbot_bringup_pkg,"config","twist_mux_locks.yaml"), 

            # used to config the interface of twistmux (to reduce or increase velocity of robot)   
            "config_joy":os.path.join(bumperbot_bringup_pkg,"config","keyboard_teleop.yaml"),     

            "use_sim_time": LaunchConfiguration("use_sim_time")
        }.items()
    )

    return LaunchDescription([
        use_sim_time_arg,
        teleop_keyboard,
        # keyboard_cmd_relay,
        twist_mux_launch
    ])