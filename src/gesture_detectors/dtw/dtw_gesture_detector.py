from gesture_detectors.gesture_detector import GestureDetector
import math
import json


class DTWGestureDetector(GestureDetector):
    def __init__(
        self,
        resample_points: int = 32,
        min_gesture_span: float = 0.15,  # Rejects tiny wrist twitches
        max_distance_threshold: float = 0.35,  # Tune based on your templates
    ):
        self.resample_points = resample_points
        self.min_gesture_span = min_gesture_span
        self.max_distance_threshold = max_distance_threshold
        self.templates: dict[str, list[list[tuple[float, float, float]]]] = {}

    def detect_gesture(
        self, xyz_points: list[tuple[float, float, float]]
    ) -> str | None:
        candidate = self._preprocess(xyz_points)
        if candidate is None or not self.templates:
            return None

        best_name = None
        best_dist = float("inf")

        for name, examples in self.templates.items():
            for template in examples:
                dist = self._dtw_distance(candidate, template)
                if dist < best_dist:
                    best_dist = dist
                    best_name = name

        if best_dist > self.max_distance_threshold:
            return None

        return best_name

    def import_gestures(self, gestures):
        self.templates = gestures

    def add_gesture(self, name: str, gesture: list[tuple[float, float, float]]):
        processed = self._preprocess(gesture)
        if processed is None:
            return False
        self.templates.setdefault(name, []).append(processed)
        return True

    def export_gestures(self) -> str:
        return json.dumps(self.templates)

    def clear_all_gestures(self):
        pass

    def _preprocess(
        self, points: list[tuple[float, float, float]]
    ) -> list[tuple[float, float, float]] | None:
        if len(points) < 4:
            return None

        # 1. Check bounding-box span to filter out stationary jitter
        xs, ys, zs = zip(*points)
        span = max(max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs))
        if span < self.min_gesture_span:
            return None

        # 2. Resample to N equidistant points along the 3D path
        seg_lengths = [
            math.dist(points[i], points[i + 1]) for i in range(len(points) - 1)
        ]
        total_len = sum(seg_lengths)
        if total_len == 0:
            return None

        step = total_len / (self.resample_points - 1)
        resampled = [points[0]]
        dist_accum = 0.0
        i = 0

        while i < len(seg_lengths) and len(resampled) < self.resample_points - 1:
            seg_len = seg_lengths[i]
            if dist_accum + seg_len >= step:
                t = (step - dist_accum) / seg_len
                p1, p2 = points[i], points[i + 1]
                interp = (
                    p1[0] + t * (p2[0] - p1[0]),
                    p1[1] + t * (p2[1] - p1[1]),
                    p1[2] + t * (p2[2] - p1[2]),
                )
                resampled.append(interp)
                # Continue from the interpolated point on the same segment
                points = [interp] + list(points[i + 1 :])
                seg_lengths = [seg_len * (1.0 - t)] + seg_lengths[i + 1 :]
                i = 0
                dist_accum = 0.0
            else:
                dist_accum += seg_len
                i += 1

        resampled.append(points[-1])

        # 3. Center at centroid and scale uniformly by max span
        cx = sum(p[0] for p in resampled) / len(resampled)
        cy = sum(p[1] for p in resampled) / len(resampled)
        cz = sum(p[2] for p in resampled) / len(resampled)

        return [
            ((p[0] - cx) / span, (p[1] - cy) / span, (p[2] - cz) / span)
            for p in resampled
        ]

    @staticmethod
    def _dtw_distance(
        seq_a: list[tuple[float, float, float]],
        seq_b: list[tuple[float, float, float]],
    ) -> float:
        n, m = len(seq_a), len(seq_b)
        dtw = [[float("inf")] * (m + 1) for _ in range(n + 1)]
        dtw[0][0] = 0.0

        for i in range(1, n + 1):
            for j in range(1, m + 1):
                cost = math.dist(seq_a[i - 1], seq_b[j - 1])
                dtw[i][j] = cost + min(dtw[i - 1][j], dtw[i][j - 1], dtw[i - 1][j - 1])

        return dtw[n][m] / (n + m)
