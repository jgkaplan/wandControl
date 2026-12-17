import asyncio
from wandpy import Wand, Color, ButtonEvent

async def main():
    async with Wand() as wand:  # Connects to the nearest wand of any type
        print(f"Connected to a {wand.wand_type.value} wand, battery {wand.state.battery}%")
        await wand.set_led(Color.TEAL)
        await wand.vibrate()

        async def on_button(event, state):
            if event == ButtonEvent.PRESSED:
                await wand.set_led(Color.GREEN)
            elif event == ButtonEvent.RELEASED:
                await wand.set_led(Color.TEAL)

        wand.on_button_event = on_button
        wand.on_imu_quaternions = lambda q: print(f"yaw={q.yaw:7.1f}  pitch={q.pitch:6.1f}  roll={q.roll:7.1f}")

        await asyncio.sleep(30)  # Play with the wand for 30 seconds

asyncio.run(main())
