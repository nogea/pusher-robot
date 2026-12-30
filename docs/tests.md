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

## Not checked

- A fall off the table
- Tipping forward under hard braking. A rough estimate says to stay below about 1.5 m/s²
- Any real fit between printed and bought parts
- How long the battery lasts
- Heat from the servos
