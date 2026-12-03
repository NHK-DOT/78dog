#include "views.hpp"

#include <algorithm>
#include <cmath>
#include <QMouseEvent>
#include <QPainter>
#include <QWheelEvent>

namespace {
const QColor background("#15191a"), grid("#343b3c"), text("#dce3e1"), muted("#acb9b5");
const QColor lidarColor("#53d5e2"), cameraColor("#ffac61");
const QColor mapColors[] = {"#39326d", "#236d87", "#239a8a", "#80c768", "#f2df78"};
QColor mapColor(double u) {
    u = std::clamp(u, 0., 1.) * 4;
    int i = std::min(3, int(u));
    auto a = mapColors[i], b = mapColors[i + 1];
    auto mix = [&](int v, int w) { return qRound(v + (w - v) * (u - i)); };
    return {mix(a.red(), b.red()), mix(a.green(), b.green()), mix(a.blue(), b.blue())};
}
}

MapView::MapView(Feeds &f) : feeds(f) {
    setMouseTracking(true);
    setMinimumSize(340, 215);
}
void MapView::mouseMoveEvent(QMouseEvent *e) { cursor = e->pos(); update(); }
void MapView::leaveEvent(QEvent *) { cursor = {-1,-1}; update(); }
void MapView::paintEvent(QPaintEvent *) {
    QPainter p(this);
    p.fillRect(rect(), background);
    if (lastRevision != feeds.mapRevision || lastMode != mode) {
        maximum = .6;
        if (mode) {
            maximum = 1;
            for (auto cell : feeds.cells)
                maximum = std::max(maximum, double(mode == 1 ? cell.lidar : cell.camera));
        }
        image.fill(background);
        for (int y = 0; y < 120; ++y) for (int x = 0; x < 280; ++x) {
            auto cell = feeds.cells[y * 280 + x];
            if (!cell.lidar && !cell.camera) continue;
            double value = cell.height / maximum;
            if (mode) {
                double hits = mode == 1 ? cell.lidar : cell.camera;
                if (hits == 0) continue;
                value = std::log1p(hits) / std::log1p(maximum);
            }
            image.setPixelColor(x, 119-y, mapColor(value));
        }
        lastRevision = feeds.mapRevision;
        lastMode = mode;
    }
    double scale = std::min((width() - 58.) / 280, (height() - 82.) / 120);
    plot = QRectF((width() - 280 * scale) / 2 + 9, (height() - 120 * scale - 50) / 2,
                  280 * scale, 120 * scale);
    p.drawImage(plot, image);
    p.setPen(grid); p.drawRect(plot);
    p.setPen(muted);
    for (int x : {-7, 0, 7}) {
        double px = plot.left() + (x + 7) * scale * 20;
        p.drawText(QRectF(px - 21, plot.bottom() + 1, 42, 20), Qt::AlignCenter, QString::number(x));
    }
    for (int y : {-3, 0, 3}) {
        double py = plot.top() + (3 - y) * scale * 20;
        p.drawText(QRectF(plot.left() - 32, py - 10, 26, 20), Qt::AlignRight|Qt::AlignVCenter, QString::number(y));
    }
    p.drawText(QRectF(plot.center().x() + 26, plot.bottom() + 1, 55, 20), Qt::AlignCenter, "x (m)");
    p.drawText(QPointF(6, 15), "y (m)");
    auto project = [&](Vector v) { return QPointF(plot.left() + (v.x() + 7) * scale * 20,
                                                   plot.top() + (3 - v.y()) * scale * 20); };
    p.setPen(QPen(Qt::white, 1.1));
    QPolygonF path;
    for (Vector v : feeds.path) path.append(project(v));
    p.drawPolyline(path);
    if (!path.empty()) { p.setBrush(Qt::white); p.drawEllipse(path.last(), 2.5, 2.5); }
    QString label = mode ? QString("0 – %1 回波/格 · 对数").arg(int(maximum)) : "0 – 0.60 m";
    double swatch = std::min(100., width() * .2);
    for (int i = 0; i < int(swatch); ++i) {
        p.setPen(mapColor(i / (swatch - 1))); p.drawLine(13+i, height()-38, 13+i, height()-30);
    }
    p.setPen(text); p.drawText(QPointF(20 + swatch, height()-29), label);
    QString detail = QString("覆盖 %1 / 33,600 格   %2 %").arg(feeds.observed)
                     .arg(100. * feeds.observed / 33600, 0, 'f', 1);
    if (plot.contains(cursor)) {
        int x = std::clamp(int((cursor.x() - plot.left()) / scale), 0, 279);
        int y = 119 - std::clamp(int((cursor.y() - plot.top()) / scale), 0, 119);
        auto cell = feeds.cells[y * 280 + x];
        detail = QString("(%1, %2) m   ").arg((x + .5) / 20 - 7, 0,'f',2).arg((y + .5) / 20 - 3, 0,'f',2);
        detail += cell.lidar || cell.camera ? QString("z %1 m   L %2   D %3").arg(cell.height,0,'f',3)
            .arg(cell.lidar).arg(cell.camera) : QString("未观测");
    }
    p.drawText(QPointF(13, height()-9), detail);
}

void TrendView::paintEvent(QPaintEvent *) {
    QPainter p(this);
    p.fillRect(rect(), background);
    if (feeds.history.empty()) {
        p.setPen(muted); p.drawText(rect(), Qt::AlignCenter, "等待电机遥测"); return;
    }
    double end = feeds.history.back().time;
    const std::array<QColor, 4> colors{"#53d5e2","#ffac61","#c899ed","#a8d97c"};
    const bool total = part == WholeRobot;
    const int plots = total ? 1 : 2;
    const int lines = total ? 1 : 4;
    for (int axis = 0; axis < plots; ++axis) {
        auto value = [&](const Sample &s, int leg) {
            if (total) return s.totalPower;
            int joint = 4 * leg + part;
            return axis == 0 ? s.torque[joint] : s.power[joint];
        };
        double limit = 1.;
        for (const auto &s : feeds.history) for (int leg = 0; leg < lines; ++leg)
            if (total || visible[leg]) limit = std::max(limit, std::abs(value(s,leg)));
        limit = std::ceil(limit);
        double plotHeight = (height() - 28.) / plots;
        QRectF r(48, 10 + axis * plotHeight, width()-68, plotHeight - 8);
        p.setPen(grid);
        for (int i = 0; i <= 4; ++i) {
            double x = r.left() + i * r.width() / 4; p.drawLine(QPointF(x,r.top()), QPointF(x,r.bottom()));
            if (axis == plots - 1) {
                p.setPen(muted);
                p.drawText(QRectF(x-20,r.bottom()+2,40,18), Qt::AlignCenter, QString("%1 s").arg(-20+5*i));
                p.setPen(grid);
            }
        }
        p.drawLine(r.topLeft(), r.topRight()); p.drawLine(r.bottomLeft(), r.bottomRight());
        p.setPen(QColor("#566164"));
        p.drawLine(QPointF(r.left(), r.center().y()), QPointF(r.right(), r.center().y()));
        p.setPen(text);
        p.drawText(QRectF(0, r.top()-6, 42, 18), Qt::AlignRight, QString("+%1").arg(limit));
        p.drawText(QRectF(0, r.center().y()-9, 42, 18), Qt::AlignRight, axis || total ? "W" : "N·m");
        p.drawText(QRectF(0, r.bottom()-11, 42, 18), Qt::AlignRight, QString("−%1").arg(limit));
        p.setRenderHint(QPainter::Antialiasing);
        for (int leg = 0; leg < lines; ++leg) {
            if (!total && !visible[leg]) continue;
            QPolygonF trace;
            for (const auto &s : feeds.history)
                trace.append({r.right() - (end-s.time)*r.width()/20, r.center().y() - value(s,leg)*r.height()/(2*limit)});
            p.setPen(QPen(total ? text : colors[leg], 1.6));
            p.drawPolyline(trace);
        }
    }
}

RenderView::RenderView(Feeds &f) : feeds(f) {
    setMinimumSize(330, 210);
    setCursor(Qt::OpenHandCursor);
    setToolTip("左键拖动旋转 · 滚轮缩放");
    orbit.x = 25.;
    orbit.y = -20.;
    orbit.z = 2.75;
    cameraControl = feeds.node->create_publisher<geometry_msgs::msg::Vector3>(
        "/rc/mujoco/orbit", rclcpp::QoS(1).transient_local());
    cameraControl->publish(orbit);
}

void RenderView::mousePressEvent(QMouseEvent *event) {
    if (event->button() == Qt::LeftButton) {
        previous = event->pos();
        setCursor(Qt::ClosedHandCursor);
    }
}

void RenderView::mouseMoveEvent(QMouseEvent *event) {
    if (!(event->buttons() & Qt::LeftButton)) return;
    const QPoint delta = event->pos() - previous;
    previous = event->pos();
    orbit.x = std::remainder(orbit.x - delta.x() * 180. / width(), 360.);
    orbit.y = std::clamp(orbit.y - delta.y() * 120. / height(), -89., 89.);
    cameraControl->publish(orbit);
}

void RenderView::mouseReleaseEvent(QMouseEvent *event) {
    if (event->button() == Qt::LeftButton) setCursor(Qt::OpenHandCursor);
}

void RenderView::wheelEvent(QWheelEvent *event) {
    orbit.z = std::clamp(orbit.z * std::pow(.87, event->angleDelta().y()/120.), .3, 30.);
    cameraControl->publish(orbit);
    event->accept();
}

void RenderView::paintEvent(QPaintEvent *) {
    QPainter painter(this);
    painter.fillRect(rect(), background);
    if (feeds.render.isNull()) {
        painter.setPen(muted);
        painter.drawText(rect(), Qt::AlignCenter, "等待 MuJoCo 图像");
        return;
    }
    QSize size = feeds.render.size().scaled(this->size(), Qt::KeepAspectRatio);
    QRect target(QPoint(0,0), size);
    target.moveCenter(rect().center());
    painter.setRenderHint(QPainter::SmoothPixmapTransform);
    painter.drawImage(target, feeds.render);
}
