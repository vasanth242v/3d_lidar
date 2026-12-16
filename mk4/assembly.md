# Assembly and commissioning gates

For review and bench planning only. The controller, final travel sensors and detailed flex terminations are not supplied. All costs and materials are unverified.

## Parts and interfaces

|Item|Count|Design reference|
|---|---|---|
|01 tray|1|108 × 108 base. Proposed 88 square chassis mounting, Ø4.5. Ø23 motor opening and 31 square screw centers. Provide motor and harness clearance below.|
|02 fixed cover|1|Ø104 × 4 with Ø48 opening and 3.70 wide by 2.50 deep blind spiral. 1.50 floor separates the follower and flex. Flat underside down for fitting trial. Verify flatness and smoothness. The Ø4.6 screw counterbores just break through the outer edge. Check seating and edge strength.|
|03 metal hub|1|Ø32 hub, Ø5.3 arc and flat 2.0 from center. Check actual shaft flat, axial reach, fixing and bearing load. Existing 23 deep case and D shaft are only proxies.|
|04 rotating deck|1|Ø92 × 5. Radial slot 3.5 wide with ends at R28 and R42. Underside relief 6.8 wide by 2.3 deep. Review bridging and finish. Scale ticks are visual references. Mark R29, R35 and R41 on the physical part.|
|05 and 06 tilt supports|1 each|SG90 body and flange assumed. Tab spacing 27.3. Opposite proposed Ø8.15 bearing seat. Inspect horizontal windows, thin webs, layer orientation, screw access and bearing retention.|
|07 sensor cradle|1|TF-Luna single-point, ear spacing 30.5. Ø2.35 trial clearances. Verify module variant, connector, fastener and horn with 14 spacing. Back down for trial.|
|08 metal spacer and tilt bearing|1 each|4.5 long spacer, nominal bearing proxy 3 ID × 8 OD × 5 long. Verify shoulder bolt, end play and actual bearing dimensions.|
|09 coupon|1 test piece|50 × 26 × 3, gauges sensor, servo, horn and bearing fits only. Does not test the guide.|
|10 follower and retainer|1 each|Custom metal reference Ø3 pin with Ø6.8 head, clip groove and separate clip proxy. Measure real retainer, axial float and guide clearance. Keep the assembly free to slide. No stock fit asserted.|
|Drive and sensing|1 each|NEMA 17 direct-drive yaw, tilt servo, horn, TF-Luna. Existing electronics need new motion control.|
|Harness|1 rolling flex, 2 upper leads|Proposed 10 wide × 0.35 thick dynamic ribbon. Active path 222.70 plus end tails. Select actual material and connectors from flex life, signal and current requirements. Ribbon inside bend 13.825, upper 54 long sensor wire minimum centerline bend 5.30. Obtain cable ratings first.|
|Hardware|trial|4 motor screws, 2 hub set screws, 4 deck screws, 4 support screws, 4 recessed cover screws, 2 servo tabs, horn attachments, pivot and 2 sensor screws plus vehicle fixings. Confirm engagement, frame strength and head clearance. No validated screw lengths.|

See [guide dimensions](drawings/03_interfaces.png). Only one of each custom part is needed, excluding the coupon. The hub, follower and spacer files are metal reference shapes. Do not treat all STLs as final print-ready production hardware.

## Dry assembly

1. Verify mounting dimensions on the actual hardware. Start with 09. Review guide tolerances and friction on a bench sample before fitting the electronics. Ensure bore finishes, flatness and safe access. Review the extra load on the motor bearings before finalizing support.
2. With power isolated fit the motor below 01. Center its shaft flat and fit 03 using the two side ports before routing the cable. Verify hub retention. Install an appropriate independently verified travel reference and limit system before powered trials.
3. Start facing forward (−Y). Route the active flex per the center view in [the three turn states](drawings/02_turn_states.png). Secure the outer end at the fixed rear port and the inner end to the rotating terminal. Provide validated strain relief and avoid sharp edges. Install 02 groove up and recess all screw heads. Verify the ribbon cannot leave its intended path. Support and guide details must reflect the real cable's stiffness.
4. Fit 10 through 04 from above and retain from beneath in the underside pocket. Confirm free radial sliding and inspect the clip. Seat the deck at center with the marker forward at R35 and the tip inside the correct groove. Guide the upper harness through the rear slot. Attach deck to the hub. Check axial clearance including the follower tip.
5. Fit the direct-view module to 07. Prepare both supports with the idler bearing, spacer, pivot, centered servo and horn. Assemble around the cradle and secure the feet. Route the sensor service loop and servo harness behind the optics. Check access, connector service, rubbing and pinch protection. Reverse this sequence for removal.
6. Isolated from power, confirm winding center and manually inspect both extremes with the head throughout its tilt range. The pin moves toward R41 at +180° and R29 at −180°. It should never be used to absorb normal drive torque at the groove ends. Stop on resistance. Check for cable abrasion and permanent creasing.

## Control requirements

Keep a **signed, unwrapped** mechanical position. Forward equals zero. A full scan proceeds from one rear endpoint to the other. Approach the endpoint with verified deceleration, settle, change tilt and reverse. Convert to circular coordinates only for mapping. Log both rear observations with direction and timestamps. Count one valid observation for the shared bin per row. Do not allow a shortest-path command to interpret the endpoints as identical.

After reset, position loss or unexpected resistance, inhibit motion until the winding state is independently re-established. A forward-facing zero mark, calibrated signed travel feedback and separate verified travel limits are needed. No automatic full-turn search. Validate braking allowance, stopped-state cable strain, error recovery and power cycling before field use.

For a single-point TF-Luna, coverage is sequential. At a hypothetical 100 valid measurements/s, 360 distinct samples require at least 3.6 s per row before settling, reversal, dropped frames or tilt changes. The GIF and CSV do not define motor timing. Use measured angles synchronized to the returns, calibrate offsets, and compare both sweep directions on fixed targets before interpreting a moving scene.
