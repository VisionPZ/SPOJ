#!/usr/bin/env python3
from collections import Counter, deque
from functools import lru_cache
import itertools
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE
while ROOT != ROOT.parent and not (ROOT / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def elegance(arrangement, weight_list):
    total = 0
    for idx in range(1, len(arrangement)):
        total += (arrangement[idx] - arrangement[idx - 1]) * weight_list[idx]
    return total


def target_by_dp(pearl_list, weight_list):
    count = len(pearl_list)
    palette = sorted(set(pearl_list))
    freq = [pearl_list.count(val) for val in palette]
    while len(palette) < 3:
        palette.append(palette[-1] + 1)
        freq.append(0)
    neg_inf = -(10**30)

    @lru_cache(maxsize=None)
    def best_tail(pos, prev_color, rem0, rem1):
        if pos == count:
            return 0
        rem2 = (count - pos) - rem0 - rem1
        counts = (rem0, rem1, rem2)
        best = neg_inf
        prev_val = palette[prev_color]
        for color in range(3):
            if counts[color] == 0:
                continue
            step = (palette[color] - prev_val) * weight_list[pos]
            n0 = rem0 - (1 if color == 0 else 0)
            n1 = rem1 - (1 if color == 1 else 0)
            val = step + best_tail(pos + 1, color, n0, n1)
            if val > best:
                best = val
        return best

    best_score = neg_inf
    for first_color in range(3):
        if freq[first_color] == 0:
            continue
        n0 = freq[0] - (1 if first_color == 0 else 0)
        n1 = freq[1] - (1 if first_color == 1 else 0)
        score = best_tail(1, first_color, n0, n1)
        if score > best_score:
            best_score = score

    result = []
    rem0, rem1, rem2 = freq
    for pos in range(count):
        counts = (rem0, rem1, rem2)
        for color in range(3):
            if counts[color] == 0:
                continue
            n0 = rem0 - (1 if color == 0 else 0)
            n1 = rem1 - (1 if color == 1 else 0)
            if pos == 0:
                val = best_tail(1, color, n0, n1)
            else:
                step = (palette[color] - result[-1]) * weight_list[pos]
                val = step + best_tail(pos + 1, color, n0, n1)
            if val == best_score:
                result.append(palette[color])
                if pos > 0:
                    best_score -= (palette[color] - result[-2]) * weight_list[pos]
                rem0, rem1 = n0, n1
                rem2 = (count - pos - 1) - rem0 - rem1
                break
    return result


def target_by_bruteforce(pearl_list, weight_list):
    best_score = None
    best_perm = None
    for perm in sorted(set(itertools.permutations(pearl_list))):
        score = elegance(perm, weight_list)
        if best_score is None or score > best_score:
            best_score = score
            best_perm = list(perm)
    return best_perm


def cycle_swaps_bfs(start_tuple, target_tuple):
    if start_tuple == target_tuple:
        return 0
    length = len(start_tuple)
    if length == 2:
        return 1
    fwd_seen = {start_tuple}
    bwd_seen = {target_tuple}
    fwd_layer = [start_tuple]
    bwd_layer = [target_tuple]
    fwd_dist = 0
    bwd_dist = 0
    while fwd_layer and bwd_layer:
        if len(fwd_layer) <= len(bwd_layer):
            next_layer = []
            for state in fwd_layer:
                for pos in range(length):
                    nxt = 0 if pos + 1 == length else pos + 1
                    if state[pos] == state[nxt]:
                        continue
                    arr = list(state)
                    arr[pos], arr[nxt] = arr[nxt], arr[pos]
                    cand = tuple(arr)
                    if cand in bwd_seen:
                        return fwd_dist + bwd_dist + 1
                    if cand not in fwd_seen:
                        fwd_seen.add(cand)
                        next_layer.append(cand)
            fwd_layer = next_layer
            fwd_dist += 1
        else:
            next_layer = []
            for state in bwd_layer:
                for pos in range(length):
                    nxt = 0 if pos + 1 == length else pos + 1
                    if state[pos] == state[nxt]:
                        continue
                    arr = list(state)
                    arr[pos], arr[nxt] = arr[nxt], arr[pos]
                    cand = tuple(arr)
                    if cand in fwd_seen:
                        return fwd_dist + bwd_dist + 1
                    if cand not in bwd_seen:
                        bwd_seen.add(cand)
                        next_layer.append(cand)
            bwd_layer = next_layer
            bwd_dist += 1
    return -1


def cycle_swaps_oneway(start_tuple, target_tuple):
    if start_tuple == target_tuple:
        return 0
    length = len(start_tuple)
    seen = {start_tuple}
    queue = deque([(start_tuple, 0)])
    while queue:
        state, dist = queue.popleft()
        for pos in range(length):
            nxt = 0 if pos + 1 == length else pos + 1
            if state[pos] == state[nxt]:
                continue
            arr = list(state)
            arr[pos], arr[nxt] = arr[nxt], arr[pos]
            cand = tuple(arr)
            if cand == target_tuple:
                return dist + 1
            if cand not in seen:
                seen.add(cand)
                queue.append((cand, dist + 1))
    return -1


def solve_case(pearl_list, weight_list, swap_dist):
    count = len(pearl_list)
    target = target_by_dp(pearl_list, weight_list)
    palette = sorted(set(pearl_list))
    color_map = {val: idx for idx, val in enumerate(palette)}
    start_colors = [color_map[val] for val in pearl_list]
    target_colors = [color_map[val] for val in target]
    groups = math.gcd(count, swap_dist)
    cycle_len = count // groups
    total = 0
    for start in range(groups):
        cyc_start = tuple(start_colors[(start + step * swap_dist) % count] for step in range(cycle_len))
        cyc_target = tuple(target_colors[(start + step * swap_dist) % count] for step in range(cycle_len))
        if Counter(cyc_start) != Counter(cyc_target):
            return -1
        total += cycle_swaps_bfs(cyc_start, cyc_target)
    return total


def oracle(text):
    tokens = text.split()
    ptr = 0
    cases = int(tokens[ptr])
    ptr += 1
    lines = []
    for _ in range(cases):
        count = int(tokens[ptr])
        swap_dist = int(tokens[ptr + 1])
        ptr += 2
        pearl_list = [int(tokens[ptr + idx]) for idx in range(count)]
        ptr += count
        weight_list = [int(tokens[ptr + idx]) for idx in range(count)]
        ptr += count
        lines.append(str(solve_case(pearl_list, weight_list, swap_dist)))
    return "\n".join(lines) + "\n"


def fmt_cases(items):
    parts = [str(len(items))]
    for swap_dist, pearl_list, weight_list in items:
        parts.append(f"{len(pearl_list)} {swap_dist}")
        parts.append(" ".join(str(val) for val in pearl_list))
        parts.append(" ".join(str(val) for val in weight_list))
    return "\n".join(parts) + "\n"


def run_self_checks():
    assert solve_case([2, 3, 4, 2, 3], [0, 0, 0, 0, 0], 1) == 3
    assert target_by_dp([2, 3, 4, 2, 3], [0, 0, 0, 0, 0]) == target_by_bruteforce([2, 3, 4, 2, 3], [0, 0, 0, 0, 0])
    assert target_by_dp([1, 2, 3, 1, 2], [9, 2, 10, 5, 5]) == target_by_bruteforce([1, 2, 3, 1, 2], [9, 2, 10, 5, 5])
    assert target_by_dp([10, 20, 30, 10, 30, 20], [100, 1, 5, 5, 2, 8]) == target_by_bruteforce([10, 20, 30, 10, 30, 20], [100, 1, 5, 5, 2, 8])
    assert cycle_swaps_oneway((0, 2, 1, 2), (1, 2, 0, 2)) == 3
    assert cycle_swaps_bfs((0, 2, 1, 2), (1, 2, 0, 2)) == 3
    assert cycle_swaps_oneway((0, 0, 1, 1), (1, 1, 0, 0)) == 2


def main():
    run_self_checks()
    suite = Suite(
        "DCEPC12D",
        oracle,
        HERE,
        level=2,
        max_input_bytes=1152,
        max_output_bytes=15,
    )

    suite.sample(fmt_cases([(1, [2, 3, 4, 2, 3], [0, 0, 0, 0, 0])]))

    suite.add("02_tiny", "n2_all_shapes", fmt_cases([
        (1, [5, 5], [0, 0]),
        (1, [5, 2], [0, 0]),
        (1, [2, 5], [0, 10]),
        (1, [5, 2], [1000000, 0]),
        (1, [10, 1], [1, 1]),
    ]))
    suite.add("02_tiny", "n3_shapes", fmt_cases([
        (1, [3, 2, 1], [0, 0, 0]),
        (2, [3, 2, 1], [0, 5, 10]),
        (1, [2, 1, 2], [0, 1, 2]),
        (2, [1, 2, 1], [5, 5, 5]),
        (1, [3, 1, 2], [0, 2, 10]),
    ]))

    suite.add("03_boundary", "d_edges_and_extremes", fmt_cases([
        (1, [1, 1000000, 1, 1000000, 1, 1000000, 1, 1000000, 1, 1000000, 1, 1000000, 1, 1000000], [0] * 14),
        (13, [1000000] * 7 + [1] * 7, [1000000] * 14),
        (7, [1, 500000, 1000000] * 4 + [1, 1000000], [0, 1000000] * 7),
        (7, [1, 1, 1, 1, 1, 1, 1, 1000000, 1000000, 1000000, 1000000, 1000000, 1000000, 1000000], [0] * 14),
        (1, [1, 1000000], [1000000, 0]),
    ]))
    suite.add("03_boundary", "b0_ignored", fmt_cases([
        (1, [3, 1, 2, 3, 1, 2], [1000000, 0, 0, 0, 0, 0]),
        (1, [3, 1, 2, 3, 1, 2], [0, 0, 0, 0, 0, 0]),
        (2, [1, 2, 3, 1, 2, 3], [999999, 10, 20, 30, 40, 50]),
        (1, [1000000, 1, 999999], [0, 1000000, 999999]),
        (2, [1000000, 1, 999999], [1000000, 0, 1000000]),
    ]))
    suite.add("03_boundary", "gcd_values", fmt_cases([
        (2, [3, 2, 1, 3, 2, 1, 3, 2, 1, 3, 2, 1], [0] * 12),
        (3, [3, 2, 1, 3, 2, 1, 3, 2, 1, 3, 2, 1], [0] * 12),
        (4, [3, 2, 1, 3, 2, 1, 3, 2, 1, 3, 2, 1], [0] * 12),
        (6, [3, 2, 1, 3, 2, 1, 3, 2, 1, 3, 2, 1], [0] * 12),
        (5, [1, 2, 3, 1, 2, 3, 1, 2, 3, 1, 2, 3, 1, 2], [0] * 14),
    ]))

    suite.add("04_structured", "sorted_rev_equal", fmt_cases([
        (1, [1, 1, 1, 2, 2, 2, 3, 3, 3], [0] * 9),
        (1, [3, 3, 3, 2, 2, 2, 1, 1, 1], [0] * 9),
        (1, [7] * 14, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14]),
        (1, [1, 2, 3] * 4 + [1, 2], [0] * 14),
        (1, [3, 2, 1] * 4 + [3, 2], [10, 9, 8, 7, 6, 5, 4, 3, 2, 1, 0, 1, 2, 3]),
    ]))
    suite.add("04_structured", "weight_patterns", fmt_cases([
        (1, [1, 2, 3, 1, 2, 3, 1, 2, 3, 1], list(range(10))),
        (1, [1, 2, 3, 1, 2, 3, 1, 2, 3, 1], list(range(9, -1, -1))),
        (1, [1, 2, 3, 1, 2, 3, 1, 2, 3, 1], [0, 100] * 5),
        (1, [1, 2, 3, 1, 2, 3, 1, 2, 3, 1], [100, 0] * 5),
        (3, [1, 2, 3, 1, 2, 3, 1, 2, 3, 1], [50] * 10),
    ]))
    suite.add("04_structured", "wrap_around_and_rotations", fmt_cases([
        (1, [3, 1, 1, 2, 2, 1, 1], [0] * 7),
        (1, [2, 2, 3, 3, 1, 1], [0] * 6),
        (1, [1, 1, 2, 2, 3, 3, 3, 1, 1, 2, 2], [0] * 11),
        (2, [2, 1, 2, 1, 2, 1, 2, 1], [0] * 8),
        (5, [1, 2, 3, 1, 2, 3, 1, 2], [0] * 8),
    ]))

    antipodal_a = [1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 3, 1, 1]
    antipodal_b = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]
    antipodal_weights = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]
    suite.add("05_adversarial", "antipodal_33", fmt_cases([
        (1, [2, 2, 2, 3, 3, 3, 3, 1, 1, 1, 1, 1, 2, 2], [0] * 14),
        (13, [2, 2, 2, 3, 3, 3, 3, 1, 1, 1, 1, 1, 2, 2], [0] * 14),
        (3, [2, 2, 2, 3, 3, 3, 3, 1, 1, 1, 1, 1, 2, 2], [0] * 14),
        (5, [2, 2, 2, 3, 3, 3, 3, 1, 1, 1, 1, 1, 2, 2], [0] * 14),
        (11, [2, 2, 2, 3, 3, 3, 3, 1, 1, 1, 1, 1, 2, 2], [0] * 14),
    ]))
    suite.add("05_adversarial", "unreachable_and_tiebreak", fmt_cases([
        (2, [1, 1, 2, 2], [0, 0, 0, 0]),
        (2, [1, 2, 1, 2], [0, 0, 0, 0]),
        (2, [1, 2, 3, 1, 2, 3], [0, 10, 10, 10, 10, 10]),
        (3, [1, 2, 3, 1, 2, 3, 1, 2, 3], [0, 5, 10, 5, 10, 5, 10, 5, 10]),
        (4, [1, 2, 3, 1, 2, 3, 1, 2, 3, 1, 2, 3], [0] * 12),
    ]))
    suite.add("05_adversarial", "note1_lex_unreachable", fmt_cases([
        (2, [2, 1, 1, 2], [0, 1, 1, 0]),
        (2, [1, 3, 2, 2, 3, 1], [0, 5, 5, 5, 5, 5]),
        (2, [1, 1, 2, 3, 3, 2], [1, 1, 1, 1, 1, 1]),
        (4, [1, 2, 1, 2, 3, 3, 3, 2], [0, 10, 10, 10, 10, 10, 10, 10]),
        (6, [1, 2, 3, 1, 2, 3, 1, 2, 3, 1, 2, 3], [0, 10, 20, 30, 20, 10, 0, 10, 20, 30, 20, 10]),
    ]))
    suite.add("05_adversarial", "alt_cycles_and_phi_trap", fmt_cases([
        (1, [1, 3, 2, 3], [0, 5, 10, 5]),
        (1, [1, 3, 2, 3, 1, 3, 2, 3], [0, 10, 10, 10, 10, 10, 10, 10]),
        (1, [1, 2, 3, 1, 2, 3, 1, 2, 3, 1, 2, 3, 1, 2], [0, 100, 50] * 4 + [0, 100]),
        (2, antipodal_a, antipodal_b),
        (1, [3, 2, 1, 3, 2, 1, 3, 2, 1, 3, 2, 1, 3, 2], antipodal_weights),
    ]))

    def make_random_block(rng, per_seed):
        items = []
        for idx in range(per_seed):
            if idx == 0:
                count = 14
            elif idx == 1:
                count = rng.randint(10, 14)
            else:
                count = rng.randint(2, 14)
            swap_dist = rng.randint(1, count - 1)
            num_colors = rng.choice([1, 2, 3, 3, 3])
            if rng.random() < 0.5:
                pool = sorted(rng.sample(range(1, 1000001), num_colors))
            else:
                pool = sorted(rng.sample(range(1, 10), num_colors))
            pearl_list = [rng.choice(pool) for _ in range(count)]
            mode = rng.randint(0, 3)
            if mode == 0:
                weight_list = [0] * count
            elif mode == 1:
                weight_list = [rng.randint(0, 5) for _ in range(count)]
            elif mode == 2:
                weight_list = [rng.randint(0, 1000000) for _ in range(count)]
            else:
                weight_list = [rng.choice([0, 1, 5, 5, 1000000]) for _ in range(count)]
            items.append((swap_dist, pearl_list, weight_list))
        return fmt_cases(items)

    suite.random_cases(make_random_block, seeds=32, per_seed=5)

    def make_exhaustive():
        cases = []
        n3_perms = sorted(set(itertools.permutations([1, 2, 3])))
        for start in range(0, len(n3_perms), 5):
            chunk = [(1, list(perm), [0, 0, 0]) for perm in n3_perms[start:start + 5]]
            cases.append((f"n3_d1_{start}", fmt_cases(chunk)))
        for start in range(0, len(n3_perms), 5):
            chunk = [(2, list(perm), [0, 2, 5]) for perm in n3_perms[start:start + 5]]
            cases.append((f"n3_d2_{start}", fmt_cases(chunk)))
        n4_perms = sorted(set(itertools.permutations([1, 2, 2, 3])))
        for start in range(0, len(n4_perms), 5):
            chunk = [(1, list(perm), [0, 0, 0, 0]) for perm in n4_perms[start:start + 5]]
            cases.append((f"n4_d1_{start}", fmt_cases(chunk)))
        for start in range(0, len(n4_perms), 5):
            chunk = [(2, list(perm), [0, 1, 1, 2]) for perm in n4_perms[start:start + 5]]
            cases.append((f"n4_d2_{start}", fmt_cases(chunk)))
        n2_pairs = list(itertools.product([1, 2, 3], repeat=2))
        for start in range(0, len(n2_pairs), 5):
            chunk = [(1, list(pair), [0, 5]) for pair in n2_pairs[start:start + 5]]
            cases.append((f"n2_all_{start}", fmt_cases(chunk)))
        return cases

    suite.exhaustive_cases(make_exhaustive)

    max_in_text = fmt_cases([(13, [1000000] * 14, [1000000] * 14)] * 5)
    assert len(max_in_text.encode("utf-8")) == 1152
    suite.add("08_max_input", "max_bytes_5x14", max_in_text)
    suite.add("08_max_input", "max_3color_5x14", fmt_cases([
        (13, [999998, 999998, 999998, 999998, 999998, 999999, 999999, 999999, 999999, 999999, 1000000, 1000000, 1000000, 1000000], [1000000] * 14),
        (13, [999999, 999999, 999999, 1000000, 1000000, 1000000, 1000000, 999998, 999998, 999998, 999998, 999998, 999999, 999999], [1000000] * 14),
        (13, [1000000, 999999, 999998, 1000000, 999999, 999998, 1000000, 999999, 999998, 1000000, 999999, 999998, 1000000, 999999], [1000000] * 14),
        (13, [999998] * 5 + [999999] * 5 + [1000000] * 4, [1000000] * 14),
        (13, [1000000] * 4 + [999999] * 5 + [999998] * 5, [1000000] * 14),
    ]))

    suite.add("09_max_output", "five_antipodal_33", fmt_cases([
        (1, [2, 2, 2, 3, 3, 3, 3, 1, 1, 1, 1, 1, 2, 2], [0] * 14),
        (13, [2, 2, 2, 3, 3, 3, 3, 1, 1, 1, 1, 1, 2, 2], [0] * 14),
        (1, [3, 3, 3, 3, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2], [0] * 14),
        (13, [2, 2, 2, 2, 3, 3, 3, 3, 3, 1, 1, 1, 1, 1], [0] * 14),
        (1, [3, 3, 2, 2, 2, 2, 2, 1, 1, 1, 1, 1, 3, 3], [0] * 14),
    ]))
    suite.add("09_max_output", "five_impossible", fmt_cases([
        (2, [1, 1, 2, 2], [0, 0, 0, 0]),
        (2, [1, 2, 1, 2], [0, 0, 0, 0]),
        (3, [1, 2, 3, 1, 2, 3], [0, 0, 0, 0, 0, 0]),
        (4, [1, 1, 2, 2, 3, 3, 1, 2], [0] * 8),
        (7, [1, 2, 3, 1, 2, 3, 1, 2, 3, 1, 2, 3, 1, 2], [0] * 14),
    ]))

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "2\n\n  5   1  \n 2  3  4  2  3 \n\n 0  0  0  0  0 \n\n4  2\n 1 2 1 2\n 0 0 0 0\n\n",
        raw=True,
    )
    suite.add(
        "10_format",
        "crlf_line_endings",
        "2\r\n5 1\r\n2 3 4 2 3\r\n0 0 0 0 0\r\n3 1\r\n3 2 1\r\n0 0 0\r\n",
        raw=True,
    )

    suite.add("11_state", "mixed_reach_unreach_zero", fmt_cases([
        (1, [2, 2, 2, 3, 3, 3, 3, 1, 1, 1, 1, 1, 2, 2], [0] * 14),
        (2, [1, 1, 2, 2], [0, 0, 0, 0]),
        (1, [1, 1, 2, 2, 3, 3], [0] * 6),
        (7, [1, 2, 1, 2, 1, 2, 1, 2, 1, 2, 1, 2, 1, 2], [0] * 14),
        (1, [2, 3, 4, 2, 3], [0, 0, 0, 0, 0]),
    ]))
    suite.add("11_state", "identical_repeats", fmt_cases([
        (1, [3, 1, 2, 3, 1, 2, 3, 1, 2], [0, 5, 10, 5, 10, 5, 10, 5, 10]),
    ] * 5))

    suite.add("12_numeric", "large_elegance_weights", fmt_cases([
        (1, [1000000, 1, 1000000, 1, 1000000, 1, 1000000, 1, 1000000, 1, 1000000, 1, 1000000, 1], [0, 1000000] * 7),
        (1, [1, 1000000, 500000] * 4 + [1, 1000000], [1000000, 0] * 7),
        (13, [999998, 999999, 1000000] * 4 + [999998, 1000000], [0, 1000000, 0, 1000000, 0, 1000000, 0, 1000000, 0, 1000000, 0, 1000000, 0, 1000000]),
        (1, [1, 1000000, 1, 1000000, 1, 1000000, 1, 1000000], [0, 1000000, 1000000, 0, 1000000, 0, 0, 1000000]),
        (1, [1, 2, 1000000, 1, 2, 1000000, 1, 2, 1000000, 1, 2, 1000000], [0, 1000000, 999999, 0, 1, 1000000, 0, 500000, 1000000, 0, 1000000, 500000]),
    ]))

    suite.add("13_long_run", "five_worst_cycles", fmt_cases([
        (1, [2, 2, 2, 3, 3, 3, 3, 1, 1, 1, 1, 1, 2, 2], [0] * 14),
        (13, [2, 2, 2, 3, 3, 3, 3, 1, 1, 1, 1, 1, 2, 2], [0] * 14),
        (3, [2, 2, 2, 3, 3, 3, 3, 1, 1, 1, 1, 1, 2, 2], [0] * 14),
        (9, [2, 2, 2, 3, 3, 3, 3, 1, 1, 1, 1, 1, 2, 2], [0] * 14),
        (11, [2, 2, 2, 3, 3, 3, 3, 1, 1, 1, 1, 1, 2, 2], [0] * 14),
    ]))

    suite.add("14_extreme", "max_all_dimensions", fmt_cases([
        (13, [999999, 999999, 999999, 1000000, 1000000, 1000000, 1000000, 999998, 999998, 999998, 999998, 999998, 999999, 999999], [1000000] * 14),
        (13, [1000000, 1000000, 1000000, 1000000, 999998, 999998, 999998, 999998, 999998, 999999, 999999, 999999, 999999, 999999], [1000000] * 14),
        (13, [999999, 999999, 1000000, 1000000, 1000000, 1000000, 999998, 999998, 999998, 999998, 999998, 999999, 999999, 999999], [1000000] * 14),
        (13, [999999, 1000000, 1000000, 1000000, 1000000, 999998, 999998, 999998, 999998, 999998, 999999, 999999, 999999, 999999], [1000000] * 14),
        (13, [1000000, 1000000, 1000000, 999998, 999998, 999998, 999998, 999998, 999999, 999999, 999999, 999999, 999999, 1000000], [1000000] * 14),
    ]))

    suite.add(
        "15_envelope",
        "no_eof_newline_leading_zeros_tabs",
        "01\t\r\n005\t001   \r\n0002\t0003\t0004\t0002\t0003   \r\n0000\t0000\t0000\t0000\t0000",
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "Iterative bidirectional BFS and insertion sort with N <= 14 use zero recursion and constant stack depth.",
    )

    suite.add("17_memory", "full_state_table_5x14", fmt_cases([
        (1, [2, 2, 2, 3, 3, 3, 3, 1, 1, 1, 1, 1, 2, 2], [0] * 14),
        (1, [3, 3, 3, 3, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2], [0] * 14),
        (1, [1, 2, 3, 1, 2, 3, 1, 2, 3, 1, 2, 3, 1, 2], [0] * 14),
        (1, [2, 3, 1, 2, 3, 1, 2, 3, 1, 2, 3, 1, 2, 3], [0] * 14),
        (1, [3, 1, 2, 3, 1, 2, 3, 1, 2, 3, 1, 2, 3, 1], [0] * 14),
    ]))

    suite.skip(
        "18_precision",
        "Input values A[i] and B[i], elegance factor E, and swap counts are exact integers with no floating point operations.",
    )

    suite.skip(
        "19_collision",
        "Solution uses a dense base-3 indexed array of size 3^14 with no hash map, hash set, or hash function.",
    )

    suite.add("20_heuristic_trap", "flow_line_b_greedy_traps", fmt_cases([
        (1, [1, 3, 2, 3], [0, 5, 10, 5]),
        (1, [1, 1, 2, 2], [0, 0, 0, 0]),
        (2, [2, 1, 1, 2], [0, 1, 1, 0]),
        (1, [1, 2, 3], [0, 2, 10]),
        (1, [3, 1, 2, 1, 3, 2], [0, 100, 1, 100, 1, 100]),
    ]))

    report = suite.write()
    print(f"generated {report['case_count']} cases across {len({c['class'] for c in report['cases']})} active classes")


if __name__ == "__main__":
    main()
