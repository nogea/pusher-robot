from dataclasses import dataclass
from typing import Dict, List, Optional
import numpy as np


# ==============================================================================
# 1. DATA CONTRACTS (Hardware, Observations, Commands)
# ==============================================================================

@dataclass
class HardwareConfig:
    name: str
    n_robots: int = 2
    mass_kg: float = 2.0
    v_sprint: float = 2.5        # m/s empty
    v_loaded: float = 1.5        # m/s pushing ball
    accel: float = 2.5           # m/s^2
    c_rr: float = 0.05           # rolling resistance on hard court
    efficiency: float = 0.55     # drivetrain + motor + ESC
    idle_power_w: float = 2.5    # MCU + radio + IMU + ToF
    battery_wh: float = 19.5     # usable Wh (e.g., 3S 2200mAh @ 80% DoD)
    standoff_m: float = 2.0      # nudge release distance from player
    slip_prob: float = 0.02      # probability of ball slip per second of pushing
    vision_delay_s: float = 0.1  # dock-to-robot latency


@dataclass
class BallState:
    ball_id: int
    pos: np.ndarray              # [x, y] in meters
    vel: np.ndarray              # [vx, vy] in m/s
    is_settled: bool = False
    delivered: bool = False


@dataclass
class RobotState:
    robot_id: int
    pos: np.ndarray
    speed: float = 0.0
    status: str = "idle"         # idle | sprinting | pushing | retreating | speculative
    ball_in_cradle: bool = False
    energy_j: float = 0.0
    peak_power_w: float = 0.0
    active_time_s: float = 0.0
    distance_m: float = 0.0
    retries: int = 0


@dataclass
class Observation:
    t: float
    point_over: bool
    player_pos: np.ndarray
    balls: List[BallState]
    robots: List[RobotState]


@dataclass
class Command:
    action: str                  # IDLE | SPRINT_TO | PUSH_BALL | RETREAT | SPECULATE_TO
    target_pos: Optional[np.ndarray] = None
    ball_id: Optional[int] = None


# Half-court geometry: active Red Zone is x in [-5.49, 5.49], y in [0, 11.89]
GREEN_ZONES = {
    "FL": np.array([-6.4, 0.5]),
    "FR": np.array([6.4, 0.5]),
    "BL": np.array([-6.4, 15.0]),
    "BR": np.array([6.4, 15.0]),
}
RED_X_LIMIT = 5.49   # doubles sideline
RED_Y_LIMIT = 11.89  # baseline


def in_red_zone(pos: np.ndarray) -> bool:
    return abs(pos[0]) <= RED_X_LIMIT and 0.0 <= pos[1] <= RED_Y_LIMIT


# ==============================================================================
# 2. WORKLOAD GENERATOR (Reproducible Match Trace)
# ==============================================================================

def generate_match_trace(n_points: int = 400, seed: int = 42) -> List[dict]:
    rng = np.random.default_rng(seed)
    trace = []
    for _ in range(n_points):
        n_balls = 1 if rng.random() < 0.65 else 2
        balls = []
        for b_idx in range(n_balls):
            final_x = rng.uniform(-4.5, 4.5)
            final_y = rng.uniform(0.6, 12.5)
            # Ball rolls for 1.5s before settling (lets strategies speculate)
            roll_dir = rng.uniform(-1.0, 1.0, size=2)
            roll_dir /= (np.linalg.norm(roll_dir) + 1e-6)
            start_pos = np.array([final_x, final_y]) - roll_dir * 2.5
            start_pos[1] = np.clip(start_pos[1], 0.3, 14.0)
            balls.append({
                "id": b_idx,
                "start_pos": start_pos,
                "final_pos": np.array([final_x, final_y]),
                "settle_time": 1.5,
            })
        trace.append({
            "player_pos": np.array([0.0, 12.0]),
            "balls": balls,
            "point_over_time": 1.5,
        })
    return trace


# ==============================================================================
# 3. SIMULATOR ENGINE (Timing + Energy + Scorecard)
# ==============================================================================

class CourtSimulator:
    def __init__(self, hw: HardwareConfig, dt: float = 0.1):
        self.hw = hw
        self.dt = dt
        self.rng = np.random.default_rng(123)

    def _move_towards(self, robot: RobotState, target: np.ndarray, v_max: float) -> bool:
        diff = target - robot.pos
        dist = float(np.linalg.norm(diff))
        if dist < 0.08:
            robot.pos = target.copy()
            robot.speed = 0.0
            return True

        # Trapezoidal braking check
        d_stop = (robot.speed ** 2) / (2.0 * self.hw.accel)
        if dist <= d_stop:
            new_speed = max(0.0, robot.speed - self.hw.accel * self.dt)
        else:
            new_speed = min(v_max, robot.speed + self.hw.accel * self.dt)

        step_dist = min(dist, 0.5 * (robot.speed + new_speed) * self.dt)
        robot.pos = robot.pos + (diff / dist) * step_dist
        robot.distance_m += step_dist

        # Mechanical + electrical power integration
        accel_actual = max(0.0, (new_speed - robot.speed) / self.dt)
        f_rr = self.hw.c_rr * self.hw.mass_kg * 9.81
        p_mech = (self.hw.mass_kg * accel_actual + f_rr) * max(robot.speed, new_speed)
        p_elec = (p_mech / self.hw.efficiency) + self.hw.idle_power_w

        robot.peak_power_w = max(robot.peak_power_w, p_elec)
        robot.energy_j += p_elec * self.dt
        robot.active_time_s += self.dt
        robot.speed = new_speed
        return False

    def run_trace(self, trace: List[dict], strategy) -> dict:
        init_zones = [GREEN_ZONES["FL"], GREEN_ZONES["BR"], GREEN_ZONES["FR"], GREEN_ZONES["BL"]]
        robots = [
            RobotState(robot_id=i, pos=init_zones[i % len(init_zones)].copy())
            for i in range(self.hw.n_robots)
        ]

        first_ball_deliveries, red_zone_clears = [], []
        deadline_misses = 0

        for pt in trace:
            strategy.reset_point()
            t = 0.0
            balls = [
                BallState(ball_id=b["id"], pos=b["start_pos"].copy(), vel=np.zeros(2))
                for b in pt["balls"]
            ]
            player_pos = pt["player_pos"].copy()
            first_deliv_t, red_clear_t = None, None

            for r in robots:
                r.status, r.ball_in_cradle, r.speed = "idle", False, 0.0

            max_t = 35.0
            while t < max_t:
                # Update rolling balls
                for b, b_spec in zip(balls, pt["balls"]):
                    if not b.delivered and not b.is_settled:
                        if t >= b_spec["settle_time"]:
                            b.pos, b.vel, b.is_settled = b_spec["final_pos"].copy(), np.zeros(2), True
                        else:
                            alpha = t / b_spec["settle_time"]
                            b.pos = (1 - alpha) * b_spec["start_pos"] + alpha * b_spec["final_pos"]
                            b.vel = (b_spec["final_pos"] - b_spec["start_pos"]) / b_spec["settle_time"]

                point_over = t >= (pt["point_over_time"] + self.hw.vision_delay_s)
                obs = Observation(t=t, point_over=point_over, player_pos=player_pos, balls=balls, robots=robots)
                commands = strategy.decide(obs)

                for r in robots:
                    cmd = commands.get(r.robot_id, Command("IDLE"))
                    if cmd.action == "IDLE":
                        r.status, r.speed = "idle", 0.0
                        r.energy_j += self.hw.idle_power_w * self.dt
                    elif cmd.action in ("SPRINT_TO", "RETREAT", "SPECULATE_TO"):
                        r.status = cmd.action.lower()
                        v_lim = self.hw.v_sprint if cmd.action != "SPECULATE_TO" else self.hw.v_loaded
                        self._move_towards(r, cmd.target_pos, v_lim)
                    elif cmd.action == "PUSH_BALL":
                        b = balls[cmd.ball_id]
                        if b.delivered:
                            r.status = "idle"
                            r.energy_j += self.hw.idle_power_w * self.dt
                            continue
                        vec = player_pos - b.pos
                        dist_bp = float(np.linalg.norm(vec))
                        if dist_bp <= self.hw.standoff_m:
                            b.delivered, r.ball_in_cradle = True, False
                            if first_deliv_t is None:
                                first_deliv_t = t - pt["point_over_time"]
                        else:
                            dir_bp = vec / dist_bp
                            if not r.ball_in_cradle:
                                r.status = "sprinting"
                                if self._move_towards(r, b.pos - dir_bp * 0.25, self.hw.v_sprint):
                                    r.ball_in_cradle = True
                            else:
                                r.status = "pushing"
                                deliv_pt = player_pos - dir_bp * self.hw.standoff_m
                                if self.rng.random() < (self.hw.slip_prob * self.dt):
                                    r.ball_in_cradle = False
                                    r.retries += 1
                                    b.pos = b.pos + self.rng.uniform(-0.4, 0.4, size=2)
                                else:
                                    arrived = self._move_towards(r, deliv_pt, self.hw.v_loaded)
                                    b.pos = r.pos + dir_bp * 0.15
                                    if arrived:
                                        b.delivered, r.ball_in_cradle = True, False
                                        if first_deliv_t is None:
                                            first_deliv_t = t - pt["point_over_time"]

                if all(b.delivered for b in balls) and all(not in_red_zone(r.pos) for r in robots):
                    red_clear_t = t - pt["point_over_time"]
                    break
                t += self.dt

            first_ball_deliveries.append(max(0.0, first_deliv_t or max_t))
            red_zone_clears.append(max(0.0, red_clear_t or max_t))
            if (red_clear_t or max_t) > 15.0:
                deadline_misses += 1

        # Match-level energy & runtime (assuming 90 points/hr cadence)
        match_hours = len(trace) / 90.0
        avg_robot_wh = np.mean([r.energy_j for r in robots]) / 3600.0
        sim_active_hrs = np.mean([r.active_time_s for r in robots]) / 3600.0
        total_wh = avg_robot_wh + self.hw.idle_power_w * max(0.0, match_hours - sim_active_hrs)
        avg_power_w = total_wh / match_hours
        runtime_hrs = self.hw.battery_wh / avg_power_w

        return {
            "config": f"{self.hw.name} | {strategy.name}",
            "p50_deliv_s": float(np.median(first_ball_deliveries)),
            "p95_deliv_s": float(np.percentile(first_ball_deliveries, 95)),
            "p50_clear_s": float(np.median(red_zone_clears)),
            "p95_clear_s": float(np.percentile(red_zone_clears, 95)),
            "miss_rate_pct": 100.0 * deadline_misses / len(trace),
            "peak_power_w": float(max(r.peak_power_w for r in robots)),
            "runtime_hrs": float(runtime_hrs),
            "km_per_match": float(np.mean([r.distance_m for r in robots]) / 1000.0 * (2.0 / match_hours)),
        }


# ==============================================================================
# 4. PLUGGABLE STRATEGIES
# ==============================================================================

class BaselinePusherStrategy:
    """Waits for point_over, assigns closest idle robot to each ball, retreats to nearest Green Zone."""
    def __init__(self):
        self.name = "Baseline (No Speculation)"
        self.assignments: Dict[int, int] = {}

    def reset_point(self):
        self.assignments.clear()

    def _nearest_green(self, pos: np.ndarray) -> np.ndarray:
        return min(GREEN_ZONES.values(), key=lambda g: float(np.linalg.norm(g - pos)))

    def decide(self, obs: Observation) -> Dict[int, Command]:
        if not obs.point_over:
            return {r.robot_id: Command("IDLE") for r in obs.robots}

        unassigned_balls = [b for b in obs.balls if not b.delivered and b.ball_id not in self.assignments.values()]
        free_robots = [r for r in obs.robots if r.robot_id not in self.assignments]
        for b in unassigned_balls:
            if not free_robots:
                break
            best_r = min(free_robots, key=lambda r: float(np.linalg.norm(r.pos - b.pos)))
            self.assignments[best_r.robot_id] = b.ball_id
            free_robots.remove(best_r)

        cmds = {}
        for r in obs.robots:
            if r.robot_id in self.assignments:
                b = obs.balls[self.assignments[r.robot_id]]
                if not b.delivered:
                    cmds[r.robot_id] = Command("PUSH_BALL", ball_id=b.ball_id)
                else:
                    del self.assignments[r.robot_id]
                    cmds[r.robot_id] = Command("RETREAT", target_pos=self._nearest_green(r.pos))
            else:
                cmds[r.robot_id] = (
                    Command("RETREAT", target_pos=self._nearest_green(r.pos))
                    if in_red_zone(r.pos) else Command("IDLE")
                )
        return cmds


class SpeculativeYellowZoneStrategy(BaselinePusherStrategy):
    """Pre-positions along the Yellow Zone perimeter while balls roll; exits to nearest Yellow edge."""
    def __init__(self):
        super().__init__()
        self.name = "Speculative + Yellow Exit"

    def _nearest_yellow_edge(self, pos: np.ndarray) -> np.ndarray:
        side_x = -6.0 if pos[0] < 0 else 6.0
        return np.array([side_x, np.clip(pos[1], 0.5, 14.5)])

    def decide(self, obs: Observation) -> Dict[int, Command]:
        if not obs.point_over:
            cmds = {}
            for i, r in enumerate(obs.robots):
                if i < len(obs.balls):
                    b = obs.balls[i]
                    pred_pos = b.pos + b.vel * 0.8
                    side_x = -6.0 if r.pos[0] < 0 else 6.0
                    cmds[r.robot_id] = Command("SPECULATE_TO", target_pos=np.array([side_x, np.clip(pred_pos[1], 0.5, 14.5)]))
                else:
                    cmds[r.robot_id] = Command("IDLE")
            return cmds

        cmds = super().decide(obs)
        for rid, cmd in cmds.items():
            if cmd.action == "RETREAT":
                cmds[rid] = Command("RETREAT", target_pos=self._nearest_yellow_edge(obs.robots[rid].pos))
        return cmds


# ==============================================================================
# 5. RUN COMPARISON
# ==============================================================================

if __name__ == "__main__":
    trace = generate_match_trace(n_points=400, seed=42)
    configs = [
        (HardwareConfig("1x Pusher (2.5m/s)", n_robots=1, v_sprint=2.5), BaselinePusherStrategy()),
        (HardwareConfig("2x Pusher (2.5m/s)", n_robots=2, v_sprint=2.5), BaselinePusherStrategy()),
        (HardwareConfig("2x Pusher (2.5m/s)", n_robots=2, v_sprint=2.5), SpeculativeYellowZoneStrategy()),
        (HardwareConfig("3x Pusher (2.5m/s)", n_robots=3, v_sprint=2.5), SpeculativeYellowZoneStrategy()),
    ]

    header = f"{'Config':<46} | {'Deliv p50/p95':<13} | {'Clear p50/p95':<13} | {'Miss>15s':<8} | {'PeakW':<6} | {'Run(h)':<6} | {'km/2h':<5}"
    print(header)
    print("-" * len(header))
    for hw, strat in configs:
        res = CourtSimulator(hw).run_trace(trace, strat)
        print(
            f"{res['config']:<46} | "
            f"{res['p50_deliv_s']:4.1f}s / {res['p95_deliv_s']:4.1f}s | "
            f"{res['p50_clear_s']:4.1f}s / {res['p95_clear_s']:4.1f}s | "
            f"{res['miss_rate_pct']:6.1f}% | "
            f"{res['peak_power_w']:5.1f}W | "
            f"{res['runtime_hrs']:5.1f}h | "
            f"{res['km_per_match']:5.2f}"
        )
