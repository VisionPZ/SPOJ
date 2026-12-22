#!/usr/bin/env python3
from __future__ import annotations

import pathlib
import random
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_INPUT_TARGET = 1_500_000
MAX_OUTPUT_TARGET = 420_000
SAMPLE_INPUT = (
    "2\n"
    "10 2\n"
    "1 2 5 1 5 1\n"
    "2 2 6 1 6 1\n"
    "5 3\n"
    "3 3 1 1 1 1 1 1\n"
    "3 3 1 1 1 1 1 1\n"
    "3 3 1 1 1 1 1 1\n"
)

CASE_CACHE: dict[tuple[int, tuple[tuple[int, tuple[tuple[int, int], ...]], ...]], int] = {}


def solve_backtrack(max_react: int, colors: list[tuple[int, list[tuple[int, int]]]]) -> int:
    gems: list[tuple[int, int, int]] = []
    limits: list[int] = []
    for color_idx, (limit, pairs) in enumerate(colors):
        limits.append(limit)
        for react, val in pairs:
            gems.append((color_idx, react, val))
    best = 0
    total = len(gems)
    for special_idx in range(-1, total):
        base_val = gems[special_idx][2] if special_idx >= 0 else 0
        remaining = [gems[idx] for idx in range(total) if idx != special_idx]
        count1 = [0] * len(colors)
        count2 = [0] * len(colors)

        def explore(pos: int, react1: int, react2: int, val: int) -> None:
            nonlocal best
            if pos == len(remaining):
                if val > best:
                    best = val
                return
            c_idx, react, gain = remaining[pos]
            explore(pos + 1, react1, react2, val)
            if react1 + react <= max_react and count1[c_idx] < limits[c_idx]:
                count1[c_idx] += 1
                explore(pos + 1, react1 + react, react2, val + gain)
                count1[c_idx] -= 1
            if react2 + react <= max_react and count2[c_idx] < limits[c_idx]:
                count2[c_idx] += 1
                explore(pos + 1, react1, react2 + react, val + gain)
                count2[c_idx] -= 1

        explore(0, 0, 0, base_val)
    return best


def oracle_case(max_react: int, colors: list[tuple[int, list[tuple[int, int]]]]) -> int:
    key = (max_react, tuple((lim, tuple(sorted(pairs))) for lim, pairs in colors))
    if key in CASE_CACHE:
        return CASE_CACHE[key]

    best_ineligible = 0
    active_colors: list[tuple[int, list[tuple[int, int]]]] = []
    for limit, pairs in colors:
        eligible: list[tuple[int, int]] = []
        for react, val in pairs:
            if limit == 0 or react > max_react:
                if val > best_ineligible:
                    best_ineligible = val
            else:
                eligible.append((react, val))
        if eligible:
            eligible.sort(key=lambda pair: (pair[0], -pair[1]))
            pruned: list[tuple[int, int]] = []
            for idx, (react, val) in enumerate(eligible):
                dom = 0
                for prior in range(idx):
                    if eligible[prior][1] >= val:
                        dom += 1
                cap = limit * 2 + 1 if val > best_ineligible else limit * 2
                if dom < cap:
                    pruned.append((react, val))
            active_colors.append((limit, pruned))

    if not active_colors:
        CASE_CACHE[key] = best_ineligible
        return best_ineligible

    best_by_state: dict[tuple[int, int, int], int] = {(0, 0, 0): 0}
    for limit, eligible in active_colors:
        gem_count = len(eligible)
        single_subsets: list[tuple[int, int, int]] = [(0, 0, 0)]

        def build_subsets(start: int, left: int, mask: int, react_sum: int, val_sum: int) -> None:
            if left == 0:
                return
            for idx in range(start, gem_count):
                react, val = eligible[idx]
                next_react = react_sum + react
                if next_react <= max_react:
                    next_mask = mask | (1 << idx)
                    next_val = val_sum + val
                    single_subsets.append((next_mask, next_react, next_val))
                    build_subsets(idx + 1, left - 1, next_mask, next_react, next_val)

        build_subsets(0, limit, 0, 0, 0)

        subset_by_react: dict[int, list[tuple[int, int]]] = {}
        for mask, react_sum, val_sum in single_subsets:
            bucket = subset_by_react.setdefault(react_sum, [])
            bucket.append((mask, val_sum))

        color_zero: dict[tuple[int, int], int] = {}
        color_one: dict[tuple[int, int], int] = {}
        all_masks_best: dict[int, int] = {}
        for idx in range(gem_count):
            all_masks_best[1 << idx] = eligible[idx][1]

        sub_count = len(single_subsets)
        for first_idx in range(sub_count):
            mask1, react1, val1 = single_subsets[first_idx]
            for second_idx in range(first_idx, sub_count):
                mask2, react2, val2 = single_subsets[second_idx]
                if mask1 & mask2:
                    continue
                low_r, high_r = (react1, react2) if react1 <= react2 else (react2, react1)
                pair_val = val1 + val2
                prev0 = color_zero.get((low_r, high_r), -1)
                if pair_val > prev0:
                    color_zero[(low_r, high_r)] = pair_val
                used_mask = mask1 | mask2
                best_sp = best_ineligible
                for idx in range(gem_count):
                    if not (used_mask & (1 << idx)):
                        gain = eligible[idx][1]
                        if gain > best_sp:
                            best_sp = gain
                if best_sp > best_ineligible:
                    cand1 = pair_val + best_sp
                    prev1 = color_one.get((low_r, high_r), -1)
                    if cand1 > prev1:
                        color_one[(low_r, high_r)] = cand1

        if len(best_by_state) * (len(color_zero) + len(color_one)) > 250_000:
            CASE_CACHE[key] = _solve_python_exact_grid(max_react, active_colors, best_ineligible)
            return CASE_CACHE[key]

        next_states: dict[tuple[int, int, int], int] = {}
        for (used0, r0a, r0b), val0 in best_by_state.items():
            for (r1a, r1b), val1 in color_zero.items():
                if r0a + r1a <= max_react and r0b + r1b <= max_react:
                    na, nb = r0a + r1a, r0b + r1b
                    if na > nb:
                        na, nb = nb, na
                    st = (used0, na, nb)
                    nv = val0 + val1
                    if nv > next_states.get(st, -1):
                        next_states[st] = nv
                if r1a != r1b and r0a + r1b <= max_react and r0b + r1a <= max_react:
                    na, nb = r0a + r1b, r0b + r1a
                    if na > nb:
                        na, nb = nb, na
                    st = (used0, na, nb)
                    nv = val0 + val1
                    if nv > next_states.get(st, -1):
                        next_states[st] = nv
            if used0 == 0:
                for (r1a, r1b), val1 in color_one.items():
                    if r0a + r1a <= max_react and r0b + r1b <= max_react:
                        na, nb = r0a + r1a, r0b + r1b
                        if na > nb:
                            na, nb = nb, na
                        st = (1, na, nb)
                        nv = val0 + val1
                        if nv > next_states.get(st, -1):
                            next_states[st] = nv
                    if r1a != r1b and r0a + r1b <= max_react and r0b + r1a <= max_react:
                        na, nb = r0a + r1b, r0b + r1a
                        if na > nb:
                            na, nb = nb, na
                        st = (1, na, nb)
                        nv = val0 + val1
                        if nv > next_states.get(st, -1):
                            next_states[st] = nv
        best_by_state = next_states

    answer = best_ineligible
    for (used_sp, _, _), val in best_by_state.items():
        total_val = val + best_ineligible if used_sp == 0 else val
        if total_val > answer:
            answer = total_val
    CASE_CACHE[key] = answer
    return answer


def _solve_python_exact_grid(
    max_react: int,
    active_colors: list[tuple[int, list[tuple[int, int]]]],
    best_ineligible: int,
) -> int:
    stride = max_react + 1
    size = stride * stride
    neg = -10**9
    dp0 = [neg] * size
    dp1 = [neg] * size
    dp0[0] = 0
    for limit, eligible in active_colors:
        gem_count = len(eligible)
        if all(r == eligible[0][0] for r, _ in eligible) and len(eligible) >= 2:
            weight = eligible[0][0]
            sorted_vals = sorted((v for _, v in eligible), reverse=True)
            prefix = [0]
            for v in sorted_vals:
                prefix.append(prefix[-1] + v)
            ndp0 = dp0[:]
            ndp1 = dp1[:]
            max_take = min(limit, gem_count)
            for c1 in range(max_take + 1):
                dr1 = c1 * weight
                if dr1 > max_react:
                    break
                for c2 in range(max_take + 1):
                    if c1 + c2 > gem_count:
                        break
                    dr2 = c2 * weight
                    if dr2 > max_react:
                        break
                    gain0 = prefix[c1 + c2]
                    gain1 = prefix[c1 + c2 + 1] if c1 + c2 < gem_count else -1
                    for r1 in range(dr1, max_react + 1):
                        drow = r1 * stride
                        srow = (r1 - dr1) * stride
                        for r2 in range(dr2, max_react + 1):
                            v0 = dp0[srow + r2 - dr2]
                            if v0 >= 0:
                                if v0 + gain0 > ndp0[drow + r2]:
                                    ndp0[drow + r2] = v0 + gain0
                                if gain1 >= 0 and v0 + gain1 > ndp1[drow + r2]:
                                    ndp1[drow + r2] = v0 + gain1
                            v1 = dp1[srow + r2 - dr2]
                            if v1 >= 0 and v1 + gain0 > ndp1[drow + r2]:
                                ndp1[drow + r2] = v1 + gain0
            dp0, dp1 = ndp0, ndp1
            continue

        cur0: dict[tuple[int, int], list[int]] = {(0, 0): dp0[:]}
        cur1: dict[tuple[int, int], list[int]] = {(0, 0): dp1[:]}
        for weight, val in eligible:
            next0 = {pair: arr[:] for pair, arr in cur0.items()}
            next1 = {pair: arr[:] for pair, arr in cur1.items()}
            for (c1, c2), arr0 in cur0.items():
                if val > best_ineligible:
                    dst_sp = next1.setdefault((c1, c2), [neg] * size)
                    for idx, cur_val in enumerate(arr0):
                        if cur_val >= 0 and cur_val + val > dst_sp[idx]:
                            dst_sp[idx] = cur_val + val
                if c1 < limit:
                    dst1 = next0.setdefault((c1 + 1, c2), [neg] * size)
                    shift = weight * stride
                    for pos in range(shift, size):
                        cand = arr0[pos - shift] + val
                        if cand > dst1[pos]:
                            dst1[pos] = cand
                if c2 < limit:
                    dst2 = next0.setdefault((c1, c2 + 1), [neg] * size)
                    for r1 in range(max_react + 1):
                        base = r1 * stride
                        for r2 in range(weight, max_react + 1):
                            cand = arr0[base + r2 - weight] + val
                            if cand > dst2[base + r2]:
                                dst2[base + r2] = cand
            for (c1, c2), arr1 in cur1.items():
                if c1 < limit:
                    dst1 = next1.setdefault((c1 + 1, c2), [neg] * size)
                    shift = weight * stride
                    for pos in range(shift, size):
                        cand = arr1[pos - shift] + val
                        if cand > dst1[pos]:
                            dst1[pos] = cand
                if c2 < limit:
                    dst2 = next1.setdefault((c1, c2 + 1), [neg] * size)
                    for r1 in range(max_react + 1):
                        base = r1 * stride
                        for r2 in range(weight, max_react + 1):
                            cand = arr1[base + r2 - weight] + val
                            if cand > dst2[base + r2]:
                                dst2[base + r2] = cand
            cur0, cur1 = next0, next1
        ndp0 = [neg] * size
        ndp1 = [neg] * size
        for arr in cur0.values():
            for idx, val in enumerate(arr):
                if val > ndp0[idx]:
                    ndp0[idx] = val
        for arr in cur1.values():
            for idx, val in enumerate(arr):
                if val > ndp1[idx]:
                    ndp1[idx] = val
        dp0, dp1 = ndp0, ndp1

    ans = best_ineligible
    for v0 in dp0:
        if v0 >= 0 and v0 + best_ineligible > ans:
            ans = v0 + best_ineligible
    for v1 in dp1:
        if v1 > ans:
            ans = v1
    return ans


def parse_input(text: str) -> list[tuple[int, list[tuple[int, list[tuple[int, int]]]]]]:
    tokens = text.split()
    if not tokens:
        return []
    pos = 0
    case_count = int(tokens[pos])
    pos += 1
    cases = []
    for _ in range(case_count):
        max_react = int(tokens[pos])
        color_count = int(tokens[pos + 1])
        pos += 2
        colors = []
        for _ in range(color_count):
            limit = int(tokens[pos])
            gem_count = int(tokens[pos + 1])
            pos += 2
            pairs = []
            for _ in range(gem_count):
                react = int(tokens[pos])
                val = int(tokens[pos + 1])
                pos += 2
                pairs.append((react, val))
            colors.append((limit, pairs))
        cases.append((max_react, colors))
    return cases


def oracle(text: str) -> str:
    answers = [str(oracle_case(max_react, colors)) for max_react, colors in parse_input(text)]
    return "\n".join(answers) + ("\n" if answers else "")


def format_cases(cases: list[tuple[int, list[tuple[int, list[tuple[int, int]]]]]], sep: str = "\n", crlf: bool = False) -> str:
    eol = "\r\n" if crlf else "\n"
    lines = [str(len(cases))]
    for max_react, colors in cases:
        lines.append(f"{max_react} {len(colors)}")
        for limit, pairs in colors:
            flat = " ".join(f"{react} {val}" for react, val in pairs)
            lines.append(f"{limit} {len(pairs)} {flat}")
    return sep.join(lines) + eol


def self_check() -> None:
    sample_out = oracle(SAMPLE_INPUT)
    assert sample_out == "3\n9\n", f"sample mismatch: {sample_out!r}"
    assert oracle_case(1, [(0, [(1, 1000)])]) == 1000
    assert oracle_case(1, [(3, [(2, 500), (1000, 999)])]) == 999
    assert oracle_case(100, [(3, [(1, 1000)] * 10) for _ in range(10)]) == 61000
    rng = random.Random(314159)
    for _ in range(60):
        max_react = rng.randint(1, 12)
        color_count = rng.randint(1, 3)
        colors = []
        for _ in range(color_count):
            limit = rng.randint(0, 3)
            gem_count = rng.randint(1, 4)
            pairs = [(rng.randint(1, 15), rng.randint(1, 50)) for _ in range(gem_count)]
            colors.append((limit, pairs))
        assert oracle_case(max_react, colors) == solve_backtrack(max_react, colors)


def make_random_block(rng: random.Random, per_seed: int) -> str:
    cases = []
    for idx in range(per_seed):
        if idx % 10 == 0:
            max_react = rng.randint(1, 100)
            color_count = rng.randint(1, 10)
            colors = []
            for _ in range(color_count):
                limit = rng.randint(0, 3)
                gem_count = rng.randint(1, 10)
                pairs = [(rng.randint(1, 1000), rng.randint(1, 1000)) for _ in range(gem_count)]
                colors.append((limit, pairs))
        elif idx % 4 == 0:
            max_react = rng.randint(1, 10)
            color_count = rng.randint(1, 3)
            colors = []
            for _ in range(color_count):
                limit = rng.randint(0, 3)
                gem_count = rng.randint(1, 5)
                pairs = [(rng.randint(1, 12), rng.randint(1, 1000)) for _ in range(gem_count)]
                colors.append((limit, pairs))
        else:
            max_react = rng.randint(1, 20)
            color_count = rng.randint(1, 3)
            colors = []
            for _ in range(color_count):
                limit = rng.randint(0, 3)
                gem_count = rng.randint(1, 4)
                pairs = [(rng.randint(1, 25), rng.randint(1, 1000)) for _ in range(gem_count)]
                colors.append((limit, pairs))
        cases.append((max_react, colors))
    return format_cases(cases)


def main() -> None:
    self_check()
    suite = Suite(
        "PONY9",
        oracle,
        HERE,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )
    suite.skip(
        "16_recursion",
        "statement bounds C <= 10 colors, N <= 10 crystals, L <= 3, and R <= 100 so the DP is purely iterative with zero recursion",
    )
    suite.skip(
        "18_precision",
        "statement supplies only integer parameters R, C, L, N, r, and v and asks for an exact integer sum with zero floating point math",
    )
    suite.skip(
        "19_collision",
        "reactivity values stay in 1..100 and colors are indexed 0..C-1, so fixed flat arrays replace every hash container",
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "single_unstable", format_cases([(1, [(0, [(1, 1)])])]))
    suite.add("02_tiny", "single_fit", format_cases([(1, [(1, [(1, 1)])])]))
    suite.add("02_tiny", "single_too_heavy", format_cases([(1, [(3, [(2, 42)])])]))
    suite.add("02_tiny", "two_fit_one_color", format_cases([(1, [(1, [(1, 10), (1, 20)])])]))
    suite.add("02_tiny", "three_fit_with_special", format_cases([(1, [(1, [(1, 10), (1, 20), (1, 30)])])]))
    suite.add("02_tiny", "limit_zero_multi", format_cases([(100, [(0, [(1, 5), (2, 1000), (3, 7)])])]))

    suite.add("03_boundary", "all_min_with_max_gem", format_cases([(1, [(0, [(1, 1), (1000, 1000)])])]))
    suite.add("03_boundary", "min_r_max_rv", format_cases([(1, [(3, [(1000, 1000)] * 10) for _ in range(10)])]))
    suite.add("03_boundary", "max_r_all_l3_max_v", format_cases([(100, [(3, [(1, 1000)] * 10) for _ in range(10)])]))
    suite.add("03_boundary", "max_r_exact_fit_100", format_cases([(100, [(1, [(100, 1000), (100, 999), (100, 998)])])]))
    suite.add("03_boundary", "just_over_r", format_cases([(100, [(3, [(101, 500), (101, 1000), (100, 10)])])]))
    suite.add("03_boundary", "mix_l_0_1_2_3", format_cases([(10, [(0, [(1, 9)]), (1, [(5, 8), (5, 7)]), (2, [(4, 6), (6, 5)]), (3, [(2, 4), (2, 3), (3, 2)])])]))
    suite.add("03_boundary", "max_color_count_all_l0", format_cases([(100, [(0, [(1, idx + 1) for idx in range(10)]) for _ in range(10)])]))

    suite.add("04_structured", "sorted_asc", format_cases([(12, [(2, [(idx, idx * 10) for idx in range(1, 7)])])]))
    suite.add("04_structured", "sorted_desc", format_cases([(12, [(2, [(idx, (7 - idx) * 10) for idx in range(6, 0, -1)])])]))
    suite.add("04_structured", "all_equal_gcd_10", format_cases([(100, [(3, [(10, 10)] * 10) for _ in range(5)])]))
    suite.add("04_structured", "alternating_weights", format_cases([(20, [(3, [(1, 100), (19, 100), (2, 99), (18, 99), (3, 98), (17, 98)])])]))
    suite.add("04_structured", "clustered_duplicates", format_cases([(30, [(2, [(5, 100), (5, 90), (5, 80), (5, 70), (5, 60), (5, 50), (5, 40)])])]))
    suite.add("04_structured", "gcd_scaling_prime", format_cases([(91, [(3, [(7, 50), (14, 120), (21, 200), (28, 300), (35, 400), (49, 600)])])]))

    suite.add("05_adversarial", "many_l3_same_r_high_v", format_cases([(100, [(3, [(1, 950)] * 10) for _ in range(10)])]))
    suite.add("05_adversarial", "all_l0_except_last", format_cases([(50, [(0, [(1, 900)] * 10) for _ in range(9)] + [(3, [(10, 1000)] * 10)])]))
    suite.add("05_adversarial", "single_heavy_high_v_plus_light", format_cases([(10, [(3, [(10, 1000)] + [(1, 200)] * 9), (3, [(10, 999)] + [(1, 199)] * 9)])]))
    suite.add("05_adversarial", "dominant_pruning_edge", format_cases([(15, [(1, [(1, 500), (1, 499), (2, 498), (2, 497), (3, 496), (3, 495), (4, 494)])])]))
    suite.add("05_adversarial", "dense_mid_react_multi", format_cases([(40, [(3, [(r * 3 + 1, 1000 - r * 30) for r in range(8)]) for _ in range(4)])]))
    suite.add("05_adversarial", "dense_r100_c10_l3_n10", format_cases([
        (100, [(3, [((c * 7 + i * 5) % 45 + 1, 1000 - (c * 13 + i * 29) % 500) for i in range(10)]) for c in range(10)])
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    exhaustive_cases = []
    for max_react in (1, 2, 3):
        for limit in (0, 1, 2):
            for r1 in (1, 2, 3):
                for r2 in (1, 2, 3):
                    if r1 > r2:
                        continue
                    cases_item = [(max_react, [(limit, [(r1, 5), (r2, 9)])])]
                    exhaustive_cases.append((f"r{max_react}_l{limit}_{r1}_{r2}", format_cases(cases_item)))
    suite.exhaustive_cases(lambda: exhaustive_cases)

    max_in_unit = (100, [(3, [(10, 999)] * 10) for _ in range(10)])
    unit_block = f"100 10\n" + "\n".join("3 10 " + " ".join("10 999" for _ in range(10)) for _ in range(10)) + "\n"
    unit_answer = str(oracle_case(*max_in_unit))
    max_in_count = (MAX_INPUT_TARGET - 16) // len(unit_block)
    max_in_text = f"{max_in_count}\n" + unit_block * max_in_count
    max_in_expected = (unit_answer + "\n") * max_in_count
    suite.add("08_max_input", "max_1_5mb_gcd10", max_in_text, expected=max_in_expected, raw=True)

    max_out_case = (1, [(0, [(1, 1000)])])
    max_out_block = "1 1\n0 1 1 1000\n"
    max_out_ans = str(oracle_case(*max_out_case))
    max_out_count = (MAX_OUTPUT_TARGET - 10) // (len(max_out_ans) + 1) + 5
    max_out_text = f"{max_out_count}\n" + max_out_block * max_out_count
    max_out_expected = (max_out_ans + "\n") * max_out_count
    suite.add("09_max_output", "max_lines_1000", max_out_text, expected=max_out_expected, raw=True)

    suite.add("10_format", "blank_lines", SAMPLE_INPUT.replace("\n", "\n\n"), expected="3\n9\n")
    suite.add("10_format", "extra_spaces", "  2   \n  10   2 \n 1  2  5  1  5  1  \n  2 2   6 1 6 1\n 5  3\n3 3 1 1 1 1 1 1\n3 3 1 1 1 1 1 1\n3 3 1 1 1 1 1 1\n", expected="3\n9\n")
    suite.add("10_format", "crlf_sample", SAMPLE_INPUT.replace("\n", "\r\n"), expected="3\n9\n")

    state_mix = [
        (100, [(3, [(1, 1000)] * 10) for _ in range(10)]),
        (1, [(0, [(1, 1)])]),
        (100, [(3, [(1, 950)] * 10) for _ in range(10)]),
        (1, [(1, [(1, 2)])]),
        (15, [(2, [(9, 65)]), (1, [(11, 34), (13, 6)]), (0, [(17, 26), (1, 25)])]),
        (1, [(1, [(1, 45), (15, 95), (15, 39), (14, 100)]), (0, [(17, 42), (17, 66)]), (1, [(17, 14), (18, 93), (12, 29)])]),
        (12, [(1, [(9, 57), (19, 74), (12, 32), (15, 65)]), (2, [(2, 24), (4, 3), (14, 85)])]),
        (100, [(3, [(10, 10)] * 10) for _ in range(10)]),
    ] * 10
    suite.add("11_state", "mixed_i16_i32_tiny_leaks", format_cases(state_mix))

    numeric_cases = [
        (100, [(3, [(1, 900)] * 10) for _ in range(10)]),
        (100, [(3, [(1, 940)] * 10) for _ in range(10)]),
        (100, [(3, [(1, 950)] * 10) for _ in range(10)]),
        (100, [(3, [(1, 960)] * 10) for _ in range(10)]),
        (100, [(3, [(1, 970)] * 10) for _ in range(10)]),
        (100, [(3, [(1, 1000)] * 10) for _ in range(10)]),
        (100, [(3, [(1, 1)] * 10) for _ in range(10)]),
        (100, [(3, [(1, 999)] * 9 + [(1000, 1000)]) for _ in range(10)]),
    ]
    suite.add("12_numeric", "int16_int32_boundaries", format_cases(numeric_cases))

    long_rng = random.Random(777)
    dense_case = (
        100,
        [[(long_rng.randint(1, 50), long_rng.randint(1, 1000)) for _ in range(10)] for _ in range(10)],
    )
    dense_colors = [(3, pairs) for pairs in dense_case[1]]
    dense_block = "100 10\n" + "\n".join(
        "3 10 " + " ".join(f"{r} {v}" for r, v in pairs) for pairs in dense_case[1]
    ) + "\n"
    dense_ans = str(_solve_python_exact_grid(100, dense_colors, 0))
    dense_reps = 200
    suite.add(
        "13_long_run",
        "dense_r100_200_repeats",
        f"{dense_reps}\n" + dense_block * dense_reps,
        expected=(dense_ans + "\n") * dense_reps,
        raw=True,
    )

    extreme_cases = [
        (100, [(3, [(1, 1000)] * 10) for _ in range(10)]),
        (100, [(3, [(1, 960)] * 10) for _ in range(10)]),
        (100, [(3, [(10, 1000)] * 10) for _ in range(10)]),
        (100, [(3, [(1, 1000)] * 6 + [(100, 1000)] * 4) for _ in range(10)]),
        dense_colors_pair := (100, dense_colors),
    ]
    extreme_expected = "\n".join(
        [
            "61000",
            str(61 * 960),
            str(21 * 1000),
            "61000",
            dense_ans,
        ]
    ) + "\n"
    suite.add("14_extreme", "combined_max_all", format_cases(extreme_cases), expected=extreme_expected)

    no_nl = SAMPLE_INPUT.rstrip("\n")
    suite.add("15_envelope", "no_trailing_newline", no_nl, expected="3\n9\n", raw=True)
    leading_zeros = "002\n010 002\n01 02 005 001 05 01\n02 02 06 01 06 01\n05 03\n03 03 01 01 01 01 01 01\n03 03 01 01 01 01 01 01\n03 03 01 01 01 01 01 01\n"
    suite.add("15_envelope", "leading_zeros", leading_zeros, expected="3\n9\n")
    tabs_crlf = SAMPLE_INPUT.replace(" ", "\t").replace("\n", "\r\n").rstrip("\r\n")
    suite.add("15_envelope", "tabs_crlf_eof", tabs_crlf, expected="3\n9\n", raw=True)

    suite.add("17_memory", "max_table_i16_and_i32", format_cases([
        (100, [(3, [(1, 1000)] * 10) for _ in range(10)]),
        (100, [(3, [(1, 500)] * 10) for _ in range(10)]),
        (100, [(3, [(10, 1000)] * 10) for _ in range(10)]),
    ]))

    suite.add("20_heuristic_trap", "ratio_greedy_fails", format_cases([
        (10, [(2, [(6, 11), (5, 9), (5, 9), (10, 11)])]),
    ]))
    suite.add("20_heuristic_trap", "max_gem_in_special_fails", format_cases([
        (10, [(1, [(10, 100), (1, 1)]), (1, [(100, 99)])]),
    ]))
    suite.add("20_heuristic_trap", "unstable_color_special_wins", format_cases([
        (10, [(0, [(1, 1000)]), (2, [(5, 10), (5, 10)])]),
    ]))
    suite.add("20_heuristic_trap", "fill_bag_one_first_fails", format_cases([
        (10, [(2, [(4, 10), (4, 10), (5, 11), (5, 11)]), (1, [(6, 15), (6, 15)])]),
    ]))
    suite.add("20_heuristic_trap", "color_limit_forces_split", format_cases([
        (10, [(1, [(4, 10), (5, 10), (6, 10)])]),
    ]))

    suite.write()


if __name__ == "__main__":
    main()
