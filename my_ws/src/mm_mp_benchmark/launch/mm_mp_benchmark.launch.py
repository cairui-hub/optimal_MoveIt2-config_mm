import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction, TimerAction, RegisterEventHandler, EmitEvent, LogInfo
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch.event_handlers import OnProcessExit
from launch.events import Shutdown
from moveit_configs_utils import MoveItConfigsBuilder
from launch_param_builder import ParameterBuilder
from ament_index_python.packages import get_package_share_directory

def launch_setup(context, *args, **kwargs):
    #scene_type = LaunchConfiguration("scene_type").perform(context)
    benchmark_yaml = LaunchConfiguration("benchmark_yaml").perform(context)
    scene_name = LaunchConfiguration("scene_name").perform(context)
    robot_name = LaunchConfiguration("robot_name").perform(context)
    config_package = LaunchConfiguration("config_package").perform(context)

    moveit_ros_benchmarks_config = (
        ParameterBuilder("mm_mp_benchmark")
        .yaml(
            parameter_namespace="benchmark_config",
            file_path=os.path.join(
                get_package_share_directory("mm_mp_benchmark"),
                benchmark_yaml
            )
        )
        .to_dict()
    )

    warehouse_ros_config = {
        "warehouse_plugin": "warehouse_ros_mongo::MongoDatabaseConnection",
        "benchmark_config": {
            "warehouse": {
                "host": "localhost",
                "port": 33829,
                "scene_name": scene_name,
            },
        },
    }

    moveit_configs = (
        MoveItConfigsBuilder(robot_name, package_name=config_package)
        .moveit_cpp(
            file_path=os.path.join(
                get_package_share_directory("mm_mp_benchmark"),
                "config/moveit_cpp.yaml"
            )
        )
        .to_moveit_configs()
        .to_dict()
    )

    moveit_ros_benchmarks_node = Node(
        name="moveit_run_benchmark",
        package="moveit_ros_benchmarks",
        executable="moveit_run_benchmark",
        output="screen",
        parameters=[
            moveit_ros_benchmarks_config,
            warehouse_ros_config,
            moveit_configs,
        ],
    )

    # scene_publisher node
    # scene_publisher_node = Node(
    #     name="scene_publisher",
    #     package="mm_mp_benchmark",
    #     executable="scene_publisher_exec",
    #     output="screen",
    #     parameters=[{"scene_type": scene_type}],
    # )

    return [
        # scene_publisher_node,
        #TimerAction(period=2.0, actions=[
        #    moveit_ros_benchmarks_node
        #]),
        moveit_ros_benchmarks_node
    ]

def generate_launch_description():

    declare_args = [
        #DeclareLaunchArgument("scene_type", default_value="double_room"),
        DeclareLaunchArgument("benchmark_yaml", default_value="config/validrobot_se_benchmark.yaml"),
        DeclareLaunchArgument("scene_name", default_value="dr_vr"),
        DeclareLaunchArgument("robot_name", default_value="rbkairos"),
        DeclareLaunchArgument("config_package", default_value="valid_robot_moveit_config_2"),
    ]

    return LaunchDescription(declare_args + [OpaqueFunction(function=launch_setup)])