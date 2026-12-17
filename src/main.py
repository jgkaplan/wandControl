import json
from textual.widgets.option_list import Option
from textual.screen import ModalScreen
from gestures import gesture_dict
from gesture_detectors.gemini_wandtiptracker import WandTipTracker
from smart_home_systems.govee_control import GoveeControl
from textual import on
from messages import (
    WandBatteryChanged,
    WandStatusChanged,
    WandButtonPushed,
    WandButtonReleased,
    WandQuaternionData,
    GestureRecognizedMessage,
    LightsOnCommand,
    LightsOffCommand,
    LightColorCommand,
    LightTemperatureCommand,
)
from wand_system import WandSystem
from gesture_detectors.dtw.dtw_gesture_detector import DTWGestureDetector
from gesture_detectors.gesture_detector import GestureDetector
from textual.app import App, ComposeResult
from textual.widgets import (
    Label,
    Header,
    Footer,
    Digits,
    Placeholder,
    Input,
    OptionList,
)
from textual.containers import HorizontalGroup, VerticalGroup
from textual.reactive import reactive
from enum import Enum

SAVE_FILE_NAME = "saved_gestures.json"


class Mode(Enum):
    Training = "Training"
    Recognizing = "Recognizing"


class WandGestureMode(Enum):
    NotTracking = "NotTracking"
    AboutToTrack = "AboutToTrack"
    Tracking = "Tracking"
    Continuous = "Continuous"


class BatteryDisplay(Label):
    # TODO: make this actually accurate

    battery = reactive(0.0)

    def on_mount(self):
        self.battery = 0

    @on(WandBatteryChanged)
    def _on_wand_battery_changed(self, msg: WandBatteryChanged):
        self.battery = msg.battery

    def watch_battery(self):
        self.update(f"Battery: {self.battery}")


class WandStatus(VerticalGroup):
    wand_status = reactive("Unknown", recompose=True)
    # def __init__(self, wandSystem: WandSystem):
    #     super().__init__()
    #     self.wand_system = wandSystem
    # get_event_bus().subscribe(WandBatteryChangedEvent, self._on_wand_battery_change)

    @on(WandStatusChanged)
    def _on_wand_status_changed(self, msg: WandStatusChanged):
        self.wand_status = msg.status

    def compose(self) -> ComposeResult:
        yield Label(f"Wand Status: {self.wand_status}")
        yield BatteryDisplay()


class GoveeStatus(HorizontalGroup):
    status = reactive("Unknown", recompose=True)

    def __init__(self, status):
        super().__init__()
        self.status = status

    def compose(self) -> ComposeResult:
        yield Label(f"Govee Lights: {self.status}")


class GestureDisplay(HorizontalGroup):
    gestureText = reactive("", recompose=True)

    @on(GestureRecognizedMessage)
    def _on_gesture_recognized(self, msg: GestureRecognizedMessage):
        self.gestureText = msg.gesture

    def compose(self) -> ComposeResult:
        yield Label(f"Gesture: {self.gestureText}")


class GestureTrainingModal(ModalScreen[str]):

    def compose(self) -> ComposeResult:
        yield Label("Enter name for this gesture, or leave blank to cancel")
        yield OptionList(*gesture_dict.keys())

    @on(OptionList.OptionSelected)
    def _on_input_submitted(self, msg: OptionList.OptionSelected):
        self.dismiss(str(msg.option.prompt))


class WandControlApp(App):

    BINDINGS = [
        ("r", "enter_recognize_mode", "Enter recognize mode"),
        ("t", "enter_training_mode", "Enter training mode"),
        ("q", "do_quit", "Quit"),
    ]

    TITLE = "Recognize Mode"

    wand_color_recognize_mode = (255, 0, 255)
    wand_color_training_mode = (255, 255, 0)
    wand_color_pressed = (0, 255, 0)

    def __init__(
        self,
        gestureDetector: GestureDetector,
        wandSystem: WandSystem,
        goveeSystem: GoveeControl,
    ):
        super().__init__()
        self.gesture_detector = gestureDetector
        self.wand_system = wandSystem
        self.govee_system = goveeSystem
        self.mode = Mode.Recognizing
        self.gesture_mode = WandGestureMode.NotTracking
        self.wand_tip_tracker = WandTipTracker(quat_order="xyzw")
        # self.wand_system.connect()

    def compose(self) -> ComposeResult:
        yield Header()
        yield WandStatus()
        yield GestureDisplay()
        yield GoveeStatus(self.govee_system.status)
        yield Footer()

    async def wand_runner(self):
        async for message in self.wand_system.wand_loop():
            match message:
                case WandBatteryChanged():
                    self.query_one(BatteryDisplay).post_message(message)
                case WandButtonPushed():
                    self.post_message(message)
                    # await self.wand_system.enable_tracking()
                case WandButtonReleased():
                    self.post_message(message)
                    # await self.wand_system.disable_tracking()
                case WandStatusChanged():
                    self.query_one(WandStatus).post_message(message)
                case WandQuaternionData():
                    self.query_one(WandStatus).post_message(message)

    def on_mount(self) -> None:
        self.run_worker(self.wand_runner(), exclusive=True)

    def action_do_quit(self) -> None:
        self.exit()

    async def action_enter_recognize_mode(self):
        self.title = "Recognize Mode"
        self.mode = Mode.Recognizing
        await self.wand_system.set_wand_color(self.wand_color_recognize_mode)

    async def action_enter_training_mode(self):
        self.title = "Training Mode"
        self.mode = Mode.Training
        await self.wand_system.set_wand_color(self.wand_color_training_mode)

    async def reset_wand_color(self):
        match self.mode:
            case Mode.Recognizing:
                await self.wand_system.set_wand_color(self.wand_color_recognize_mode)
            case Mode.Training:
                await self.wand_system.set_wand_color(self.wand_color_training_mode)

    @on(WandButtonPushed)
    async def _on_wand_button_pushed(self, msg: WandButtonPushed):
        self.gesture_mode = WandGestureMode.AboutToTrack
        await self.wand_system.set_wand_color(self.wand_color_pressed)
        await self.wand_system.enable_tracking()

    @on(WandStatusChanged)
    async def _on_wand_status_changed(self, msg: WandStatusChanged):
        if msg.status == "Connected":
            await self.reset_wand_color()

    @on(WandButtonReleased)
    async def _on_wand_button_released(self, msg: WandButtonReleased):
        await self.reset_wand_color()
        await self.wand_system.disable_tracking()
        if (
            self.gesture_mode == WandGestureMode.Tracking
            or self.gesture_mode == WandGestureMode.AboutToTrack
        ):
            self.gesture_mode = WandGestureMode.NotTracking

            match self.mode:
                case Mode.Training:

                    def _on_modal_close(name: str | None):
                        if name:
                            self.gesture_detector.add_gesture(
                                name, self.wand_tip_tracker.stroke_3d
                            )
                            # TODO: save gestures
                            print(self.gesture_detector.export_gestures())
                        with open(SAVE_FILE_NAME, "w") as f:
                            f.write(self.gesture_detector.export_gestures())

                    self.push_screen(GestureTrainingModal(), _on_modal_close)
                case Mode.Recognizing:
                    detected_gesture = self.gesture_detector.detect_gesture(
                        self.wand_tip_tracker.stroke_3d
                    )
                    if detected_gesture:
                        self.query_one(GestureDisplay).post_message(
                            GestureRecognizedMessage(detected_gesture)
                        )

    @on(GestureRecognizedMessage)
    async def _on_gesture_recognized(self, msg: GestureRecognizedMessage):
        g = gesture_dict[msg.gesture]
        async for message in g.trigger():
            self.post_message(message)

    @on(WandQuaternionData)
    async def _on_wand_quaternion_data(self, msg: WandQuaternionData):
        match self.gesture_mode:
            case WandGestureMode.NotTracking:
                pass
            case WandGestureMode.AboutToTrack:
                self.gesture_mode = WandGestureMode.Tracking
                self.wand_tip_tracker.start_gesture(msg.quat)
            case WandGestureMode.Tracking:
                self.wand_tip_tracker.update(msg.quat)
            case WandGestureMode.Continuous:
                pass  # TODO

    @on(LightsOnCommand)
    def _on_lights_on(self, msg: LightsOnCommand):
        self.govee_system.lights_on()

    @on(LightsOffCommand)
    def _on_lights_off(self, msg: LightsOffCommand):
        self.govee_system.lights_off()

    @on(LightColorCommand)
    def _on_lights_color(self, msg: LightColorCommand):
        self.govee_system.set_color(*msg.color)

    @on(LightTemperatureCommand)
    def _on_lights_temperature(self, msg: LightTemperatureCommand):
        self.govee_system.set_temperature(msg.temperature)


if __name__ == "__main__":
    # TODO: load gestures
    gestureDetector = DTWGestureDetector()
    try:
        with open(SAVE_FILE_NAME) as f:
            data = f.read()
            json_data = json.loads(data)
            gestureDetector.import_gestures(json_data)
    except FileNotFoundError:
        pass
    app = WandControlApp(
        gestureDetector=gestureDetector,
        wandSystem=WandSystem(),
        goveeSystem=GoveeControl(),
    )
    app.run()
