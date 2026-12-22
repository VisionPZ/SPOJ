#!/usr/bin/env python3
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


def format_hours(hours: float) -> str:
    safe = 0.0 if hours < 0.0 else hours
    return f"{safe:.10f}"


def solve_case_breakpoints(
    flat_rate: float,
    slope_factor: float,
    max_speed: float,
    fuel_limit: float,
    segments: list[tuple[float, float]],
) -> str:
    ratio = slope_factor / flat_rate
    target_meters = (fuel_limit * 1000.0) / flat_rate
    slope_zero = 0.0
    fuel_zero_terms: list[float] = []
    fuel_max_meters = 0.0
    total_dist_meters = 0.0
    fixed_time_meters = 0.0
    has_non_pos = False
    active: list[tuple[float, float]] = []

    for horiz_dist, height_diff in segments:
        raw_dist = math.sqrt(horiz_dist * horiz_dist + height_diff * height_diff)
        total_dist_meters += raw_dist
        if height_diff >= 0.0:
            has_non_pos = True
            slope_zero += raw_dist
            if height_diff > 0.0:
                neg_free = (ratio * height_diff) / horiz_dist
                fuel_zero_terms.append(raw_dist * neg_free)
                fuel_max_meters += raw_dist * (max_speed + neg_free)
            else:
                fuel_max_meters += raw_dist * max_speed
        else:
            free_speed = (ratio * (-height_diff)) / horiz_dist
            if free_speed <= 0.0:
                has_non_pos = True
                slope_zero += raw_dist
                fuel_max_meters += raw_dist * max_speed
            elif free_speed >= max_speed:
                fixed_time_meters += raw_dist / max_speed
            else:
                fuel_max_meters += raw_dist * (max_speed - free_speed)
                active.append((free_speed, raw_dist))

    fuel_zero_meters = math.fsum(fuel_zero_terms)
    min_fuel_liters = (fuel_zero_meters * flat_rate) / 1000.0
    zero_tol = 1e-12 * max(1.0, fuel_limit)
    if has_non_pos and (fuel_limit - min_fuel_liters) <= zero_tol:
        return "IMPOSSIBLE"
    if fuel_max_meters <= target_meters:
        max_hours = total_dist_meters / (max_speed * 1000.0)
        if not (max_hours <= 24.0 + 1e-6):
            return "IMPOSSIBLE"
        return format_hours(max_hours)

    active.sort(key=lambda pair: pair[0])
    cur_speed = 0.0
    cur_slope = slope_zero
    cur_fuel = fuel_zero_meters
    idx = 0
    count = len(active)
    while idx < count:
        next_speed = active[idx][0]
        delta_fuel = cur_slope * (next_speed - cur_speed)
        if cur_fuel + delta_fuel > target_meters:
            break
        cur_fuel += delta_fuel
        cur_speed = next_speed
        while idx < count and active[idx][0] == next_speed:
            cur_slope += active[idx][1]
            idx += 1

    if cur_slope > 0.0:
        opt_speed = cur_speed + (target_meters - cur_fuel) / cur_slope
        if opt_speed < cur_speed:
            opt_speed = cur_speed
        if opt_speed > max_speed:
            opt_speed = max_speed
    else:
        opt_speed = max_speed

    if opt_speed <= 0.0:
        return "IMPOSSIBLE"
    rem_time_meters = fixed_time_meters
    for pos in range(idx, count):
        brk_speed, brk_dist = active[pos]
        rem_time_meters += brk_dist / brk_speed
    total_hours = (rem_time_meters + cur_slope / opt_speed) / 1000.0
    if not (total_hours <= 24.0 + 1e-6):
        return "IMPOSSIBLE"
    return format_hours(total_hours)


def solve_case_bisect(
    flat_rate: float,
    slope_factor: float,
    max_speed: float,
    fuel_limit: float,
    segments: list[tuple[float, float]],
) -> str:
    segs_info: list[tuple[float, float]] = []
    min_fuel_terms: list[float] = []
    has_non_pos = False
    for horiz_dist, height_diff in segments:
        dist_km = math.sqrt(horiz_dist * horiz_dist + height_diff * height_diff) / 1000.0
        slope = height_diff / horiz_dist
        segs_info.append((dist_km, slope))
        if slope >= 0.0:
            has_non_pos = True
            if slope > 0.0:
                min_fuel_terms.append(dist_km * slope_factor * slope)
        else:
            free_v = (-slope_factor * slope) / flat_rate
            if free_v <= 0.0:
                has_non_pos = True

    min_fuel = math.fsum(min_fuel_terms)
    zero_tol = 1e-12 * max(1.0, fuel_limit)
    if has_non_pos and (fuel_limit - min_fuel) <= zero_tol:
        return "IMPOSSIBLE"

    def fuel_at(speed: float) -> float:
        total = 0.0
        for dist_km, slope in segs_info:
            rate = flat_rate * speed + slope_factor * slope
            if rate > 0.0:
                total += dist_km * rate
        return total

    if fuel_at(max_speed) <= fuel_limit:
        max_hours = sum(dist_km for dist_km, _ in segs_info) / max_speed
        if not (max_hours <= 24.0 + 1e-6):
            return "IMPOSSIBLE"
        return format_hours(max_hours)

    low = 0.0
    high = max_speed
    for _ in range(100):
        mid = 0.5 * (low + high)
        if fuel_at(mid) <= fuel_limit:
            low = mid
        else:
            high = mid

    opt = low
    if opt <= 0.0:
        return "IMPOSSIBLE"
    total_time = 0.0
    for dist_km, slope in segs_info:
        free_v = (-slope_factor * slope) / flat_rate
        chosen = opt if free_v < opt else free_v
        if chosen > max_speed:
            chosen = max_speed
        total_time += dist_km / chosen
    if not (total_time <= 24.0 + 1e-6):
        return "IMPOSSIBLE"
    return format_hours(total_time)


def oracle_case_checked(
    flat_rate: float,
    slope_factor: float,
    max_speed: float,
    fuel_limit: float,
    segments: list[tuple[float, float]],
) -> str:
    ans_fast = solve_case_breakpoints(flat_rate, slope_factor, max_speed, fuel_limit, segments)
    ans_ref = solve_case_bisect(flat_rate, slope_factor, max_speed, fuel_limit, segments)
    if ans_fast == "IMPOSSIBLE" or ans_ref == "IMPOSSIBLE":
        assert ans_fast == ans_ref, (ans_fast, ans_ref, flat_rate, slope_factor, max_speed, fuel_limit, segments[:5])
    else:
        val_fast = float(ans_fast)
        val_ref = float(ans_ref)
        diff = abs(val_fast - val_ref)
        tol = 1e-7 * max(1.0, abs(val_ref))
        assert diff <= tol, (ans_fast, ans_ref, diff, tol)
    return ans_fast


def parse_and_solve(text: str, cross_check: bool = False) -> str:
    tokens = text.split()
    if not tokens:
        return ""
    pos = 0
    case_count = int(tokens[pos])
    pos += 1
    out_lines: list[str] = []
    for _ in range(case_count):
        flat_rate = float(tokens[pos])
        slope_factor = float(tokens[pos + 1])
        max_speed = float(tokens[pos + 2])
        fuel_limit = float(tokens[pos + 3])
        seg_count = int(tokens[pos + 4])
        pos += 5
        segments: list[tuple[float, float]] = []
        append_seg = segments.append
        for _ in range(seg_count):
            append_seg((float(tokens[pos]), float(tokens[pos + 1])))
            pos += 2
        if cross_check:
            out_lines.append(oracle_case_checked(flat_rate, slope_factor, max_speed, fuel_limit, segments))
        else:
            out_lines.append(solve_case_breakpoints(flat_rate, slope_factor, max_speed, fuel_limit, segments))
    return "\n".join(out_lines) + "\n"


def format_case(
    flat_rate: float | str,
    slope_factor: float | str,
    max_speed: float | str,
    fuel_limit: float | str,
    segments: list[tuple[float | str, float | str]],
) -> str:
    lines = [f"{flat_rate} {slope_factor} {max_speed} {fuel_limit}", str(len(segments))]
    for horiz_dist, height_diff in segments:
        lines.append(f"{horiz_dist} {height_diff}")
    return "\n".join(lines) + "\n"


def format_cases(cases: list[str]) -> str:
    return f"{len(cases)}\n" + "".join(cases)


def oracle_strict(text: str) -> str:
    return parse_and_solve(text, cross_check=True)


def oracle_fast(text: str) -> str:
    return parse_and_solve(text, cross_check=False)


def verify_sample_matches_statement() -> None:
    sample_text = (
        "2\n"
        "1.0 100.0 200.0 10\n"
        "2\n"
        "1000 0\n"
        "1000 -1000\n"
        "10.0 1.0 150 0.0\n"
        "1\n"
        "100.0 -100.0\n"
    )
    ans = oracle_strict(sample_text).splitlines()
    assert abs(float(ans[0]) - 0.1141421356) < 1e-9, ans
    assert abs(float(ans[1]) - 1.414213562) < 1e-9, ans


def verify_heuristic_trap() -> str:
    flat_rate = 1.0
    slope_factor = 10.0
    max_speed = 200.0
    fuel_limit = 20.0
    segments = [(1000.0, 0.0), (1000.0, 500.0), (1000.0, -500.0)]
    optimal = float(oracle_case_checked(flat_rate, slope_factor, max_speed, fuel_limit, segments))

    dist0 = 1.0
    dist1 = math.sqrt(1.0 + 0.25)
    dist2 = math.sqrt(1.0 + 0.25)
    f_per_seg = fuel_limit / 3.0
    v0 = f_per_seg / (dist0 * flat_rate)
    v1 = (f_per_seg / dist1 - slope_factor * 0.5) / flat_rate
    v2 = (f_per_seg / dist2 + slope_factor * 0.5) / flat_rate
    equal_fuel_time = dist0 / v0 + dist1 / v1 + dist2 / v2
    assert equal_fuel_time > optimal + 1e-3, (equal_fuel_time, optimal)

    case_a = format_case(flat_rate, slope_factor, max_speed, fuel_limit, segments)
    case_b = format_case(1.0, 50.0, 200.0, 10.0, [(1000.0, 0.0), (1000.0, -1000.0)])
    case_c = format_case(1.0, 100.0, 200.0, 5.0, [(1000.0, 0.0), (1000.0, -200.0), (1000.0, -1000.0)])
    return format_cases([case_a, case_b, case_c])


def build_random_block(rng: random.Random, per_seed: int) -> str:
    cases: list[str] = []
    for kind in range(per_seed):
        flat_rate = round(rng.uniform(0.1, 100.0), 3)
        slope_factor = round(rng.uniform(0.1, 100.0), 3)
        max_speed = round(rng.uniform(10.0, 200.0), 2)
        mode = kind % 4
        seg_count = rng.randint(1, 45)
        segments: list[tuple[float, float]] = []
        if mode == 0:
            fuel_limit = 0.0
            for _ in range(seg_count):
                horiz_dist = round(rng.uniform(1.0, 1000.0), 2)
                height_diff = round(rng.uniform(-1000.0, -1.0), 2)
                segments.append((horiz_dist, height_diff))
        elif mode == 1:
            fuel_limit = round(rng.uniform(0.0, 50.0), 3)
            for _ in range(seg_count):
                horiz_dist = round(rng.uniform(1.0, 1000.0), 2)
                height_diff = round(rng.uniform(-1000.0, 1000.0), 2)
                segments.append((horiz_dist, height_diff))
        elif mode == 2:
            fuel_limit = round(rng.uniform(0.1, 50.0), 3)
            for _ in range(seg_count):
                horiz_dist = round(rng.uniform(50.0, 1000.0), 2)
                height_diff = round(rng.uniform(-800.0, 50.0), 2)
                segments.append((horiz_dist, height_diff))
        else:
            fuel_limit = round(rng.uniform(0.5, 50.0), 3)
            for _ in range(seg_count):
                horiz_dist = float(rng.randint(1, 1000))
                height_diff = float(rng.randint(-1000, 1000))
                segments.append((horiz_dist, height_diff))
        cases.append(format_case(flat_rate, slope_factor, max_speed, fuel_limit, segments))
    return format_cases(cases)


def build_exhaustive_cases() -> list[tuple[str, str]]:
    items: list[tuple[str, str]] = []
    slopes = (-100, 0, 100)
    fuels = ("0.0", "0.5", "5.0", "50.0")
    idx = 0
    for y_one in slopes:
        for y_two in slopes:
            for fuel in fuels:
                if idx < 18:
                    text = format_cases([
                        format_case("1.0", "10.0", "100.0", fuel, [(100, y_one), (100, y_two)])
                    ])
                    items.append((f"grid{idx:02d}", text))
                idx += 1
    return items


def build_large_decimal_suite(case_count: int, seg_count: int, seed: int) -> str:
    rng = random.Random(seed)
    parts: list[str] = [f"{case_count}\n"]
    for case_idx in range(case_count):
        flat_rate = 0.25 + (case_idx % 4) * 0.25
        slope_factor = 70.0 + (case_idx % 6) * 5.0
        max_speed = 200.0
        fuel_limit = 35.0 + (case_idx % 15) * 1.0
        parts.append(f"{flat_rate:.2f} {slope_factor:.2f} {max_speed:.1f} {fuel_limit:.2f}\n{seg_count}\n")
        seg_lines = [
            f"{rng.uniform(100.0, 200.0):.3f} {rng.uniform(-400.0, -100.0):.3f}\n"
            for _ in range(seg_count)
        ]
        parts.append("".join(seg_lines))
    return "".join(parts)


def build_long_run_suite(case_count: int, seg_count: int, seed: int) -> str:
    rng = random.Random(seed)
    parts: list[str] = [f"{case_count}\n"]
    for case_idx in range(case_count):
        mode = case_idx % 4
        if mode == 0:
            parts.append(f"1.0 100.0 200.0 20.0\n{seg_count}\n")
            seg_lines = [f"{rng.randint(100, 400)} {rng.randint(-400, -10)}\n" for _ in range(seg_count)]
        elif mode == 1:
            parts.append(f"10.0 10.0 150.0 0.0\n{seg_count}\n")
            seg_lines = [f"{rng.randint(100, 400)} {rng.randint(-400, -100)}\n" for _ in range(seg_count)]
        elif mode == 2:
            parts.append(f"50.0 50.0 200.0 1.0\n{seg_count}\n")
            seg_lines = [f"{rng.randint(100, 1000)} {rng.randint(100, 1000)}\n" for _ in range(seg_count)]
        else:
            parts.append(f"0.1 100.0 200.0 50.0\n{seg_count}\n")
            seg_lines = [f"{rng.randint(100, 400)} {rng.randint(-400, 0)}\n" for _ in range(seg_count)]
        parts.append("".join(seg_lines))
    return "".join(parts)


def build_extreme_suite(case_count: int, seg_count: int, seed: int) -> str:
    rng = random.Random(seed)
    parts: list[str] = [f"{case_count}\n"]
    for case_idx in range(case_count):
        if case_idx % 2 == 0:
            parts.append(f"100.0 100.0 200.0 50.0\n{seg_count}\n")
            seg_lines = [f"{rng.randint(1, 400)} {rng.randint(-400, -1)}\n" for _ in range(seg_count)]
        else:
            parts.append(f"0.1 0.1 10.0 50.0\n{seg_count}\n")
            seg_lines = [f"{rng.randint(1, 1000)} {rng.randint(-1000, 1000)}\n" for _ in range(seg_count)]
        parts.append("".join(seg_lines))
    return "".join(parts)


def build_max_output_suite() -> str:
    cases: list[str] = []
    for case_idx in range(100):
        horiz = 1000
        height = 0
        speed_target = 10.0 + (case_idx % 10) * 1.1
        seg_count = 150
        total_km = (seg_count * horiz) / 1000.0
        fuel_limit = round(0.1 * speed_target * total_km, 4)
        cases.append(format_case("0.1", "0.1", "200.0", f"{fuel_limit:.4f}", [(horiz, height)] * seg_count))
    return format_cases(cases)


def main() -> None:
    verify_sample_matches_statement()

    suite = Suite(
        "BYTESB",
        oracle_fast,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=16_500_000,
        max_output_bytes=1400,
    )

    sample_text = (
        "2\n"
        "1.0 100.0 200.0 10\n"
        "2\n"
        "1000 0\n"
        "1000 -1000\n"
        "10.0 1.0 150 0.0\n"
        "1\n"
        "100.0 -100.0\n"
    )
    suite.add("01_sample", "sample", sample_text, expected=oracle_strict(sample_text))

    tiny_items = [
        ("flat_ok", format_cases([format_case("1.0", "1.0", "100.0", "10.0", [(1000, 0)])])),
        ("flat_zero_fuel", format_cases([format_case("1.0", "1.0", "100.0", "0.0", [(1000, 0)])])),
        ("up_zero_fuel", format_cases([format_case("1.0", "1.0", "100.0", "0.0", [(1000, 1000)])])),
        ("up_vmax", format_cases([format_case("0.1", "0.1", "10.0", "50.0", [(1000, 1000)])])),
        ("up_short_fuel", format_cases([format_case("1.0", "100.0", "200.0", "10.0", [(1000, 1000)])])),
        ("down_free_below", format_cases([format_case("10.0", "1.0", "150.0", "0.0", [(1000, -1000)])])),
        ("down_free_above", format_cases([format_case("1.0", "100.0", "50.0", "0.0", [(1000, -1000)])])),
        ("down_free_exact", format_cases([format_case("1.0", "100.0", "100.0", "0.0", [(1000, -1000)])])),
        ("min_x_flat", format_cases([format_case("0.1", "0.1", "10.0", "0.5", [(1, 0)])])),
    ]
    for label, text in tiny_items:
        suite.add("02_tiny", label, text, expected=oracle_strict(text))

    exact_f0 = math.sqrt(2.0) * 1.0
    exact_vmax = 1.0 * 100.0 * 1.0
    boundary_items = [
        ("param_a_min_b_max", format_cases([format_case("0.1", "100.0", "200.0", "50.0", [(1000, 100), (1000, -1000)])])),
        ("param_a_max_b_min", format_cases([format_case("100.0", "0.1", "10.0", "50.0", [(1000, -100), (500, 0)])])),
        ("exact_f0_imp", format_cases([format_case("1.0", "1.0", "200.0", f"{exact_f0:.15f}", [(1000, 1000)])])),
        ("rounded_f0_over24", format_cases([format_case("1.0", "1.0", "10.0", "1.414214", [(1000, 1000)])])),
        ("tiny_fuel_over24", format_cases([format_case("1.0", "1.0", "200.0", "0.0001", [(1000, 0)])])),
        ("exact_24h", format_cases([format_case("1.0", "1.0", "200.0", "24.0", [(1000, 0)] * 24)])),
        ("down_zero_over24", format_cases([format_case("100.0", "0.1", "200.0", "0.0", [(1000, -1)])])),
        ("exact_vmax_flat", format_cases([format_case("1.0", "10.0", "100.0", f"{exact_vmax:.15f}", [(1000, 0)])])),
        ("just_below_vmax", format_cases([format_case("1.0", "10.0", "100.0", f"{exact_vmax - 1e-4:.10f}", [(1000, 0)])])),
        ("just_above_vmax", format_cases([format_case("1.0", "10.0", "100.0", f"{exact_vmax + 1e-4:.10f}", [(1000, 0)])])),
        ("steep_up_down", format_cases([format_case("0.1", "0.1", "200.0", "50.0", [(1, 1000), (1, -1000)])])),
        ("hundred_single", format_cases([format_case("1.0", "50.0", "120.0", f"{idx * 0.5:.2f}", [(100, -50 + idx)]) for idx in range(100)])),
    ]
    for label, text in boundary_items:
        suite.add("03_boundary", label, text, expected=oracle_strict(text))

    structured_items = [
        ("sorted_asc", format_cases([format_case("1.0", "100.0", "200.0", "15.0", [(100, -100 + idx * 2) for idx in range(100)])])),
        ("sorted_desc", format_cases([format_case("1.0", "100.0", "200.0", "15.0", [(100, 100 - idx * 2) for idx in range(100)])])),
        ("all_equal_pos", format_cases([format_case("1.0", "10.0", "200.0", "25.0", [(100, 10)] * 100)])),
        ("all_equal_zero", format_cases([format_case("2.5", "50.0", "150.0", "30.0", [(200, 0)] * 100)])),
        ("all_equal_neg", format_cases([format_case("1.0", "100.0", "200.0", "0.0", [(100, -50)] * 100)])),
        ("alternating", format_cases([format_case("1.0", "50.0", "200.0", "20.0", [(100, -200 if idx % 2 == 0 else 0) for idx in range(100)])])),
        ("dup_breakpoints", format_cases([format_case("1.0", "100.0", "200.0", "10.0", [(100 + (idx % 7) * 50, -(50 + (idx % 3) * 25) * (100 + (idx % 7) * 50) / 100.0) for idx in range(90)])])),
    ]
    for label, text in structured_items:
        suite.add("04_structured", label, text, expected=oracle_strict(text))

    rng_adv = random.Random(20260505)
    clustered = [(100.0, -round(50.0 + rng_adv.uniform(-1e-3, 1e-3), 6)) for _ in range(10000)]
    all_dup = [(100.0 + (idx % 5) * 10.0, -0.5 * (100.0 + (idx % 5) * 10.0)) for idx in range(10000)]
    one_flat = [(100.0, -100.0)] * 9999 + [(1.0, 0.0)]
    exact_vmax_mix = [(100.0, -200.0)] * 5000 + [(100.0, -50.0)] * 5000
    adv_items = [
        ("clustered_10k", format_cases([format_case("1.0", "100.0", "200.0", "30.0", clustered)])),
        ("duplicates_10k", format_cases([format_case("1.0", "100.0", "200.0", "20.0", all_dup)])),
        ("one_flat_zero_fuel", format_cases([format_case("1.0", "100.0", "200.0", "0.0", one_flat)])),
        ("exact_vmax_10k", format_cases([format_case("1.0", "100.0", "200.0", "0.0", exact_vmax_mix)])),
    ]
    for label, text in adv_items:
        suite.add("05_adversarial", label, text, expected=oracle_fast(text))

    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        text = build_random_block(rng, 4)
        suite.add("06_random", f"s{seed:02d}", text, seed=seed, expected=oracle_strict(text))

    for label, text in build_exhaustive_cases():
        suite.add("07_exhaustive", label, text, expected=oracle_strict(text))

    max_in_text = build_large_decimal_suite(100, 10000, 20260808)
    suite.add("08_max_input", "max100x10k", max_in_text, expected=oracle_fast(max_in_text))

    max_out_text = build_max_output_suite()
    suite.add("09_max_output", "max100_lines", max_out_text, expected=oracle_strict(max_out_text))

    fmt_text = (
        "\n\n  2 \n\n"
        "  1.0   100.0\t200.0  10  \n"
        "\n  2\n"
        "  1000   0  \n"
        "  1000  -1000\n\n"
        "10.0 1.0 150 0.0 1 100.0 -100.0\n\n"
    )
    suite.add("10_format", "blank_spaces", fmt_text, expected=oracle_strict(fmt_text), raw=True)

    state_cases: list[str] = []
    for rep in range(15):
        state_cases.append(format_case("1.0", "10.0", "100.0", "0.0", [(1000, 1000)]))
        state_cases.append(format_case("1.0", "10.0", "100.0", "50.0", [(100, -100)]))
        state_cases.append(format_case("10.0", "1.0", "150.0", "0.0", [(100, -100)]))
        state_cases.append(format_case("1.0", "100.0", "200.0", "10.0", [(1000, 0), (1000, -1000)]))
        if rep == 5:
            state_cases.append(format_case("1.0", "100.0", "200.0", "15.0", [(100, -10 - idx % 50) for idx in range(2000)]))
    state_text = format_cases(state_cases)
    suite.add("11_state", "repeated_mix", state_text, expected=oracle_fast(state_text))

    num_cases = [
        format_case("0.1", "100.0", "200.0", "0.0", [(1, -1000)]),
        format_case("100.0", "0.1", "10.0", "50.0", [(1000, -1)]),
        format_case("0.1", "0.1", "200.0", "50.0", [(1000, 0)] * 100),
        format_case("100.0", "100.0", "200.0", "50.0", [(1000, 1000)] * 50),
        format_case("1.0", "1.0", "100.0", "0.0", [(100, "-0.0")]),
        format_case("1.0", "1.0", "100.0", "1.0", [(100, "-0.0")]),
        format_case("0.1", "0.1", "10.0", "0.000001", [(1, 0)]),
    ]
    num_text = format_cases(num_cases)
    suite.add("12_numeric", "extremes", num_text, expected=oracle_strict(num_text))

    long_run_text = build_long_run_suite(100, 10000, 20261313)
    suite.add("13_long_run", "run100x10k", long_run_text, expected=oracle_fast(long_run_text))

    extreme_text = build_extreme_suite(100, 10000, 20261414)
    suite.add("14_extreme", "bounds100x10k", extreme_text, expected=oracle_fast(extreme_text))

    huge_zeros = "0" * 5000 + "1000.0"
    chunk_zeros = "0" * 262200 + "100.0"
    env_no_nl = "2\n0001.0 00100.0 00200.0 0010\n2\n" + huge_zeros + " +0.0\n1e3 -1.000e+3\n+10.0 1. 150 .0\n1\n" + chunk_zeros + " -100.0"
    env_crlf = "2\r\n1.0\t100.0\t200.0\t10  \r\n2\r\n1000\t0  \r\n1000\t-1000\r\n10.0 1.0 150 0.0\r\n1\r\n100.0 -100.0  \r\n"
    suite.add("15_envelope", "no_nl_zeros_sci", env_no_nl, expected=oracle_fast(env_no_nl), raw=True)
    suite.add("15_envelope", "crlf_tabs", env_crlf, expected=oracle_strict(env_crlf), raw=True)

    suite.skip(
        "16_recursion",
        "Independent road segments have no tree, graph, or recursive structure; solver is purely iterative.",
    )

    mem_segs = [(100.0 + (idx % 100), -(1.0 + (idx % 198))) for idx in range(10000)]
    mem_text = format_cases([format_case("1.0", "100.0", "200.0", "20.0", mem_segs)] * 5)
    suite.add("17_memory", "full_active_10k", mem_text, expected=oracle_fast(mem_text))

    kahan_seg_dist = math.sqrt(100.0 * 100.0 + 10.0 * 10.0) / 1000.0
    kahan_fuel_exact = 10000 * kahan_seg_dist * 0.1 * (10.0 / 100.0)
    kahan_segs = [(100, 10)] * 10000
    prec_cases = [
        format_case("1.0", "0.1", "200.0", f"{kahan_fuel_exact:.14f}", kahan_segs),
        format_case("1.0", "0.1", "200.0", f"{kahan_fuel_exact + 0.05:.14f}", kahan_segs),
        format_case("100.0", "0.1", "200.0", "0.0", [(1000, -0.001)]),
        format_case("1.0", "100.0", "200.0", "10.0", [(1000, 0), (1000, -100), (1000, -100.000001)]),
        format_case("1.0", "100.0", "200.0", "5.0000000001", [(1000, 0), (1000, -50)]),
    ]
    prec_text = format_cases(prec_cases)
    suite.add("18_precision", "kahan_and_break", prec_text, expected=oracle_fast(prec_text))

    suite.skip(
        "19_collision",
        "No hash table or keyed map is used; segments reside in flat float arrays indexed sequentially.",
    )

    trap_text = verify_heuristic_trap()
    suite.add("20_heuristic_trap", "equal_fuel_trap", trap_text, expected=oracle_strict(trap_text))

    suite.write()


if __name__ == "__main__":
    main()
