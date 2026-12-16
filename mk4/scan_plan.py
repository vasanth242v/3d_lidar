"""Generate a geometric scan plan. Samples have no motor timing information."""

import csv
from pathlib import Path
from typing import NamedTuple

from direct_view import point_mm


class Sample(NamedTuple):
    row: int
    sample: int
    signed_yaw_deg: float
    tilt_deg: float
    rear_based_bin: int
    keep_if_valid: int
    nominal_marker_radius_mm: float


def sweep(elevations=(-35, -20, 0, 20, 35), bins=360):
    """Alternate the direction of successive rows, starting at the rear."""
    if bins < 2 or bins % 2:
        raise ValueError("Use an even number of azimuth bins")
    for row, tilt in enumerate(elevations):
        if not -35 <= tilt <= 35:
            raise ValueError("Pitch outside model")
        direction = 1 if row % 2 == 0 else -1
        for step in range(bins + 1):
            yaw = direction * (-180 + 360 * step / bins)
            # Retain both mechanical endpoints. Only the map index wraps.
            map_bin = (direction * step) % bins
            yield Sample(row, step, yaw, tilt, map_bin, int(step < bins), 35 + yaw / 30)


def check_row(samples, bins):
    """Check one pass for missing directions, angle jumps and seam errors."""
    first, last = samples[0], samples[-1]
    kept = [sample.rear_based_bin for sample in samples if sample.keep_if_valid]
    assert sorted(kept) == list(range(bins))
    assert first.rear_based_bin == last.rear_based_bin == 0
    assert abs(last.signed_yaw_deg - first.signed_yaw_deg) == 360
    assert abs(last.nominal_marker_radius_mm - first.nominal_marker_radius_mm) == 12
    for left, right in zip(samples, samples[1:]):
        delta = abs(right.signed_yaw_deg - left.signed_yaw_deg)
        assert abs(delta - 360 / bins) < 1e-8

    # A stationary rear target must map to the same point at both endpoints.
    start, end = [
        point_mm(1500, s.signed_yaw_deg, s.tilt_deg, origin_mm=(-5.25, -9.55, 0))
        for s in (first, last)
    ]
    assert max(abs(a - b) for a, b in zip(start, end)) < 1e-8


if __name__ == "__main__":
    bins = 360
    plan = list(sweep(bins=bins))
    for offset in range(0, len(plan), bins + 1):
        row = plan[offset : offset + bins + 1]
        check_row(row, bins)
        if offset:
            assert plan[offset - 1].signed_yaw_deg == row[0].signed_yaw_deg

    output = Path(__file__).resolve().parent / "checks" / "raster_example.csv"
    with output.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(Sample._fields)
        writer.writerows(plan)
    print("PASS 5 rows of 360 unique logical headings, 5 duplicated end bins excluded")
