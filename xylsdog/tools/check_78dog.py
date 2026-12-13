"""GPU regression test. No external policy or persistent runs required."""
from pathlib import Path
from tempfile import TemporaryDirectory

import torch

from train_78dog import Dog78Runner, ExecutionConfig, read_checkpoint, recipe
from agents.dog78 import SPEC
from agents.env78 import Dog78Env


@torch.no_grad()
def check_transitions(env):
    env.reset()
    robot = env.sim.scene["robot"]
    order = [f"{leg}_{part}_joint" for leg in ("FL", "FR", "RL", "RR")
             for part in ("hip", "thigh", "calf")]
    order += [f"{leg}_wheel_joint" for leg in ("FL", "FR", "RL", "RR")]
    assert [name for term in env.terms for name in term._target_names] == order
    pose = robot.data.default_joint_pos.clone()
    pose[::2, robot.joint_names.index("FL_hip_joint")] = -.59
    robot.write_joint_state_to_sim(pose, torch.zeros_like(pose))
    env.sim.sim.forward()
    result = env.step(torch.zeros(10, 16, device=env.device))
    hit = result.final_state.physical[:, -1]
    expected = torch.arange(10, device=env.device) % 2 == 0
    torch.testing.assert_close(hit.bool(), expected)
    print("[OK] Folded/standing self-contact", hit.tolist())

    state = env.reset()
    for _ in range(6):
        action = .1 * torch.randn(10, 16, device=env.device)
        filtered = env.task.filtered_action(state, action)
        result = env.step(action)
        if env.strict_rewards:
            torch.testing.assert_close(result.reward, env.sim.reward_buf)
        torch.testing.assert_close(filtered, torch.cat([t._raw_actions for t in env.terms], dim=-1))
        torch.testing.assert_close(env.task.observe(result.final_state), env.sim.obs_buf["critic"][:, :53])
        state = result.next_state
    env.sim.episode_length_buf[0] = env.sim.max_episode_length - 1
    result = env.step(action)
    assert result.truncated[0] and result.next_state.memory[0].count_nonzero() == 0
    torch.testing.assert_close(result.final_state.memory[0, :16], action[0])
    torch.testing.assert_close(result.final_state.data[1:], result.next_state.data[1:])
    state = env.reset()
    state.command[:] = torch.tensor([.4, 0., 0.], device=env.device)
    state.context.zero_()
    forward = torch.zeros_like(action)
    forward[:, 12:] = .6
    failure = torch.zeros_like(action[:, 0])
    assert (env.task.reward(state, forward, state, failure) >
            env.task.reward(state, -forward, state, failure)).all()
    env.reset()
    print("[OK] Observations, delay, filtering, selective reset and terminal state")


def check_learning(env, directory):
    def runner():
        return Dog78Runner(env, recipe(True), execution=ExecutionConfig(wm_compile=False, cuda_graph=False))

    run = runner()
    path = directory / "test.pt"
    try:
        modules = (run.actor, run.critic, run.model)
        initial = [torch.nn.utils.parameters_to_vector(m.parameters()).detach() for m in modules]
        if env.strict_rewards:
            before_head = run.model.outcome[-1].weight.detach().clone()
        run.learn(2)
        if env.strict_rewards:
            assert (run.model.outcome[-1].weight != before_head).any(dim=1).all()
            env.sim.episode_length_buf[0] = env.sim.max_episode_length - 1
            run.collect(1)
            slot = (run.replay.clock - 1) % run.replay.capacity
            assert run.replay.done[slot, 0] and not run.replay.terminated[slot, 0]
            assert torch.isfinite(run.replay.rewards[slot]).all()
            print("[OK] Both outcome heads updated, timeout retained in replay")
        for before, module in zip(initial, modules):
            after = torch.nn.utils.parameters_to_vector(module.parameters()).detach()
            assert torch.isfinite(after).all() and not torch.equal(before, after)
        seed = run.replay.sample_seeds(16)
        state = seed.state
        action = run.actor(seed.history, env.task.actor_heightmap(state), env.task.actor_mask(state))
        if env.strict_rewards:
            inputs = env.task.model_input(state, action)
            score, stop = run.model.predict_outcome(state, action, inputs, run.model(state, action))
            assert ((stop >= 0) & (stop <= 1)).all()
            grad, = torch.autograd.grad((score - stop).sum(), action)
            assert torch.isfinite(grad).all() and grad.abs().max() > 0
        # Propagate through enough steps for even a three-cycle delay to expire.
        for i in range(4):
            state = run.model(state, action if i == 0 else torch.zeros_like(action))
        grad, = torch.autograd.grad(env.task.body_linear_velocity(state).sum(), action)
        assert torch.isfinite(grad).all() and grad.abs().max() > 0
        run.save(path)
        print("[OK] World model, actor, critic updated. Action to velocity gradient", grad.norm().item())
    finally:
        run.close()
    recovered = runner()
    try:
        recovered.load(path)
        assert recovered.iteration == 2 and recovered.real_steps == run.real_steps
        for name in ("actor", "critic", "model"):
            torch.testing.assert_close(getattr(run, name).state_dict(), getattr(recovered, name).state_dict())
        assert recovered.learner.actor_optimizer.state
        recovered.learn(1)
        assert recovered.iteration == 3 and recovered.learner.actor_updates.item() == 3
        print("[OK] Resume with optimizers and fresh replay")
    finally:
        recovered.close()


def main():
    with TemporaryDirectory() as folder:
        directory = Path(folder)
        for sample in ({"actor_state_dict": {}}, {"format": "supermimic_proof_teacher_v2"},
                       {"format": SPEC.model_id, "spec": {"semantic_id": "old"}, "course": "flat"}):
            path = directory / "foreign.pt"
            torch.save(sample, path)
            try:
                read_checkpoint(path)
            except ValueError:
                continue
            raise AssertionError("Foreign checkpoint accepted")
        for course, strict in (("flat", False), ("rc2027", False), ("rc2027", True)):
            env = Dog78Env(course, 10, 42, strict_rewards=strict)
            try:
                check_transitions(env)
                check_learning(env, directory)
            finally:
                env.close()


if __name__ == "__main__":
    main()
