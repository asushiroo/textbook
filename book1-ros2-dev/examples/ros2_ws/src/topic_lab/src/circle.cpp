#include <chrono>
#include "geometry_msgs/msg/twist.hpp"
#include "rclcpp/rclcpp.hpp"

using Twist = geometry_msgs::msg::Twist;
using namespace std::chrono_literals;

int main(int argc, char **argv)
{
  rclcpp::init(argc, argv);
  auto node = rclcpp::Node::make_shared("circle");
  auto pub = node->create_publisher<Twist>("/turtle1/cmd_vel", 10);
  auto timer = node->create_wall_timer(100ms, [pub]() {
    Twist cmd;
    cmd.linear.x = 1.0;
    cmd.angular.z = 0.5;
    pub->publish(cmd);
  });
  rclcpp::spin(node);
  rclcpp::shutdown();
}
