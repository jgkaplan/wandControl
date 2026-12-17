import asyncio
from wandpy import Wand, Color, ButtonEvent
from enum import Enum, auto
from messages import (
    WandBatteryChanged,
    WandButtonPushed,
    WandButtonReleased,
    WandStatusChanged,
    WandQuaternionData,
)

# class WandMessage(Enum):
#     Battery = auto()
#     Button_Pushed = auto()
#     Button_Released = auto()
#     Quaternion = auto()
#     Status = auto()


class WandSystem:
    def __init__(self):
        self.wand = Wand(imu_streaming=False)

    async def set_wand_color(self, color):
        if self.wand.is_connected:
            await self.wand.set_led(Color(*color))

    async def vibrate(self, duration_ms=None):
        if self.wand.is_connected:
            await self.wand.vibrate(duration_ms=duration_ms)

    async def close(self):
        # if self.loop_task is not None:
        #     self.loop_task.cancel()
        #     try:
        #         await self.loop_task
        #     except asyncio.CancelledError:
        #         pass
        #     self.loop_task = None
        await self.wand.disconnect()

    async def enable_tracking(self):
        if self.wand.is_connected:
            await self.wand.start_imu()

    async def disable_tracking(self):
        if self.wand.is_connected:
            await self.wand.stop_imu()

    # def start_wand_loop(self):
    #     self.loop_task = asyncio.create_task(self.wand_loop())

    async def wand_loop(self):
        while True:
            try:
                # await wand.set_led(Color.TEAL)
                # await wand.vibrate()
                yield WandStatusChanged("Scanning")
                devices = await self.wand.scan(5.0)
                if not devices:
                    continue

                success = await self.wand.connect(devices[0])
                if success:
                    yield WandStatusChanged("Connected")

                msg_queue = asyncio.Queue()

                async def on_button(event, state):
                    if event == ButtonEvent.PRESSED:
                        await msg_queue.put(WandButtonPushed())
                        # yield WandMessage.Button_Pushed
                        # await wand.set_led(Color.GREEN)
                        # await wand.start_imu()
                    elif event == ButtonEvent.RELEASED:
                        await msg_queue.put(WandButtonReleased())
                        # yield WandMessage.Button_Released
                        # await wand.set_led(Color.TEAL)
                        # await wand.stop_imu()

                # async def on_fused_data(fused):
                #     pass

                async def on_battery(bat: int):
                    await msg_queue.put(WandBatteryChanged(bat))

                async def on_quat(q):
                    await msg_queue.put(WandQuaternionData(q.xyzw))

                async def on_disconnect():
                    await msg_queue.put(WandStatusChanged("Disconnected"))

                self.wand.on_button_event = on_button
                self.wand.on_imu_quaternions = on_quat  # lambda q: print(f"yaw={q.yaw:7.1f}  pitch={q.pitch:6.1f}  roll={q.roll:7.1f}")
                # wand.on_imu_fused = on_fused_data
                self.wand.on_battery = on_battery
                self.wand.on_disconnect = on_disconnect
                while self.wand.is_connected:
                    yield await msg_queue.get()
            except ConnectionError:
                # print("Couldn't find wand. Trying again.")
                yield WandStatusChanged("Disconnected")


"""
async def main():

    # print(living_room_light.supports_lan)
    # print(devices)
    # return
    # client.power(living_room_light, on=True)

    while True:
        try:
            async with Wand(
                imu_streaming=False
            ) as wand:  # Connects to the nearest wand of any type
                if wand.wand_type is None:
                    print("Wand type is None. Exiting")
                    return
                print(
                    f"Connected to a {wand.wand_type.value} wand, battery {wand.state.battery}%"
                )
                await wand.set_led(Color.TEAL)
                await wand.vibrate()

                should_start_gesture = False
                gesture_started = False

                async def on_button(event, state):
                    nonlocal gesture_started, should_start_gesture
                    if event == ButtonEvent.PRESSED:
                        await wand.set_led(Color.GREEN)
                        # await wand.reset_quaternions()
                        await wand.start_imu()
                        gesture_started = False
                        should_start_gesture = True
                    elif event == ButtonEvent.RELEASED:
                        await wand.set_led(Color.TEAL)
                        await wand.stop_imu()
                        gesture_started = False
                        should_start_gesture = False
                        name = input(
                            "Enter an event name to add, or leave blank to cancel:"
                        )
                        if name:
                            recognizer.add_template(name, wtt.stroke_3d)
                            print(f"Added {name}")
                        else:
                            guess, distance = recognizer.recognize(wtt.stroke_3d)
                            print(
                                f"Guess: {guess}\tDistance (lower is better):{distance}"
                            )

                async def on_fused_data(fused):
                    pass

                async def on_battery(bat: int):
                    print(f"Battery: {bat}")

                async def on_quat(q):
                    nonlocal should_start_gesture, gesture_started
                    if should_start_gesture:
                        if not gesture_started:
                            gesture_started = True
                            wtt.start_gesture(q.xyzw)
                        else:
                            wtt.update(q.xyzw)

                wand.on_button_event = on_button
                wand.on_imu_quaternions = on_quat  # lambda q: print(f"yaw={q.yaw:7.1f}  pitch={q.pitch:6.1f}  roll={q.roll:7.1f}")
                wand.on_imu_fused = on_fused_data
                wand.on_battery = on_battery
                while wand.is_connected:
                    await asyncio.sleep(30)  # Play with the wand for 30 seconds
        except ConnectionError:
            print("Couldn't find wand. Trying again.")
"""
