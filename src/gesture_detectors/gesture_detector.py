from abc import ABC, abstractmethod


class GestureDetector(ABC):
    @abstractmethod
    def detect_gesture(
        self, xyz_points: list[tuple[float, float, float]]
    ) -> str | None:
        pass

    @abstractmethod
    def import_gestures(self, gestures):
        pass

    @abstractmethod
    def add_gesture(self, name, gesture):
        pass

    @abstractmethod
    def export_gestures(self) -> str:
        pass

    @abstractmethod
    def clear_all_gestures(self):
        pass
