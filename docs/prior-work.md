# Similar projects

| Project | Why it matters here |
|---|---|
| [st3215_ble_drive](https://github.com/arduino12/st3215_ble_drive) | A two-wheeled robot with two ST3215 servos and the **same Waveshare board**. Good evidence for the electronics, and useful code to learn from |
| [tag_rl](https://deepwiki.com/tfpgh/tag_rl) | Two small wheeled robots trained in simulation to play tag, with AprilTag tracking. Tunes 24 simulator values to match the real robots. We found no published real-world scores |
| [Spatial Action Maps](https://arxiv.org/abs/2004.09141) (2020) | A palm-size Anki Vector pushes objects to a goal, tracked by an overhead camera and markers |
| [Bench-Push](https://arxiv.org/abs/2512.11736) | A benchmark for robots that push things, tested on a real TurtleBot3 |
| [Robot soccer sim-to-real](https://arxiv.org/abs/2008.12624) | Learned players for a league of small two-wheeled robots, with a camera 2 m above the field |

## What Bench-Push found

Pushing boxes into a goal was much harder than getting around them. Share of boxes delivered:

| Method | Simulation | Real robot |
|---|---|---|
| PPO | 8 to 20% | 0% |
| SAC | 13 to 15% | 13 to 33% |
| Spatial action maps | 98 to 100% | 67 to 78% |

The authors put part of the drop down to boxes slipping off the bumper. The C-shaped scoop here is meant to help with that.

The first and last projects were read only as search excerpts, so check them before relying on details.
