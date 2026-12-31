"""One ball on board or two? Searches motor, wheel, robot count and battery for match play.

Court and points come from sim.py. Motors are Pololu 37D 12 V gearmotors (published no-load speed,
stall torque, stall current 5.5 A). Driving follows the motor's own speed-torque line, so nothing
assumes a top speed. Every point: k balls (1 or 2) have strayed, the player needs k balls back, and
the robots return to their waiting spots. Robots never move during a point.
Timing and energy only: no ball physics. GUESS = nobody has measured it.
"""
import itertools, math, sys
from functools import lru_cache
import numpy as np
from sim import GREEN_ZONES, generate_match_trace, in_red_zone

MOTORS = {'10:1': (1000, 4.9), '19:1': (530, 8.5), '30:1': (330, 14.0), '50:1': (200, 21.0)}  # rpm, kg cm
STALL_A, IDLE_A, VOLT = 5.5, 0.2, 12.0
MASS = {1: 2.2, 2: 2.5}       # GUESS kg with small battery, without balls
BALL = 0.058
CRR = 0.05                    # from the Gemini notes
GRIP = 0.6 * 0.65             # GUESS friction x share of weight on the driven wheels
AMAX_CARRY = 3.0              # GUESS m/s2 before balls or robot get upset
HOTEL_W = 2.5                 # from the Gemini notes: computer, radio, sensors
SEE_S, INTAKE_S, RELEASE_S, TURN_S = 0.1, 0.5, 0.3, 0.3   # all but the first are GUESS
STANDOFF = 2.0
BATTERY = {'2200 mAh': (19.5, 0.0), '5000 mAh': (44.4, 0.2)}   # usable Wh at 80%, extra kg
POINTS_PER_H = 90


class Drive:
    def __init__(self, motor, wheel_mm, mass, cap_v=9.9):
        rpm, tq = MOTORS[motor]
        self.r, self.m = wheel_mm / 2000, mass
        self.v0 = min(rpm * 2 * math.pi / 60 * self.r, 99)
        self.f0 = 2 * tq * 0.0980665 / self.r         # both motors, stall force at the ground
        self.cap = cap_v
        dt, v, x, e, self.up = 0.01, 0.0, 0.0, 0.0, [(0, 0, 0)]
        lim = min(self.f0 * 0.5, GRIP * mass * 9.81, mass * (AMAX_CARRY + CRR * 9.81))  # half stall at most
        self.peak = 0
        for _ in range(1500):
            f = min(lim, self.f0 * (1 - v / self.v0))
            if v >= cap_v: f = CRR * mass * 9.81
            a = f / mass - CRR * 9.81
            i = 2 * (IDLE_A + (STALL_A - IDLE_A) * f / self.f0)
            volts = VOLT * min(1, max(v, 0) / self.v0 + f / self.f0)
            p = i * volts / 0.9                        # 90% motor driver
            self.peak = max(self.peak, p)
            v = max(0, v + a * dt); x += v * dt; e += p * dt
            self.up.append((v, x, e))
        self.brake = min(GRIP * 9.81, AMAX_CARRY)
        self.memo = {}
        self.vtop = v

    def go(self, d):
        """Seconds and joules to drive d meters from rest to rest."""
        key = round(d, 2)
        if key not in self.memo:
            lo, hi = 0, len(self.up) - 1
            while lo < hi:
                mid = (lo + hi + 1) // 2
                v, x, _ = self.up[mid]
                if x + v * v / 2 / self.brake <= key: lo = mid
                else: hi = mid - 1
            v, x, e = self.up[lo]
            self.memo[key] = (lo * 0.01 + v / self.brake + (key - x - v * v / 2 / self.brake) / max(v, .3), e)
        return self.memo[key]


def dist(a, b): return math.hypot(a[0] - b[0], a[1] - b[1])
ZONES = {k: tuple(map(float, v)) for k, v in GREEN_ZONES.items()}


def leave(p):
    z = min(ZONES.values(), key=lambda q: dist(p, q)); d = dist(p, z)
    for i in range(41):
        q = (p[0] + (z[0] - p[0]) * i / 40, p[1] + (z[1] - p[1]) * i / 40)
        if not in_red_zone(np.array(q)): return d * i / 40, z
    return d, z


def play_point(drv, cap, pos, stock, strays, me, both):
    """Try every order of jobs for every robot; keep the best mix of first ball and clear court."""
    k, n, best = len(strays), len(pos), None
    def rec(p, s, t, e, given, first, second, left):
        nonlocal best
        if best and max(t) + (first or 0) >= best[0]: return
        if not left and given == k:
            end, ee, park = 0, list(e), []
            for r in range(n):
                d, z = leave(p[r])
                full = drv.go(dist(p[r], z)); ee[r] += full[1]; park.append(z)
                if d > 0: end = max(end, t[r] + drv.go(d + 0.3)[0])
            score = first + end
            if best is None or score < best[0]: best = (score, first, second, end, ee, park, list(s))
            return
        for r in range(n):
            if given < k and s[r] > 0:
                d = max(0, dist(p[r], me) - STANDOFF); g = min(s[r], k - given)
                f = STANDOFF / max(dist(p[r], me), STANDOFF)
                q = (me[0] + (p[r][0] - me[0]) * f, me[1] + (p[r][1] - me[1]) * f)
                go = drv.go(d); tt = t[r] + go[0] + RELEASE_S + (TURN_S if e[r] else 0)
                for gg in {1, g}:
                    t2 = tt + (gg - 1) * RELEASE_S
                    rec(p[:r] + [q] + p[r+1:], s[:r] + [s[r]-gg] + s[r+1:], t[:r] + [t2] + t[r+1:], e[:r] + [e[r]+go[1]+.01] + e[r+1:],
                        given + gg, tt if first is None else min(first, tt), max(second or 0, t2), left)
            if s[r] < cap:
                for j in left:
                    go = drv.go(dist(p[r], strays[j])); tt = t[r] + go[0] + INTAKE_S + (TURN_S if e[r] else 0)
                    rec(p[:r] + [strays[j]] + p[r+1:], s[:r] + [s[r]+1] + s[r+1:], t[:r] + [tt] + t[r+1:], e[:r] + [e[r]+go[1]+.01] + e[r+1:],
                        given, first, second, left - {j})
    rec(list(pos), list(stock), [SEE_S] * n, [0.0] * n, 0, None, None, frozenset(range(k)))
    return best


def season(drv, cap, n, stock, trace):
    spots = ['BL', 'BR'] if n == 2 else ['BL']
    pos, st = [ZONES[s] for s in spots], list(stock)
    F, S, C, E = [], [], [], [0.0] * n
    for pt in trace:
        me = tuple(map(float, pt['player_pos'])); strays = [tuple(map(float, b['final_pos'])) for b in pt['balls']]
        r = play_point(drv, cap, pos, st, strays, me, None)
        _, first, second, end, ee, park, st = r
        # walk back around the outside to the back corner nearest the player, slowly and off the clock
        for i in range(n):
            home = ZONES[spots[i]]; d = abs(park[i][0] - home[0]) + abs(park[i][1] - home[1])
            E[i] += ee[i] + drv.go(d)[1] * 0.7
        pos = [ZONES[s] for s in spots]
        F.append(first); S.append(second); C.append(end)
    q = lambda x, p: float(np.percentile(x, p))
    watts = max(E) / len(trace) * POINTS_PER_H / 3600 + HOTEL_W
    return dict(first=q(F, 50), first95=q(F, 95), last=q(S, 50), clear=q(C, 50), clear95=q(C, 95), miss=100 * float(np.mean(np.array(C) > 15)), watts=watts)


CASES = [('1 robot, 1 ball', 1, 1, [1]), ('1 robot, 2 balls', 2, 1, [2]), ('2 robots, 1 ball each', 1, 2, [1, 1]), ('2 robots, room for 2 each', 2, 2, [1, 1])]

if __name__ == '__main__':
    small = generate_match_trace(80, 7); big = generate_match_trace(600, 11)
    for name, cap, n, st in CASES:
        rows = []
        for mo in MOTORS:
            for w in (80, 100, 120, 150):
                d = Drive(mo, w, MASS[cap] + BALL * cap)
                r = season(d, cap, n, st, small); rows.append((r['first'] + r['clear95'], mo, w, d, r))
        rows.sort(key=lambda x: x[0])
        print('\n==', name)
        for s, mo, w, d, r in rows[:4] + rows[-1:]: print(f"  {mo:>5} {w} mm  top {d.vtop:.1f} m/s peak {d.peak:3.0f} W | first {r['first']:.1f} clear {r['clear']:.1f}/{r['clear95']:.1f} | {r['watts']:.1f} W")
        _, mo, w, d, _ = rows[0]
        r = season(d, cap, n, st, big)
        print(f"  BEST {mo} {w} mm: first {r['first']:.1f}/{r['first95']:.1f}  all balls {r['last']:.1f}  clear {r['clear']:.1f}/{r['clear95']:.1f}  over 15 s {r['miss']:.1f}%  avg {r['watts']:.1f} W")
        for b, (wh, extra) in BATTERY.items():
            d2 = Drive(mo, w, MASS[cap] + BALL * cap + extra); r2 = season(d2, cap, n, st, small)
            print(f"     {b}: {wh / r2['watts']:.1f} h, clear {r2['clear95']:.1f} s bad day")
