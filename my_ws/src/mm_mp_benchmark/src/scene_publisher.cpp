#include <rclcpp/rclcpp.hpp>
#include <moveit_msgs/msg/collision_object.hpp>
#include <moveit_msgs/msg/planning_scene.hpp>
#include <shape_msgs/msg/mesh.hpp>
#include <geometric_shapes/shape_operations.h>
#include <geometry_msgs/msg/pose.hpp>

class ScenePublisher : public rclcpp::Node
{
public:
  ScenePublisher() : Node("scene_publisher")
  {
    // Declare and get the scene type parameter
    this->declare_parameter<std::string>("scene_type", "single_room");
    this->get_parameter("scene_type", scene_type_);

    planning_scene_pub_ = this->create_publisher<moveit_msgs::msg::PlanningScene>("/planning_scene", 10);
    timer_ = this->create_wall_timer(std::chrono::seconds(1), std::bind(&ScenePublisher::publishScene, this));
  }

private:
  void publishScene()
  {
    moveit_msgs::msg::PlanningScene scene;
    scene.is_diff = true;

    std::vector<std::tuple<std::string, std::string, std::array<float, 4>>> objects;

    // Select object list based on scene_type
    if (scene_type_ == "single_room") {
      objects = {
        {"wall", "package://mm_mp_benchmark/world/common/wall.stl", {1.0f, 1.0f, 1.0f, 1.0f}},
        {"shelf", "package://mm_mp_benchmark/world/common/shelf.stl", {0.6f, 0.4f, 0.2f, 1.0f}},
        {"workbenches", "package://mm_mp_benchmark/world/common/workbenches.stl", {0.5f, 0.3f, 0.1f, 1.0f}},
        {"peoples", "package://mm_mp_benchmark/world/common/peoples.stl", {1.0f, 0.8f, 0.6f, 1.0f}},
        {"wall_shelves", "package://mm_mp_benchmark/world/single_room/wall_shelves.stl", {0.4f, 0.6f, 1.0f, 1.0f}},
        {"windows", "package://mm_mp_benchmark/world/single_room/windows.stl", {0.6f, 0.8f, 1.0f, 0.5f}},
        {"door", "package://mm_mp_benchmark/world/single_room/door.stl", {0.6f, 0.6f, 0.6f, 1.0f}}
      };
    } else if (scene_type_ == "double_room") {
      objects = {
        {"wall", "package://mm_mp_benchmark/world/common/wall.stl", {1.0f, 1.0f, 1.0f, 1.0f}},
        {"shelf", "package://mm_mp_benchmark/world/common/shelf.stl", {0.6f, 0.4f, 0.2f, 1.0f}},
        {"workbenches", "package://mm_mp_benchmark/world/common/workbenches.stl", {0.5f, 0.3f, 0.1f, 1.0f}},
        {"peoples", "package://mm_mp_benchmark/world/common/peoples.stl", {1.0f, 0.8f, 0.6f, 1.0f}},
        {"inner_wall", "package://mm_mp_benchmark/world/double_room/inner_wall.stl", {1.0f, 1.0f, 1.0f, 1.0f}},
        {"wall_shelves", "package://mm_mp_benchmark/world/double_room/wall_shelves.stl", {0.4f, 0.6f, 1.0f, 1.0f}},
        {"windows", "package://mm_mp_benchmark/world/double_room/windows.stl", {0.6f, 0.8f, 1.0f, 0.5f}},
        {"doors", "package://mm_mp_benchmark/world/double_room/doors.stl", {0.6f, 0.6f, 0.6f, 1.0f}}
      };
    } else {
      RCLCPP_ERROR(this->get_logger(), "Invalid scene_type parameter: %s", scene_type_.c_str());
      return;
    }

    for (const auto& [name, mesh_path, color] : objects)
    {
      moveit_msgs::msg::CollisionObject obj;
      obj.header.frame_id = "world";
      obj.id = name;
      obj.operation = moveit_msgs::msg::CollisionObject::ADD;

      shapes::Mesh* m = shapes::createMeshFromResource(mesh_path);
      if (!m)
      {
        RCLCPP_ERROR(this->get_logger(), "Failed to load mesh: %s", mesh_path.c_str());
        continue;
      }

      shapes::ShapeMsg shape_msg;
      shapes::constructMsgFromShape(m, shape_msg);
      shape_msgs::msg::Mesh mesh_msg = boost::get<shape_msgs::msg::Mesh>(shape_msg);
      delete m;

      geometry_msgs::msg::Pose pose;
      pose.orientation.w = 1.0;

      obj.meshes.push_back(mesh_msg);
      obj.mesh_poses.push_back(pose);
      scene.world.collision_objects.push_back(obj);

      moveit_msgs::msg::ObjectColor obj_color;
      obj_color.id = name;
      obj_color.color.r = color[0];
      obj_color.color.g = color[1];
      obj_color.color.b = color[2];
      obj_color.color.a = color[3];
      scene.object_colors.push_back(obj_color);
    }

    planning_scene_pub_->publish(scene);
    if (first_publish_) {
      RCLCPP_INFO(this->get_logger(), "Published planning scene: %s", scene_type_.c_str());
      first_publish_ = false;
    }
  }

  std::string scene_type_;
  bool first_publish_ = true;
  rclcpp::Publisher<moveit_msgs::msg::PlanningScene>::SharedPtr planning_scene_pub_;
  rclcpp::TimerBase::SharedPtr timer_;
};

int main(int argc, char** argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<ScenePublisher>());
  rclcpp::shutdown();
  return 0;
}