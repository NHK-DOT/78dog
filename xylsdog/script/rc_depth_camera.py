"""Ideal optical depth from the published D435i reference intrinsics."""
import mujoco
import numpy as np

from rc_head_sensors import DEPTH_LIMITS, DEPTH_SIZE, K


class DepthCamera:
    def __init__(self, model):
        w, h = DEPTH_SIZE
        model.vis.global_.offwidth = max(w, model.vis.global_.offwidth)
        model.vis.global_.offheight = max(h, model.vis.global_.offheight)
        self.renderer = mujoco.Renderer(model, h, w)
        self.option = mujoco.MjvOption()
        self.option.geomgroup[:] = [1, 1, 1, 0, 0, 0]
        u, v = np.meshgrid(np.arange(w), np.arange(h))
        self.x = ((u - K["cx"]) / K["fx"]).astype(np.float32)
        self.y = ((v - K["cy"]) / K["fy"]).astype(np.float32)

    def points(self, robot, origin, axes):
        w, h = DEPTH_SIZE
        renderer = self.renderer
        renderer.update_scene(robot.data, scene_option=self.option)
        for camera in renderer.scene.camera:
            camera.pos[:] = origin
            camera.forward[:] = axes[:, 2]
            camera.up[:] = -axes[:, 1]
            near = camera.frustum_near
            camera.frustum_center = ((w - 1) / 2 - K["cx"]) * near / K["fx"]
            camera.frustum_top = (K["cy"] + .5) * near / K["fy"]
            camera.frustum_bottom = -(h - .5 - K["cy"]) * near / K["fy"]
        renderer.enable_depth_rendering()
        depth = renderer.render()
        renderer.enable_segmentation_rendering()
        labels = renderer.render()
        renderer.disable_segmentation_rendering()
        ids = labels[:, :, 0]
        valid = ((labels[:, :, 1] == mujoco.mjtObj.mjOBJ_GEOM) &
                 (robot.model.geom_bodyid[np.maximum(ids, 0)] == 0) &
                 (depth >= DEPTH_LIMITS[0]) & (depth <= DEPTH_LIMITS[1]))
        z = depth[valid]
        return np.column_stack((self.x[valid] * z, self.y[valid] * z, z))

    def close(self):
        self.renderer.close()
