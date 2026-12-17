import math


class WandTipTracker:

    def __init__(
        self,
        wand_length: float = 1.0,
        forward_axis: tuple[float, float, float] = (0.0, 0.0, 1.0),
        quat_order: str = "wxyz",  # Change to "xyzw" if scalar w is last
        min_step_dist: float = 0.015,  # Filters stationary hand tremor
    ):
        self.wand_length = wand_length
        self.forward_axis = forward_axis
        self.quat_order = quat_order
        self.min_step_dist = min_step_dist

        self.q0_inv: tuple[float, float, float, float] | None = None
        self.stroke_3d: list[tuple[float, float, float]] = []
        self.stroke_2d: list[tuple[float, float]] = []

    def _normalize(
        self, raw_q: tuple[float, float, float, float]
    ) -> tuple[float, float, float, float]:
        if self.quat_order == "xyzw":
            x, y, z, w = raw_q
        else:
            w, x, y, z = raw_q

        norm = math.sqrt(w * w + x * x + y * y + z * z)
        if norm == 0:
            return (1.0, 0.0, 0.0, 0.0)
        return (w / norm, x / norm, y / norm, z / norm)

    @staticmethod
    def _conjugate(
        q: tuple[float, float, float, float],
    ) -> tuple[float, float, float, float]:
        w, x, y, z = q
        return (w, -x, -y, -z)

    @staticmethod
    def _multiply(
        q1: tuple[float, float, float, float],
        q2: tuple[float, float, float, float],
    ) -> tuple[float, float, float, float]:
        w1, x1, y1, z1 = q1
        w2, x2, y2, z2 = q2
        return (
            w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2,
            w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2,
            w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
            w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2,
        )

    @staticmethod
    def _rotate_vector(
        q: tuple[float, float, float, float], v: tuple[float, float, float]
    ) -> tuple[float, float, float]:
        w, qx, qy, qz = q
        vx, vy, vz = v
        # t = 2 * cross(q.xyz, v)
        tx = 2.0 * (qy * vz - qz * vy)
        ty = 2.0 * (qz * vx - qx * vz)
        tz = 2.0 * (qx * vy - qy * vx)
        # v' = v + w * t + cross(q.xyz, t)
        return (
            vx + w * tx + (qy * tz - qz * ty),
            vy + w * ty + (qz * tx - qx * tz),
            vz + w * tz + (qx * ty - qy * tx),
        )

    def start_gesture(self, current_raw_q: tuple[float, float, float, float]):
        """Call when button is pressed or motion begins to zero facing direction."""
        q0 = self._normalize(current_raw_q)
        self.q0_inv = self._conjugate(q0)
        self.stroke_3d.clear()
        self.stroke_2d.clear()

    def update(
        self, raw_q: tuple[float, float, float, float]
    ) -> tuple[tuple[float, float, float], tuple[float, float]]:
        """Feed each quaternion packet from wandpy; returns (tip_3d, tip_2d)."""
        q = self._normalize(raw_q)
        if self.q0_inv is None:
            self.q0_inv = self._conjugate(q)

        # Relative rotation from starting pose
        q_rel = self._multiply(self.q0_inv, q)

        # 3D tip position
        rx, ry, rz = self._rotate_vector(q_rel, self.forward_axis)
        tip_3d = (
            rx * self.wand_length,
            ry * self.wand_length,
            rz * self.wand_length,
        )

        # 2D projection for $Q (assuming +z forward, +x right, +y up)
        depth = max(rz, 0.15)
        tip_2d = (rx / depth, ry / depth)

        # Append only if the wand actually moved beyond jitter threshold
        if not self.stroke_3d:
            self.stroke_3d.append(tip_3d)
            self.stroke_2d.append(tip_2d)
        else:
            lx, ly, lz = self.stroke_3d[-1]
            dist = math.sqrt(
                (tip_3d[0] - lx) ** 2 + (tip_3d[1] - ly) ** 2 + (tip_3d[2] - lz) ** 2
            )
            if dist >= self.min_step_dist:
                self.stroke_3d.append(tip_3d)
                self.stroke_2d.append(tip_2d)

        return tip_3d, tip_2d
