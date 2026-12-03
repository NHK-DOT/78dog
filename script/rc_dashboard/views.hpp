#pragma once
#include "feeds.hpp"
#include <QImage>
#include <QWidget>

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
    explicit TrendView(Feeds &f) : feeds(f) { setMinimumSize(280, 135); }
    int part = 3;
    std::array<bool, 4> visible{true, true, true, true};
protected:
    void paintEvent(QPaintEvent *) override;
private:
    Feeds &feeds;
};

class RenderView : public QWidget {
public:
    explicit RenderView(Feeds &f) : feeds(f) { setMinimumSize(330, 210); }
protected:
    void paintEvent(QPaintEvent *) override;
private:
    Feeds &feeds;
};
