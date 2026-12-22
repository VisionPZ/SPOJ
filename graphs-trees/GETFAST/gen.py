#!/usr/bin/env python3
from decimal import Decimal, ROUND_HALF_UP, getcontext
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

getcontext().prec = 50

TWO_DECIMALS = Decimal("0.01")
HALF = Decimal("0.5")
MAX_INPUT_TARGET = 1600000
MAX_OUTPUT_TARGET = 50000


def exact_sqrt_cached(cache, int_value):
    cached = cache.get(int_value)
    if cached is not None:
        return cached
    root_val = Decimal(int_value).sqrt()
    cache[int_value] = root_val
    return root_val


def solve_case_oracle(route_len, max_accel, max_decel, checkpoints, sqrt_cache):
    count = len(checkpoints)
    positions = [0] * (count + 1)
    min_speeds = [0] * (count + 1)
    max_speeds = [0] * (count + 1)
    for idx, (pos, low_v, high_v) in enumerate(checkpoints, 1):
        positions[idx] = pos
        min_speeds[idx] = low_v
        max_speeds[idx] = high_v

    for idx in range(1, count + 1):
        if min_speeds[idx] > max_speeds[idx]:
            return "*"

    two_accel = 2 * max_accel
    two_decel = 2 * max_decel
    speed_cap_sq = [v * v for v in max_speeds]
    speed_cap_sq[0] = 0

    for idx in range(1, count + 1):
        dist = positions[idx] - positions[idx - 1]
        reach_sq = speed_cap_sq[idx - 1] + two_accel * dist
        if reach_sq < speed_cap_sq[idx]:
            speed_cap_sq[idx] = reach_sq
        if speed_cap_sq[idx] < min_speeds[idx] * min_speeds[idx]:
            return "*"

    for idx in range(count - 1, 0, -1):
        dist = positions[idx + 1] - positions[idx]
        back_sq = speed_cap_sq[idx + 1] + two_decel * dist
        if back_sq < speed_cap_sq[idx]:
            speed_cap_sq[idx] = back_sq
        if speed_cap_sq[idx] < min_speeds[idx] * min_speeds[idx]:
            return "*"

    accel_dec = Decimal(max_accel)
    decel_dec = Decimal(max_decel)
    sum_ad = Decimal(max_accel + max_decel)
    total_time = Decimal(0)

    for idx in range(count):
        dist = positions[idx + 1] - positions[idx]
        start_sq = speed_cap_sq[idx]
        end_sq = speed_cap_sq[idx + 1]
        start_v = exact_sqrt_cached(sqrt_cache, start_sq)
        end_v = exact_sqrt_cached(sqrt_cache, end_sq)
        peak_num = two_accel * max_decel * dist + max_decel * start_sq + max_accel * end_sq
        peak_q, peak_r = divmod(peak_num, max_accel + max_decel)
        if peak_r == 0:
            peak_v = exact_sqrt_cached(sqrt_cache, peak_q)
        else:
            peak_v = (Decimal(peak_num) / sum_ad).sqrt()
        acc_time = (peak_v - start_v) / accel_dec
        dec_time = (peak_v - end_v) / decel_dec
        if count <= 80:
            assert acc_time >= Decimal("-1e-40")
            assert dec_time >= Decimal("-1e-40")
            reconstructed = (
                start_v * acc_time
                + HALF * accel_dec * acc_time * acc_time
                + end_v * dec_time
                + HALF * decel_dec * dec_time * dec_time
            )
            assert abs(reconstructed - Decimal(dist)) < Decimal("1e-35")
        total_time += acc_time + dec_time

    last_dist = route_len - positions[count]
    last_sq = speed_cap_sq[count]
    last_v = exact_sqrt_cached(sqrt_cache, last_sq)
    final_v = exact_sqrt_cached(sqrt_cache, last_sq + two_accel * last_dist)
    total_time += (final_v - last_v) / accel_dec
    return str(total_time.quantize(TWO_DECIMALS, rounding=ROUND_HALF_UP))


def brute_envelope_oracle(route_len, max_accel, max_decel, checkpoints):
    count = len(checkpoints)
    xs = [0] + [c[0] for c in checkpoints]
    vs = [0] + [c[1] for c in checkpoints]
    ws = [0] + [c[2] for c in checkpoints]
    for idx in range(1, count + 1):
        if vs[idx] > ws[idx]:
            return "*"
    upper_sq = [0] * (count + 1)
    for idx in range(1, count + 1):
        best = ws[idx] * ws[idx]
        for prev in range(idx):
            cand = (0 if prev == 0 else ws[prev] * ws[prev]) + 2 * max_accel * (xs[idx] - xs[prev])
            if cand < best:
                best = cand
        for nxt in range(idx + 1, count + 1):
            cand = ws[nxt] * ws[nxt] + 2 * max_decel * (xs[nxt] - xs[idx])
            if cand < best:
                best = cand
        if best < vs[idx] * vs[idx]:
            return "*"
        upper_sq[idx] = best
    ad = Decimal(max_accel + max_decel)
    total = Decimal(0)
    for idx in range(count):
        d = xs[idx + 1] - xs[idx]
        su = Decimal(upper_sq[idx])
        sv = Decimal(upper_sq[idx + 1])
        sp = (Decimal(2 * max_accel * max_decel * d) + Decimal(max_decel) * su + Decimal(max_accel) * sv) / ad
        vp = sp.sqrt()
        total += (vp - su.sqrt()) / Decimal(max_accel) + (vp - sv.sqrt()) / Decimal(max_decel)
    d = route_len - xs[count]
    su = Decimal(upper_sq[count])
    total += ((su + Decimal(2 * max_accel * d)).sqrt() - su.sqrt()) / Decimal(max_accel)
    return str(total.quantize(TWO_DECIMALS, rounding=ROUND_HALF_UP))


def oracle(text):
    tokens = text.split()
    pos = 0
    total_tokens = len(tokens)
    sqrt_cache = {}
    outputs = []
    while pos + 3 < total_tokens:
        count = int(tokens[pos])
        route_len = int(tokens[pos + 1])
        max_accel = int(tokens[pos + 2])
        max_decel = int(tokens[pos + 3])
        pos += 4
        if count == -1 and route_len == -1 and max_accel == -1 and max_decel == -1:
            break
        checkpoints = []
        for _ in range(count):
            cp_x = int(tokens[pos])
            cp_v = int(tokens[pos + 1])
            cp_w = int(tokens[pos + 2])
            pos += 3
            checkpoints.append((cp_x, cp_v, cp_w))
        outputs.append(solve_case_oracle(route_len, max_accel, max_decel, checkpoints, sqrt_cache))
    return "\n".join(outputs) + ("\n" if outputs else "")


def format_case(route_len, max_accel, max_decel, checkpoints):
    lines = [f"{len(checkpoints)} {route_len} {max_accel} {max_decel}"]
    for cp_x, cp_v, cp_w in checkpoints:
        lines.append(f"{cp_x} {cp_v} {cp_w}")
    return "\n".join(lines)


def pack_cases(cases):
    return "\n".join(cases) + "\n-1 -1 -1 -1\n"


def make_random_case(rng):
    mode = rng.randrange(5)
    if mode == 0:
        count = rng.randint(1, 5)
        route_len = rng.randint(count + 1, 200)
        max_accel = rng.randint(1, 20)
        max_decel = rng.randint(1, 20)
        xs = sorted(rng.sample(range(1, route_len), count))
        cps = []
        for cp_x in xs:
            low_v = rng.randint(1, 25)
            high_v = rng.randint(low_v, 40)
            cps.append((cp_x, low_v, high_v))
        return format_case(route_len, max_accel, max_decel, cps)
    if mode == 1:
        count = rng.randint(1, 8)
        route_len = rng.randint(count + 1, 10000)
        max_accel = rng.randint(1, 100)
        max_decel = rng.randint(1, 100)
        xs = sorted(rng.sample(range(1, route_len), count))
        cps = []
        for cp_x in xs:
            low_v = rng.randint(1, 100)
            high_v = rng.randint(low_v, 100)
            cps.append((cp_x, low_v, high_v))
        return format_case(route_len, max_accel, max_decel, cps)
    if mode == 2:
        count = rng.randint(2, 10)
        route_len = rng.randint(count + 1, 10000000)
        max_accel = rng.randint(1, 100)
        max_decel = rng.randint(1, 100)
        xs = sorted(rng.sample(range(1, route_len), count))
        cps = []
        for cp_x in xs:
            v_val = rng.randint(1, 100)
            cps.append((cp_x, 1, v_val))
        return format_case(route_len, max_accel, max_decel, cps)
    if mode == 3:
        count = rng.randint(1, 6)
        route_len = rng.randint(count + 5, 500)
        max_accel = rng.randint(1, 100)
        max_decel = rng.randint(1, 100)
        xs = sorted(rng.sample(range(1, route_len), count))
        cps = []
        cur_max = 0.0
        prev_x = 0
        for cp_x in xs:
            d = cp_x - prev_x
            cur_max = math.sqrt(min(10000.0, cur_max * cur_max + 2.0 * max_accel * d))
            hi = max(1, min(100, int(cur_max)))
            lo = rng.randint(1, hi)
            if rng.randrange(4) == 0 and hi < 100:
                lo = hi + 1
                hi = min(100, lo + rng.randint(0, 5))
            cps.append((cp_x, lo, hi))
            prev_x = cp_x
            cur_max = float(hi)
        return format_case(route_len, max_accel, max_decel, cps)
    count = rng.randint(1, 4)
    route_len = rng.randint(count + 1, 100)
    max_accel = rng.choice([8, 16, 20, 40, 50, 80, 100])
    max_decel = rng.choice([8, 16, 20, 40, 50, 80, 100])
    xs = sorted(rng.sample(range(1, route_len), count))
    cps = []
    for cp_x in xs:
        v_val = rng.randint(1, 20)
        w_val = rng.randint(v_val, 30)
        cps.append((cp_x, v_val, w_val))
    return format_case(route_len, max_accel, max_decel, cps)


def make_random_block(rng, per_seed):
    return pack_cases([make_random_case(rng) for _ in range(per_seed)])


def verify_oracle():
    cache = {}
    assert solve_case_oracle(40, 10, 1, [(20, 21, 21)], cache) == "*"
    assert solve_case_oracle(40, 10, 5, [(20, 20, 20)], cache) == "2.83"
    assert solve_case_oracle(20, 10, 50, [(10, 14, 15)], cache) == "2.00"
    assert solve_case_oracle(
        1000,
        2,
        5,
        [(400, 30, 80), (600, 35, 50), (700, 10, 30), (900, 30, 40), (950, 10, 30)],
        cache,
    ) == "35.96"
    assert solve_case_oracle(18, 16, 20, [(2, 8, 8), (5, 5, 5)], cache) == "1.88"
    assert solve_case_oracle(20, 16, 20, [(2, 8, 8), (11, 1, 1)], cache) == "2.53"
    assert solve_case_oracle(29, 16, 20, [(8, 16, 16), (18, 3, 3)], cache) == "2.88"
    cross_cases = [
        (40, 10, 5, [(20, 20, 20)]),
        (29, 16, 20, [(8, 16, 16), (18, 3, 3)]),
        (1000, 2, 5, [(400, 30, 80), (600, 35, 50), (700, 10, 30), (900, 30, 40), (950, 10, 30)]),
        (100, 1, 1, [(10, 1, 100), (20, 1, 100), (21, 1, 1)]),
        (100, 3, 7, [(15, 5, 10), (30, 1, 8), (60, 12, 15), (90, 2, 2)]),
    ]
    for route_len, max_accel, max_decel, cps in cross_cases:
        assert solve_case_oracle(route_len, max_accel, max_decel, cps, cache) == brute_envelope_oracle(
            route_len, max_accel, max_decel, cps
        )


def build_max_input_case():
    count = 100000
    route_len = 10000000
    start_x = 9900000
    cps = [(start_x + i, 100, 100) for i in range(count)]
    return pack_cases([format_case(route_len, 100, 100, cps)])


def build_max_output_case():
    cases = []
    for offset in range(7000):
        cases.append(format_case(10000000, 1, 1, [(1000 + offset, 1, 1)]))
    return pack_cases(cases)


def build_long_run_sawtooth():
    count = 100000
    route_len = 10000000
    cps = [(100 * (i + 1) - 1, 1, 1 if i % 2 == 0 else 100) for i in range(count)]
    return pack_cases([format_case(route_len, 1, 1, cps)])


def build_long_run_repeated():
    count = 100000
    route_len = 10000000
    c1 = format_case(route_len, 100, 1, [(5000000 + i, 1, 100) for i in range(count)])
    c2 = format_case(route_len, 1, 100, [(100 + i * 98, 1, 10 + (i % 91)) for i in range(count)])
    return pack_cases([c1, c2])


def build_extreme_case():
    count = 100000
    route_len = 10000000
    cps = []
    for i in range(count):
        pos = 1 + i * 99
        hi = 100 if i % 5 != 0 else 50
        lo = 1 if i % 7 != 0 else 10
        cps.append((pos, lo, hi))
    tail_cases = [
        format_case(10000000, 100, 100, [(1, 100, 100)]),
        format_case(10000000, 1, 1, [(9999999, 100, 100)]),
        format_case(10000000, 1, 1, [(5000000, 1, 100), (9999999, 1, 1)]),
    ]
    return pack_cases([format_case(route_len, 100, 100, cps)] + tail_cases)


def build_memory_case():
    count = 100000
    route_len = 10000000
    c1 = format_case(route_len, 50, 50, [(50000 + i * 99, 1, 100) for i in range(count)])
    c2 = format_case(2, 1, 1, [(1, 1, 1)])
    c3 = format_case(route_len, 100, 1, [(200 + i * 99, 1, 50 + (i % 51)) for i in range(count)])
    return pack_cases([c1, c2, c3])


def build_precision_cancellation():
    count = 100000
    route_len = 10000000
    cps = [(20000 + i, 100, 100) for i in range(count)]
    return pack_cases([format_case(route_len, 1, 1, cps)])


def build_precision_huge_time():
    count = 100000
    route_len = 10000000
    cps = [(100 * (i + 1) - 1, 1, 1) for i in range(count)]
    return pack_cases([format_case(route_len, 1, 1, cps)])


def main():
    verify_oracle()
    suite = Suite(
        "GETFAST",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )

    sample_text = (
        "1 40 10 1\n"
        "20 21 21\n"
        "1 40 10 5\n"
        "20 20 20\n"
        "1 20 10 50\n"
        "10 14 15\n"
        "5 1000 2 5\n"
        "400 30 80\n"
        "600 35 50\n"
        "700 10 30\n"
        "900 30 40\n"
        "950 10 30\n"
        "-1 -1 -1 -1\n"
    )
    suite.sample(sample_text)

    suite.add(
        "02_tiny",
        "min_all",
        pack_cases([
            format_case(2, 1, 1, [(1, 1, 1)]),
            format_case(2, 1, 1, [(1, 2, 2)]),
            format_case(2, 100, 100, [(1, 1, 100)]),
            format_case(2, 1, 100, [(1, 1, 1)]),
            format_case(2, 100, 1, [(1, 1, 100)]),
            format_case(3, 1, 1, [(1, 1, 1), (2, 1, 1)]),
            format_case(3, 1, 1, [(1, 1, 2), (2, 2, 2)]),
            format_case(3, 1, 1, [(1, 2, 2), (2, 1, 1)]),
        ]),
    )
    suite.add(
        "02_tiny",
        "inverted_interval",
        pack_cases([
            format_case(10, 5, 5, [(5, 6, 5)]),
            format_case(100, 10, 10, [(20, 10, 20), (50, 30, 10), (80, 1, 100)]),
        ]),
    )

    suite.add(
        "03_boundary",
        "accel_exact_edges",
        pack_cases([
            format_case(100, 1, 1, [(50, 10, 10)]),
            format_case(100, 1, 1, [(50, 11, 11)]),
            format_case(100, 1, 1, [(50, 1, 10), (51, 10, 10)]),
            format_case(100, 1, 1, [(50, 10, 10), (51, 1, 9)]),
            format_case(100, 1, 1, [(50, 10, 10), (59, 1, 9)]),
            format_case(100, 1, 1, [(50, 10, 10), (60, 1, 9)]),
            format_case(10000000, 1, 1, [(1, 1, 100)]),
            format_case(10000000, 1, 1, [(9999999, 100, 100)]),
            format_case(10000000, 100, 100, [(1, 14, 14)]),
            format_case(10000000, 100, 100, [(1, 15, 15)]),
            format_case(10000000, 100, 1, [(1, 10, 10), (5000, 100, 100), (9999999, 1, 1)]),
            format_case(10000000, 1, 100, [(5000, 100, 100), (5050, 1, 1)]),
            format_case(10000000, 1, 100, [(5000, 100, 100), (5049, 1, 1)]),
        ]),
    )
    suite.add(
        "03_boundary",
        "single_max_gap",
        pack_cases([
            format_case(10000000, 100, 100, [(5000000, 100, 100)]),
            format_case(10000000, 1, 1, [(5000000, 100, 100)]),
            format_case(10000000, 100, 1, [(9999999, 100, 100)]),
            format_case(10000000, 1, 100, [(1, 1, 1)]),
            format_case(10000000, 100, 100, [(1, 1, 1), (9999999, 1, 1)]),
        ]),
    )

    suite.add(
        "04_structured",
        "shapes",
        pack_cases([
            format_case(1000, 5, 5, [(100 + i * 20, 1, 10 + i) for i in range(40)]),
            format_case(1000, 5, 5, [(100 + i * 20, 1, 50 - i) for i in range(40)]),
            format_case(1000, 3, 7, [(50 + i * 10, 1, 20) for i in range(90)]),
            format_case(1000, 3, 7, [(50 + i * 10, 20, 20) for i in range(90)]),
            format_case(1000, 2, 2, [(50 + i * 15, 1, 5 if i % 2 == 0 else 50) for i in range(60)]),
            format_case(1000, 10, 10, [(1 + i, 1, 100) for i in range(100)]),
            format_case(1000, 10, 10, [(899 + i, 1, 100) for i in range(100)]),
            format_case(1000, 1, 100, [(200 + i * 50, 1, 100 if i < 10 else 10) for i in range(15)]),
            format_case(1000, 100, 1, [(200 + i * 50, 1, 100 if i < 10 else 10) for i in range(15)]),
        ]),
    )

    suite.add(
        "05_adversarial",
        "backward_cascade",
        pack_cases([
            format_case(10000, 10, 1, [(100 + i * 10, 1, 100) for i in range(500)] + [(5100, 1, 1)]),
            format_case(10000, 10, 1, [(100 + i * 10, 40 if i == 400 else 1, 100) for i in range(500)] + [(5100, 1, 1)]),
            format_case(10000, 10, 1, [(100 + i * 10, 50 if i == 400 else 1, 100) for i in range(500)] + [(5100, 1, 1)]),
            format_case(100000, 1, 1, [(10000 + i, 100 if i == 0 else 1, 100) for i in range(4999)] + [(14999, 1, 1)]),
            format_case(100000, 1, 1, [(10000 + i, 100 if i == 0 else 1, 100) for i in range(5000)] + [(15000, 1, 1)]),
        ]),
    )
    suite.add(
        "05_adversarial",
        "late_infeasible_drain",
        pack_cases([
            format_case(
                100000,
                100,
                100,
                [(1000 + i, 1, 100) for i in range(2000)] + [(3000, 10, 5), (3001, 1, 100)],
            ),
            format_case(
                100000,
                1,
                100,
                [(10 + i, 1, 100) for i in range(2000)] + [(99999, 100, 100)],
            ),
        ]),
    )

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        cases = []
        for max_accel in (1, 2, 3):
            for max_decel in (1, 2, 3):
                for low_v in (1, 2, 3):
                    for high_v in range(low_v, 4):
                        label = f"n1_a{max_accel}_d{max_decel}_v{low_v}_w{high_v}"
                        cases.append((label, pack_cases([format_case(2, max_accel, max_decel, [(1, low_v, high_v)])])))
        for v1 in (1, 2):
            for v2 in (1, 2):
                label = f"n2_l3_a1_d1_v{v1}_v{v2}"
                cases.append((label, pack_cases([format_case(3, 1, 1, [(1, v1, v1), (2, v2, v2)])])))
        return cases

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "max_n_l_a_d", build_max_input_case())
    suite.add("09_max_output", "many_cases", build_max_output_case())

    suite.add(
        "10_format",
        "whitespace_and_blanks",
        "\n\n  1   40  10   1\n\n  20  21  21  \n\n\n  1 40 10 5\n  20 20 20\n\n  -1   -1   -1   -1  \n\n",
    )
    suite.add(
        "10_format",
        "repeated_sample",
        pack_cases([
            format_case(40, 10, 1, [(20, 21, 21)]),
            format_case(40, 10, 5, [(20, 20, 20)]),
            format_case(40, 10, 1, [(20, 21, 21)]),
            format_case(20, 10, 50, [(10, 14, 15)]),
        ]),
    )

    suite.add(
        "11_state",
        "leak_probe",
        pack_cases([
            format_case(100000, 100, 1, [(100 + i * 50, 1, 100) for i in range(500)]),
            format_case(2, 1, 1, [(1, 1, 1)]),
            format_case(2, 1, 1, [(1, 2, 2)]),
            format_case(100000, 1, 100, [(100 + i * 50, 10, 10) for i in range(500)]),
            format_case(20, 10, 50, [(10, 14, 15)]),
            format_case(40, 10, 1, [(20, 21, 21)]),
            format_case(40, 10, 5, [(20, 20, 20)]),
            format_case(1000, 2, 5, [(400, 30, 80), (600, 35, 50), (700, 10, 30), (900, 30, 40), (950, 10, 30)]),
            format_case(2, 1, 1, [(1, 1, 1)]),
        ]),
    )

    suite.add(
        "12_numeric",
        "peak_numerator_edges",
        pack_cases([
            format_case(10000000, 100, 100, [(9999999, 100, 100)]),
            format_case(10000000, 100, 100, [(1, 1, 100), (9999999, 100, 100)]),
            format_case(10000000, 100, 100, [(1, 1, 1), (9999999, 1, 1)]),
            format_case(10000000, 1, 100, [(9999999, 100, 100)]),
            format_case(10000000, 100, 1, [(1, 1, 100), (9999998, 100, 100), (9999999, 98, 98)]),
            format_case(10000000, 100, 1, [(1, 1, 100), (9999998, 100, 100), (9999999, 99, 99)]),
        ]),
    )

    suite.add("13_long_run", "sawtooth_100k", build_long_run_sawtooth())
    suite.add("13_long_run", "repeated_100k", build_long_run_repeated())
    suite.add("14_extreme", "combined_max", build_extreme_case())

    raw_no_nl = "1 40 10 5\n20 20 20\n-1 -1 -1 -1"
    suite.add("15_envelope", "no_trailing_newline", raw_no_nl, expected=oracle(raw_no_nl), raw=True)

    raw_crlf = "1 40 10 5\r\n20 20 20\r\n1 20 10 50\r\n10 14 15\r\n-1 -1 -1 -1\r\n"
    suite.add("15_envelope", "crlf_endings", raw_crlf, expected=oracle(raw_crlf), raw=True)

    raw_tabs = "\t00001\t00040\t00010\t00005\t\n\t00020\t00020\t00020   \n\n\t-1\t-1\t-1\t-1\t\n"
    suite.add("15_envelope", "tabs_leading_zeros", raw_tabs, expected=oracle(raw_tabs), raw=True)

    raw_mixed = "  \r\n1  40  10  1 \r\n\t20\t21\t21\r\n  \r\n1 20 10 50\r\n10 14 15\r\n-1 -1 -1 -1   "
    suite.add("15_envelope", "mixed_crlf_no_eof_nl", raw_mixed, expected=oracle(raw_mixed), raw=True)

    suite.skip(
        "16_recursion",
        "Statement describes a strictly ordered 1D route solved by linear forward and backward sweeps without recursion or tree structures.",
    )

    suite.add("17_memory", "max_table_reuse", build_memory_case())

    suite.add(
        "18_precision",
        "exact_half_ties",
        pack_cases([
            format_case(18, 16, 20, [(2, 8, 8), (5, 5, 5)]),
            format_case(20, 16, 20, [(2, 8, 8), (11, 1, 1)]),
            format_case(29, 16, 20, [(8, 16, 16), (18, 3, 3)]),
            format_case(20, 10, 50, [(10, 14, 15)]),
            format_case(40, 10, 5, [(20, 20, 20)]),
        ]),
    )
    suite.add("18_precision", "cancellation_100k", build_precision_cancellation())
    suite.add("18_precision", "huge_time_100k", build_precision_huge_time())

    suite.skip(
        "19_collision",
        "Checkpoints are given in strictly ascending order of distance X and require no hashing or collision-prone lookup container.",
    )

    suite.add(
        "20_heuristic_trap",
        "greedy_forward_trap",
        pack_cases([
            format_case(100, 10, 1, [(50, 1, 100), (51, 1, 1)]),
            format_case(100, 10, 1, [(50, 15, 100), (51, 1, 1)]),
            format_case(100, 10, 1, [(50, 2, 100), (51, 1, 1)]),
            format_case(1000, 5, 5, [(200, 1, 20), (800, 1, 20)]),
            format_case(500, 2, 3, [(100, 1, 30), (150, 1, 50), (200, 1, 15), (250, 1, 40), (300, 1, 5)]),
        ]),
    )

    suite.write()


if __name__ == "__main__":
    main()
