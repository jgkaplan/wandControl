import math
import asyncio
from wandpy import Wand, Color, ButtonEvent
from textual.app import App, ComposeResult
from textual.widgets import Label
# from govee_data.govee_device_aliases import living_room_light
# from govee import GoveeClient, Colors

# client = GoveeClient(
#     api_key = "d2f457ef-3567-467b-8664-a4097447b9cb",
#     # api_key = "",
#     prefer_lan=True
# )

from govee_lan_control import GoveeLanDevice
living_room_light = GoveeLanDevice()

# Exit if the device isn't found
if living_room_light.isInitialized == False:
    exit()
# Print the discovered device
print(f"Discovered Govee LED device: {living_room_light.name} at IP: {living_room_light.ip} with MAC: {living_room_light.mac}")

class MyApp(App):
    def compose(self) -> ComposeResult:
        self.yaw = 0
        self.pitch = 0
        self.roll = 0
        self.textInfo = Label(f"yaw={self.yaw:7.1f}  pitch={self.pitch:6.1f}  roll={self.roll:7.1f}")
        yield self.textInfo

    def on_button_pressed(self) -> None:
        self.exit()

def remap(value, old_min, old_max, new_min, new_max):
    return (value-old_min)/(old_max-old_min) * (new_max-new_min) + new_min

async def main():
    # print(living_room_light.supports_lan)
    # print(devices)
    # return
    # client.power(living_room_light, on=True)
    async with Wand() as wand:  # Connects to the nearest wand of any type
        if wand.wand_type is None:
            print("Wand type is None. Exiting")
            return
        print(f"Connected to a {wand.wand_type.value} wand, battery {wand.state.battery}%")
        
        living_room_light.on()

        await wand.set_led(Color.TEAL)
        await wand.vibrate()

        async def on_button(event, state):
            if event == ButtonEvent.PRESSED:
                await wand.set_led(Color.GREEN)
            elif event == ButtonEvent.RELEASED:
                await wand.set_led(Color.TEAL)

        async def on_quaternions(q):
            print(f"yaw={q.yaw:7.1f}  pitch={q.pitch:6.1f}  roll={q.roll:7.1f}")
            r = int(remap(q.yaw, -180.0, 180.0, 0.0, 255.0))
            g = int(remap(q.pitch, -180.0, 180.0, 0.0, 255.0))
            b = int(remap(q.roll, -180.0, 180.0, 0.0, 255.0))
            # client.set_color(living_room_light, (r,g,b))
            living_room_light.color([r,g,b], 0)

        wand.on_button_event = on_button
        # wand.on_imu_quaternions = lambda q: print(f"yaw={q.yaw:7.1f}  pitch={q.pitch:6.1f}  roll={q.roll:7.1f}")
        wand.on_imu_quaternions = on_quaternions
        await asyncio.sleep(30)  # Play with the wand for 30 seconds
    # client.power(living_room_light, on=False)
    living_room_light.off()

if __name__ == "__main__":
    # app = MyApp()
    # app.run(inline=True)
    asyncio.run(main())
