# Printing

**Print nothing yet.** Measure the real motors, battery and board first (see [open questions](open-questions.md)).

The table below describes the first version, drawn for PETG and TPU. The printer we have uses **PLA with a 0.4 mm nozzle**, so these files will be replaced. Checked against our PLA rules:

| Piece | Problem |
|---|---|
| Wheel | Steep lip, 15 mm flat spans, screw holes that start in mid-air, no slope at the bottom edge. Replaced by [wheel-plain-v2](wheel-plain-v2.md) |
| Tire | Not needed with the new wheel |
| Body | One overhang steeper than 45° |
| Lid | Four screw holes that start in mid-air |
| Scoop | No slope at the bottom edge |
| Tail | Four screw holes that start in mid-air, no slope at the bottom edge |

## Rules for new pieces (PLA)

- Slope the bottom edge 0.5 mm. The first layer spreads.
- Give the seam a place away from anything that rolls, slides or fits.
- No ceiling with a hole in it. Close it with a 0.4 mm skin and drill it by hand.
- Nothing leaning out more than 45°, and flat spans under 10 mm.
- PLA softens near 55 °C, gives slowly under screws and cracks at cut threads. Use washers and pushed-in nuts.
- Measure a real part before drawing around it, stretched or loaded as it will be used.

## First version (PETG and TPU)

| Piece | File | Qty | Size (mm) | Material | Walls | Infill | Side on the bed |
|---|---|---|---|---|---|---|---|
| Body | `body` | 1 | 106 × 114 × 56 | PETG | 5 | 30% | Floor |
| Lid | `lid` | 1 | 106 × 114 × 24 | PETG | 3 | 20% | Roof |
| Scoop | `scoop` | 1 | 94 × 43 × 27 | PETG | 4 | 30% | Underside |
| Tail | `tail` | 1 | 104 × 34 × 13 | PETG | 4 | 40% | Flat back |
| Wheel | `wheel` | 2 | 84 across × 16 | PETG | 4 | 30% | Outer face |
| Tire | `tire` | 2 | 90 across × 9 | TPU 95A | 4 | 100% | Side |

Sizes are rounded. Use the files for the real shapes.

- **Filament:** about 350 g of PETG and 22 g of TPU.
- **Supports:** the overhang check found none needed with the sides above.
- **Layer height:** not specified. Pick what suits the printer.
- **Stronger is better for the body.** The side walls carry the servos, so keep its 5 walls.

## Fits that matter

| Fit | Designed as |
|---|---|
| Tire on wheel | Tire is 81.4 mm inside, rim is 82 mm, so it stretches on |
| M3 screws into the body | Cut their own thread in the plastic |
| M2 screws into the servos | Go into the servo's own holes. **Never longer than 8 mm** |
| Battery between the rails | 64.5 mm slot, drawn for a 63 mm wide pack. To be widened |

None of these has been test-printed.
