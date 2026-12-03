#include "rviz_view.hpp"
#include <rviz_common/render_panel.hpp>
#include <rviz_common/visualization_manager.hpp>
#include <rviz_common/display_group.hpp>
#include <rviz_common/ros_integration/ros_node_abstraction.hpp>
#include <rviz_common/yaml_config_reader.hpp>
#define slots Q_SLOTS
#include <rviz_rendering/render_window.hpp>
#undef slots

RvizView::RvizView() : panel(new rviz_common::RenderPanel),
    node(std::make_shared<rviz_common::ros_integration::RosNodeAbstraction>("rc78_rviz")) {}
RvizView::~RvizView() = default;

void RvizView::initialize(const QString &file) {
    panel->getRenderWindow()->initialize();
    manager = std::make_unique<rviz_common::VisualizationManager>(panel, node, nullptr, node->get_raw_node()->get_clock());
    panel->initialize(manager.get());
    manager->initialize();
    rviz_common::Config config;
    rviz_common::YamlConfigReader reader;
    reader.readFile(config, file);
    if (reader.error()) throw std::runtime_error(reader.errorMessage().toStdString());
    manager->load(config.mapGetChild("Visualization Manager"));
    manager->startUpdate();
}
void RvizView::enable(const QString &name, bool enabled) {
    if (!manager) return;
    auto group = manager->getRootDisplayGroup();
    for (int i=0; i < group->numDisplays(); ++i) {
        auto display = group->getDisplayAt(i);
        if (display->getName() == name) display->setEnabled(enabled);
    }
}
