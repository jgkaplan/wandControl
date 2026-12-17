import colorsys


def remap(value, old_min, old_max, new_min, new_max):
    return (value - old_min) / (old_max - old_min) * (new_max - new_min) + new_min


def hsv01_to_rgb255(h: float, s: float, v: float) -> tuple[int, int, int]:
    r, g, b = colorsys.hsv_to_rgb(h, s, v)
    return (
        int(remap(r, 0, 1, 0, 255)),
        int(remap(g, 0, 1, 0, 255)),
        int(remap(b, 0, 1, 0, 255)),
    )
