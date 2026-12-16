"""Offline geometric reference only. No device connection or motor commands.
Units mm and degrees. Origin at base underside, forward -Y, up +Z.
Supply measured, synchronized joint angles and calibrated optical origin.
"""

from math import radians, sin, cos, isclose


def point_mm(
    range_mm, yaw_deg, pitch_deg, *, origin_mm, axis_height_mm=74.0, bias_mm=0.0
):
    """Rotate a corrected range from the sensor frame into the base frame."""
    if not range_mm > 0:
        raise ValueError("Invalid return")
    if not (-180 <= yaw_deg <= 180 and -35 <= pitch_deg <= 35):
        raise ValueError("Outside the MK4 study limits")
    yaw, pitch = radians(yaw_deg), radians(pitch_deg)
    x, y, z = origin_mm
    y -= range_mm - bias_mm
    # The cradle tilts about its local X axis before the deck rotates about Z.
    tilted_y = y * cos(pitch) + z * sin(pitch)
    tilted_z = -y * sin(pitch) + z * cos(pitch)
    return (
        cos(yaw) * x - sin(yaw) * tilted_y,
        sin(yaw) * x + cos(yaw) * tilted_y,
        axis_height_mm + tilted_z,
    )


if __name__ == "__main__":
    for a, e, expected in [
        (0, 0, (0, -1000, 74)),
        (90, 0, (1000, 0, 74)),
        (0, 30, (0, -866.025403784, 574)),
    ]:
        actual = point_mm(1000, a, e, origin_mm=(0, 0, 0))
        assert all(isclose(u, v, abs_tol=1e-6) for u, v in zip(actual, expected))
    print("Three direct-view transform checks passed")
