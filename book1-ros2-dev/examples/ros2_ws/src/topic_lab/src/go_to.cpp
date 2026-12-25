#include <algorithm>
#include <cmath>
#include "geometry_msgs/msg/twist.hpp"
#include "rclcpp/rclcpp.hpp"
#include "turtlesim/msg/pose.hpp"

using Pose = turtlesim::msg::Pose;
using Twist = geometry_msgs::msg::Twist;

Twist command(const Pose &p)
{
  const double dx = 1.0 - p.x;
  const double dy = 1.0 - p.y;
  const double d = std::hypot(dx, dy);
  Twist cmd;
  if (d <= 0.1) return cmd;

  const double a = std::atan2(dy, dx) - p.theta;
  const double error = std::atan2(std::sin(a), std::cos(a));
  if (std::abs(error) > 0.2) {
    cmd.angular.z = error;
  } else {
    cmd.linear.x = std::min(3.0, d);
  }
  return cmd;
}

int main(int argc, char **argv)
{
  rclcpp::init(argc, argv);
  auto node = rclcpp::Node::make_shared("go_to");
  auto pub = node->create_publisher<Twist>("/turtle1/cmd_vel", 10);
  auto sub = node->create_subscription<Pose>(
    "/turtle1/pose", 10, [pub](const Pose &p) {
      pub->publish(command(p));
    });
  rclcpp::spin(node);
  rclcpp::shutdown();
}
