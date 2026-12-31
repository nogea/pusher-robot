# What was checked

These are all computer estimates. Nothing has been built.

## Strength

The target was a safety factor of 2 or more.

| Test | Load | Result |
|---|---|---|
| Scoop tip pushed sideways | 100 N | 3.9, estimated pass |
| Wheel knocked sideways | 30 N | 2.9, estimated pass, **if** the rail under the servo takes half the load |
| The same knock, with the screws taking it all | 30 N | About 1.4, **below target** |

So avoid hard hits to the side of a wheel. **A poor print could break at about this load (30 N), even with the rail helping.**

## Driving

![A frame from the simulation](../images/simulation.png)

The model was driven in MuJoCo with **scripted** wheel speeds, not a learned policy, at about 0.1 m/s.

- **Puck:** ended about 1 cm from the center of the X, and stayed there.
- **Ping pong ball:** stayed in the scoop while moving, then rolled past the X once the robot braked. Start with a puck.

The simulation leaves out the camera, tracking, Wi-Fi delay and motor quirks. Friction values are guesses. Treat the 1 cm as a best case.

## Crash tests, December 2026

Thousands of random runs in MuJoCo with simple shapes and guessed friction. "Trapped" means that backing up and turning did not free it. The safer body has two small skids on the scoop, a ramped foot and more room underneath. It is a draft and not in this repo yet: it will be corrected with real measurements first.

| Floor edges | This version, rubber tires | Safer body, bare wheels | Safer body, rubber bands |
|---|---|---|---|
| Up to 2 mm | 0.1% trapped | 0.1% | 0% |
| 2.5 mm | 14% | 5% | 0% |
| 3 mm | 44% | 18% | 0% |

- Walls, corners and chair legs: always got free. None tipped over.
- Loose objects 4 to 8 mm high can still trap every version. Clear the floor first.
- **Puck:** a 1 mm floor edge stops it 80 to 90% of the time.
- **Real tennis ball in the 72 mm scoop** (safer body, rubber bands): pushed straight and over edges up to 2 mm every time, kept on 80% of wide turns and 8% of tight ones. After a stop it rolls on about 0.3 m.

## Not checked

- A fall off the table
- Tipping forward under hard braking. A rough estimate says to stay below about 1.5 m/s²
- Any real fit between printed and bought parts
- How long the battery lasts
- Heat from the servos
