from smart_home_systems.govee_lan_control.govee_lan_device import GoveeLanDevice


class GoveeControl:

    def __init__(self):
        self.living_room_light = GoveeLanDevice()
        self.status = (
            "Connected" if self.living_room_light.isInitialized else "Disconnected"
        )

    def _debug_print_device(self):
        print(
            f"Discovered Govee LED device: {self.living_room_light.name} at IP: {self.living_room_light.ip} with MAC: {self.living_room_light.mac}"
        )

    # Turns on the lights
    def lights_on(self):
        self.living_room_light.on()

    # Turns off the lights
    def lights_off(self):
        self.living_room_light.off()

    # Sets the color of the lights. r,g,b in range [0,255]
    def set_color(self, r: int, g: int, b: int):
        self.living_room_light.color((r, g, b), 0)

    # Sets the brightness of the lights, from 0 - 100
    def set_brightness(self, brightness: int):
        self.living_room_light.brightness(brightness)

    # Sets the temperature of the lights, from 2700-9000
    def set_temperature(self, temperature: int = 7200):
        self.living_room_light.color((255, 255, 255), temperature)

    """
    r = int(remap(q.yaw, -180.0, 180.0, 0.0, 255.0))
                g = int(remap(q.pitch, -180.0, 180.0, 0.0, 255.0))
                b = int(remap(q.roll, -180.0, 180.0, 0.0, 255.0))
                # client.set_color(living_room_light, (r,g,b))
                living_room_light.color([r,g,b], 0)
                """
