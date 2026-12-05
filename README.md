# [78dog SuperMimic](artifacts/mp4/78dogSuperMimic_16轴冻结策略_平地起伏路与坡顶停车_20261205_2218.mp4?raw=1)

![78dog SuperMimic 在 MuJoCo 中平地转向、通过起伏路并在 20° 坡顶停车](artifacts/gif/78dogSuperMimic_12.5fps轮腿跟速_三项闭环演示_20261205_2218.gif)

[78dog 实测视频 MP4](artifacts/mp4/78dogSuperMimic_16轴冻结策略_平地起伏路与坡顶停车_20261205_2218.mp4?raw=1) · [78dog 策略权重](model/policies/78dog_rolling_supermimic.pt?raw=1) · [训练与复现](docs/WHEEL_SUPERMIMIC.md) · [与 S-Dog 对照的视频](artifacts/mp4/Sdog与78dog_盲策略演示与轮腿跟速_坡顶停车对照_20261205_2207.mp4?raw=1)

[七地形联合训练权重](model/policies/78dog_seven_terrain_supermimic.pt?raw=1) · [七地形训练与验收结果](docs/SEVEN_TERRAIN_SUPERMIMIC.md)

![78dog 平地下蹲，侧视前后膝相向，前后轮保持顺序](artifacts/gif/78dog平地下蹲_前后膝相向轮序保持_侧视折叠回放_20261206_0104.gif)

[侧视下蹲神经策略源码](script/train_downward_fold.py) · [下蹲策略与世界模型权重](model/policies/78dog_downward_fold_supermimic.pt?raw=1) · [动作判据与三个朝向的实测](docs/SEVEN_TERRAIN_SUPERMIMIC.md#侧视向下折叠)

![78dog SuperMimic 限高架第 4 组，顶部最小净空 10.1 mm，全程无碰架，侧向越界，出框后未站稳](artifacts/gif/78dog限高架_SuperMimic顶部净空10.1mm_无碰架出框回放_20261206_0050.gif)

[限高架第 4 组回放 GIF](artifacts/gif/78dog限高架_SuperMimic顶部净空10.1mm_无碰架出框回放_20261206_0050.gif) · [本次结果与验收判据](docs/SEVEN_TERRAIN_SUPERMIMIC.md#限高架整机净空专项) · [六组数据 CSV](artifacts/csv/78dog限高架_SuperMimic整机净空_六起点冻结验收_20261206_0044.csv)

[旧限高架连续控制与验收源码](script/train_gantry_clearance.py) · [世界模型训练源码](script/fit_gantry_world_model.py) · [旧 GIF 对应权重](model/policies/78dog_gantry_clearance_supermimic.pt?raw=1) · [GIF 录制源码](script/record_gantry_clearance.py)
