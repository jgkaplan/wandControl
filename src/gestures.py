from textual.message import Message
from collections.abc import AsyncGenerator
from abc import ABC, abstractmethod
from utils import hsv01_to_rgb255
from messages import (
    LightsOnCommand,
    LightsOffCommand,
    LightColorCommand,
    LightTemperatureCommand,
)


class Gesture(ABC):
    NAME: str

    @abstractmethod
    def trigger(self) -> AsyncGenerator[Message]:
        pass


class GestureV(Gesture):
    NAME = "V"

    async def trigger(self):
        yield LightsOnCommand()


class GestureCarat(Gesture):
    NAME = "^"

    async def trigger(self):
        yield LightsOffCommand()


class GestureLightning(Gesture):
    NAME = "Lightning"

    async def trigger(self):
        yield LightTemperatureCommand(2700)


COLOR_STEPS = 10


class GestureCircle(Gesture):
    NAME = "Circle"

    colors = [
        hsv01_to_rgb255(float(h) / COLOR_STEPS, 1, 1) for h in range(0, COLOR_STEPS)
    ]
    index = 0

    async def trigger(self):
        yield LightColorCommand(self.colors[self.index])
        self.index = (self.index + 1) % len(self.colors)


gesture_dict: dict[str, Gesture] = {
    g.NAME: g for g in (GestureV(), GestureCarat(), GestureCircle(), GestureLightning())
}
