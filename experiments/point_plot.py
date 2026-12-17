from asyncio.tasks import Task
import math
import asyncio
from wandpy import Wand, Color, ButtonEvent
import matplotlib.pyplot as plt

def remap(value, old_min, old_max, new_min, new_max):
    return (value-old_min)/(old_max-old_min) * (new_max-new_min) + new_min

async def main():
    # print(living_room_light.supports_lan)
    # print(devices)
    # return
    # client.power(living_room_light, on=True)
    with plt.ion():
        fig = plt.figure()
        ax = plt.axes()
        yaws: list[float] = [0]
        pitches: list[float] = [0]
        ax.plot(yaws, pitches)
        plt.show()
        plt.pause(0.001)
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
                            # points.clear()
                            pitches.clear()
                            yaws.clear()
                            ax.clear()
                        elif event == ButtonEvent.RELEASED:
                            await wand.set_led(Color.TEAL)
                            await wand.stop_imu()
                            ax.plot(yaws, pitches)
                            fig.canvas.draw()
                            fig.canvas.flush_events()
                            plt.pause(0.001)

                    async def on_fused_data(fused):
                        pass

                    async def on_quat(q):
                        pitches.append(q.pitch)
                        yaws.append(q.yaw)
                        # points.append((q.pitch, q.yaw))

                    wand.on_button_event = on_button
                    wand.on_imu_quaternions = on_quat # lambda q: print(f"yaw={q.yaw:7.1f}  pitch={q.pitch:6.1f}  roll={q.roll:7.1f}")
                    wand.on_imu_fused = on_fused_data
                    while wand.is_connected:
                        await asyncio.sleep(30)  # Play with the wand for 30 seconds
            except ConnectionError:
                print("Couldn't find wand. Trying again.")


if __name__ == "__main__":
    asyncio.run(main())
