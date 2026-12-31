# Design notes

Why the robot is shaped the way it is, what was rejected, which sizes depend on each other, how the files were exported and what is still worrying. Read this before changing a shape. Written 2026-12-30.

- **Checked**: re-run or compared on 2026-12-30
- **Source**: from a published page, linked in section 6
- **Guess**: chosen by judgment, nothing behind it

## 1. State of the design

A complete first draft, not finished. `cad/source/` matches the 3D design, and fresh exports of the body and wheel are identical to `print/body.stl` and `print/wheel.stl` (checked).

**What changed since this was written:** printing is in PLA, not PETG and TPU. The wheel is replaced by [wheel-plain-v2](wheel-plain-v2.md). A safer body is being drawn, with skids on the scoop and a ramped foot, after [crash tests](tests.md) showed this one gets trapped on small floor edges. Where these notes disagree with [printing](printing.md) or [open questions](open-questions.md), those are newer.

Known changes still to make:

1. Widen the battery slot for the USB version of the battery.
2. Give access to the board's USB-C socket.
3. Correct anything that measuring the real parts shows.

The last shape change turned the wheel's open windows into 1.2 mm deep dimples, because a finger could reach through a turning wheel.

**Scoop test:** the valid one is 100 N sideways near the tip, held by the four screws, with a result of 3.94. The copy saved in the original 3D design was later changed to an easier load and support, which gives 5.28. Don't use that figure.

## 2. Why the main choices were made

Two aims drive most of it: hardware that is easy to build and resilient, with the hard part in software.

**Body shape**
- It is one open tub, so the servos, battery and scoop can't shift relative to each other.
- It is open on top for the servos and at the back for the battery.
- The battery lies flat at the bottom, under the servos, to keep the weight low.
- The flat roof exists to hold the tracking marker. An overhead camera needs a clear view of it.
- Everything is screwed. No glue or soldering.

**Scoop**
- The C shape keeps the puck in front while the robot turns. In the Bench-Push study, boxes slipping off the bumper were part of why real-world results dropped.
- The mouth is 72 mm, for a 40 mm puck or ping pong ball. The exact width is a guess.
- It is held by four screws running through its two arms into the body's solid corners, beside the battery. A screw that is too long can't reach the battery.
- It sits 1.5 mm above the table so it doesn't drag. That gap is a guess.

**Rear foot**
- Two wheels need a third support. A smooth fixed foot has no moving parts to buy, jam or model.
- It is part of the tail, which also keeps the battery in.
- Its real friction on the table is unknown.

**Wheel size and position**
- The servos turn at 106 rpm at most, so the wheels need to be large to get useful speed. 90 mm gives about 0.5 m/s in theory (106 / 60 × π × 0.09).
- The 90 mm wheel also puts the axle at 45 mm, which leaves room for the battery under the servos.
- The wheels bolt straight to the servos, so there are no belts, gears or couplings.
- Wheel centers are 121 mm apart. That follows from the servo length, wall and wheel neck. It wasn't chosen separately.

**Servo mounting**
- The servos lie along the axle, back to back, each screwed through a side wall by four M2 × 8 screws.
- The 6 mm wall leaves 4 mm of plastic under each screw head, and the screw reaches 4 mm into the servo.
- The inner end of each servo sits on a rail. Three ribs tie that rail to the wall, so a side knock is shared.
- Fins under the lid sit just above the servos so they can't lift.

## 3. Tried or considered, then rejected

**In the design**

| Rejected | Why |
|---|---|
| Scoop screws pointing into the body behind the scoop | A screw that is too long could pierce the battery |
| Moving those screws up onto a flange above the battery | The flange failed the strength check |
| Thinner side walls (body 102 mm wide) | Failed the strength check. Now 6 mm, body 106 mm |
| The 6 mm screws that come with the servos | Too little grip through this wall. Now M2 × 8 |
| Open windows in the wheels | Finger hazard |
| A caster | Extra part to buy. Replaced by the fixed foot |

**In the parts**

| Rejected | Why |
|---|---|
| Small gearmotors, encoders and a separate motor driver (the first idea) | More wiring and probably soldering |
| Plain ST3215 or Feetech C018 servos | About 45 rpm, less than half the speed |
| DYNAMIXEL XL330-M077-T | Much faster, but 5 V. Needs a different board, power and body |
| Waveshare WAVE ROVER | Four skidding wheels are harder to simulate. No wheel encoders seen in the listing. Nothing to print |
| Pololu 3pi+ 2040 | About $195 assembled, with no Wi-Fi listed |
| SO-101 arm, or legged robots | Harder first project, and more hardware trouble |
| Separate on/off switch cable, $15.50 | The battery photo shows a built-in switch |
| Starting with a ping pong ball | It rolled about 11 cm past the X in simulation |

## 4. Sizes that depend on each other

Millimeters. In the assembly, X is along the axle, front is -Y, and Z is up.

**The biggest trap:** the lid, tail and scoop have the body's outline typed in as plain numbers. Changing the body's wall or height does **not** update them.

| If you change | You must also check or change |
|---|---|
| **Wheel or tire diameter** | Axle height must equal half the tire diameter (45). Otherwise the foot and scoop leave the right height above the table |
| **Axle height** (`axle_z`) | Tire size, rail height (32.5), lid fins (57.65), body height |
| **Side wall** (`wall`, 6) | Lid outline (106 × 114), tail width (104), gap to the wheel. Wheel-to-wall gap is only 0.8, so more than 6.5 is too much |
| **Body height** (`chassis.top_z`, 60) | Lid `base_z` must match it. They are two separate settings |
| **Battery width** (`battery_w`, 63) | The rails move with it, and they also hold up the servos. Limit is 66: beyond about 66.5 the ribs would poke into the battery slot |
| **Scoop mouth** (72) | Don't widen it. Only about 1.7 of plastic is left beside each screw-head hole. The scoop's own limit is 72, but the Build it tab wrongly allows 76 |
| **Rim** (82) | Tire inner diameter (81.4) must stay 0.6 smaller |
| **Marker** | Paper 80, black square 64. The tracking code must use 64. The simulation picture draws 63 |

**Tightest gaps, as drawn**

| Between | Gap |
|---|---|
| Servo and the rail under it | 0.14 |
| Servo and the lid fins above it | 0.29 |
| 64 mm battery and each rail | 0.25 |
| 63 mm battery and each rail | 0.75 |
| Tire and the two lips of the wheel | 0.4 in total |
| Wheel neck and the hole in the wall | 0.8 all round |
| Wheel and body wall | 0.8 |
| Board's power socket and the servos below | About 4, using a guessed 11 mm socket height |

**Screw lengths are part of the design**

- **Servos:** M2 × 8, never longer. The servo's hole is assumed to be 4.5 deep, and the screw uses 4.
- **Wheels:** M3 × 6, never longer. There is 3.6 of plastic under the head, so the tip already ends about 0.2 past the metal disc.
- **Scoop, tail and lid:** M3 × 12.
- **Board:** M2.5 × 8.

**For the USB version of the battery (64 mm):** `battery_w = 64` gives a 65.5 slot. Measure the real battery first.

## 5. How the files were exported

The design is written in Partdown, a text CAD format that belongs to the 3D Builds artifact. These used that tool's command line, called `$C` here, from the design's `project` folder. `$R` is the repo folder. The original design is private, but `cad/source/` holds all its parts.

```bash
# 3MF plates, laid out for a Bambu printer (it wrote three plates)
$C buildIt.export . '{"file":"$R/print/all-pieces-draft.3mf","slicer":"bambu"}'

# One STL per piece, already turned for the print bed
$C buildIt.export . '{"file":"$R/print/body.stl","body":"chassis"}'

# One STEP per piece, in the part's own axes
$C model.export . '{"file":"$R/cad/body.step","body":"chassis"}'

# Whole robot
$C model.export . '{"file":"$R/cad/robot-assembled.step"}'
```

| Repo name | Name in the design |
|---|---|
| body | `chassis` |
| lid | `canopy` |
| scoop | `scoop` |
| tail | `tail` |
| wheel | `wheel_right` |
| tire | `tire_right` |

The left and right wheels and tires are the same part.

**If you don't have that tool,** edit the STEP files in another CAD program and export STL from there. The STEP files don't keep the named settings in section 4. If you use the tool, get its current version.

**Checked before pushing**

- Every STL is watertight and sits at z = 0. Sizes matched the design.
- The saved design matched my copy.
- `robot.json` is valid and no links between the docs were broken.

**Checked after pushing**

- 46 files on GitHub, the repo is public, and the commit matches.

**Not checked before pushing**

- The 3MF plates were never opened in a slicer.
- The STEP files were never opened in another CAD program.
- The tool says it hasn't ruled out parts colliding while the wheels turn. That needs its slower collision check.

**Checked later:** no piece needs supports in its listed position, by the tool's own rules (bridges up to 50 mm allowed).

## 6. Where the numbers came from

**From a source**

| Number | Source |
|---|---|
| Servo: 106 rpm at 12 V, 2.4 A stalled, 45.22 × 24.72 mm case | [Waveshare wiki](https://www.waveshare.com/wiki/ST3215-HS_Servo_Motor) |
| Servo: 68 g, 6 to 12.6 V | [Waveshare product page](https://www.waveshare.com/st3215-hs-servo-motor.htm) |
| Servo screw positions, disc 19.2 mm, bolt circle 14 mm | Maker's drawing, cross-checked with [this servo model](https://github.com/EricBabatunde/sts3215) |
| Board: 65 × 30 mm, holes 58 × 23 mm, 2.75 mm holes, 6 to 12 V in | [Waveshare docs](https://docs.waveshare.com/Servo_Driver_with_ESP32) |
| Board: 5 A maximum | [OpenELAB listing](https://openelab.io/a/s/products/waveshare-esp32-servo-driver-expansion-board) |
| Battery: 12.6 to 9 V out, 3 A continuous | [Supplier listing](https://yabopower.en.alibaba.com/product/60653655794-815136140/Yabopower_Rechargeable_12v_3000mAh_Lithium_Ion_Battery_With_CE_ROHS_FCC_UN38_3_Certification.html) |
| Battery, plain version: 4.13 × 2.48 × 0.94 in (105 × 63 × 24 mm) | [eBay listing](https://www.ebay.com/itm/198224229573) |
| Battery, USB version: about 1 mm wider (64 mm) | [Shop listing](https://www.desertcart.co.il/products/36703177-talentcell-rechargeable-12v-3000mah-lithium-ion-battery-pack-for-led) |
| Battery, USB version: 195 g, and 2389 mAh measured on one pack | [SOTABEAMS test](https://sotabeams.co.uk/blog/talentcell-yb1203000-usb-sn-201830829642) |
| Gear play 0.8 to 0.9° on the related STS3215 | [Robo9](https://robonine.com/backlash-compensation-in-sts3215-servo-actuators/) |
| Not suited to being driven backward (same related servo) | [Robo9 test](https://robonine.com/testing-of-feetech-sts3215-servomotor-backlash-repeatability-and-torque/) |
| Same servos and board used together in a two-wheeled robot | [st3215_ble_drive](https://github.com/arduino12/st3215_ble_drive), read only as a search excerpt |
| Bench-Push results | [Paper](https://arxiv.org/abs/2512.11736) |

**Calculated from those**

- Top speed 0.5 m/s. This is the no-load figure, so expect less.
- 4.8 A if both servos stall.
- Weight 738 g, size, and filament of about 344 g PETG and 22 g TPU.
- Strength results. They rely on the tool's figures for a typical print.

**Guesses**

- Depth of the servo's screw holes, 4.5 mm. It comes from the other person's servo model, which marks it as unconfirmed.
- Servo weight split, disc thickness detail, and the size and position of the board's sockets.
- All friction values in the simulation.
- Puck: 40 mm across, 20 mm tall, 15 g.
- Printing clearances. None are tuned to a real printer.
- The loads in the strength tests, 100 N and 30 N, and the target of 2.
- Camera about 1 m above the table, and an edge strip at least 25 mm tall.

**From the shop's product photos**

- The battery's plug and switch are on a short end.
- The battery's split cable appears to have the right plugs for the board.
- The board's USB-C is not at the same end as its power socket.

## 7. Unfinished, and what is worrying

**Sort out before power-up**

1. **Board voltage.** The board is listed for 6 to 12 V. This battery gives 12.6 V when full. The servos accept 12.6 V, but it isn't confirmed that the board does. Ask Waveshare or find the limit of its power parts before connecting a full battery.
2. **No separate emergency stop.** The switch cable was removed, so the battery's own switch is the quick stop. Check that a hand can reach it through the tail window (52 × 16 mm).
3. **Battery current.** 3 A maximum, against 4.8 A if both wheels jam. Cap the torque in software from the first test.
4. **Lithium battery.** Use only its own charger, with someone nearby. Someone who knows electronics should check the build.

**Weak spots in the design**

5. **Side knocks on a wheel.** All at 30 N, target 2, checked:

   | Case | Result |
   |---|---|
   | Rail takes half the load | 2.86 |
   | Screws take it all | 1.39, fails |
   | Poor print, rail helping | About 1.0, so it could break at that load |

6. **Servo cables.** The backs of the two servos are only 30 mm apart and their plugs face each other. The other person's model allows 15 mm for each plug and cable, which uses all of it.
7. **Tipping forward.** There is no front support, only the scoop 1.5 mm off the table. By a rough estimate, the weight sits about 8 mm behind the axle, so braking harder than about 1.5 m/s² could tip it onto the scoop. The simulation only drove at 0.1 m/s. Limit braking in software and test it.
8. **Edge of the table.** A fall has not been tested. Use a raised edge.
9. **Small robot, small gaps.** Several gaps in section 4 are under 0.3 mm, which is within normal printing error.

**Not started**

- Firmware, camera tracking, the simulator for training, and any learning. The only simulation is a scripted demo inside the 3D design.

**Suggested order**

1. Settle the board voltage question before the battery touches the board.
2. Measure the battery, then test-print a thin slice of its slot.
3. Measure the motors, discs and board, then test-print one motor corner of the body.
4. Correct the wheel and the safer body, and run the strength, print and crash checks again.
5. Print the rest, drive it from a laptop, and prove that it stops when the signal drops.
