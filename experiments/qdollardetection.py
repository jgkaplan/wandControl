from collections import deque
from asyncio.tasks import Task
import math
import asyncio
from wandpy import Wand, Color, ButtonEvent
from qdollar.recognizer import Gesture, Recognizer, Point

pattern1 = [
    Point(-1,1),
    Point(1,-1),
    Point(-1,-1),
    Point(1,1)
]

pattern2 = [
    Point(-1,1),
    Point(1,1),
    Point(1,-1),
    Point(-1,-1),
    Point(-1,1)
]

pattern3 = [
    Point(-1,1),
    Point(0,-1),
    Point(1,1)
]

templates = [
    Gesture('Xish',pattern1),
    Gesture('Square',pattern2),
    Gesture('V',pattern3)
]

async def main():
    # print(living_room_light.supports_lan)
    # print(devices)
    # return
    # client.power(living_room_light, on=True)
    points : deque[Point] = deque()
    while True:
        try:
            async with Wand(imu_streaming=False) as wand:  # Connects to the nearest wand of any type
                if wand.wand_type is None:
                    print("Wand type is None. Exiting")
                    return
                print(f"Connected to a {wand.wand_type.value} wand, battery {wand.state.battery}%")
                await wand.set_led(Color.TEAL)
                await wand.vibrate()

                async def on_button(event, state):
                    if event == ButtonEvent.PRESSED:
                        await wand.set_led(Color.GREEN)
                        await wand.reset_quaternions()
                        await wand.start_imu()
                        points.clear()
                    elif event == ButtonEvent.RELEASED:
                        await wand.set_led(Color.TEAL)
                        await wand.stop_imu()
                        test_gesture = Gesture("Test", points)
                        res = Recognizer().classify(test_gesture, templates)
                        print(res)
                        print(res[0])
                        print(res[0].name)

                async def on_fused_data(fused):
                    pass

                async def on_battery(bat: int):
                    print(f"Battery: {bat}")

                async def on_quat(q):
                    points.append(Point(-q.yaw, q.pitch))
                    # points.append((q.pitch, q.yaw))

                wand.on_button_event = on_button
                wand.on_imu_quaternions = on_quat # lambda q: print(f"yaw={q.yaw:7.1f}  pitch={q.pitch:6.1f}  roll={q.roll:7.1f}")
                wand.on_imu_fused = on_fused_data
                wand.on_battery = on_battery
                while wand.is_connected:
                    await asyncio.sleep(30)  # Play with the wand for 30 seconds
        except ConnectionError:
            print("Couldn't find wand. Trying again.")


if __name__ == "__main__":
    asyncio.run(main())
