"""R7: pixel -> base_link. Pure Python, no ROS.
Numbers from the Unity Inspector (2026-12-05), see docs/localization_method.md.
Run `python3 localization.py` for the self-test."""
import math

W, H = 640, 480
FOV_V = math.radians(48.0)           # vertical FOV, Physical Camera off
PITCH = math.radians(50.0)           # camera pitched down
CAM = (0.0, 0.75, -1.1)              # camera position, Unity world (= base_link origin frame)
BELT_TOP_Z = 0.15
CUBE_SIZE = 0.06
H_PLANE = BELT_TOP_Z + CUBE_SIZE / 2  # 0.18: cube centre height (decision: plane at cube centre)
FY = (H / 2) / math.tan(FOV_V / 2)    # fx = fy = 539.0 px


def pix_to_base(u, v, h=H_PLANE):
    """Pixel centroid -> (X, Y, Z) in base_link, ray cut with the plane at height h."""
    a = (u - W / 2) / FY
    b = (v - H / 2) / FY
    dy = -math.sin(PITCH) - math.cos(PITCH) * b      # Unity world ray direction
    dz = math.cos(PITCH) - math.sin(PITCH) * b
    t = (h - CAM[1]) / dy
    unity_x = CAM[0] + t * a
    unity_z = CAM[2] + t * dz
    return unity_z, -unity_x, h                       # ROS X = Unity z, ROS Y = -Unity x


class StableCentroid:
    """True once the last `frames` centroids all lie within `tol_px` of the first of them
    (belt stopped, cube at rest). A moving belt at 0.3 m/s shifts the centroid about 14 px/frame at 15 Hz."""

    def __init__(self, frames=5, tol_px=2.0):
        self.frames, self.tol, self.hist = frames, tol_px, []

    def update(self, u, v):
        self.hist = (self.hist + [(u, v)])[-self.frames:]
        u0, v0 = self.hist[0]
        return len(self.hist) == self.frames and all(math.hypot(a - u0, b - v0) <= self.tol for a, b in self.hist)

    def reset(self):
        self.hist = []


def _selftest():
    def to_pix(X, Y, h=H_PLANE):                       # inverse, test only
        d = (-Y - CAM[0], h - CAM[1], X - CAM[2])
        fwd = (0, -math.sin(PITCH), math.cos(PITCH))
        down = (0, -math.cos(PITCH), -math.sin(PITCH))
        zc = sum(d[i] * fwd[i] for i in range(3))
        yc = sum(d[i] * down[i] for i in range(3))
        return W / 2 + FY * d[0] / zc, H / 2 + FY * yc / zc

    for X, Y in [(-0.6, 0), (-0.7, 0.12), (-0.5, -0.12), (-0.55, 0.06)]:
        x, y, z = pix_to_base(*to_pix(X, Y))
        assert abs(x - X) < 1e-9 and abs(y - Y) < 1e-9 and z == H_PLANE, (X, Y, x, y)
    u, v = to_pix(-0.6, 0.0)
    assert abs(v - 228.2) < 0.1                         # station is not at the image centre row
    s = StableCentroid()
    assert not any(s.update(100 + 14 * i, 200) for i in range(10))   # sliding cube
    s.reset()
    assert [s.update(100.0 + 0.5 * (i % 2), 200) for i in range(6)][-1]  # resting, small jitter
    print("self-test ok; FY=%.1f px, station row=%.1f" % (FY, v))


if __name__ == "__main__":
    _selftest()