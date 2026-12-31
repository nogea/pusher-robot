# Plain PLA wheel, version 2

A test wheel that needs no tire. It replaces `wheel.stl` and `tire.stl`. Nothing has been printed yet, so all figures here are from the drawing or are estimates.

**Don't print this file. It will change first.** There will be no separate test print: the first real pair, in gray, is the test. Before that:

1. Measure the real motor disc and fit the hub to it.
2. Make the outer rolling edge 0.3 mm smaller, so it is clear which edge carries the robot. The edge nearer the body stays at 90.0 mm.
3. Close the small openings beside the neck.
4. Measure a rubber band while it is stretched around something wheel-sized, then set the channel depth so that it stands about 0.4 mm proud.

| File | Use |
|---|---|
| `print/wheel-plain-v2.stl` | Print this, one piece |
| `cad/wheel-plain-v2.step` | Measure or change it |
| `cad/source/wheel-plain-v2.part.txt` | How it was drawn (Partdown) |

## Shape

- 90.0 mm across, 15.8 mm tall. It rolls on two plastic edges, each with a flat about 1 mm wide.
- Between the edges is a channel 1.5 mm deep with a flat floor 6 mm wide, for an optional rubber band.
- A small V notch, 1.5 mm wide and 0.6 mm deep, crosses both edges in line with one marking groove. The print seam goes there.
- The edge at the build plate has a 0.5 mm slope, so first-layer spread stays clear of the rolling surface.
- The other rolling corners are rounded.

## Printing

- PLA, 0.4 mm nozzle, outer face down as exported. No supports.
- 4 walls and 30% infill were assumed for the strength estimates.
- Place the seam in the notch and check it in the preview. The shape alone doesn't guarantee it.
- Each of the four screw holes is closed by a 0.4 mm skin. Drill it out by hand to 3.4 mm, slowly, from the neck side.

## What the test print should tell us

1. Diameter of both rolling edges, measured with calipers
2. Roundness, and whether the seam stays below the edge
3. How clean the drilled screw holes are
4. The angle at which it slides, lying flat on a tilted wooden board
5. Whether a rubber band about 6 mm wide stays in the channel

The fit on the motor disc can't be tested until the motors arrive.

## Checked on the computer

- The STL is closed and sits at z = 0. The longest bridge is about 6 mm.
- No collisions with the current body through a full turn. The closest gap is 0.8 mm, at the neck.
- 30 N side load in PLA, four cases: 3.9 to 6.3 times the strength needed, against a target of 2. These are estimates.
