#pragma once
#include <memory>
#include <QString>

namespace rviz_common { class RenderPanel; class VisualizationManager;
namespace ros_integration { class RosNodeAbstraction; } }

class RvizView {
public:
    RvizView();
    ~RvizView();
    void initialize(const QString &config);
    void enable(const QString &layer, bool enabled);
    rviz_common::RenderPanel *panel;
private:
    std::shared_ptr<rviz_common::ros_integration::RosNodeAbstraction> node;
    std::unique_ptr<rviz_common::VisualizationManager> manager;
};
