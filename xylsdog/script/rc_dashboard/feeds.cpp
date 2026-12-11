#include "feeds.hpp"

#include <algorithm>
#include <cmath>
#include <cstring>
#include <QJsonDocument>
#include <QQuaternion>
#include <QtEndian>
#include <nav_msgs/msg/path.hpp>
#include <sensor_msgs/msg/joint_state.hpp>
#include <sensor_msgs/msg/image.hpp>
#include <std_msgs/msg/string.hpp>

namespace {
using Field = sensor_msgs::msg::PointField;

// PointCloud2 may have padded rows, reorganized fields and non-native byte order.
struct Layout {
    std::array<int, 5> offsets{};
    bool valid = true;
    explicit Layout(const Cloud &c, bool elevation) {
        const std::array<std::string, 5> names{"x", "y", "z", "lidar_hits", "camera_hits"};
        valid = uint64_t(c.width) * c.point_step <= c.row_step &&
                uint64_t(c.height) * c.row_step <= c.data.size();
        for (int i = 0; i < (elevation ? 5 : 3); ++i) {
            auto it = std::find_if(c.fields.begin(), c.fields.end(), [&](const auto &f) {
                return f.name == names[i] && f.count == 1 && uint64_t(f.offset) + 4 <= c.point_step &&
                       f.datatype == (i < 3 ? Field::FLOAT32 : Field::UINT32);
            });
            if (it == c.fields.end()) { valid = false; return; }
            offsets[i] = it->offset;
        }
    }
};

template<class Visitor>
bool visit(const Cloud &c, bool elevation, Visitor fn) {
    Layout layout(c, elevation);
    if (!layout.valid) return false;
    for (uint32_t row = 0; row < c.height; ++row) {
        for (uint32_t col = 0; col < c.width; ++col) {
            auto point = &c.data[size_t(row) * c.row_step + size_t(col) * c.point_step];
            auto bits = [&](int field) {
                auto src = point + layout.offsets[field];
                return c.is_bigendian ? qFromBigEndian<quint32>(src) : qFromLittleEndian<quint32>(src);
            };
            float xyz[3];
            for (int i = 0; i < 3; ++i) {
                auto value = bits(i);
                std::memcpy(&xyz[i], &value, sizeof(float));
            }
            if (std::isfinite(xyz[0]) && std::isfinite(xyz[1]) && std::isfinite(xyz[2]))
                fn(Vector(xyz[0], xyz[1], xyz[2]), elevation ? bits(3) : 0, elevation ? bits(4) : 0);
        }
    }
    return true;
}

const std::array<std::string, 16> jointNames = [] {
    std::array<std::string, 16> names;
    int i = 0;
    for (std::string leg : {"左前", "右前", "左后", "右后"})
        for (std::string part : {"髋", "大腿", "小腿", "轮"}) names[i++] = leg + part + "_joint";
    return names;
}();
}

Feeds::Feeds(rclcpp::Node::SharedPtr n) : node(n) {
    auto live = rclcpp::SensorDataQoS().keep_last(1);
    auto retained = rclcpp::QoS(1).transient_local();
    subscriptions.push_back(n->create_subscription<sensor_msgs::msg::Image>("/rc/mujoco/image", live,
        [this](const sensor_msgs::msg::Image &msg) {
            if (msg.encoding != "rgb8" || !msg.width || !msg.height || uint64_t(msg.width)*3 > msg.step ||
                msg.data.size() < uint64_t(msg.height)*msg.step) return;
            render = QImage(msg.data.data(), msg.width, msg.height, msg.step, QImage::Format_RGB888).copy();
            ++renderRevision;
        }));
    subscriptions.push_back(n->create_subscription<nav_msgs::msg::Path>("/rc/path", retained,
        [this](const nav_msgs::msg::Path &msg) {
            path.clear();
            for (const auto &pose : msg.poses) {
                const auto &p = pose.pose.position;
                path.emplace_back(p.x, p.y, p.z);
            }
        }));
    subscriptions.push_back(n->create_subscription<Cloud>("/rc/elevation", retained,
        [this](const Cloud &msg) {
            if (msg.header.frame_id != "map") return;
            int count = 0;
            if (!Layout(msg, true).valid) return;
            cells.fill({});
            hits.fill(0);
            visit(msg, true, [&](Vector p, uint32_t lidar, uint32_t camera) {
                int x = std::floor((p.x() + 7.) * 20), y = std::floor((p.y() + 3.) * 20);
                if (x >= 0 && x < 280 && y >= 0 && y < 120) {
                    cells[y * 280 + x] = {p.z(), lidar, camera};
                    hits[0] += lidar;
                    hits[1] += camera;
                    ++count;
                }
            });
            observed = count;
            ++mapRevision;
            if (mapAge.isValid() && mapAge.elapsed() > 0) mapHz = 1000. / mapAge.elapsed();
            mapAge.start();
        }));
    subscriptions.push_back(n->create_subscription<sensor_msgs::msg::JointState>("/rc/joint_states",
        rclcpp::SensorDataQoS(), [this](const sensor_msgs::msg::JointState &msg) {
            Sample sample{};
            sample.time = rclcpp::Time(msg.header.stamp).seconds();
            for (int i = 0; i < 16; ++i) {
                auto it = std::find(msg.name.begin(), msg.name.end(), jointNames[i]);
                size_t j = it - msg.name.begin();
                if (it == msg.name.end() || j >= msg.effort.size() || j >= msg.velocity.size()) return;
                sample.torque[i] = msg.effort[j];
                sample.power[i] = msg.effort[j] * msg.velocity[j];
                if (!std::isfinite(sample.power[i])) return;
                sample.totalPower += sample.power[i];
            }
            if (!history.empty() && sample.time <= history.back().time) history.clear();
            history.push_back(sample);
            while (history.size() > 512 || history.front().time < sample.time - 20.) history.pop_front();
            motorAge.start();
        }));
    subscriptions.push_back(n->create_subscription<std_msgs::msg::String>("/rc/run_status", live,
        [this](const std_msgs::msg::String &msg) {
            status = QJsonDocument::fromJson(QByteArray::fromStdString(msg.data)).object();
            statusAge.start();
        }));
    pause = n->create_client<Pause>("/rc/pause");
}
