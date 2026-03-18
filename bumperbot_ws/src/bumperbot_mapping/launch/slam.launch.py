# main class for creating the launch description.
from launch import LaunchDescription

# for launch arguements
from launch.actions import DeclareLaunchArgument

# getting the launch arguement at runtime
from launch.substitutions import LaunchConfiguration

# for getting the path of shared directory and to join
from ament_index_python.packages import get_package_share_directory
import os

# to run ros2 nodes
from launch_ros.actions import Node

def generate_launch_description():

    # Launch arguements
    use_sim_time_arg = DeclareLaunchArgument(
        "use_sim_time",
        default_value = "true" 
    )

    slam_config_arg = DeclareLaunchArgument(
        "slam_config",
        default_value = os.path.join(
            get_package_share_directory("bumperbot_mapping"),
            "config",
            "slam_toolbox.yaml"
        )
    )

    # Reading the run time value assigned to the launch parameters
    use_sim_time = LaunchConfiguration('use_sim_time')
    slam_config = LaunchConfiguration('slam_config')

    lifecycle_nodes = ["map_saver_server"]
    # Note: for ROS versions > humble eg: Jazzy, the slam_toolbox is a lifecycle node.
    
    # ROS2 nodes

    ### RUNNING SLAM
    slam_toolbox = Node(
        package = "slam_toolbox",
        executable = "sync_slam_toolbox_node",
        name = "slam_toolbox",
        output = "screen",
        parameters = [
            slam_config,
            {"use_sim_time":use_sim_time}
        ] 
    )

    ### TO STORE MAP CREATED BY SLAM_TOOLBOX
    nav2_map_saver = Node(
        package = "nav2_map_server",
        executable = "map_saver_server",
        name = "map_saver_server",
        output = 'screen',
        parameters=[
            {"save_map_timeout": 5.0},
            {"use_sim_time": use_sim_time},
            {"free_threshold_default": 0.196},
            {"occupied_thresh_default": 0.65}
        ]
    )

    ### starting lifecycle manager to control the map-saver-node
    nav2_lifecycle_manager = Node(
        package = "nav2_lifecycle_manager",
        executable = "lifecycle_manager",
        name = "lifecycle_manager",
        output = "screen",
        parameters = [
            {"node_names": lifecycle_nodes},
            {"use_sim_time":use_sim_time}
        ]
    )


    return LaunchDescription([
        # launch arguements
        use_sim_time_arg,
        slam_config_arg,

        # nodes
        slam_toolbox,
        nav2_map_saver,
        nav2_lifecycle_manager,
    ])
