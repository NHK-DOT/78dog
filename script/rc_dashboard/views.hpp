#pragma once
#include "feeds.hpp"
#include <QImage>
#include <QWidget>
#include <geometry_msgs/msg/vector3.hpp>

class MapView : public QWidget {
public:
    explicit MapView(Feeds &feeds);
    int mode = 0;
protected:
    void paintEvent(QPaintEvent *) override;
    void mouseMoveEvent(QMouseEvent *event) override;
    void leaveEvent(QEvent *) override;
private:
    Feeds &feeds;
    QImage image{280, 120, QImage::Format_RGB32};
    QRectF plot;
    QPoint cursor{-1, -1};
    int lastRevision = -1, lastMode = -1;
    double maximum = 0;
};

class TrendView : public QWidget {
public:
    explicit TrendView(Feeds &f, int jointPart) : part(jointPart), feeds(f) { setMinimumSize(215, 135); }
    static constexpr int WholeRobot = -1;
    const int part;
    std::array<bool, 4> visible{true, true, true, true};
protected:
    void paintEvent(QPaintEvent *) override;
private:
    Feeds &feeds;
};

class RenderView : public QWidget {
public:
    explicit RenderView(Feeds &f);
protected:
    void paintEvent(QPaintEvent *) override;
    void mousePressEvent(QMouseEvent *) override;
    void mouseMoveEvent(QMouseEvent *) override;
    void mouseReleaseEvent(QMouseEvent *) override;
    void wheelEvent(QWheelEvent *) override;
private:
    Feeds &feeds;
    QPoint previous;
    geometry_msgs::msg::Vector3 orbit;
    rclcpp::Publisher<geometry_msgs::msg::Vector3>::SharedPtr cameraControl;
};
