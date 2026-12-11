#include "views.hpp"
#include "rviz_view.hpp"
#include <rviz_common/render_panel.hpp>
#include <QFileInfo>
#include "resources.hpp"

#include <QApplication>
#include <QCheckBox>
#include <QComboBox>
#include <QDateTime>
#include <QFileDialog>
#include <QGridLayout>
#include <QMessageBox>
#include <QSaveFile>
#include <QTextStream>
#include <QLabel>
#include <QShortcut>
#include <QStyle>
#include <QTimer>
#include <QToolButton>

namespace {
QLabel *heading(const QString &title) {
    auto label = new QLabel(title);
    auto font = label->font();
    font.setBold(true); label->setFont(font);
    return label;
}
QHBoxLayout *toolbar(const QString &title) {
    auto bar = new QHBoxLayout;
    bar->addWidget(heading(title)); bar->addStretch();
    return bar;
}
QCheckBox *toggle(QHBoxLayout *bar, const QString &text, const QColor &color) {
    auto box = new QCheckBox(text);
    box->setChecked(true);
    box->setStyleSheet(QString("color: %1").arg(color.name()));
    bar->addWidget(box);
    return box;
}
bool recent(const QElapsedTimer &age, int timeout) { return age.isValid() && age.elapsed() < timeout; }
}

int main(int argc, char **argv) {
    rclcpp::init(argc, argv);
    QApplication app(argc, argv);
    app.setApplicationName("rc78-dashboard");
    app.setDesktopFileName("rc78-dashboard");
    app.setStyle("Fusion");
    app.setFont(QFont("Noto Sans CJK SC", 10));
    app.setStyleSheet(
        "QWidget {background:#202627;color:#e2e8e5;}"
        "QComboBox,QToolButton {background:#303838;border:1px solid #54605f;padding:3px 7px;}"
        "QToolButton:disabled {color:#81908d;}"
        );
    auto node = std::make_shared<rclcpp::Node>("rc78_dashboard");
    Feeds feeds(node);
    rclcpp::executors::SingleThreadedExecutor executor;
    executor.add_node(node);

    QWidget window;
    window.setWindowTitle("78dog 障碍赛仪表盘");
    window.resize(1460, 740);
    auto layout = new QGridLayout(&window);
    layout->setContentsMargins(13, 8, 13, 10);
    layout->setHorizontalSpacing(12);
    layout->setVerticalSpacing(5);
    auto status = new QLabel("等待坡道仿真");
    auto pause = new QToolButton;
    pause->setToolButtonStyle(Qt::ToolButtonTextBesideIcon);
    pause->setIcon(app.style()->standardIcon(QStyle::SP_MediaPause));
    pause->setText("暂停");
    pause->setToolTip("暂停或继续坡道仿真（空格）");
    auto header = new QHBoxLayout;
    header->addWidget(status, 1); header->addWidget(pause);
    layout->addLayout(header, 0, 0, 1, 15);

    auto video = new RenderView(feeds);
    auto videoBar = toolbar("MuJoCo · 实时渲染");
    auto videoRate = new QLabel("等待图像");
    videoBar->addWidget(videoRate);
    layout->addLayout(videoBar, 1, 0, 1, 5);
    layout->addWidget(video, 2, 0, 1, 5);

    RvizView scene;
    auto sceneBar = toolbar("RViz · 参考支架");
    auto lidar = toggle(sceneBar, "MID-360S", QColor("#53d5e2"));
    auto camera = toggle(sceneBar, "D435i", QColor("#ffac61"));
    auto fov = toggle(sceneBar, "FOV", Qt::white);
    QObject::connect(lidar, &QCheckBox::toggled, [&](bool b) { scene.enable("MID-360S", b); });
    QObject::connect(camera, &QCheckBox::toggled, [&](bool b) { scene.enable("D435i", b); });
    QObject::connect(fov, &QCheckBox::toggled, [&](bool b) { scene.enable("FOV", b); });
    layout->addLayout(sceneBar, 1, 10, 1, 5);
    layout->addWidget(scene.panel, 2, 10, 1, 5);

    auto map = new MapView(feeds);
    auto mapBar = toolbar("地形图 · 5 cm");
    auto modes = new QComboBox;
    modes->addItems({"最高可见高程","MID-360S 命中数","D435i 命中数"});
    mapBar->addWidget(modes);
    auto save = new QToolButton;
    save->setIcon(app.style()->standardIcon(QStyle::SP_DialogSaveButton));
    save->setToolTip("导出当前高程与双传感器命中数 CSV");
    mapBar->addWidget(save);
    QObject::connect(save, &QToolButton::clicked, [&] {
        auto snapshot = feeds.cells;
        QString name = "78dog坡道_5cm高程与命中数_观测网格_" + QDateTime::currentDateTime().toString("yyyyMMdd_HHmm") + ".csv";
        auto file = QFileDialog::getSaveFileName(&window, "导出当前网格", name, "CSV (*.csv)");
        if (file.isEmpty()) return;
        QSaveFile output(file);
        if (output.open(QIODevice::WriteOnly | QIODevice::Text)) {
            QTextStream csv(&output);
            csv.setRealNumberNotation(QTextStream::FixedNotation);
            csv.setRealNumberPrecision(5);
            csv << "x_m,y_m,observed_top_z_m,lidar_hits,camera_hits\n";
            for (int y = 0; y < 120; ++y) for (int x = 0; x < 280; ++x) {
                const auto &cell = snapshot[y * 280 + x];
                if (cell.lidar || cell.camera)
                    csv << (x + .5) / 20 - 7 << ',' << (y + .5) / 20 - 3 << ',' << cell.height
                        << ',' << cell.lidar << ',' << cell.camera << '\n';
            }
            csv.flush();
            if (csv.status() == QTextStream::Ok && output.commit()) return;
        }
        QMessageBox::warning(&window, "CSV 导出失败", output.errorString());
    });
    QObject::connect(modes, qOverload<int>(&QComboBox::currentIndexChanged),
                     [&](int mode) { map->mode = mode; map->update(); });
    layout->addLayout(mapBar, 1, 5, 1, 5);
    layout->addWidget(map, 2, 5, 1, 5);

    auto trendBar = toolbar("关节输出 · 最近 20 s");
    const QStringList legs{"左前","右前","左后","右后"}, parts{"髋","大腿","小腿","轮"};
    const std::array<QColor, 4> colors{"#53d5e2","#ffac61","#c899ed","#a8d97c"};
    std::array<TrendView *, 4> trends;
    for (int i = 0; i < 4; ++i) {
        trends[i] = new TrendView(feeds, i);
        layout->addWidget(heading(parts[i]), 4, i*3, 1, 3);
        layout->addWidget(trends[i], 5, i*3, 1, 3);
    }
    auto total = new TrendView(feeds, TrendView::WholeRobot);
    auto totalBar = toolbar("整机净机械功率");
    auto totalValue = new QLabel("— W");
    totalBar->addWidget(totalValue);
    layout->addLayout(totalBar, 4, 12, 1, 3);
    layout->addWidget(total, 5, 12, 1, 3);
    for (int leg = 0; leg < 4; ++leg) {
        auto box = toggle(trendBar, legs[leg], colors[leg]);
        QObject::connect(box, &QCheckBox::toggled, [&, leg](bool enabled) {
            for (auto trend : trends) { trend->visible[leg] = enabled; trend->update(); }
        });
    }
    layout->addLayout(trendBar, 3, 0, 1, 15);
    auto mapStats = new QLabel("等待建图");
    layout->addWidget(mapStats, 6, 0, 1, 15);
    auto resources = new QLabel;
    layout->addWidget(resources, 7, 0, 1, 15);
    Resources usage;
    QElapsedTimer sampled;
    for (int i = 0; i < 15; ++i) layout->setColumnStretch(i, 1);
    layout->setRowStretch(2, 6); layout->setRowStretch(5, 4);

    bool paused = false, waiting = false;
    int64_t requestId = 0;
    QElapsedTimer requestAge;
    QObject::connect(pause, &QToolButton::clicked, [&] {
        if (waiting || !feeds.pause->service_is_ready()) return;
        auto req = std::make_shared<Pause::Request>();
        req->data = !paused;
        waiting = true;
        requestAge.start();
        requestId = feeds.pause->async_send_request(req, [&, desired=req->data](rclcpp::Client<Pause>::SharedFuture reply) {
            waiting = false;
            if (reply.get()->success) paused = desired;
            pause->setText(paused ? "继续" : "暂停");
            pause->setIcon(app.style()->standardIcon(paused ? QStyle::SP_MediaPlay : QStyle::SP_MediaPause));
        }).request_id;
    });
    QShortcut space(Qt::Key_Space, &window);
    QObject::connect(&space, &QShortcut::activated, pause, &QToolButton::click);
    QShortcut close(QKeySequence::Close, &window);
    QObject::connect(&close, &QShortcut::activated, &window, &QWidget::close);
    QTimer timer;
    double lastMotorTime = -1;
    int lastFrame = 0, countedFrames = 0, lastMap = -1;
    QElapsedTimer rateWindow;
    rateWindow.start();
    QObject::connect(&timer, &QTimer::timeout, [&] {
        if (!rclcpp::ok()) { app.quit(); return; }
        executor.spin_some(std::chrono::milliseconds(10));

        if (waiting && requestAge.elapsed() > 2000) {
            feeds.pause->remove_pending_request(requestId); waiting = false;
        }
        save->setEnabled(feeds.observed > 0);
        const bool fault = feeds.status.value("fault").isString();
        pause->setEnabled(!fault && !waiting && feeds.pause->service_is_ready());
        if (feeds.status.contains("phase")) {
            const auto &s = feeds.status;
            if (!waiting && s.contains("paused") && paused != s["paused"].toBool()) {
                paused = s["paused"].toBool();
                pause->setText(paused ? "继续" : "暂停");
                pause->setIcon(app.style()->standardIcon(paused ? QStyle::SP_MediaPlay : QStyle::SP_MediaPause));
            }
            QString phase = fault ? "保护停机" : paused ? "已暂停" : s["phase"].toString();
            QStringList missing;
            if (!paused && !fault) {
                if (!recent(feeds.statusAge, 3000)) missing << "位姿";
                if (!recent(feeds.mapAge, 4000)) missing << "地图";
                if (!recent(feeds.motorAge, 3000)) missing << "电机";
            }
            QString line = QString("%1    %2 s    俯仰 %3°    x %4   y %5 m     MID-360S  %6    D435i  %7 点（参考标定）")
                .arg(phase).arg(s["sim_time"].toDouble(),0,'f',1).arg(s["pitch"].toDouble(),0,'f',1)
                .arg(s["x"].toDouble(),0,'f',2).arg(s["y"].toDouble(),0,'f',2)
                .arg(s["lidar_active"].toBool() ? QString("%1 点 · %2").arg(s["lidar"].toInt()).arg(s["lidar_source"].toString()) : QString("待扫描数据")).arg(s["camera"].toInt());
            if (!missing.empty()) line += "    等待 " + missing.join(" · ");
            status->setText(line);
            status->setToolTip(s["fault"].toString());
        }
        if (!feeds.history.empty() && feeds.history.back().time != lastMotorTime) {
            const auto &s = feeds.history.back();
            lastMotorTime = s.time;
            totalValue->setText(QString("%1 W").arg(s.totalPower, 0, 'f', 1));
            total->update();
            for (auto trend : trends) trend->update();
        }
        if (feeds.renderRevision != lastFrame) { video->update(); lastFrame = feeds.renderRevision; ++countedFrames; }
        if (rateWindow.elapsed() >= 2000) {
            videoRate->setText(QString("%1 fps").arg(countedFrames * 1000. / rateWindow.elapsed(), 0, 'f', 1));
            countedFrames = 0; rateWindow.restart();
        }
        if (!sampled.isValid() || sampled.elapsed() >= 1000) {
            resources->setText(usage.sample());
            sampled.start();
        }
        mapStats->setText(QString("建图    覆盖 %1 / 33,600 格（%2%）    累计入图   MID-360S %3 点    D435i %4 点    更新 %5 Hz")
            .arg(feeds.observed).arg(100.*feeds.observed/33600,0,'f',1).arg(feeds.hits[0]).arg(feeds.hits[1])
            .arg(paused || !recent(feeds.mapAge, 3000) ? 0. : feeds.mapHz,0,'f',1));
        if (lastMap != feeds.mapRevision) { lastMap = feeds.mapRevision; map->update(); }
    });
    timer.start(12);
    window.show();
    app.processEvents();
    auto rvizConfig = qEnvironmentVariable("RC_RVIZ_CONFIG", "model/courses/rc_elevation.rviz");
    scene.initialize(rvizConfig);
    int result = app.exec();
    executor.remove_node(node);
    rclcpp::shutdown();
    return result;
}
