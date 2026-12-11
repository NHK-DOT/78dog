#pragma once
#include <array>
#include <deque>
#include <vector>

#include <QElapsedTimer>
#include <QJsonObject>
#include <QImage>
#include <QMatrix4x4>
#include <QVector3D>
#include <rclcpp/rclcpp.hpp>
#include <sensor_msgs/msg/point_cloud2.hpp>
#include <std_srvs/srv/set_bool.hpp>
#include <tf2_ros/buffer.h>
#include <tf2_ros/transform_listener.h>
#include <visualization_msgs/msg/marker_array.hpp>

using Cloud = sensor_msgs::msg::PointCloud2;
using Marker = visualization_msgs::msg::Marker;
using Vector = QVector3D;
using Points = std::vector<Vector>;
using Pause = std_srvs::srv::SetBool;

struct Cell {
    float height;
    uint32_t lidar, camera;
};
struct Sample {
    double time;
    std::array<double, 16> torque, power;
    double totalPower = 0;
};

struct Feeds {
    explicit Feeds(rclcpp::Node::SharedPtr node);

    rclcpp::Node::SharedPtr node;
    std::vector<rclcpp::SubscriptionBase::SharedPtr> subscriptions;
    rclcpp::Client<Pause>::SharedPtr pause;
    QImage render;
    int renderRevision = 0;
    std::array<uint64_t, 2> hits{};
    double mapHz = 0;
    Points path;
    std::array<Cell, 280 * 120> cells{};
    int observed = 0, mapRevision = 0;
    std::deque<Sample> history;
    QJsonObject status;
    QElapsedTimer statusAge, motorAge, mapAge;
};
