# Pusher robot

A small two-wheeled robot that learns to push things around a table.

![The robot](images/robot.png)

First game: push one puck onto an X without touching a net. After that it practices with a real tennis ball, as the first step toward a [court robot](court-robot/README.md) that fetches balls between points in a match.

**If you are an AI agent, read [AGENTS.md](AGENTS.md) first.**

## Where it stands

| | |
|---|---|
| 3D design | First version done. A safer body is being drawn, and the wheel is redrawn |
| Print files | **Drafts. Please print nothing yet.** Motors get measured first |
| Real parts | Ordered. Due January 4 to 14, 2027. Not measured |
| Physical robot | Does not exist yet. No fit has been test-printed |
| Firmware, tracking, training code | Not written |

## How it works

A webcam above the table finds the robot and the puck. A Mac picks two wheel speeds and sends them over Wi-Fi. The robot just drives. There is no camera or bump sensor on board, but the motors report their position, speed, load, current, voltage and temperature, so the software can tell when it is stuck. Most changes are software changes.

## At a glance

| | |
|---|---|
| Size | 132 × 161 × 90 mm |
| Weight | About 740 g (estimated) |
| Drive | Two smart servos, one per wheel, plus a smooth rear foot |
| Wheels | 90 mm across, 121 mm apart (center to center) |
| Top speed | About 0.5 m/s (from the servo's rated speed) |
| Electronics cost | About $113 before tax, webcam and screws (December 2026 prices) |

## What's in here

| Path | What it is |
|---|---|
| [`docs/printing.md`](docs/printing.md) | Specs for each printed piece |
| [`docs/parts.md`](docs/parts.md) | What to buy |
| [`docs/assembly.md`](docs/assembly.md) | Servo setup, build order, first power-up |
| [`docs/tests.md`](docs/tests.md) | What was checked, and what those checks can't tell you |
| [`docs/learning.md`](docs/learning.md) | The first game and a starting point for training |
| [`docs/prior-work.md`](docs/prior-work.md) | Similar projects and what they found |
| [`docs/design-notes.md`](docs/design-notes.md) | Why it is built this way, what was rejected, tight sizes, sources and worries |
| [`court-robot/`](court-robot/README.md) | The plan for the tennis robot, what it must sense, and its simulations |
| [`docs/wheel-plain-v2.md`](docs/wheel-plain-v2.md) | The new wheel, which needs no tire |
| [`docs/open-questions.md`](docs/open-questions.md) | What still needs measuring or deciding |
| `robot.json` | The key numbers, for scripts |
| `print/` | STL for each piece, and 3MF plates laid out for a Bambu P1-size bed |
| `cad/` | STEP files, editable in most CAD programs, and `source/` with the original text CAD |

## Safety

It carries a lithium battery and strong servos. For the first power-up, prop it up with the wheels in the air. Have someone who knows electronics or robotics check the design before it is used.
