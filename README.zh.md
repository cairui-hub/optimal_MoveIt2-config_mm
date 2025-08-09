# 适用于移动操纵器运动规划的最优MoveIt2配置研究
## 关键词
MoveIt2、运动规划、移动操纵器、虚拟关节、基准测试、统计建模

## 描述
通过添加平面虚拟关节，可以将MoveIt2扩展用于移动操纵器。本项目研究了 MoveIt2 中不同配置组件（包括虚拟关节、IK 求解器、规划组和规划器）对移动操纵器运动规划性能的影响。目标是找出规划组结构与规划器的最优组合，以最大化规划性能（如成功率、规划时间、路径质量）。

分析基于自定义的MoveIt2基准测试架构并结合统计方法（如混合效应模型）。该项目面向希望以数据驱动方式优化移动操纵器MoveIt2配置的开发者、研究人员和工程师。
### 特点
- 借助虚拟关节集成移动底盘来实现底盘运动的模拟
- 选择适用于移动操纵器的逆运动学求解器
- 调整并成功运行适配移动操纵器MoveIt2的基准测试架构
- 比较不同规划组结构（整体链式组 vs. 两个子组组合）
- 系统评估OMPL中的23个规划器（因技术原因未考虑CHOMP、STOMP和Pilz）
- 针对不同移动操纵器进行基准测试
- 结果分析主要采用统计建模（如LMM、GLMM、GAM）

## 可视化
以下动图演示了一个双房间场景下移动操纵器运动规划的基准测试示例。

![基准测试示例](benchmark_results/Benchmark-Demo.gif)

## 安装
### 环境要求
- Ubuntu 22.04
- ROS2 Humble
- Python 3.10
- R（≥ 4.3），并安装`lme4`、`mgcv`、`DHARMa`、`ggplot2`等包

建议使用Docker，以确保环境的干净和可复现性。
### 安装步骤（推荐借助Docker）
1. 克隆仓库：
   ```bash
   git clone https://github.com/cairui-hub/optimal_MoveIt2-config_mm.git
   cd optimal_MoveIt2-config_mm
   ```
2. 创建并启动容器：
   ```bash
   ./create.sh         # 首次初始化
   ./start.sh          # 启动容器并进入开发环境
   ```
3. 在容器终端中安装依赖、编译项目并配置环境：
   ```bash
   cd ~/my_ws
   rosdep install --from-paths src --ignore-src -r -y
   colcon build
   source install/setup.bash
   ```
### 安装步骤（本地直装）
如果不使用Docker：
1. 先卸载系统中已安装的MoveIt2，避免冲突。
2. 克隆仓库：
   ```bash
   git clone https://github.com/cairui-hub/optimal_MoveIt2-config_mm.git
   ```
3. 安装依赖、编译并配置环境：
   ```bash
   cd ~/optimal_MoveIt2-config_mm/my_ws
   rosdep install --from-paths src --ignore-src -r -y
   colcon build
   source install/setup.bash
   ```

## 使用
### 目录结构
- **`fundament/`** - 包含全部基础包
  - 移动操纵器模型包
  - MoveIt2包
  - 逆运动学求解器包（*bio_ik*，*pick_ik*）
  - 我修改的MoveIt2基准测试包
- **`mm_moveit_config/`** - 包含移动操纵器的MoveIt2配置包
- **`mm_mp_benchmark/`** - 包含全部基准测试所需文件
  - **`world/`** - 基准测试场景文件
  - **`config/`** - 基准测试参数文件
  - **`scripts/`**
    - `run_all_benchmarks.py`适用于希望在多台机器人上并行运行基准测试且不需要实时控制台输出的用户。
    - 另外两个脚本用于提取与分析基准测试的日志数据。
  - **`databases/db/`** - 存储场景和运动请求的Mongo数据库目录
  - **`launch/`** - 单机器人基准测试（带实时输出）的启动文件
  - **`src/`** - 用来发布场景与修正RViz2中颜色/透明度的源码
### 基准测试复现
1. **调整基准测试参数**  
   根据所需配置编辑`mm_mp_benchmark/config/`中的参数文件。
2. **运行基准测试**
   - **并行模式（多机器人，无实时输出）**  
     在脚本`run_all_benchmarks.py`中，通过注释或取消注释脚本中的条目可以控制要执行的机器人与场景组合。
     ```bash
     ros2 run mm_mp_benchmark run_all_benchmarks.py
     ```
   - **单进程模式（单机器人，实时输出）**  
     在文件`mm_mp_benchmark.launch.py`中调整参数`benchmark_yaml`、`scene_name`、`robot_name`和`config_package`的默认值。
     ```bash
     ros2 launch mm_mp_benchmark mm_mp_benchmark.launch.py
     ```
3. **分析结果**
   - 首先提取日志数据并转化为Excel文件：
     ```bash
     python3 ~/optimal_MoveIt2-config_mm/my_ws/mm_mp_benchmark/scripts/extract_log_data.py <日志目录路径>
     ```
   - 然后分析数据（使用第二个含有五个指标的子表作为基础）：
     ```bash
     python3 ~/optimal_MoveIt2-config_mm/my_ws/mm_mp_benchmark/scripts/analysis_data.py <Excel文件路径>
### 创建自己的基准测试项目
1. 使用MoveIt Setup Assistant（参见我的硕士论文）为自己的机器人创建一个配置包。
2. 将自己的场景文件和基准测试参数文件分别放入对应的子文件夹（`world/`、`config/`）。
3. 删除`databases/db/`中的所有文件，并按照[MoveIt2官方文档](https://moveit.picknik.ai/humble/doc/examples/benchmarking/benchmarking_tutorial.html)的说明，存放自己的场景和运动请求。
4. 在`mm_mp_benchmark.launch.py`或`run_all_benchmarks.py`中修改四个参数（`benchmark_yaml`、`scene_name`、`robot_name`和`config_package`）。
5. 按照 *`基准测试复现`* 部分的说明运行基准测试。

## 支持
如有问题，请联系：

电子邮箱：xilianglanling@gmail.com

## 贡献者
本项目已完成，但欢迎改进或扩展。对于可能的进一步开发或后续项目，可以参考硕士论文的“展望”章节作为基础。

## 作者与致谢
高才瑞 – 亚琛工业大学硕士论文

导师：闫毅诚，亚琛工业大学在读博士

特别感谢：
- [MoveIt2官方网站](https://moveit.picknik.ai/main/index.html)与ROS2社区论坛，提供了核心参考资料。
- **Ansari Kashif**提供的[移动操纵器URDF模型](https://github.com/kashifansaricodes/mobile_manipulator_ROS2_IK)
- **Robotnik Automation**提供的[rbkairos开源机器人模型](https://github.com/RobotnikAutomation/robotnik_description/tree/humble-devel)

## 许可证
本项目基于BSD-3-Clause许可协议，允许在特定条件下自由使用、修改和再分发。

## 项目状态
🔒 已完成–于2025年硕士论文期间完成，现不再维护。

📘 源代码与结果保留供参考与研究。