from textual.message import Message


class WandBatteryChanged(Message):
    def __init__(self, battery: int) -> None:
        self.battery = battery
        super().__init__()


class WandStatusChanged(Message):
    def __init__(self, status: str) -> None:
        self.status = status
        super().__init__()


class WandButtonPushed(Message):
    pass


class WandButtonReleased(Message):
    pass


class WandQuaternionData(Message):
    def __init__(self, quat):
        self.quat = quat
        super().__init__()


class LightsOnCommand(Message):
    pass


class LightsOffCommand(Message):
    pass


class LightColorCommand(Message):
    def __init__(self, color: tuple[int, int, int]) -> None:
        self.color = color
        super().__init__()


class LightTemperatureCommand(Message):
    def __init__(self, temperature: int) -> None:
        self.temperature = temperature
        super().__init__()


class GestureRecognizedMessage(Message):
    def __init__(self, gesture: str):
        self.gesture = gesture
        super().__init__()
