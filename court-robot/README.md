# Court robot

The next robot after the prototype. **A plan and simulations only. Nothing here is built or measured.** Updated 2026-12-31.

**Goal:** between points in a live tennis match, get a ball to the player and clear the balls that are in the way. It is for friendly matches on a hard court that allows it.

## Rules it must follow

- It never moves while a point is being played. It rests in one of four corners.
- It would rather forget a ball than get stuck, block play or run out of time.
- No failure it can't get out of. Fix that by shape first, then software.
- Called by a gesture. Nothing to wear.
- It changes ends by itself. Nobody carries it.
- It stops by itself if anything important goes quiet.

## Shape

| | Target |
|---|---|
| Size | About 18 × 20 × 9 cm |
| Weight | 1 to 1.5 kg |
| Balls | Two, side by side, each in its own lane with its own gate |
| Drive | Two 25 mm gearmotors with encoders, 80 mm wheels |
| Speed | 2.0 m/s to start with |
| Battery | 3S 2200 mAh, about 2.5 hours |
| Touches the court with | Wide, soft, non-marking rubber and a soft roller. No bare plastic, no sliding foot |
| Plastic | Not PLA. It softens near 55 °C, and a court in the sun can get close |

The two motors set the width, so the second ball adds only about 3 cm of length.

**Camera box:** sits on the net post, at most 20 cm above it, with one camera facing each half, a computer and a battery. There is no mast and no charging dock.

## What the software must be able to find out

The hardware has to answer these questions. Leave room and connectors for every sensor here, even if the first software ignores some of them.

| Decision | What it needs to know | Where that comes from | If it doesn't know |
|---|---|---|---|
| May I move? | Point over, player ready, gesture | Camera box | Stay still |
| Which ball first, and is there time? | Balls, player, own position, seconds since the point ended | Camera box, with a marker or light on the robot's roof | Leave the ball |
| Line up with a ball | Ball position to about 1 cm in the last half meter | Camera on the robot | Back off once, then leave it |
| Did I get it? Which lane is full? | Ball present, for each lane | **One light sensor per lane** | Assume the lane is full |
| Did the ball leave? | The same sensor, and the gate's position | Lane sensor | Try once more, then go |
| Am I stuck or slipping? | Wheels turning, motor effort, real movement | Wheel encoders, **motor current**, motion sensor | Cut power, reverse, ask for help |
| Is someone or something in the way? | Obstacle ahead | Camera on the robot, and a **separate distance sensor** | Stop and wait |
| Where am I beside the net post? | Movement since last seen | Encoders and motion sensor, then the camera box again | Stop after 2 m |
| Can I finish and get home? | Battery level, motor temperature | **Voltage and temperature sensors** | Go to a corner and stay |
| Lifted or flipped? | Which way is up | Motion sensor | Cut power |
| Is anyone still in charge? | A fresh message, several times a second | Radio, checked **on the robot** | Stop |

Also needed:

- **A big stop button and a status light** that shows whether it is resting, about to move or needs help.
- **A record of everything:** sensor readings, commands and decisions, all with the same clock, so a mistake can be replayed later.
- **Two sources, or a safe default,** for anything that could hurt someone or stop play.
- **Spare connectors, space and computer power** for one more sensor.

## What the simulations say

One robot, two balls, 2.0 m/s, back in a corner within 20 s, keeping 1 m from the player:

| | Result |
|---|---|
| Lets go of the first ball, 2 m from the player | 5.0 s typical, 7.7 s on a bad day |
| Balls left lying in the open | 2% (a one-ball robot leaves 9%) |
| Balls left at the net or fence | About 70% |
| Late getting off the court | 0% |

Run them with Python and NumPy from `sim/`:

| File | What it answers |
|---|---|
| `honest.py` | Match timing. **Use this one** |
| `small.py` | Smallest size, with smaller motors |
| `cost_benefit.py` | Parts cost against performance. Drawn up for a larger version. Batch prices are mostly guesses |
| `capacity.py` | Motor model used by the others. Its own match timings are too optimistic |
| `sim.py` | The first simulator, used for the court and the points |

Ball positions, pickup time, misses, grip and weights are guesses.

## Limits from the 2026 rules of tennis

- 25 s from the end of one point to the first serve of the next.
- Things on the net post: at most 20 cm above it, and approved as Player Analysis Technology in official matches.
- The rules don't mention robots. For wheelchairs, wheels must not mark or damage the court, and powered ones may go up to 15 km/h. This robot would do about 7 km/h.
- Something already lying on your side when the point starts is not a hindrance.
- Many courts ban wheeled devices. Ask first.

## Order of work

1. **Before parts arrive:** film 15 to 20 minutes of a match from the net post, about 1.27 m up, with the widest lens at the highest resolution. Include the path around the post at a change of ends. It shows where balls end up, how long there is between points, and whether a camera can see the balls. Ask the court.
2. **Prototype:** print it, drive it from the laptop, measure the delay and prove that it stops when the signal drops. Then let a fixed camera steer it to a spot.
3. **Printed fronts, tested at home.** The front is swappable. Simulate several, print the best two or three, and try them with real tennis balls in the open, against a wall, against a hanging net and in a corner.
4. **The best front with a moving robot:** collect, push, stop short and let a ball roll. Then resting corners and coming when called.
5. **Rerun the timing with measured numbers.** Then get an independent critique, and only then order motors.
6. **Build one court robot.** Steer it with a remote on an empty court, then between points, then let it run by itself.

## Still open

- Picking up balls at the net and fence
- Glare, wind and shade for the cameras
- Bags, benches and people on the way around the net post
- Rain, dust and heat
- Clay courts, where wheels may leave tracks
