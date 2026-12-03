"""Local ROS 2 observability board for the running 78dog course."""

import argparse
from collections import deque
import gzip
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import json
import math
from pathlib import Path
import threading
import time
from urllib.parse import parse_qs, urlsplit

import numpy as np
from PIL import Image
import rclpy
from nav_msgs.msg import Path as RobotPath
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, qos_profile_sensor_data
from sensor_msgs.msg import JointState, PointCloud2
from sensor_msgs_py.point_cloud2 import read_points
from std_msgs.msg import String
from Xlib import X, display, error
from Xlib.ext import composite

ROOT = Path(__file__).resolve().parents[1]
BOARD = ROOT / "web/board"
FILES = {"/": (BOARD / "index.html", "text/html; charset=utf-8"),
         "/board.css": (BOARD / "board.css", "text/css"),
         "/board.js": (BOARD / "board.js", "text/javascript"),
         "/lucide.js": (ROOT / "web/node_modules/lucide/dist/umd/lucide.min.js", "text/javascript")}


class Board(Node):
    def __init__(self):
        super().__init__("rc_board")
        self.lock = threading.Lock()
        self.history = deque(maxlen=240)
        self.sample = {}
        self.status = {}
        self.path = []
        self.grid = None
        self.map_info = {}
        self.map_sequence = 0
        self.last_joint = self.last_status = self.last_map = 0
        self.create_subscription(JointState, "/rc/joint_states", self.on_joints, qos_profile_sensor_data)
        self.create_subscription(String, "/rc/run_status", self.on_status, qos_profile_sensor_data)
        qos = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.create_subscription(RobotPath, "/rc/path", self.on_path, qos)
        self.create_subscription(PointCloud2, "/rc/elevation", self.on_map, qos)

    def on_joints(self, msg):
        if not (len(msg.name) == len(msg.velocity) == len(msg.effort) == 16):
            return
        rpm = [round(v * 30 / math.pi, 2) for v in msg.velocity]
        effort = [round(v, 3) for v in msg.effort]
        stamp = msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9
        with self.lock:
            self.sample = dict(names=msg.name, rpm=rpm, effort=effort)
            self.history.append((stamp, effort, rpm))
            self.last_joint = time.monotonic()

    def on_status(self, msg):
        with self.lock:
            self.status = json.loads(msg.data)
            self.last_status = time.monotonic()

    def on_path(self, msg):
        with self.lock:
            self.path = [[round(p.pose.position.x, 3), round(p.pose.position.y, 3)] for p in msg.poses]

    def on_map(self, msg):
        points = read_points(msg)
        if not {"x", "y", "z", "lidar_hits", "camera_hits"}.issubset(points.dtype.names):
            return
        grid = np.zeros((120, 280), dtype=[("height", "<f4"), ("lidar", "<u4"), ("camera", "<u4")])
        grid["height"] = np.nan
        ix = np.floor((points["x"] + 7) / 0.05).astype(int)
        iy = np.floor((points["y"] + 3) / 0.05).astype(int)
        valid = (ix >= 0) & (ix < 280) & (iy >= 0) & (iy < 120)
        coords = (iy[valid], ix[valid])
        for dest, source in (("height", "z"), ("lidar", "lidar_hits"), ("camera", "camera_hits")):
            grid[dest][coords] = points[source][valid]
        observed = np.isfinite(grid["height"])
        hits = grid["lidar"][observed].astype(np.uint64) + grid["camera"][observed]
        blob = gzip.compress(grid.tobytes(), compresslevel=1, mtime=0)
        with self.lock:
            self.grid = blob
            self.map_sequence += 1
            self.map_info = dict(seq=self.map_sequence, cells=len(hits), sparse=int((hits <= 2).sum()),
                                 lidar=int(grid["lidar"].sum()), camera=int(grid["camera"].sum()))
            self.last_map = time.monotonic()

    def state(self, joint):
        now = time.monotonic()
        with self.lock:
            history = [[round(t - self.history[-1][0], 2), e[joint], v[joint]] for t, e, v in self.history
                       if t >= self.history[-1][0] - 20]
            return dict(status=self.status, motors=self.sample, history=history, map=self.map_info, path=self.path,
                        jointLive=now - self.last_joint < 3, live=now - self.last_status < 3,
                        mapLive=now - self.last_map < 4)


class WindowFrames(threading.Thread):
    """Read each X11 client pixmap, including when another window covers it."""

    def __init__(self, pids):
        super().__init__(daemon=True)
        self.pids = pids
        self.frames = {}
        self.captured = 0
        self.lock = threading.Lock()
        self.requested = 0

    def get(self, name):
        with self.lock:
            self.requested = time.monotonic()
            return self.frames.get(name) if self.requested - self.captured < 2 else None

    def run(self):
        conn = display.Display()
        root = conn.screen().root
        clients = conn.intern_atom("_NET_CLIENT_LIST")
        pid_atom = conn.intern_atom("_NET_WM_PID")
        redirected = set()
        while True:
            if time.monotonic() - self.requested < 4:
                frames = {}
                listing = root.get_full_property(clients, X.AnyPropertyType)
                for xid in listing.value if listing else ():
                    win = conn.create_resource_object("window", xid)
                    try:
                        prop = win.get_full_property(pid_atom, X.AnyPropertyType)
                        name = self.pids.get(int(prop.value[0])) if prop is not None else None
                        if not name or win.get_attributes().map_state != X.IsViewable:
                            continue
                        if xid not in redirected:
                            win.composite_redirect_window(composite.RedirectAutomatic)
                            conn.sync()
                            redirected.add(xid)
                        pix = win.composite_name_window_pixmap()
                        try:
                            geo = pix.get_geometry()
                            if geo.width < 300 or geo.height < 180:
                                continue
                            data = pix.get_image(0, 0, geo.width, geo.height, X.ZPixmap, 0xffffffff)
                            img = Image.frombytes("RGB", (geo.width, geo.height), data.data, "raw", "BGRX")
                            img.thumbnail((1024, 720), Image.Resampling.BILINEAR if hasattr(Image, "Resampling") else Image.BILINEAR)
                            out = BytesIO()
                            img.save(out, "JPEG", quality=78)
                            frames[name] = out.getvalue()
                        finally:
                            pix.free()
                    except error.XError:
                        redirected.discard(xid)
                with self.lock:
                    self.frames = frames
                    self.captured = time.monotonic()
            time.sleep(0.25)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mujoco-pid", required=True, type=int)
    parser.add_argument("--rviz-pid", required=True, type=int)
    parser.add_argument("--port", default=8765, type=int)
    args = parser.parse_args()
    rclpy.init(args=[])
    board = Board()
    frames = WindowFrames({args.mujoco_pid: "mujoco", args.rviz_pid: "rviz"})
    frames.start()
    threading.Thread(target=rclpy.spin, args=(board,), daemon=True).start()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            url = urlsplit(self.path)
            encoding = None
            if url.path in FILES:
                path, mime = FILES[url.path]
                if not path.is_file():
                    self.send_error(404)
                    return
                body = path.read_bytes()
            elif url.path == "/api/state":
                index = parse_qs(url.query).get("joint", ["3"])[0]
                if not index.isdecimal() or len(index) > 2 or int(index) >= 16:
                    self.send_error(400)
                    return
                body = json.dumps(board.state(int(index)), separators=(",", ":")).encode()
                mime = "application/json"
            elif url.path == "/api/grid":
                with board.lock:
                    body = board.grid
                mime, encoding = "application/octet-stream", "gzip"
            elif url.path in ("/frames/mujoco.jpg", "/frames/rviz.jpg"):
                body = frames.get(Path(url.path).stem)
                mime = "image/jpeg"
            else:
                self.send_error(404)
                return
            if body is None:
                self.send_error(503, "Waiting for source")
                return
            self.send_response(200)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store" if url.path not in FILES else "no-cache")
            if encoding:
                self.send_header("Content-Encoding", encoding)
            self.end_headers()
            try:
                self.wfile.write(body)
            except (BrokenPipeError, ConnectionResetError):
                pass

    with ThreadingHTTPServer(("127.0.0.1", args.port), Handler) as server:
        print(f"78dog board: http://127.0.0.1:{args.port}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
