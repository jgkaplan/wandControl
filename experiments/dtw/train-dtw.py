import asyncio
from wandpy import Wand, Color, ButtonEvent
from gemini_dtw import GestureRecognizer3D
from gemini_wandtiptracker import WandTipTracker


recognizer = GestureRecognizer3D()
async def wand_loop():
    wtt = WandTipTracker(quat_order="xyzw")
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

async def input_loop():
    wants = input("")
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


if __name__ == "__main__":
    asyncio.run(main())
