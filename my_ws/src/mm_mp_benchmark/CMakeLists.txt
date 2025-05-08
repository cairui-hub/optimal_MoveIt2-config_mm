cmake_minimum_required(VERSION 3.10.2)
project(mm_mp_benchmark)
find_package(ament_cmake REQUIRED)
find_package(moveit_msgs REQUIRED)
find_package(geometric_shapes REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(shape_msgs REQUIRED)


add_executable(scene_publisher src/scene_publisher.cpp)

ament_target_dependencies(scene_publisher rclcpp moveit_msgs geometric_shapes geometry_msgs shape_msgs)

install(PROGRAMS
  scripts/run_all_benchmarks.py
  DESTINATION lib/${PROJECT_NAME})

install(TARGETS
  scene_publisher
  DESTINATION lib/${PROJECT_NAME})

install(DIRECTORY config databases launch world DESTINATION share/${PROJECT_NAME})

ament_package()