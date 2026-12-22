#!/usr/bin/env python3
from decimal import Decimal, ROUND_HALF_EVEN, localcontext
import math
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
TOOLS_DIR = ROOT.parent.parent / "skills" / "spoj" / "tools"
sys.path.insert(0, str(TOOLS_DIR))
from spoj_hardcases import Suite

MAX_INPUT_TARGET = 380000
MAX_OUTPUT_TARGET = 300000
QUANT = Decimal("0.001")
ZERO = Decimal(0)
ONE = Decimal(1)
TWO = Decimal(2)
STOP_REL = Decimal("1e-26")
STOP_ABS = Decimal("1e-26")


def format_three(value):
    rounded = value.quantize(QUANT, rounding=ROUND_HALF_EVEN)
    if rounded == ZERO:
        rounded = Decimal("0.000")
    return f"{rounded:.3f}"


def solve_single(values, cache):
    key = tuple(values)
    cached = cache.get(key)
    if cached is not None:
        return cached
    with localcontext() as ctx:
        ctx.prec = 80
        lycan_x, lycan_y, sniper_x, sniper_y, vel_x, vel_y, sniper_speed, bullet_speed, max_range = [
            Decimal(token) for token in values
        ]
        flight_time = max_range / bullet_speed
        rel_x = (lycan_x - sniper_x) + vel_x * flight_time
        rel_y = (lycan_y - sniper_y) + vel_y * flight_time

        def margin(wait_time):
            dx = rel_x + vel_x * wait_time
            dy = rel_y + vel_y * wait_time
            dist = (dx * dx + dy * dy).sqrt()
            return sniper_speed * wait_time - abs(dist - max_range)

        if margin(ZERO) >= ZERO:
            best_wait = ZERO
        else:
            low = ZERO
            high = ONE
            while margin(high) < ZERO:
                high *= TWO
            for _ in range(300):
                mid = (low + high) / TWO
                if margin(mid) >= ZERO:
                    high = mid
                else:
                    low = mid
                if high - low <= STOP_ABS + STOP_REL * high:
                    break
            best_wait = high
        total_time = best_wait + flight_time
        answer = f"{format_three(max_range)} {format_three(total_time)}"
    cache[key] = answer
    return answer


def oracle(text):
    tokens = text.split()
    cache = {}
    lines = []
    pos = 0
    total = len(tokens)
    while pos + 9 <= total:
        group = tokens[pos:pos + 9]
        pos += 9
        if all(Decimal(item) == ZERO for item in group):
            break
        lines.append(solve_single(group, cache))
    if not lines:
        return ""
    return "\n".join(lines) + "\n"


def format_case(values):
    return " ".join(values)


def pack(cases, terminator="0 0 0 0 0 0 0 0 0"):
    return "\n".join(cases + [terminator]) + "\n"


def decimal_str(value, places=6, avoid_tie=False):
    text = f"{value:.{places}f}"
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    if text in ("-0", ""):
        return "0"
    if avoid_tie and "." in text:
        frac = text.split(".", 1)[1]
        if len(frac) == 4 and frac[3] == "5":
            text = text[:-1] + "6"
    return text


def verify_oracle_asserts():
    sample_one = oracle("-1 0 0 10 1 0 2 10 10\n0 0 0 0 0 0 0 0 0\n")
    assert sample_one == "10.000 1.000\n", sample_one
    sample_two = oracle("0 0 0 5 0 1 2 6 6\n0 0 0 0 0 0 0 0 0\n")
    assert sample_two == "6.000 3.000\n", sample_two
    stationary = oracle("0 0 3 4 0 0 1 10 0\n0 0 0 0 0 0 0 0 0\n")
    assert stationary == "0.000 5.000\n", stationary
    tangent = oracle("0 0 0 6 0 1 2 10 10\n0 0 0 0 0 0 0 0 0\n")
    assert tangent == "10.000 6.000\n", tangent


def random_case(rng, small_mode=False):
    if small_mode:
        coord_limit = 50.0
        speed_limit = 100.0
        range_limit = 200.0
    else:
        coord_limit = 10000.0
        speed_limit = 100000.0
        range_limit = 100000.0
    x1 = rng.uniform(-coord_limit, coord_limit)
    y1 = rng.uniform(-coord_limit, coord_limit)
    x2 = rng.uniform(-coord_limit, coord_limit)
    y2 = rng.uniform(-coord_limit, coord_limit)
    if x1 == x2 and y1 == y2:
        x2 += 1.0
    mode = rng.randrange(6)
    if mode == 0:
        lx = 0.0
        ly = 0.0
        vd = rng.uniform(0.5, speed_limit * 0.5)
        vb = vd + rng.uniform(0.5, speed_limit - vd)
        max_range = rng.uniform(0.0, range_limit)
    elif mode == 1:
        max_vel = min(10000.0, speed_limit * 0.4)
        lx = rng.uniform(-max_vel, max_vel)
        ly = rng.uniform(-max_vel, max_vel)
        spd = math.hypot(lx, ly)
        gap = rng.uniform(0.01, min(10.0, speed_limit - spd - 1.0))
        vd = spd + gap
        vb = vd + rng.uniform(0.1, speed_limit - vd)
        max_range = rng.uniform(0.0, range_limit)
    elif mode == 2:
        max_vel = min(10000.0, speed_limit * 0.4)
        lx = rng.uniform(-max_vel, max_vel)
        ly = rng.uniform(-max_vel, max_vel)
        spd = math.hypot(lx, ly)
        vd = spd + rng.uniform(1.0, speed_limit - spd - 1.0)
        vb = vd + rng.uniform(1.0, speed_limit - vd)
        max_range = 0.0
    else:
        max_vel = min(10000.0, speed_limit * 0.45)
        lx = rng.uniform(-max_vel, max_vel)
        ly = rng.uniform(-max_vel, max_vel)
        spd = math.hypot(lx, ly)
        vd = spd + rng.uniform(0.5, (speed_limit - spd) * 0.5)
        vb = vd + rng.uniform(0.5, speed_limit - vd)
        flight = rng.uniform(0.0, range_limit / vb)
        if mode == 3:
            max_range = vb * flight
        else:
            dx = (x1 - x2) + lx * (range_limit / vb)
            dy = (y1 - y2) + ly * (range_limit / vb)
            dist = math.hypot(dx, dy)
            max_range = min(range_limit, max(0.0, dist * rng.uniform(0.2, 2.5)))
    digits = rng.choice([0, 2, 3, 5])
    if digits == 0:
        x1i, y1i, x2i, y2i = int(x1), int(y1), int(x2), int(y2)
        if x1i == x2i and y1i == y2i:
            x2i += 1
        lxi, lyi = int(lx), int(ly)
        spdi = math.hypot(lxi, lyi)
        vdi = max(int(math.floor(spdi)) + 1, int(vd))
        if vdi <= spdi:
            vdi = int(math.ceil(spdi)) + 1
        vbi = max(vdi + 1, int(vb))
        li = min(100000, max(0, int(max_range)))
        if vbi <= 100000 and abs(lxi) <= 10000 and abs(lyi) <= 10000:
            return f"{x1i} {y1i} {x2i} {y2i} {lxi} {lyi} {vdi} {vbi} {li}"
    return " ".join([
        decimal_str(x1, digits),
        decimal_str(y1, digits),
        decimal_str(x2, digits),
        decimal_str(y2, digits),
        decimal_str(lx, digits),
        decimal_str(ly, digits),
        decimal_str(vd, digits),
        decimal_str(vb, digits),
        decimal_str(max_range, digits, avoid_tie=True),
    ])


def make_random_block(rng, count):
    small = (rng.randrange(4) == 0)
    return pack([random_case(rng, small_mode=small) for _ in range(count)])


def make_exhaustive_groups():
    groups = []
    batch = []
    for x2 in (-2, -1, 1, 2):
        for y2 in (-1, 0, 1):
            for lx in (-1, 0, 1):
                for ly in (0, 1):
                    for vd in (2, 3):
                        for max_range in (0, 1, 2, 4, 8):
                            batch.append(f"0 0 {x2} {y2} {lx} {ly} {vd} 6 {max_range}")
    chunk_size = 96
    for idx in range(0, len(batch), chunk_size):
        groups.append((f"grid_{idx // chunk_size:02d}", pack(batch[idx:idx + chunk_size])))
    return groups


def build_max_input():
    rng = random.Random(20260808)
    lines = []
    total_bytes = 0
    terminator = "0 0 0 0 0 0 0 0 0\n"
    while total_bytes + len(terminator) < MAX_INPUT_TARGET - 200:
        x1 = rng.uniform(-9999.0, 9999.0)
        y1 = rng.uniform(-9999.0, 9999.0)
        x2 = rng.uniform(-9999.0, 9999.0)
        y2 = rng.uniform(-9999.0, 9999.0)
        lx = rng.uniform(-9000.0, 9000.0)
        ly = rng.uniform(-4000.0, 4000.0)
        spd = math.hypot(lx, ly)
        vd = spd + rng.uniform(50.0, 10000.0)
        vb = vd + rng.uniform(50.0, 20000.0)
        max_range = rng.uniform(0.0, 100000.0)
        range_text = decimal_str(max_range, 4, avoid_tie=True)
        line = (
            f"{x1:.4f} {y1:.4f} {x2:.4f} {y2:.4f} "
            f"{lx:.4f} {ly:.4f} {vd:.4f} {vb:.4f} {range_text}"
        )
        lines.append(line)
        total_bytes += len(line) + 1
    return pack(lines)


def build_max_output():
    line = "0 0 1 0 0 0 1 100000 100000"
    count = 14000
    return pack([line] * count)


def build_long_run():
    templates = [
        "0 0 10000 10000 3000 4000 5001 100000 100000",
        "0 0 0 3 0 1 2 10 10",
        "0 0 0 1 0 1 2 10 100000",
        "-10000 -10000 10000 10000 10000 0 10000.001 100000 100000",
        "0 0 1 0 0 0 1 10 0",
        "123.456 -789.012 -456.789 321.654 12.345 -67.89 80 120 54321.987",
    ]
    lines = []
    for idx in range(7500):
        lines.append(templates[idx % len(templates)])
    return pack(lines)


def build_extreme():
    templates = [
        "-10000 -10000 10000 10000 10000 0 10000.0001 100000 100000",
        "10000 -10000 -10000 10000 -7071 7071 9999.9143 100000 100000",
        "0 0 0 10000 0 1 1.00002 100000 100000",
        "0 0 10000 0 0 0 0.0002 100000 100000",
    ]
    lines = []
    for idx in range(4200):
        lines.append(templates[idx % len(templates)])
    return pack(lines)


def build_suite():
    verify_oracle_asserts()
    suite = Suite(
        "HUNT1",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )
    suite.sample("-1 0 0 10 1 0 2 10 10\n0 0 0 5 0 1 2 6 6\n0 0 0 0 0 0 0 0 0\n")

    suite.add("02_tiny", "empty_stream", "0 0 0 0 0 0 0 0 0\n")
    suite.add("02_tiny", "zero_range", pack([
        "0 0 1 0 0 0 1 2 0",
        "0 0 3 4 0 0 5 10 0",
        "1 2 4 6 0 0 2 3 0",
    ]))
    suite.add("02_tiny", "instant_hit", pack([
        "0 0 10 0 0 0 1 10 10",
        "-1 0 0 10 1 0 2 10 10",
        "0 0 0 5 0 0 1 5 5",
    ]))
    suite.add("02_tiny", "tiny_values", pack([
        "0 0 0.001 0 0 0 0.001 0.002 0.001",
        "0 0 0.01 0 0.001 0 0.002 0.01 0.005",
        "0 0 0.001 0.001 0 0 1 2 0.0005",
    ]))

    suite.add("03_boundary", "corners_and_max", pack([
        "-10000 -10000 10000 10000 0 0 10000 100000 100000",
        "10000 10000 -10000 -10000 10000 10000 20000 100000 100000",
        "-10000 10000 10000 -10000 -10000 10000 99999 100000 100000",
        "10000 -10000 -10000 10000 10000 -10000 99999 100000 0",
        "0 0 10000 0 0 0 99999.999 100000 100000",
        "0 0 10000 0 0 0 0.01 100000 100000",
    ]))
    suite.add("03_boundary", "seam_around_L", pack([
        "0 0 10 0 0 0 2 10 9.9999",
        "0 0 10 0 0 0 2 10 10",
        "0 0 10 0 0 0 2 10 10.0001",
        "0 0 10 0 1 0 2 10 10.9999",
        "0 0 10 0 1 0 2 10 11",
        "0 0 10 0 1 0 2 10 11.0001",
    ]))

    suite.add("04_structured", "collinear_and_perp", pack([
        "0 0 100 0 5 0 10 50 20",
        "0 0 100 0 -5 0 10 50 20",
        "0 0 100 0 0 5 10 50 20",
        "0 0 0 100 5 0 10 50 20",
        "0 0 100 100 300 400 1000 5000 2500",
        "0 0 -100 -100 -500 1200 2000 10000 5000",
        "0 0 50 -50 800 -1500 2500 12000 100",
        "0 0 -50 50 -700 -2400 3000 20000 99999",
    ]))
    suite.add("04_structured", "tangency_and_quadrants", pack([
        "0 0 0 6 0 1 2 10 10",
        "0 0 0 -6 0 -1 2 10 10",
        "0 0 6 0 1 0 2 10 10",
        "0 0 -6 0 -1 0 2 10 10",
        "0 0 6 8 3 4 10 50 100",
        "0 0 -6 -8 -3 -4 10 50 100",
    ]))

    suite.add("05_adversarial", "near_1e9_and_tangency", pack([
        "0 0 10000 0 1 0 1.00001 1000 0",
        "0 0 10000 0 100 0 100.00001 10000 1000",
        "0 0 1 0 0 0 0.0001 1 50000",
        "0 0 0 5 0 1 2 10 10",
        "0 0 0 4.9999999 0 1 2 10 10",
        "0 0 0 5.0000001 0 1 2 10 10",
        "0 0 0 1 0 1 2 10000 100000",
        "0 0 100 0 0 10 10.000001 100 50",
        "0 0 100 0 0 10 10.000001 10.000002 50",
        "0 0 100 0 -10 0 10.000001 10.000002 50000",
    ]))
    suite.add("05_adversarial", "dot_signs_and_cancel", pack([
        "0 0 10 0 5 0 10 20 1",
        "0 0 10 0 -5 0 10 20 1",
        "0 0 10 0 9.999 0 10 20 1",
        "0 0 10 0 -9.999 0 10 20 1",
        "0 0 1 0 9.999 0 10 20 1000",
        "0 0 1 0 -9.999 0 10 20 1000",
        "0 0 0 1 0 3 5 10 100000",
        "0 0 0 -1 0 3 5 10 100000",
        "0 0 0 0.000001 0 1 2 10 10",
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive_groups)
    suite.add("08_max_input", "full_precision_stream", build_max_input())
    suite.add("09_max_output", "flush_boundary_stream", build_max_output())

    suite.add("10_format", "blanks_and_spaces", (
        "\n   -1   0   0   10   1   0   2   10   10   \n\n"
        "  0  0  0  5  0  1  2  6  6  \n\n\n"
        "0 0 3 4 0 0 1 10 0.000000\n"
        "   0   0   0   0   0   0   0   0   0   \n\n"
    ), raw=True, expected="10.000 1.000\n6.000 3.000\n0.000 5.000\n")

    suite.add("11_state", "mixed_and_repeated", pack([
        "0 0 10000 0 100 0 100.00002 10000 100000",
        "-1 0 0 10 1 0 2 10 10",
        "0 0 1 0 0 0 1 2 0",
        "0 0 0 5 0 1 2 6 6",
        "0 0 0 3 0 1 2 10 10",
        "-1 0 0 10 1 0 2 10 10",
        "0 0 10000 0 100 0 100.00002 10000 100000",
        "0 0 0 5 0 1 2 6 6",
    ]))

    suite.add("12_numeric", "extreme_magnitudes", pack([
        "-10000 -10000 10000 10000 10000 0 10000.0001 100000 100000",
        "-10000 -10000 10000 10000 0 0 0.0001 100000 0",
        "0 0 10000 0 0 0 99999 100000 100000",
        "0 0 10000 0 0 0 100 100.0001 100000",
        "0 0 1 0 0 0 100000 100000.0001 100000",
        "0 0 1 0 0 0 0.000001 100000 0",
        "0 0 0.000001 0 0 0 1 2 0.000001",
    ]))

    suite.add("13_long_run", "mixed_heavy_stream", build_long_run())
    suite.add("14_extreme", "combined_maxima", build_extreme())

    env_crlf = (
        "-1 0 0 10 1 0 2 10 10\r\n"
        "0 0 0 5 0 1 2 6 6\r\n"
        "0 0 0 0 0 0 0 0 0\r\n"
    )
    suite.add("15_envelope", "crlf_lines", env_crlf, raw=True,
              expected="10.000 1.000\n6.000 3.000\n")

    env_no_nl = "0 0 3 4 0 0 1 10 0\n0 0 0 0 0 0 0 0 0"
    suite.add("15_envelope", "no_trailing_newline", env_no_nl, raw=True,
              expected="0.000 5.000\n")

    env_sci = (
        "\t+00000\t-0.0\t.5\t0.\t0\t0\t1e0\t1.0E+1\t5.\n"
        "  -1.0e+0 0. 0.0 +1.0e+1 10e-1 0. 2.0 10. 1e1  \n"
        "0.0\t0.0\t0\t0\t0\t0\t0\t0\t0   "
    )
    suite.add("15_envelope", "tabs_sci_and_signs", env_sci, raw=True,
              expected=oracle(env_sci))

    env_split = (
        " " * 512 + "-1\n0\t0\r\n10\n1 0\n2 10 10\n\n"
        "0 0 0 0 0 0 0 0 0\n"
    )
    suite.add("15_envelope", "split_and_padding", env_split, raw=True,
              expected="10.000 1.000\n")

    suite.skip(
        "16_recursion",
        "Iterative per-case closed-form geometry over a flat stream uses O(1) stack with no recursion allowed or needed."
    )
    suite.skip(
        "17_memory",
        "Each line depends only on nine real numbers and solves in O(1) working memory with no dynamic graph or table allocation."
    )

    suite.add("18_precision", "ties_and_cancellation", pack([
        "0 0 1.125 0 0 0 1 10 0",
        "0 0 1.375 0 0 0 1 10 0",
        "0 0 1 0 3 4 5.00001 10 10",
        "0 0 1000 0 3000 4000 5000.00001 100000 100000",
        "0 0 10000 0 3000 4000 5000.00001 100000 100000",
        "0 0 10000 0 3000 4000 5000.000001 100000 100000",
        "0 0 1000 0 3000 4000 5000.0001 100000 100000",
        "0 0 0 6 0 1 2 10 10",
        "0 0 0 6.000000001 0 1 2 10 10",
        "0 0 0 5.999999999 0 1 2 10 10",
        "0 0 10 0 0 0 2 10 10.000000001",
        "0 0 10 0 0 0 2 10 9.999999999",
        "0 0 10000.0000000001 0 0 0 2 10 10000",
        "0 0 1 0 0 0 1 100000 0.0001",
        "0 0 1 0 0 0 1 100000 0.000001",
        "0 0 1 0 0 0 1 100000 99999.9999",
        "0 0 10 0 0 0 2 10 10.001",
        "0 0 10 0 0 0 2 10 9.999",
    ]))

    suite.skip(
        "19_collision",
        "Streaming closed-form solver uses no hash table, dictionary, map, or set, so key collisions cannot occur."
    )

    suite.add("20_heuristic_trap", "run_away_and_inside_circle", pack([
        "0 0 0 5 0 1 2 6 6",
        "0 0 0 1 0 0 1 10 1000",
        "0 0 10 0 5 0 6 100 10000",
        "0 0 0 10 10 0 20 100 50",
        "0 0 1 0 0 0 1 2 100000",
        "0 0 0 0.5 0 1 2 10 100",
        "0 0 100 0 0 50 60 70 1",
        "0 0 5 0 0 0 2 4 4",
    ]))

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}B, "
        f"max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    build_suite()
