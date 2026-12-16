# Why I changed the cable route

The MK3 head could turn 120° either way from center. That left a 120° blind sector behind the robot. I wanted to cover that sector while keeping the cable, the existing motor mount and the ±35° tilt range.

## Testing the simplest change

I first extended the commanded yaw to ±180° without changing the ribbon. The fold came within 1.15 mm of the rotating connector at −180°, below my provisional 2 mm clearance target. I then moved the neutral return bend from 180° to 160°. The shorter loop gave the fold more room at both endpoints.

| Quantity | Original MK3 | Extended MK3 | MK4 |
| --- | ---: | ---: | ---: |
| Horizontal travel | 240° | 360° | 360° |
| Ribbon length between terminals | 245.04 mm | 245.04 mm | 222.70 mm |
| Minimum gap from fold to terminal | 15.48 mm | 1.15 mm | 7.57 mm |
| Inner wrap at the positive limit | 93.75° | 50.63° | 30.63° |

The two full-turn variants share the same travel limits. Comparing them at those limits gives a **6.42 mm increase in minimum clearance**. The shorter loop leaves less ribbon wrapped around the hub at the positive limit, which makes actual bend behavior important to check.

[Calculation](cad/travel.py) · [Numerical results](checks/travel.json) · [Design criteria](requirements.md)

## Distinguishing the two rear positions

The direction of the beam alone cannot tell me which end of travel the scanner has reached. I added a radial slot in the rotating deck and a spiral groove in the fixed cover. A pin follows the groove as the deck turns. Its radius changes by 12 mm over the sweep, enough to distinguish the two ends visually.

![Pin and ribbon positions at each end of the sweep and at center](drawings/02_turn_states.png)

The marker is passive. A physical prototype still needs a position reference and independent travel limits.

## What the change costs

The rotating deck grew from about 16,511 to 27,600 mm³. The fixed cover grew from 10,112 to 24,338 mm³. A larger deck can increase the load on the motor, and the sliding pin introduces friction. Before selecting the mechanism for a robot, I would measure motor load, pin wear, cable fatigue and reversal error on a bench fixture.

[Part measurements](checks/parts.json) · [Validation report](validation_report.md)
