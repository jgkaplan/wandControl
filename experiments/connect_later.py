from asyncio.tasks import Task
import math
import asyncio
from wandpy import Wand, Color, ButtonEvent

def remap(value, old_min, old_max, new_min, new_max):
    return (value-old_min)/(old_max-old_min) * (new_max-new_min) + new_min

class TemporaryTracker:
    wand: Wand
    sleep_time: float
    handle: Task | None = None

    def __init__(self, wand: Wand, sleep_time: float = 5):
        self.wand = wand
        self.sleep_time = sleep_time

    async def trigger_tracking(self):
        if self.handle is not None:
            self.handle.cancel()
        if not self.wand.imu_streaming:
            await self.wand.start_imu()
        self.handle = asyncio.create_task(self._stop_tracking())
            
    async def _stop_tracking(self):
        await asyncio.sleep(self.sleep_time)
        await self.wand.stop_imu()
        await self.wand.set_led(Color.TEAL)

    async def __aenter__(self) -> "TemporaryTracker":
        return self
    
    async def __aexit__(self, *exc_info) -> None:
        if self.handle is not None:
            self.handle.cancel()
        await self._stop_tracking()


async def main():
    # print(living_room_light.supports_lan)
    # print(devices)
    # return
    # client.power(living_room_light, on=True)
    while True:
        try:
            async with Wand(imu_streaming=False) as wand:  # Connects to the nearest wand of any type
                async with TemporaryTracker(wand) as tracker:
                    if wand.wand_type is None:
                        print("Wand type is None. Exiting")
                        return
                    print(f"Connected to a {wand.wand_type.value} wand, battery {wand.state.battery}%")
                    await wand.set_led(Color.TEAL)
                    await wand.vibrate()

                    async def on_button(event, state):
                        if event == ButtonEvent.PRESSED:
                            await wand.set_led(Color.GREEN)
                            await tracker.trigger_tracking()
                            
                        elif event == ButtonEvent.RELEASED:
                            pass
                            

                    wand.on_button_event = on_button
                    wand.on_imu_quaternions = lambda q: print(f"yaw={q.yaw:7.1f}  pitch={q.pitch:6.1f}  roll={q.roll:7.1f}")
                    
                    while wand.is_connected:
                        await asyncio.sleep(30)  # Play with the wand for 30 seconds
        except ConnectionError:
            print("Couldn't find wand. Trying again.")


if __name__ == "__main__":
    asyncio.run(main())
