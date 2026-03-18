# for path joining 
import os

# for main launch file to be executed
from launch import LaunchDescription

# for accepting launch arguements
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration

# to join path
from launch.substitutions import PathJoinSubstitution

# to launch nodes
from launch_ros.actions import Node

# to get the package shared directory   
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    
    # DECLARE LAUNCH ARGUEMENTS
    use_sim_time_arg = DeclareLaunchArgument(
        "use_sim_time",
        default_value = "true"
    )

    map_name_arg = DeclareLaunchArgument(
        "map_name",
        default_value = "small_house"
    )

    amcl_config_arg = DeclareLaunchArgument(
        "amcl_config",
        default_value = os.path.join(get_package_share_directory("bumperbot_localization"), "config", "amcl.yaml")
    )

    # READ THE RUNTIME VALUE OF LAUNCH ARGUEMENTS
    map_name = LaunchConfiguration("map_name")
    use_sim_time = LaunchConfiguration("use_sim_time")
    amcl_config = LaunchConfiguration("amcl_config")

    # variables
    lifecycle_nodes = ["map_server","amcl"]
    # lifecycle_nodes = ["map_server"]

    map_path = PathJoinSubstitution([
        get_package_share_directory('bumperbot_mapping'),
        "maps",
        map_name,
        "map.yaml"
    ])

    # run ros2 node
    nav2_map_server = Node(
        package = "nav2_map_server",
        executable = "map_server",
        name = 'map_server',
        output = 'screen', # we want the output of the node to be displayed in the terminal 
        parameters = [
            {"yaml_filename": map_path},
            {"use_sim_time": use_sim_time}
        ]
    )

    nav2_amcl = Node(
        package = "nav2_amcl",
        executable = "amcl",
        name = "amcl", 
        output = "screen",
        parameters=[
                    amcl_config,
                    {"use_sim_time": use_sim_time},
                   ]
    )
    
    nav2_lifecycle_manager = Node(
        package = "nav2_lifecycle_manager",
        executable = "lifecycle_manager",
        name = "Lifecycle_manager_localization",
        output = 'screen',
        parameters = [
            {"node_names": lifecycle_nodes},
            {"use_sim_time": use_sim_time},
            {"autostart": True}
        ]
    )

    return LaunchDescription([
        # args:
        map_name_arg,
        use_sim_time_arg,
        amcl_config_arg,

        # nodes:
        nav2_map_server,
        nav2_amcl,
        nav2_lifecycle_manager,

    ])