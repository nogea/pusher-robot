# Parts to buy

Prices are what Amazon listed in late December 2026, before tax.

## Electronics

| Part | Qty | Price | Notes |
|---|---|---|---|
| Waveshare ST3215-HS bus servo | 2 | $30.99 each, plus $4.23 delivery | Motor, gears, encoder and speed control in one case. 6 to 12.6 V, 106 rpm at 12 V |
| Waveshare Servo Driver with ESP32 (SKU 21593) | 1 | $22.59 | Wi-Fi board. Both servos plug into it |
| TalentCell 12 V 3000 mAh battery, USB version | 1 | $23.99 | Comes with its charger. 3 A maximum output. Has its own on/off switch in the shop photo. About 1 mm wider than the plain YB1203000 |
| USB-C data cable | 1 | | A charge-only cable won't work |
| USB webcam, 1080p | 1 | | 60 frames a second helps |
| Boom arm for the webcam | 1 | | Holds it about 1 m above the table |

## Screws

| Screw | Qty | For |
|---|---|---|
| M3 × 12 pan head | 12 | Scoop, tail and lid, 4 each |
| M2 × 8 self-tapping | 8 | Servos to the body |
| M3 × 6 pan head | 8 | Wheels. Possibly included with the servos |
| M2.5 × 8 self-tapping | 4 | Board to the lid |

## For the table

- Wood or stiff foam strip, at least 25 mm tall, all the way around the edge
- A light puck, about 40 mm across. Ping pong balls come later
- Paper and double-sided tape for the tracking marker

**Check the voltage first.** The board is listed for 6 to 12 V, but this battery gives 12.6 V when full. Don't connect a full battery until the board's real limit is confirmed.

**Watch the current.** If both wheels jam, the servos could draw about 4.8 A together, but the battery is rated for 3 A. Limit the servo torque in software.
