"""Smallest court robot for one or two balls: packing, then match timing with smaller motors.
Known: Pololu 25D 12 V motors (25 x 65 mm with encoder; HP 20.4:1 500 rpm 7.4 kg cm, HP 9.7:1 1000 rpm 3.9, 5 A stall),
3S 2200 mAh 'shorty' battery 75 x 34 x 26.5 mm, 137 g; ball 67 mm. GUESS: weights of the rest, wall and gap sizes."""
import capacity as c, honest as h, cost_benefit as cb
from sim import generate_match_trace
BALL, WALL, GAP, WHEEL_W, WHEEL_D, MOTOR_L, MOTOR_D, BAT = 72, 3, 3, 20, 80, 65, 25, 34
def pack(balls, side_by_side):
    lanes = balls if side_by_side else 1; deep = 1 if side_by_side else balls
    house_w = lanes * BALL + (lanes + 1) * WALL; drive_w = 2 * MOTOR_L + 2 * (GAP + WHEEL_W)
    house_l = 30 + deep * BALL + WALL                        # 30 mm of mouth and gate in front
    beside = house_w + 2 * (GAP + WHEEL_W) <= drive_w        # can the wheels reach forward past the ball box?
    axle = house_l + (GAP + MOTOR_D / 2 if beside else GAP + WHEEL_D / 2)
    return max(house_w, drive_w), axle + max(WHEEL_D / 2, MOTOR_D / 2 + BAT + WALL)
for n, b, s in (('one ball', 1, True), ('two, side by side', 2, True), ('two, in a row', 2, False)): print(n.ljust(20), 'width %.0f x length %.0f mm' % pack(b, s))
print('height: ball box %d, wheel %d, electronics over the motors about %d mm' % (BALL + 2 * WALL, WHEEL_D, WHEEL_D / 2 + MOTOR_D / 2 + 26.5 + 8))
parts = dict(motors=208, battery=137, wheels=80, electronics=60, camera=20, gate_servos=26, plastic=330, rollers_wires_screws=90)
print('empty weight about', sum(parts.values()), 'g')
old = c.Drive
def use(rpm, tq, stall, wheel, mass, hotel):
    c.MOTORS['x'] = (rpm, tq); c.STALL_A, c.IDLE_A, c.HOTEL_W = stall, .3, hotel; c.MASS.update({1: mass - .04, 2: mass}); c.BATTERY['2200 mAh'] = (19.5, 0)
    c.Drive = lambda mo, w, m, v=9.9: old('x', wheel, mass + .116, v)
if __name__ == '__main__':
    tr = generate_match_trace(300, 11)
    for label, a in (('25D HP 20:1, 80 mm wheel', (500, 7.4, 5., 80)), ('25D HP 10:1, 80 mm wheel', (1000, 3.9, 5., 80)), ('25D medium power 20:1', (380, 3.2, 1.8, 80))):
        for m in (.95, 1.4):
            use(*a, m, 4.0)
            for v in (2.0, 2.5):
                d = c.Drive('x', 0, 0, v)
                if d.vtop < v - .35: continue
                r = h.season(1, 2, v, 20); o = h.season(1, 1, v, 20); b = cb.score(2, 1, 'small', tr)
                print(f"{label:<26} {m:.2f} kg limit {v}: really {d.vtop:.2f} m/s, 2 m/s in {next((i/100 for i,u in enumerate(d.up) if u[0]>=min(1.9,d.vtop*.95)),9):.1f} s | first {r['first']:.1f}/{r['first95']:.1f} | open left {r['openleft']:.0f}% wall left {r['wallleft']:.0f}% late {r['late']:.0f}% | one ball: open left {o['openleft']:.0f}% | about {b['hrs']:.1f} h")
    import math
    print('\nchanging ends: 15 m to the net, 1.5 m past it, 15 m back:', *(f'{v} m/s {32/v:.0f} s' for v in (1., 1.5, 2.)))
    for x in (.7, 1., 1.5): print(f'  {x} m outside the post the two 110 degree cameras miss a {2*x*math.tan(math.radians(35)):.1f} m stretch')
