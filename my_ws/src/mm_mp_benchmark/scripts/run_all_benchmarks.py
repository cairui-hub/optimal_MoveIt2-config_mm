#!/usr/bin/env python3

import subprocess
import time
import os

def main():
    # Define each set of test parameters: scene_type, benchmark_yaml, scene_name, robot_name, config_package  
    configs = [
        (#"single_room",
        "config/testrobot_os_benchmark.yaml", "os_tr", "mobilearm", "test_robot_moveit_config"),
        (#"single_room", 
        "config/testrobot_benchmark.yaml", "sr_tr", "mobilearm", "test_robot_moveit_config"),
        (#"single_room", 
        "config/testrobot_benchmark.yaml", "dr_tr", "mobilearm", "test_robot_moveit_config"),
        (#"single_room", 
        "config/testrobot_os_benchmark.yaml", "os_tr", "mobilearm", "test_robot_moveit_config_2"),
        (#"single_room", 
        "config/testrobot_benchmark.yaml", "sr_tr", "mobilearm", "test_robot_moveit_config_2"),
        (#"single_room", 
        "config/testrobot_benchmark.yaml", "dr_tr", "mobilearm", "test_robot_moveit_config_2"),
        (#"single_room", 
        "config/validrobot_os_benchmark.yaml", "os_vr", "rbkairos", "valid_robot_moveit_config"),
        (#"single_room", 
        "config/validrobot_benchmark.yaml", "sr_vr", "rbkairos", "valid_robot_moveit_config"),
        (#"single_room", 
        "config/validrobot_benchmark.yaml", "dr_vr", "rbkairos", "valid_robot_moveit_config"),
        (#"single_room", 
        "config/validrobot_os_benchmark.yaml", "os_vr", "rbkairos", "valid_robot_moveit_config_2"),
        (#"single_room", 
        "config/validrobot_benchmark.yaml", "sr_vr", "rbkairos", "valid_robot_moveit_config_2"),
        (#"single_room", 
        "config/validrobot_benchmark.yaml", "dr_vr", "rbkairos", "valid_robot_moveit_config_2"),
    ]

    for i, (#type_, 
    yaml, scene, robot, pkg) in enumerate(configs, 1):
        print(f"\n===== Running benchmark {i}/{len(configs)}: {scene} ({pkg}) =====")
        
        launch_cmd = [
            "ros2", "launch", "mm_mp_benchmark", "mm_mp_benchmark.launch.py",
            #f"scene_type:={type_}",
            f"benchmark_yaml:={yaml}",
            f"scene_name:={scene}",
            f"robot_name:={robot}",
            f"config_package:={pkg}",
        ]

        try:
            with open(os.devnull, 'w') as devnull:
                subprocess.run(launch_cmd, check=True, stdout=devnull, stderr=devnull)
        except subprocess.CalledProcessError as e:
            print(f"[ERROR] Benchmark for {scene} failed with error code {e.returncode}")
        
        time.sleep(2)  # Optional wait between benchmarks

if __name__ == "__main__":
    main()