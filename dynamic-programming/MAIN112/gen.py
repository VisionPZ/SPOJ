#!/usr/bin/env python3
from itertools import permutations
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE
while ROOT != ROOT.parent and not (ROOT / "skills/spoj/tools/spoj_hardcases.py").exists():
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT / "skills/spoj/tools"))
from spoj_hardcases import Suite

MAX_INPUT_BYTES = 1233
MAX_OUTPUT_BYTES = 60
ORACLE_CACHE = {}


def permutation_cost(order, costs):
    total = 0
    for pos in range(1, len(order)):
        total += abs(order[pos] - order[pos - 1]) * costs[pos]
    return total


def brute_force_oracle(values, costs):
    if len(values) <= 1:
        return 0
    best = None
    for order in permutations(values):
        current = permutation_cost(order, costs)
        if best is None or current < best:
            best = current
    return best


def backward_dp_oracle(values, costs):
    n = len(values)
    if n <= 1:
        return 0
    key = (tuple(sorted(values)), tuple(costs[1:]))
    if key in ORACLE_CACHE:
        return ORACLE_CACHE[key]
    sorted_vals = key[0]
    tail_costs = key[1]
    if all(c == tail_costs[0] for c in tail_costs):
        ans = (sorted_vals[-1] - sorted_vals[0]) * tail_costs[0]
        ORACLE_CACHE[key] = ans
        return ans
    diff = [[abs(sorted_vals[i] - sorted_vals[j]) for j in range(n)] for i in range(n)]
    full = (1 << n) - 1
    inf = 10 ** 18
    layers = [{} for _ in range(n + 1)]
    for i in range(n):
        layers[1][1 << i] = [0 if k == i else inf for k in range(n)]
    for size in range(1, n):
        edge_cost = costs[n - size]
        current_layer = layers[size]
        next_layer = layers[size + 1]
        for mask, row in current_layer.items():
            rem = full ^ mask
            while rem:
                bit = rem & -rem
                rem ^= bit
                head = bit.bit_length() - 1
                drow = diff[head]
                best = inf
                mb = mask
                while mb:
                    lb = mb & -mb
                    mb ^= lb
                    nxt = lb.bit_length() - 1
                    cand = row[nxt] + drow[nxt] * edge_cost
                    if cand < best:
                        best = cand
                nm = mask | bit
                target = next_layer.get(nm)
                if target is None:
                    target = [inf] * n
                    next_layer[nm] = target
                if best < target[head]:
                    target[head] = best
        layers[size] = {}
    ans = min(layers[n][full])
    ORACLE_CACHE[key] = ans
    return ans


def self_check_oracles():
    assert backward_dp_oracle([1, 8, 3, 6, 5], [1, 2, 3, 4, 5]) == 24
    assert brute_force_oracle([1, 8, 3, 6, 5], [1, 2, 3, 4, 5]) == 24
    rng = random.Random(2026112)
    for _ in range(120):
        n = rng.randint(1, 7)
        vals = [rng.randint(-40, 149) for _ in range(n)]
        costs = [rng.randint(1, 149) for _ in range(n)]
        dp_ans = backward_dp_oracle(vals, costs)
        bf_ans = brute_force_oracle(vals, costs)
        assert dp_ans == bf_ans, (vals, costs, dp_ans, bf_ans)
        alt_costs = [rng.randint(1, 149)] + costs[1:]
        assert backward_dp_oracle(vals, alt_costs) == dp_ans


def oracle(text):
    tokens = [int(tok) for tok in text.split()]
    idx = 0
    t = tokens[idx]
    idx += 1
    lines = []
    for _ in range(t):
        n = tokens[idx]
        idx += 1
        vals = tokens[idx:idx + n]
        idx += n
        costs = tokens[idx:idx + n]
        idx += n
        assert 1 <= n <= 15
        assert all(v < 150 for v in vals)
        assert all(1 <= c < 150 for c in costs)
        lines.append(str(backward_dp_oracle(vals, costs)))
    assert idx == len(tokens)
    return "\n".join(lines) + "\n"


def format_cases(cases):
    out_lines = [str(len(cases))]
    for vals, costs in cases:
        out_lines.append(str(len(vals)))
        out_lines.append(" ".join(str(v) for v in vals))
        out_lines.append(" ".join(str(c) for c in costs))
    return "\n".join(out_lines) + "\n"


def greedy_nearest_cost(values, costs, start_index):
    remaining = list(values)
    order = [remaining.pop(start_index)]
    while remaining:
        last = order[-1]
        pick = min(range(len(remaining)), key=lambda i: (abs(remaining[i] - last), remaining[i]))
        order.append(remaining.pop(pick))
    return permutation_cost(order, costs)


def make_random_block(rng, per_seed):
    t = rng.randint(1, 10)
    cases = []
    for _ in range(t):
        n = rng.choice([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12])
        mode = rng.randint(0, 4)
        if mode == 0:
            vals = [rng.randint(0, 149) for _ in range(n)]
        elif mode == 1:
            base = rng.randint(0, 140)
            vals = [min(149, base + rng.randint(0, 9)) for _ in range(n)]
        elif mode == 2:
            vals = [rng.randint(-149, 149) for _ in range(n)]
        elif mode == 3:
            pool = [rng.randint(0, 149) for _ in range(max(1, n // 2))]
            vals = [rng.choice(pool) for _ in range(n)]
        else:
            vals = rng.sample(range(0, 150), n)
        costs = [rng.randint(1, 149) for _ in range(n)]
        cases.append((vals, costs))
    return format_cases(cases)


def make_max_input_case():
    rng = random.Random(20260808)
    cases = []
    for _ in range(10):
        vals = [rng.randint(100, 149) for _ in range(15)]
        costs = [rng.randint(100, 149) for _ in range(15)]
        cases.append((vals, costs))
    text = format_cases(cases)
    assert len(text.encode("utf-8")) == MAX_INPUT_BYTES
    return text


def make_max_output_case():
    cases = []
    for shift in range(10):
        vals = [(i * 11 + shift * 7) % 150 for i in range(15)]
        vals[0] = 0
        vals[14] = 149
        costs = [149] * 15
        cases.append((vals, costs))
    text = format_cases(cases)
    out = oracle(text)
    assert len(out.encode("utf-8")) == MAX_OUTPUT_BYTES
    return text


def build_suite():
    self_check_oracles()
    suite = Suite(
        "MAIN112",
        oracle,
        HERE,
        min_random_seeds=32,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample = (
        "1\n"
        "5\n"
        "1 8 3 6 5\n"
        "1 2 3 4 5\n"
    )
    suite.sample(sample)

    suite.add("02_tiny", "n1_zero", format_cases([([0], [1])]))
    suite.add("02_tiny", "n1_max", format_cases([([149], [149])]))
    suite.add("02_tiny", "n2_pairs", format_cases([
        ([5, 5], [149, 149]),
        ([0, 149], [1, 149]),
        ([149, 0], [149, 1]),
        ([10, 25], [1, 7]),
    ]))
    suite.add("02_tiny", "n3_small", format_cases([
        ([1, 2, 100], [149, 1, 149]),
        ([1, 2, 100], [149, 149, 1]),
        ([5, 5, 5], [1, 149, 2]),
    ]))

    suite.add("03_boundary", "n1_extremes", format_cases([
        ([-149], [1]),
        ([0], [149]),
        ([149], [1]),
    ]))
    suite.add("03_boundary", "n2_extremes", format_cases([
        ([0, 149], [149, 149]),
        ([0, 149], [1, 1]),
        ([148, 149], [1, 149]),
        ([149, 149], [149, 1]),
    ]))
    suite.add("03_boundary", "n15_all_min_cost", format_cases([
        (list(range(0, 15)), [1] * 15),
        ([i * 10 for i in range(15)], [1] * 15),
    ]))
    suite.add("03_boundary", "n15_all_max_cost", format_cases([
        (list(range(135, 150)), [149] * 15),
        ([0] * 15, [149] * 15),
        ([149] * 15, [149] * 15),
    ]))

    suite.add("04_structured", "sorted_and_reversed", format_cases([
        (list(range(12)), [i + 1 for i in range(12)]),
        (list(range(11, -1, -1)), [12 - i for i in range(12)]),
        (list(range(12)), [149 if i % 2 == 0 else 1 for i in range(12)]),
    ]))
    suite.add("04_structured", "all_equal_and_two_values", format_cases([
        ([77] * 15, [149 - i for i in range(15)]),
        ([0] * 8 + [149] * 7, [149 if i % 2 else 1 for i in range(15)]),
        ([10] * 7 + [140] * 8, [1] + [149] * 6 + [1] + [149] * 7),
    ]))
    suite.add("04_structured", "alternating_peaks", format_cases([
        ([0 if i % 2 == 0 else 149 for i in range(15)], [1 + (i * 13) % 149 for i in range(15)]),
        ([i * 9 for i in range(15)], [149 - abs(7 - i) * 20 for i in range(15)]),
    ]))
    suite.add("04_structured", "duplicates_clustered", format_cases([
        ([1, 1, 1, 50, 50, 50, 100, 100, 100, 149, 149, 149], [1, 149, 149, 2, 149, 149, 3, 149, 149, 4, 149, 149]),
        ([0, 0, 2, 2, 5, 5, 9, 9, 149, 149], [149, 1, 149, 2, 149, 3, 149, 4, 149, 1]),
    ]))

    suite.add("05_adversarial", "distinct_zigzag_costs", format_cases([
        ([i * 10 for i in range(15)], [149 if i % 2 else 1 for i in range(15)]),
        ([0, 3, 7, 13, 21, 31, 43, 57, 73, 91, 105, 118, 129, 139, 149], [1, 149, 2, 148, 3, 147, 4, 146, 5, 145, 6, 144, 7, 143, 8]),
    ]))
    suite.add("05_adversarial", "wide_gaps_non_monotone", format_cases([
        ([1, 4, 10, 22, 45, 46, 47, 90, 91, 120, 125, 130, 140, 148, 149], [77, 149, 1, 148, 2, 147, 3, 146, 4, 145, 5, 144, 6, 143, 7]),
        ([2, 17, 31, 44, 59, 71, 83, 97, 109, 121, 131, 139, 143, 147, 149], [1, 20, 140, 5, 135, 10, 130, 15, 125, 25, 120, 30, 115, 35, 110]),
    ]))

    suite.random_cases(make_random_block, seeds=36, per_seed=1)

    base_vals = [0, 3, 10, 30]
    for mask in range(8):
        c1 = 50 if (mask & 1) else 1
        c2 = 50 if (mask & 2) else 1
        c3 = 50 if (mask & 4) else 1
        suite.add("07_exhaustive", f"m{mask:02d}", format_cases([(base_vals, [149, c1, c2, c3])]))

    suite.add("08_max_input", "t10_n15_3digits", make_max_input_case())
    suite.add("09_max_output", "t10_n15_max_ans", make_max_output_case())

    suite.add("10_format", "blank_lines_and_spaces", (
        "\n  2  \n\n"
        "   5\n"
        "  1   8    3   6   5  \n"
        "  1   2    3   4   5  \n\n"
        "  3 \n"
        "  10   20    50  \n"
        "  149   1    149  \n\n"
    ), raw=True)
    suite.add("10_format", "single_line_layout", "2 4 1 10 20 100 1 149 2 149 3 0 50 149 10 1 149\n", raw=True)

    state_cases = [
        (list(range(0, 150, 10)), [149 - i * 5 for i in range(15)]),
        ([42], [149]),
        ([i * 9 for i in range(14)], [1 + i * 10 for i in range(14)]),
        ([1, 2], [149, 1]),
        ([i * 7 + 3 for i in range(15)], [1 + (i * 23) % 149 for i in range(15)]),
        ([10, 10, 10], [149, 149, 149]),
        ([0, 100, 149, 1], [149, 1, 149, 2]),
        ([5], [1]),
        ([0, 149], [1, 149]),
        ([10, 20, 30, 40, 50], [1, 10, 20, 30, 40]),
    ]
    suite.add("11_state", "size_oscillation", format_cases(state_cases))
    suite.add("11_state", "c0_ignored", format_cases([
        ([1, 8, 3, 6, 5], [1, 2, 3, 4, 5]),
        ([1, 8, 3, 6, 5], [149, 2, 3, 4, 5]),
        ([1, 8, 3, 6, 5], [73, 2, 3, 4, 5]),
        ([0, 50, 149], [1, 10, 20]),
        ([0, 50, 149], [149, 10, 20]),
    ]))

    suite.add("12_numeric", "zero_and_149", format_cases([
        ([0, 149, 0, 149, 0, 149, 0, 149, 0, 149, 0, 149, 0, 149, 0], [149] * 15),
        ([149] + [0] * 14, [149] * 15),
        ([0] * 15, [149] * 15),
    ]))
    suite.add("12_numeric", "signed_values", format_cases([
        ([-149, 149], [1, 149]),
        ([-149, -100, -50, 0, 50, 100, 149], [1, 149, 1, 149, 1, 149, 1]),
        ([-149, -1, 0, 1, 149, -148, 148, -2, 2], [149, 1, 149, 2, 149, 3, 149, 4, 149]),
    ]))

    hard_vals = [0, 7, 15, 24, 34, 45, 57, 70, 84, 99, 111, 122, 132, 141, 149]
    hard_costs = [5, 149, 2, 148, 3, 147, 4, 146, 6, 145, 7, 144, 8, 143, 9]
    suite.add("13_long_run", "t10_repeated_n15", format_cases([(hard_vals, hard_costs) for _ in range(10)]))

    extreme_rng = random.Random(20261414)
    extreme_cases = []
    for k in range(10):
        vals = extreme_rng.sample(range(0, 150), 15)
        vals[0] = 0
        vals[1] = 149
        if k % 2 == 0:
            costs = [149 if i % 2 else 148 for i in range(15)]
        else:
            costs = [1 if i % 2 else 149 for i in range(15)]
        extreme_cases.append((vals, costs))
    suite.add("14_extreme", "t10_n15_combined", format_cases(extreme_cases))

    crlf_body = format_cases([
        ([1, 8, 3, 6, 5], [1, 2, 3, 4, 5]),
        ([0, 10, 50, 149], [1, 149, 2, 149]),
    ]).replace("\n", "\r\n")
    suite.add("15_envelope", "crlf", crlf_body, raw=True)

    tab_body = (
        "02\t\n"
        "005\t\n"
        "001\t008\t003\t006\t005\t\n"
        "001\t002\t003\t004\t005\t\n"
        "004\t\n"
        "0000\t0050\t0149\t0010\t\n"
        "0099\t0001\t0149\t0002\t\n"
    )
    suite.add("15_envelope", "tabs_leading_zeros", tab_body, raw=True)

    no_eof_nl = "2\n3\n0 10 100\n1 149 1\n1\n7\n149"
    suite.add("15_envelope", "no_eof_newline", no_eof_nl, expected=oracle(no_eof_nl), raw=True)

    suite.skip(
        "16_recursion",
        "Statement bounds N to at most 15 independent integers per test case with no tree, graph, or recursion depth.",
    )

    mem_rng = random.Random(20261717)
    mem_cases = []
    for _ in range(10):
        vals = mem_rng.sample(range(0, 150), 15)
        costs = mem_rng.sample(range(1, 150), 15)
        mem_cases.append((vals, costs))
    suite.add("17_memory", "t10_n15_full_dp", format_cases(mem_cases))

    suite.skip(
        "18_precision",
        "Statement defines exact integer sums with N up to 15, values under 150, and 1 <= C[i] < 150 without division or floats.",
    )
    suite.skip(
        "19_collision",
        "Statement supplies at most 15 positional integers indexed directly by bitmask with no hash keys, strings, or collisions.",
    )

    trap_a = [0, 2, 10, 12, 50, 140]
    trap_c = [1, 1, 149, 1, 149, 1]
    trap_opt = backward_dp_oracle(trap_a, trap_c)
    assert trap_opt < permutation_cost(sorted(trap_a), trap_c)
    assert trap_opt < permutation_cost(sorted(trap_a, reverse=True), trap_c)
    assert trap_opt < greedy_nearest_cost(trap_a, trap_c, 0)
    assert trap_opt < greedy_nearest_cost(trap_a, trap_c, len(trap_a) - 1)

    trap2_a = [0, 1, 2, 50, 100, 101]
    trap2_c = [1, 149, 1, 149, 149, 1]
    trap2_opt = backward_dp_oracle(trap2_a, trap2_c)
    assert trap2_opt < permutation_cost(sorted(trap2_a), trap2_c)
    assert trap2_opt < permutation_cost(sorted(trap2_a, reverse=True), trap2_c)
    assert trap2_opt < greedy_nearest_cost(trap2_a, trap2_c, 0)
    assert trap2_opt < greedy_nearest_cost(trap2_a, trap2_c, len(trap2_a) - 1)

    suite.add("20_heuristic_trap", "sorted_and_nn_fail", format_cases([(trap_a, trap_c)]))
    suite.add("20_heuristic_trap", "split_clusters_trap", format_cases([(trap2_a, trap2_c)]))

    report = suite.write()
    print(
        f"wrote MAIN112 suite: level={report['suite_level']} "
        f"cases={report['case_count']} seeds={report['random_seed_count']} "
        f"max_in={report['max_input_bytes']} max_out={report['max_output_bytes']}"
    )


if __name__ == "__main__":
    build_suite()
