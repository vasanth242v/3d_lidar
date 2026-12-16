"""Engineering figures rendered from the Blender component views and exported profiles."""

from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from matplotlib.collections import PolyCollection
import numpy as np

root = Path(__file__).resolve().parents[1]
out = root / "drawings"
ink = "#132c40"
teal = "#006b73"
orange = "#ba4a18"
grey = "#455e73"


def text(x, y, s, sz=12, c=ink, w="normal"):
    f.text(x, y, s, fontsize=sz, color=c, weight=w, linespacing=1.4)


def page(n, h):
    global f
    f = plt.figure(figsize=(16, 10))
    text(
        0.045,
        0.947,
        "MK4    /    DIRECT-VIEW LiDAR                                            REVERSING YAW      •      "
        + n,
        12,
        teal,
        "bold",
    )
    text(0.045, 0.882, h, 25, ink, "bold")
    text(0.045, 0.03, "CONCEPT    /    UNTESTED HARDWARE", 10, orange, "bold")
    text(0.72, 0.03, "15 DEC 2026    /    mm    /    DO NOT SCALE", 10, grey)


def save(k):
    f.savefig(out / (k + ".png"), dpi=105)
    plt.close(f)


def img(k, x, y, w, h):
    a = f.add_axes([x, y, w, h])
    a.imshow(plt.imread(out / (k + ".png")))
    a.axis("off")


page("01", "One full turn per pass, then reverse")
img("assembly", 0.045, 0.123, 0.562, 0.696)
text(0.634, 0.743, "360° horizontal coverage", 16, teal, "bold")
text(
    0.634,
    0.651,
    "The head turns from −180° to +180° at one\ntilt angle, changes elevation and scans back.\nBoth endpoints face the rear.",
    12,
    grey,
)
text(0.634, 0.551, "A new cable route", 16, teal, "bold")
text(
    0.634,
    0.461,
    "The ribbon rolls under the deck. The active\nlength is 222.70 mm. The minimum modeled\nturn-to-connector clearance is 7.57 mm.",
    12,
    grey,
)
text(0.634, 0.361, "A mechanical position marker", 16, teal, "bold")
text(
    0.634,
    0.271,
    "The orange follower sits in a stationary spiral.\nIts radial position distinguishes opposite ends\nof the turn even at the same heading.",
    12,
    grey,
)
text(0.634, 0.152, "No mirror   /   No slip ring", 15, orange, "bold")
save("01_overview")
page("02", "Same heading, different cable position")
for j, (src, deg, r) in enumerate(
    [("negative", "−180°", 29), ("center", "0°", 35), ("positive", "+180°", 41)]
):
    x = 0.105 + 0.294 * j
    text(x + 0.075, 0.823, deg + "    /    R " + str(r), 14, teal, "bold")
    img("track_" + src, x, 0.49, 0.265, 0.316)
    img("flex_" + src, x, 0.16, 0.265, 0.316)
f.text(0.064, 0.627, "GUIDE", rotation=90, fontsize=12, color=teal, weight="bold")
f.text(0.064, 0.288, "RIBBON", rotation=90, fontsize=12, color=teal, weight="bold")
text(
    0.105,
    0.093,
    "Fixed top views with the deck hidden. The pin moves 12 mm radially. Align at R35 before commissioning.",
    12,
    ink,
    "bold",
)
save("02_turn_states")
page("03", "Guide and turn indicator dimensions")
for j, (k, caption) in enumerate(
    [("02", "Stationary cam plate"), ("04", "Rotating deck")]
):
    x = 0.06 + 0.48 * j
    a = f.add_axes([x, 0.346, 0.38, 0.498])
    arr = np.frombuffer(
        next((root / "exports").glob(k + "_*.stl")).read_bytes(),
        dtype="3f4,(3,3)f4,u2",
        offset=84,
    )["f1"].astype(float)
    # Horizontal surfaces visible from above, highest last
    z = arr[:, :, 2].mean(axis=1)
    n = np.cross(arr[:, 1] - arr[:, 0], arr[:, 2] - arr[:, 0])
    for height in np.unique(z[n[:, 2] > 0].round(3)):
        sel = arr[(n[:, 2] > 0) & (np.abs(z - height) < 0.00051)]
        col = teal if abs(height - arr[:, :, 2].max()) < 0.01 else ink
        a.add_collection(
            PolyCollection(
                sel[:, :, :2],
                facecolor=col,
                edgecolor=col,
                linewidth=0.1,
                antialiased=False,
            )
        )
    a.set_xlim(-58, 58)
    a.set_ylim(-58, 58)
    a.set_aspect("equal")
    a.axis("off")
    a.plot([0, 0], [0, -45], color="#ffbb48", ls="--", lw=1.4)
    a.add_patch(Circle((0, -35), 1.5, color="#ffa432"))
    text(x + 0.023, 0.308, k + "    /    " + caption, 15, teal, "bold")
text(
    0.083,
    0.169,
    "Ø104 × 4     •     Ø48 center opening\n3.70 wide × 2.50 deep spiral groove, 12 lead per turn\nCenterline R28.50 to R41.50 over 390°",
    12,
    grey,
)
text(
    0.563,
    0.169,
    "Ø92 × 5     •     Ø3.00 nominal pin\n3.50 radial slot, end centers at R28 and R42\n6.80 underside relief for the retaining clip",
    12,
    grey,
)
text(
    0.083,
    0.086,
    "The extra 15° at each end is a design allowance. Command only ±180°. Stop strength and sensor limits need verification.",
    11,
    orange,
    "bold",
)
save("03_interfaces")
