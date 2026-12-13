"""Two synchronous RC2027 collectors feeding a single SuperMimic runner."""
import multiprocessing as mp
import os
import traceback

import torch
from .supermimic import TaskState, EnvStep


def _worker(pipe, gpu, count, seed, options):
    # Spawn starts a fresh interpreter. Bind before importing the simulator.
    os.environ["CUDA_VISIBLE_DEVICES"] = gpu
    env = None
    try:
        from .env78 import Dog78Env
        env = Dog78Env("rc2027", count, seed, **options)
        print(f"[worker] gpu={gpu} seed={seed} envs={count}", flush=True)
        pipe.send(("ready", str(torch.cuda.get_device_properties(0).uuid)))
        with torch.no_grad():
            while True:
                cmd, payload = pipe.recv()
                if cmd == "close":
                    break
                if cmd == "reset":
                    state = env.reset()
                    pipe.send(("reset", (state.data.cpu().numpy(), state.widths)))
                    continue
                if cmd != "step":
                    raise ValueError(cmd)
                step = env.step(torch.as_tensor(payload, device=env.device))
                data = (step.final_state.data, step.next_state.data, step.reward,
                        step.terminated, step.truncated, step.context_version,
                        env.goal_fraction, env.contact_fraction)
                pipe.send(("step", tuple(x.cpu().numpy() for x in data)))
    except EOFError:
        pass
    except Exception:
        pipe.send(("error", traceback.format_exc()))
    finally:
        pipe.close()
        if env is not None:
            env.close()


class JointRC:
    course = "rc2027"
    device = "cuda:0"

    def __init__(self, course, num_envs, seed, *, strict_rewards=False, guided=False, level=None):
        from .env78 import Dog78Env
        devices = os.environ.get("CUDA_VISIBLE_DEVICES", "").split(",")
        if course != self.course or num_envs < 2 or num_envs % 2:
            raise ValueError("Joint RC2027 training requires an even total environment count")
        if len(devices) != 2 or torch.cuda.device_count() != 2:
            raise ValueError("Expose exactly two distinct GPUs with CUDA_VISIBLE_DEVICES")
        self.num_envs = num_envs
        self.half = num_envs // 2
        ctx = mp.get_context("spawn")
        self.pipe, child = ctx.Pipe()
        self.strict_rewards = strict_rewards
        options = dict(strict_rewards=strict_rewards, guided=guided, level=level)
        self.proc = ctx.Process(target=_worker, args=(child, devices[1], self.half, seed + 1, options),
                                daemon=True)
        self.proc.start()
        child.close()
        self.local = None
        try:
            self.local = Dog78Env(course, self.half, seed, **options)
            self.task = self.local.task
            ids = [str(torch.cuda.get_device_properties(0).uuid), self._receive("ready")]
            if ids[0] == ids[1]:
                raise RuntimeError("The collectors must run on separate devices")
            self.assignment = dict(gpus=devices, uuids=ids, seeds=[seed, seed + 1],
                                   envs_per_gpu=self.half, learner=devices[0])
            print("[joint]", self.assignment, flush=True)
        except BaseException:
            self.close()
            raise

    def _receive(self, expected):
        if not self.pipe.poll(360):
            raise TimeoutError(f"Timed out waiting for {expected} on the second GPU")
        kind, data = self.pipe.recv()
        if kind != expected:
            raise RuntimeError(f"Second GPU returned {kind} instead of {expected}\n{data}")
        return data

    def _merge(self, local, remote):
        other = torch.as_tensor(remote, device=self.device)
        if other.shape != local.shape or other.dtype != local.dtype:
            raise RuntimeError("Collector shapes or types differ")
        return torch.cat((local, other), 0)

    def reset(self):
        self.pipe.send(("reset", None))
        left = self.local.reset()
        right, widths = self._receive("reset")
        if widths != left.widths:
            raise RuntimeError("Collector state layouts differ")
        return TaskState.from_flat(self._merge(left.data, right), widths)

    def step(self, action):
        self.pipe.send(("step", action[self.half:].detach().cpu().numpy()))
        step = self.local.step(action[:self.half])
        final, following, reward, terminated, truncated, version, goal, contact = self._receive("step")
        self.goal_fraction = (self.local.goal_fraction + float(goal)) / 2
        self.contact_fraction = (self.local.contact_fraction + float(contact)) / 2
        return EnvStep(
            TaskState.from_flat(self._merge(step.final_state.data, final), step.final_state.widths),
            TaskState.from_flat(self._merge(step.next_state.data, following), step.next_state.widths),
            self._merge(step.reward, reward), self._merge(step.terminated, terminated),
            self._merge(step.truncated, truncated), self._merge(step.context_version, version))

    def close(self):
        try:
            self.pipe.send(("close", None))
        except (BrokenPipeError, OSError):
            pass
        self.pipe.close()
        self.proc.join(10)
        if self.proc.is_alive():
            self.proc.terminate()
            self.proc.join(5)
        if self.proc.is_alive():
            self.proc.kill()
            self.proc.join()
        if self.local is not None:
            self.local.close()
