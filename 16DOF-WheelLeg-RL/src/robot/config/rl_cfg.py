from mjlab.rl import (
    RslRlModelCfg,
    RslRlOnPolicyRunnerCfg,
    RslRlPpoAlgorithmCfg,
)


def flat_ppo_runner_cfg() -> RslRlOnPolicyRunnerCfg:
    cfg = rough_ppo_runner_cfg()
    cfg.experiment_name = "robot_flat"
    cfg.max_iterations = 10_000
    return cfg


def rough_ppo_runner_cfg() -> RslRlOnPolicyRunnerCfg:
    return RslRlOnPolicyRunnerCfg(
        # mjlab 1.4 defaults to wandb, which needs `wandb login` before training.
        # Local tensorboard logs are the safer default here; switch back with
        # `--agent.logger wandb` if you have an account configured.
        logger="tensorboard",
        actor=RslRlModelCfg(
            hidden_dims=(512, 256, 128),
            activation="elu",
            obs_normalization=False,
            distribution_cfg={
                "class_name": "GaussianDistribution",
                "init_std": 1.0,
                "std_type": "log",
            },
        ),
        critic=RslRlModelCfg(
            hidden_dims=(512, 256, 128),
            activation="elu",
            obs_normalization=False,
        ),
        algorithm=RslRlPpoAlgorithmCfg(
            value_loss_coef=1.0,
            use_clipped_value_loss=True,
            clip_param=0.2,
            entropy_coef=0.003,#第一轮为0.003，第二轮0.001，第三轮0.0008
            num_learning_epochs=5,#2048为5 4096为3
            num_mini_batches=4,#2048为4 4096为8
            learning_rate=8.0e-4,
            schedule="adaptive",
            gamma=0.99,
            lam=0.95,
            desired_kl=0.01,
            max_grad_norm=1.0,
        ),
        experiment_name="robot_rough",
        save_interval=100,
        num_steps_per_env=24,
        max_iterations=20_000,
    )


def crawl_ppo_runner_cfg() -> RslRlOnPolicyRunnerCfg:
    cfg = rough_ppo_runner_cfg()
    cfg.experiment_name = "robot_crawl"
    return cfg


def stepstone_ppo_runner_cfg() -> RslRlOnPolicyRunnerCfg:
    """梅花桩任务：沿用比赛架构的 PPO 超参，只换实验名。

    观测从 53 维扩到 326 维（多了 273 维高度扫描），网络结构不变。
    """
    cfg = rough_ppo_runner_cfg()
    cfg.experiment_name = "robot_stepstone"
    cfg.max_iterations = 20_000
    return cfg

def gapcourse_ppo_runner_cfg() -> RslRlOnPolicyRunnerCfg:
    """沟壑课程：结构同梅花桩（多 273 维高度扫描），只换实验名。"""
    cfg = stepstone_ppo_runner_cfg()
    cfg.experiment_name = "robot_gapcourse"
    return cfg


def slalom_ppo_runner_cfg() -> RslRlOnPolicyRunnerCfg:
    """绕桩课程：结构同梅花桩，只换实验名。"""
    cfg = stepstone_ppo_runner_cfg()
    cfg.experiment_name = "robot_slalom"
    return cfg

def combo_ppo_runner_cfg() -> RslRlOnPolicyRunnerCfg:
    """两条赛道并排的组合任务。"""
    cfg = stepstone_ppo_runner_cfg()
    cfg.experiment_name = "robot_combo"
    return cfg


def rough_stepstone_ppo_runner_cfg() -> RslRlOnPolicyRunnerCfg:
    """同一条地形内先粗糙地形后梅花桩的串联复合任务。"""
    cfg = stepstone_ppo_runner_cfg()
    cfg.experiment_name = "robot_rough_stepstone"
    return cfg


def full_obstacle_stepstone_ppo_runner_cfg() -> RslRlOnPolicyRunnerCfg:
    """同一条地形内先过全套障碍（碎石/限高/斜坡/楼梯/矮墙）再过梅花桩的大满贯任务。"""
    cfg = stepstone_ppo_runner_cfg()
    cfg.experiment_name = "robot_full_obstacle_stepstone"
    return cfg


def rc2027_strict_ppo_runner_cfg() -> RslRlOnPolicyRunnerCfg:
    """RC2027 严格五赛道任务（actor 观测 347 维）。"""
    cfg = stepstone_ppo_runner_cfg()
    cfg.experiment_name = "robot_rc2027_strict"
    return cfg


def rc2027_cmd_ppo_runner_cfg() -> RslRlOnPolicyRunnerCfg:
    """RC2027 多向/多速底层控制策略（用于分层控制或全向摇杆控制）。"""
    cfg = stepstone_ppo_runner_cfg()
    cfg.experiment_name = "robot_rc2027_cmd"
    return cfg


def rc2027_plan_ppo_runner_cfg() -> RslRlOnPolicyRunnerCfg:
    """RC2027 10 Hz 上层速度规划器（输出 3 维 [vx, vy, wz] 驱动冻结 50 Hz 底层）。"""
    cfg = stepstone_ppo_runner_cfg()
    cfg.experiment_name = "robot_rc2027_plan"
    cfg.actor.hidden_dims = (256, 128, 64)
    cfg.critic.hidden_dims = (256, 128, 64)
    cfg.algorithm.learning_rate = 5.0e-4
    cfg.algorithm.entropy_coef = 0.005
    cfg.algorithm.desired_kl = 0.012
    return cfg


def rc2027_plan_cnn_ppo_runner_cfg() -> RslRlOnPolicyRunnerCfg:
    """RC2027 2D-CNN + SpatialSoftmax 10 Hz 上层速度规划器。"""
    cnn_cfg = {
        "output_channels": [16, 32],
        "kernel_size": [3, 3],
        "stride": [1, 1],
        "padding": "zeros",
        "activation": "elu",
        "max_pool": False,
        "global_pool": "none",
        "spatial_softmax": True,
        "spatial_softmax_temperature": 0.5,
    }
    cls_name = "mjlab.rl.spatial_softmax:SpatialSoftmaxCNNModel"
    cfg = stepstone_ppo_runner_cfg()
    cfg.experiment_name = "robot_rc2027_plan_cnn"
    cfg.actor = RslRlModelCfg(
        hidden_dims=(256, 128, 64),
        activation="elu",
        obs_normalization=False,
        cnn_cfg=cnn_cfg,
        class_name=cls_name,
        distribution_cfg={"class_name": "GaussianDistribution", "init_std": 0.6, "std_type": "log"},
    )
    cfg.critic = RslRlModelCfg(
        hidden_dims=(256, 128, 64),
        activation="elu",
        obs_normalization=False,
        cnn_cfg=cnn_cfg,
        class_name=cls_name,
    )
    cfg.obs_groups = {"actor": ("actor", "height_map"), "critic": ("critic", "height_map")}
    cfg.algorithm.learning_rate = 3.0e-4
    cfg.algorithm.entropy_coef = 0.003
    cfg.algorithm.desired_kl = 0.010
    return cfg


def rc2027_cmd_cnn_ppo_runner_cfg() -> RslRlOnPolicyRunnerCfg:
    """RC2027 2D-CNN + SpatialSoftmax 50 Hz 底层多向/变速控制策略。"""
    cnn_cfg = {
        "output_channels": [16, 32],
        "kernel_size": [3, 3],
        "stride": [1, 1],
        "padding": "zeros",
        "activation": "elu",
        "max_pool": False,
        "global_pool": "none",
        "spatial_softmax": True,
        "spatial_softmax_temperature": 0.5,
    }
    cls_name = "mjlab.rl.spatial_softmax:SpatialSoftmaxCNNModel"
    cfg = stepstone_ppo_runner_cfg()
    cfg.experiment_name = "robot_rc2027_cmd_cnn"
    cfg.actor = RslRlModelCfg(
        hidden_dims=(512, 256, 128),
        activation="elu",
        obs_normalization=False,
        cnn_cfg=cnn_cfg,
        class_name=cls_name,
        distribution_cfg={"class_name": "GaussianDistribution", "init_std": 0.35, "std_type": "log"},
    )
    cfg.critic = RslRlModelCfg(
        hidden_dims=(512, 256, 128),
        activation="elu",
        obs_normalization=False,
        cnn_cfg=cnn_cfg,
        class_name=cls_name,
    )
    cfg.obs_groups = {"actor": ("actor", "height_map"), "critic": ("critic", "height_map")}
    cfg.algorithm.learning_rate = 1.5e-4
    cfg.algorithm.entropy_coef = 0.0018
    cfg.algorithm.desired_kl = 0.010
    return cfg


def rc2027_line_cmd_ppo_runner_cfg() -> RslRlOnPolicyRunnerCfg:
    """RC2027 50 Hz 直线参考速度 MLP 底层策略。"""
    cfg = rc2027_cmd_ppo_runner_cfg()
    cfg.experiment_name = "robot_rc2027_line_cmd"
    cfg.algorithm.learning_rate = 1.0e-4
    cfg.algorithm.entropy_coef = 0.0012
    return cfg


def rc2027_line_cmd_cnn_ppo_runner_cfg() -> RslRlOnPolicyRunnerCfg:
    """RC2027 2D-CNN + SpatialSoftmax 50 Hz straight-track longitudinal low-level controller."""
    cfg = rc2027_cmd_cnn_ppo_runner_cfg()
    cfg.experiment_name = "robot_rc2027_line_cmd_cnn"
    cfg.algorithm.learning_rate = 8.0e-5
    cfg.algorithm.entropy_coef = 0.0012
    return cfg


def rc2027_line_plan_cnn_ppo_runner_cfg() -> RslRlOnPolicyRunnerCfg:
    """RC2027 1D straight-track longitudinal 2D-CNN planner over frozen 2D-CNN low-level."""
    cfg = rc2027_plan_cnn_ppo_runner_cfg()
    cfg.experiment_name = "robot_rc2027_line_plan_cnn"
    cfg.algorithm.learning_rate = 2.0e-4
    cfg.algorithm.entropy_coef = 0.0025
    return cfg


def rc2027_strict_moe_ppo_runner_cfg() -> RslRlOnPolicyRunnerCfg:
    """RC2027 RoboGauge-style 8-Expert MoE Actor-Critic over fixed straight-ahead reference velocity."""
    cls_name = "robot.rsl_rl.modules.moe_model:RoboGaugeMoEModel"
    cfg = rc2027_strict_ppo_runner_cfg()
    cfg.experiment_name = "robot_rc2027_strict_moe"
    cfg.actor = RslRlModelCfg(
        hidden_dims=(512, 256, 128),
        activation="elu",
        obs_normalization=False,
        class_name=cls_name,
        distribution_cfg={"class_name": "GaussianDistribution", "init_std": 0.45, "std_type": "log"},
    )
    cfg.critic = RslRlModelCfg(
        hidden_dims=(512, 256, 128),
        activation="elu",
        obs_normalization=False,
        class_name=cls_name,
    )
    cfg.algorithm.learning_rate = 3.0e-4
    cfg.algorithm.entropy_coef = 0.0025
    cfg.algorithm.desired_kl = 0.010
    return cfg
