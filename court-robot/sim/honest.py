"""Match timing with the easy assumptions removed (after the critique of 2026-12-30).

Changes from capacity.py: strays also lie at the net and fence; the player is wherever the point ended;
pickup takes 1 s in the open and 4 s at a net or fence, with 3% and 28% misses (older court-sim numbers);
the robot keeps 1 m from the player; its trip home counts, and it starts the next point from whichever
corner it reached. It plans ahead and leaves balls it can't fetch in time ("better to forget a ball").
Still guesses: ball layout, player positions, seeing and deciding time. No ball physics.
"""
import itertools, math, sys
import numpy as np
import capacity as c
Z = list(c.ZONES.values()); d = c.dist
SEE, OPEN, WALL, F_OPEN, F_WALL, RETRY = .5, 1., 4., .03, .28, 3.
P = lambda x, q: float(np.percentile(x, q)) if len(x) else float('nan')

def world(n, seed, share_wall=.6, two=.35):
    r = np.random.default_rng(seed); out = []
    for _ in range(n):
        s = []
        for _ in range(1 + (r.random() < two)):
            u = r.random()
            if u < share_wall * .45: s.append((r.uniform(-5, 5), r.uniform(.05, .3), True))
            elif u < share_wall: s.append((r.uniform(-7, 7), r.uniform(17.9, 18.2), True))
            else: s.append((r.uniform(-6, 6), r.uniform(.6, 16.5), False))
        out.append((( r.uniform(-4, 4), r.uniform(9, 14)), s))
    return out

def leg(drv, a, b, me):
    """Drive a to b, bending round a 1 m circle about the player."""
    L = d(a, b)
    if L < .01: return 0.
    t = max(0, min(1, ((me[0]-a[0])*(b[0]-a[0]) + (me[1]-a[1])*(b[1]-a[1])) / L**2))
    near = d(me, (a[0]+t*(b[0]-a[0]), a[1]+t*(b[1]-a[1])))
    if near < 1 and 0 < t < 1: L += 2 * (math.hypot(L/2, 1 - near) - L/2) + .3
    return drv.go(L)[0]

def season(n, cap, v, limit, skip=False, seed=3, pts=700, roll=0., **kw):
    """limit: seconds after the point by which robots must be in a corner."""
    drv = c.Drive('19:1', 120, c.MASS[cap] + .2 + cap * c.BALL, v); r = np.random.default_rng(seed + 50)
    pos = [Z[2], Z[3]][:n]; stock = [2] if (n, cap) == (1, 2) else [1] * n
    first, late, open_all, open_left, wall_all, wall_left, overrun = [], 0, 0, 0, 0, 0, []
    for me, s in world(pts, seed, **kw):
        t, p, st = [SEE] * n, list(pos), list(stock)
        i = min(range(n), key=lambda k: (st[k] == 0, d(p[k], me)))
        if st[i]:                                            # hand over what it holds, up to the number of strays
            D = d(p[i], me); f = min(1, c.STANDOFF / D); q = (me[0]+(p[i][0]-me[0])*f, me[1]+(p[i][1]-me[1])*f)
            t[i] += leg(drv, p[i], q, me) + c.RELEASE_S; p[i] = q; g = min(st[i], len(s)); st[i] -= g; first.append(t[i] + roll)
        plan = lambda b: (WALL * (1 + F_WALL) + F_WALL * RETRY if b[2] else OPEN)
        todo = [b for b in s if not (skip and b[2])]
        while todo:                                           # quickest job that still leaves time to get off
            best = None
            for k in range(n):
                if st[k] >= cap: continue
                for b in todo:
                    a = t[k] + leg(drv, p[k], b, me) + c.TURN_S + plan(b); home = min(leg(drv, b, z, me) for z in Z)
                    if a + home <= limit and (best is None or a < best[0]): best = (a, k, b)
            if not best: break
            _, k, b = best; t[k] += leg(drv, p[k], b, me) + c.TURN_S + (WALL if b[2] else OPEN); p[k] = b[:2]; todo.remove(b); got = True
            while r.random() < (F_WALL if b[2] else F_OPEN):
                if t[k] + RETRY + min(leg(drv, b, z, me) for z in Z) > limit: got = False; break
                t[k] += RETRY
            if got: st[k] += 1; s = [x for x in s if x is not b]
        for b in s:
            if b[2]: wall_left += 1
            else: open_left += 1
        end = 0
        for k in range(n):
            z = min(range(4), key=lambda j: leg(drv, p[k], Z[j], me) + (9 if n == 2 and k and Z[j] == p[0] else 0)); t[k] += leg(drv, p[k], Z[z], me)
            spare = max(0, limit - t[k]); goal = Z[2 + k]     # drift on towards a back corner if time allows
            if drv.go(abs(goal[0]-Z[z][0]) + abs(goal[1]-Z[z][1]))[0] < spare: z = 2 + k
            p[k] = Z[z]; end = max(end, t[k])
        pos = p; overrun.append(end)
        stock = [2] if (n, cap) == (1, 2) else [1] * n        # balls come back through play
    W = [b for _, s in world(pts, seed, **kw) for b in s]; nw = sum(b[2] for b in W)
    return dict(first=P(first, 50), first95=P(first, 95), openleft=100 * open_left / max(1, len(W) - nw), wallleft=100 * wall_left / max(1, nw), end=P(overrun, 50), end95=P(overrun, 95), late=100 * np.mean(np.array(overrun) > limit))

def row(label, **k):
    r = season(**k); print(f"{label:<40} first {r['first']:.1f}/{r['first95']:.1f} | left lying: in the open {r['openleft']:3.0f}%, net/fence {r['wallleft']:3.0f}% | home by {r['end']:.0f}/{r['end95']:.0f} s | late {r['late']:.0f}%")
if __name__ == '__main__':
    for limit in (15, 20):
        print(f'\nMust be in a corner {limit} s after the point')
        for n in (1, 2):
            for cap in (1, 2):
                for v in (1.5, 2.0, 2.5, 3.0): row(f'{n} robot(s) hold {cap}, {v} m/s', n=n, cap=cap, v=v, limit=limit)
        row('1 robot holds 2, 2.0 m/s, open balls only', n=1, cap=2, v=2.0, limit=limit, skip=True)
        row('1 robot holds 2, 2.5 m/s, open balls only', n=1, cap=2, v=2.5, limit=limit, skip=True)
    print('\nother layouts, 1 robot holds 2, 2.0 m/s, 20 s')
    for w in (.2, .4, .8): row(f'{w:.0%} of strays at net/fence', n=1, cap=2, v=2.0, limit=20, share_wall=w)
    for v0 in (1., 1.5, 2.): 
        for a in (.3, .5): 
            u = v0*v0 - 2*a*2; print(f'ball let go 2 m away at {v0} m/s, slowing {a}: ' + (f'{(v0-math.sqrt(u))/a:.1f} s, arrives at {math.sqrt(u):.1f} m/s' if u > 0 else f'stops {2-v0*v0/2/a:.1f} m short'))
