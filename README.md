# Investigation of the Optimal MoveIt2 Configuration for Motion Planning of Mobile Manipulators
English | [中文](README.zh.md) | [Deutsch](README.de.md)

## Keywords
MoveIt2, motion planning, mobile manipulators, virtual joints, benchmarking, statistical modeling

## Description
With planar virtual joints, MoveIt2 can be adapted for mobile manipulators. This project investigates how different configuration components (including virtual joints, IK solvers, planning groups and planners) in MoveIt2 influence the motion planning of mobile manipulators. The goal is to identify the optimal combination of planning group structure and motion planner to maximize planning performance (e.g. success rate, planning time, path quality).

The analysis is based on a customized MoveIt2 benchmarking infrastructure and applies statistical methods (e.g., mixed-effects models). The project is intended for developers, researchers, and practitioners of MoveIt2 who want to improve their configurations for mobile manipulators in a data-driven manner.
### Features
- Integration of mobile bases via virtual joints to simulate base motion
- Selection of functional IK solvers for mobile manipulators
- Adaptation and successful execution of the MoveIt2 benchmarking infrastructure for mobile manipulators
- Comparison of different planning group structures (single full-chain group vs. combination of two subgroups)
- Systematic evaluation of 23 OMPL planners (CHOMP, STOMP, and Pilz excluded due to technical limitations)
- Benchmarking with different mobile manipulators
- Results analysis mainly through statistical modeling (e.g., LMM, GLMM, GAM)

## Visualization
The following GIF shows an example benchmark run, demonstrating motion planning of the mobile manipulator in the double-room scene.

![Benchmark-Demo](benchmark_results/Benchmark-Demo.gif)

## Installation
### Requirements
- Ubuntu 22.04
- ROS2 Humble
- Python 3.10
- R (≥ 4.3) with packages `lme4`, `mgcv`, `DHARMa`, `ggplot2`, etc.

Using Docker is recommended for a clean and reproducible development environment.
### Installation Steps (Recommended via Docker)
1. Clone repository:
   ```bash
   git clone https://github.com/cairui-hub/optimal_MoveIt2-config_mm.git
   cd optimal_MoveIt2-config_mm
   ```
2. Create and start container:
   ```bash
   ./create.sh         # First-time initialization
   ./start.sh          # Start container and open development environment
   ```
3. Inside the container terminal, install dependencies, build project, and set up environment:
   ```bash
   cd ~/my_ws
   rosdep install --from-paths src --ignore-src -r -y
   colcon build
   source install/setup.bash
   ```
### Installation Steps (Directly on Local System)
If you prefer to run locally without Docker:
1. Remove any existing MoveIt2 installation to avoid conflicts.
2. Clone repository:
   ```bash
   git clone https://github.com/cairui-hub/optimal_MoveIt2-config_mm.git
   ```
3. Install dependencies, build, and set up environment:
   ```bash
   cd ~/optimal_MoveIt2-config_mm/my_ws
   rosdep install --from-paths src --ignore-src -r -y
   colcon build
   source install/setup.bash
   ```

## Usage
### Directory Structure
- **`fundament/`** - Contains all foundational packages:
  - Mobile manipulator model package
  - MoveIt2 packages
  - IK solver packages (*bio_ik*, *pick_ik*)
  - my modified version of the MoveIt2 benchmark package
- **`mm_moveit_config/`** - Contains MoveIt2 configuration packages for the mobile manipulators
- **`mm_mp_benchmark/`** - Contains all files required for the benchmark::
  - **`world/`** – Scene files for the benchmark
  - **`config/`** – Benchmark parameter files
  - **`scripts/`** 
    - `run_all_benchmarks.py` is intended for users who want to run benchmarks in parallel on multiple robots without live console output.
    - The other two scripts are for extracting and analyzing the benchmark log data.
  - **`databases/db/`** – MongoDB directory storing scenes and motion requests
  - **`launch/`** – Launch files for single-robot benchmarking with live output
  - **`src/`** – Source code used to publish scenes and to adjust color and transparency settings in RViz2
### Benchmark Reproduction
1. **Adjust benchmark parameter**  
   Edit the parameter files in `mm_mp_benchmark/config/` to match your desired configuration.
2. **Run benchmark**
   - **Parallel (multiple robots, no live output)**  
     In the script `run_all_benchmarks.py`, you can control which robot–scene combinations are executed by commenting or uncommenting entries.
     ```bash
     ros2 run mm_mp_benchmark run_all_benchmarks.py
     ```
   - **Single (one robot, live output)**  
     Adjust the default values of the parameters `benchmark_yaml`, `scene_name`, `robot_name` and `config_package` in the file `mm_mp_benchmark.launch.py`.
     ```bash
     ros2 launch mm_mp_benchmark mm_mp_benchmark.launch.py
     ```
3. **Analyze results**
   - First extract log data and convert them into an Excel file:
     ```bash
     python3 ~/optimal_MoveIt2-config_mm/my_ws/mm_mp_benchmark/scripts/extract_log_data.py <path_to_log_directory>
     ```
   - Then analyze data (the second worksheet containing five metrics serves as the basis):
     ```bash
     python3 ~/optimal_MoveIt2-config_mm/my_ws/mm_mp_benchmark/scripts/analysis_data.py <path_to_excel_file>
     ```
### Create Your Own Benchmark Project
1. Use the MoveIt Setup Assistant (see my master’s thesis) to create a configuration package for your own robot.
2. Place your custom scene files and benchmark parameter files into the corresponding subfolders (`world/`, `config/`).
3. Delete all files in `databases/db/` and, following the [official MoveIt2 documentation](https://moveit.picknik.ai/humble/doc/examples/benchmarking/benchmarking_tutorial.html), store your own scenes and motion requests.
4. In `mm_mp_benchmark.launch.py` or `run_all_benchmarks.py`, adjust the four parameters (`benchmark_yaml`, `scene_name`, `robot_name` and `config_package`).
5. Run the benchmark as described under *`Benchmark Reproduction`*.

## Support
For questions or issues, please contact:

Email: xilianglanling@gmail.com

## Contributors
The project is completed, but contributions are welcome. For potential further developments or follow-up projects, the "Outlook" chapter of the master’s thesis can serve as a basis.

## Authors & Acknowledgments
Cairui Gao – Master's thesis at RWTH Aachen

Supervisor: Yicheng Yan M.Sc., RWTH Aachen

Special thanks to:
- The official [MoveIt2 website](https://moveit.picknik.ai/main/index.html) and ROS2 community forum, which served as key reference sources.
- **Ansari Kashif** for the [mobile manipulator URDF model](https://github.com/kashifansaricodes/mobile_manipulator_ROS2_IK)
- **Robotnik Automation** for their [rbkairos robot model](https://github.com/RobotnikAutomation/robotnik_description/tree/humble-devel)

## License
This project is licensed under the BSD-3-Clause License, allowing free use, modification, and redistribution under certain conditions.

## Project Status
🔒 Completed – Conducted in 2025 as part of a Master’s thesis, no longer actively maintained.

📘 Source code and results remain available for reference and research purposes.