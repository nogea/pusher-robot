# Learning

None of this is built yet. It is a starting point to argue with.

## First game

- One robot and one puck on a table with raised edges
- An X to push the puck onto, and a strip of cardboard as the net
- Win: the puck stops on the X. Lose: the robot touches the net, or time runs out

Hand-written code could probably play this one. That makes it a good first test that the robot, camera and simulator agree, and gives something to compare a learned policy with.

## A simple first setup

| | |
|---|---|
| Sees | Position and heading of the robot, position of the puck, X and net, from the camera. Wheel position, speed, load, current, voltage and temperature, from the motors |
| Does | Two wheel speeds |
| Runs | On the Mac. Commands go over Wi-Fi |
| Reward | Puck gets closer to the X, a bonus for stopping on it, a penalty for touching the net |

A trap to expect: reward touching the puck, and it may learn to nudge it forever.

## Closing the gap to the real table

1. Drive the real robot through a few set moves and record it with the camera.
2. Tune the simulator until it does the same. Friction, delay and motor response matter most.
3. Vary those values during training, so the policy doesn't depend on one exact table.

**Record everything from the first drive:** camera positions, motor readings, commands and times, all on one clock. Stop the robot on the robot itself when commands stop arriving.

## Then what

A real tennis ball, then the [court robot](../court-robot/README.md). Also several pucks, tag between two robots, two robots moving one box, other printed fronts, learning from a person driving, a language model that sets the goals, or running the policy on an FPGA.
