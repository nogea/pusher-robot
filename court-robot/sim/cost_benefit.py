"""Parts cost per robot against match performance. The dock is a separate fixed cost and is left out.

Prices in US dollars, read 2026-12-30. S = seen on a shop or marketplace page, G = my guess.
'one' is a first robot from US shops. 'batch' is each robot in a run of about 100, assembly included.
"""
import math
import numpy as np
import capacity as c
from sim import generate_match_trace

#        item                              one    src  batch  src
BASE = [('2 motors with encoders',        121.90, 'S', 20, 'G'),   # Pololu 4751; Alibaba JGB37-520 about 5-12 each plus freight
        ('motor drivers',                  25.90, 'S', 4, 'G'),
        ('Wi-Fi control board',            19.95, 'S', 10, 'G'),
        ('distance sensor',                14.95, 'S', 3, 'G'),
        ('motion sensor',                  29.50, 'S', 3, 'G'),
        ('wheels, hubs, tires, brackets',  35.00, 'G', 9, 'G'),
        ('plastic body, about 1 kg',       20.00, 'G', 15, 'G'),
        ('wiring, switch, fuse, screws',   25.00, 'G', 8, 'G'),
        ('charger',                        15.00, 'G', 6, 'G'),
        ('assembly and testing',            0.00, 'G', 20, 'G')]
BATT = {'small': (20.0, 9.0), 'large': (37.99, 16.0)}
GATE = (9.95, 3.0)                        # one small servo; two balls need two, so one can leave at a time
LONGER = (3.0, 2.0)                       # extra plastic for the second ball
def cost(cap, batt):
    one = sum(x[1] for x in BASE) + BATT[batt][0] + cap * GATE[0] + (LONGER[0] if cap == 2 else 0)
    many = sum(x[3] for x in BASE) + BATT[batt][1] + cap * GATE[1] + (LONGER[1] if cap == 2 else 0)
    return one, many

HOME = {1: ['BL'], 2: ['BL', 'BR'], 3: ['BL', 'BR', 'FR']}
def carrier(cap, n, batt, tr, motor='19:1', wheel=120, v=2.5):
    d = c.Drive(motor, wheel, c.MASS[cap] + c.BALL * cap + c.BATTERY[{'small': '2200 mAh', 'large': '5000 mAh'}[batt]][1], v)
    st = [2] if (cap, n) == (2, 1) else [1] * n
    F, S, C, E = [], [], [], [0.0] * n
    home = [c.ZONES[z] for z in HOME[n]]; stock = list(st)
    for pt in tr:
        me = tuple(map(float, pt['player_pos'])); sb = [tuple(map(float, b['final_pos'])) for b in pt['balls']]
        _, f, s, end, ee, park, stock = c.play_point(d, cap, list(home), stock, sb, me, None)
        for i in range(n): E[i] += ee[i] + d.go(abs(park[i][0] - home[i][0]) + abs(park[i][1] - home[i][1]))[1] * .7
        F.append(f); S.append(s); C.append(end)
    return F, S, C, max(E) / len(tr)

def pusher(n, batt, tr, v=2.5):
    extra = c.BATTERY[{'small': '2200 mAh', 'large': '5000 mAh'}[batt]][1]
    d, slow = c.Drive('19:1', 120, 2.0 + extra, v), c.Drive('19:1', 120, 2.06 + extra, 1.5)
    home = [c.ZONES[z] for z in HOME[n]]; F, S, C, E = [], [], [], [0.0] * n
    for pt in tr:
        me = tuple(map(float, pt['player_pos'])); t, p, got = [c.SEE_S] * n, list(home), []
        todo = [tuple(map(float, b['final_pos'])) for b in pt['balls']]
        while todo:
            def job(i, b):
                D = max(c.dist(b, me), .01); away = ((b[0] - me[0]) / D, (b[1] - me[1]) / D)
                to = (p[i][0] - b[0], p[i][1] - b[1]); L = max(math.hypot(*to), .01)
                turn = math.acos(max(-1, min(1, (to[0] * away[0] + to[1] * away[1]) / L)))
                a, q = d.go(L + .35 * turn), slow.go(max(0, D - c.STANDOFF))
                k = min(1, c.STANDOFF / D)
                return t[i] + a[0] + q[0] + c.TURN_S, a[1] + q[1], (me[0] + (b[0] - me[0]) * k, me[1] + (b[1] - me[1]) * k)
            i, j = min(((i, j) for i in range(n) for j in range(len(todo))), key=lambda z: job(z[0], todo[z[1]])[0])
            t[i], e, p[i] = job(i, todo.pop(j)); E[i] += e; got.append(t[i])
        end = 0
        for i in range(n):
            x, z = c.leave(p[i]); E[i] += d.go(c.dist(p[i], z))[1] + .7 * d.go(abs(z[0] - home[i][0]) + abs(z[1] - home[i][1]))[1]
            if t[i] > c.SEE_S: end = max(end, t[i] + (d.go(x + .3)[0] if x else 0))
        F.append(min(got)); S.append(max(got)); C.append(end)
    return F, S, C, max(E) / len(tr)

CASES = [(cap, n) for n in (1, 2, 3) for cap in (0, 1, 2) if not (n == 3 and cap == 2)]
def score(cap, n, batt, tr):
    F, S, C, j = pusher(n, batt, tr) if cap == 0 else carrier(cap, n, batt, tr)
    hrs = {'small': 19.5, 'large': 44.4}[batt] / (j * c.POINTS_PER_H / 3600 + c.HOTEL_W); C = np.array(C)
    return dict(first=np.median(F), first95=np.percentile(F, 95), all95=np.percentile(S, 95), clear=np.median(C), clear95=np.percentile(C, 95), m15=100 * np.mean(C > 15), m20=100 * np.mean(C > 20), hrs=hrs)
def name(cap, n): return f"{n} x {['pushes', 'holds 1', 'holds 2'][cap]}"

def main():
    tr = generate_match_trace(400, 11)
    print('config         battery | parts: one-off  batch | first typ/bad  all bad | clear typ/bad | >15s  >20s | hours')
    for cap, n in CASES:
        for b in BATT:
            r = score(cap, n, b, tr); one, many = cost(cap, b)
            print(f"{name(cap, n):<14} {b:<7} | {n*one:7.0f} {n*many:7.0f}     | {r['first']:5.1f} {r['first95']:5.1f}  {r['all95']:5.1f}  | {r['clear']:5.1f} {r['clear95']:5.1f}  | {r['m15']:4.0f}% {r['m20']:4.0f}% | {r['hrs']:.1f}")
    print('\n% of points over 15 s (and over 20 s) if a guess is wrong, small battery')
    share = lambda q: [p for p in generate_match_trace(1500, 5)]
    big = generate_match_trace(1500, 5); one = [p for p in big if len(p['balls']) == 1]; two = [p for p in big if len(p['balls']) == 2]
    def line(label, t):
        print(label.ljust(36), *(f"{name(*k)}: {r['m15']:.0f} ({r['m20']:.0f})".ljust(21) for k in CASES for r in [score(*k, 'small', t)]))
    line('as guessed', tr); line('two strays on 20% of points', one[:240] + two[:60]); line('two strays on 60% of points', one[:120] + two[:180])
    old = c.INTAKE_S, c.RELEASE_S, c.TURN_S, c.GRIP
    c.INTAKE_S = 1.5; line('pickup takes 1.5 s', tr)
    c.INTAKE_S, c.RELEASE_S, c.TURN_S, c.GRIP = 1.5, 1.0, 1.0, .2; line('everything goes badly', tr)
    c.INTAKE_S, c.RELEASE_S, c.TURN_S, c.GRIP = old

if __name__ == '__main__': main()
