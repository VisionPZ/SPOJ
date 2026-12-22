#!/usr/bin/env python3
from bisect import bisect_left, bisect_right
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT
while REPO_ROOT != REPO_ROOT.parent and not (REPO_ROOT / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO_ROOT = REPO_ROOT.parent
sys.path.insert(0, str(REPO_ROOT / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_N = 100000
MAX_V = 10**18
MAX_INPUT_BYTES = len(f"{MAX_N}\n") + MAX_N * len(f"1 {MAX_V}\n")
MAX_OUTPUT_BYTES = len(f"{MAX_N} {MAX_V + 1}\n")


def brute_small_oracle(pairs):
    candidates = {0}
    max_small = 0
    for _, value in pairs:
        if value <= 25:
            max_small = max(max_small, value)
        candidates.add(value)
        candidates.add(value + 1)
        if value > 0:
            candidates.add(value - 1)
    for x in range(max_small + 2):
        candidates.add(x)
    best_count = -1
    best_x = 0
    for x in sorted(candidates):
        count = 0
        for kind, value in pairs:
            if kind == 1 and x > value:
                count += 1
            elif kind == 2 and x < value:
                count += 1
            elif kind == 3 and x == value:
                count += 1
            elif kind == 4 and x != value:
                count += 1
        if count > best_count:
            best_count = count
            best_x = x
    return best_count, best_x


def oracle(text):
    tokens = text.split()
    n = int(tokens[0])
    gt_vals = []
    lt_vals = []
    eq_counts = {}
    ne_counts = {}
    ne_total = 0
    candidates = {0}
    idx = 1
    for _ in range(n):
        kind = int(tokens[idx])
        value = int(tokens[idx + 1])
        idx += 2
        if kind == 1:
            gt_vals.append(value)
            candidates.add(value + 1)
        elif kind == 2:
            lt_vals.append(value)
            candidates.add(value)
        elif kind == 3:
            eq_counts[value] = eq_counts.get(value, 0) + 1
            candidates.add(value)
            candidates.add(value + 1)
        else:
            ne_counts[value] = ne_counts.get(value, 0) + 1
            ne_total += 1
            candidates.add(value)
            candidates.add(value + 1)
    gt_vals.sort()
    lt_vals.sort()
    lt_len = len(lt_vals)
    best_count = -1
    best_x = 0
    for x in sorted(candidates):
        score = (
            bisect_left(gt_vals, x)
            + (lt_len - bisect_right(lt_vals, x))
            + eq_counts.get(x, 0)
            + (ne_total - ne_counts.get(x, 0))
        )
        if score > best_count:
            best_count = score
            best_x = x
    return f"{best_count} {best_x}\n"


def format_pairs(pairs):
    lines = [str(len(pairs))]
    lines.extend(f"{kind} {value}" for kind, value in pairs)
    return "\n".join(lines) + "\n"


def self_check():
    assert oracle("4\n1 10\n2 9\n3 7\n4 4\n") == "3 7\n"
    assert oracle(f"1\n1 {MAX_V}\n") == f"1 {MAX_V + 1}\n"
    assert oracle("1\n4 1\n") == "1 0\n"
    sample_pairs = [(1, 10), (2, 9), (3, 7), (4, 4)]
    assert brute_small_oracle(sample_pairs) == (3, 7)


def make_random_block(rng, per_seed, seed_index):
    pairs = []
    mode = seed_index % 4
    for _ in range(per_seed):
        kind = rng.randint(1, 4)
        if mode == 0:
            value = rng.randint(1, MAX_V)
        elif mode == 1:
            value = rng.randint(1, 12)
        elif mode == 2:
            value = rng.randint(MAX_V - 100, MAX_V)
        else:
            exp = rng.randint(0, 60)
            base = 1 << exp
            value = min(MAX_V, max(1, base + rng.randint(-3, 3)))
        pairs.append((kind, value))
    return format_pairs(pairs)


def main():
    self_check()
    suite = Suite(
        "BTCODE_C",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("4\n1 10\n2 9\n3 7\n4 4\n")

    suite.add("02_tiny", "one_gt_min", format_pairs([(1, 1)]))
    suite.add("02_tiny", "one_lt_min", format_pairs([(2, 1)]))
    suite.add("02_tiny", "one_eq_min", format_pairs([(3, 1)]))
    suite.add("02_tiny", "one_ne_min", format_pairs([(4, 1)]))
    suite.add("02_tiny", "one_gt_max", format_pairs([(1, MAX_V)]))
    suite.add("02_tiny", "one_lt_two", format_pairs([(2, 2)]))

    suite.add("03_boundary", "all_types_at_one", format_pairs([(1, 1), (2, 1), (3, 1), (4, 1)]))
    suite.add("03_boundary", "all_types_at_max", format_pairs([(1, MAX_V), (2, MAX_V), (3, MAX_V), (4, MAX_V)]))
    suite.add("03_boundary", "off_by_one_gap", format_pairs([(1, 5), (2, 7), (4, 5), (4, 7)]))
    suite.add("03_boundary", "adjacent_disjoint", format_pairs([(2, 10), (1, 9)]))
    suite.add(
        "03_boundary",
        "tight_1e18_window",
        format_pairs([(1, MAX_V - 2), (2, MAX_V), (3, MAX_V - 1), (4, MAX_V)]),
    )
    suite.add("03_boundary", "min_x_beats_later_tie", format_pairs([(2, 5), (1, MAX_V - 1)]))

    suite.add("04_structured", "all_equal_eq", format_pairs([(3, 42)] * 50))
    suite.add("04_structured", "all_equal_ne", format_pairs([(4, 1)] * 50))
    suite.add("04_structured", "all_equal_gt", format_pairs([(1, 100)] * 50))
    suite.add("04_structured", "all_equal_lt", format_pairs([(2, 100)] * 50))
    suite.add("04_structured", "sorted_asc", format_pairs([((i % 4) + 1, i + 1) for i in range(100)]))
    suite.add("04_structured", "sorted_desc", format_pairs([((i % 4) + 1, 100 - i) for i in range(100)]))
    suite.add(
        "04_structured",
        "alternating_eq_ne",
        format_pairs([(3 if i % 2 == 0 else 4, 777) for i in range(100)]),
    )

    same_point = [(3 if i % 2 == 0 else 4, 10**17) for i in range(MAX_N)]
    suite.add("05_adversarial", "same_point_cancellation", format_pairs(same_point))

    dense_cluster = [((i % 4) + 1, MAX_V - (i % 501)) for i in range(MAX_N)]
    suite.add("05_adversarial", "dense_cluster_1e18", format_pairs(dense_cluster))

    adv_rng = random.Random(20269991)
    full_width = [(adv_rng.randint(1, 4), adv_rng.randint(1, MAX_V)) for _ in range(MAX_N)]
    suite.add("05_adversarial", "full_width_radix", format_pairs(full_width))

    staircase = [(3, 10**16 + i * 2) for i in range(MAX_N)]
    suite.add("05_adversarial", "staircase_tie_break", format_pairs(staircase))

    one_spike = [(4, i + 1) for i in range(MAX_N - 2)] + [(3, MAX_V), (3, MAX_V)]
    suite.add("05_adversarial", "one_spike_at_end", format_pairs(one_spike))

    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        suite.add("06_random", f"s{seed:02d}", make_random_block(rng, 200, seed), seed=seed)

    small_pairs = [(kind, val) for kind in (1, 2, 3, 4) for val in (1, 2)]
    ex_idx = 0
    for first in small_pairs:
        for second in small_pairs:
            suite.add("07_exhaustive", f"e{ex_idx:03d}", format_pairs([first, second]))
            ex_idx += 1

    suite.add("08_max_input", "max_lines_all_gt", format_pairs([(1, MAX_V)] * MAX_N))

    max_out_pairs = [(1, MAX_V)] * (MAX_N - 1) + [(4, 1)]
    suite.add("09_max_output", "max_count_max_x", format_pairs(max_out_pairs))

    suite.add("10_format", "leading_spaces", "  4  \n  1   10  \n  2   9\n  3   7  \n4   4\n")
    suite.add("10_format", "blank_lines", "4\n\n1 10\n\n2 9\n\n3 7\n\n4 4\n\n")
    suite.add("10_format", "crlf_lines", "4\r\n1 10\r\n2 9\r\n3 7\r\n4 4\r\n", raw=True)

    suite.add("11_state", "repeat_ne_same", format_pairs([(4, 5)] * 25))
    mixed_blocks = [(1, k * 10) for k in range(1, 21)] + [(2, k * 10 + 2) for k in range(1, 21)]
    suite.add("11_state", "many_equal_switches", format_pairs(mixed_blocks))

    pow2_pairs = []
    for exp in range(1, 60):
        base = 1 << exp
        if base <= MAX_V:
            pow2_pairs.append((3, base - 1))
            pow2_pairs.append((1, base))
            if base + 1 <= MAX_V:
                pow2_pairs.append((2, base + 1))
    suite.add("12_numeric", "powers_of_two", format_pairs(pow2_pairs))

    near_max = []
    for delta in range(11):
        val = MAX_V - delta
        for kind in (1, 2, 3, 4):
            near_max.append((kind, val))
    suite.add("12_numeric", "near_1e18", format_pairs(near_max))

    radix_edges = []
    for shift in (11, 22, 33, 44, 55):
        base = 1 << shift
        for offset in (-1, 0, 1):
            val = base + offset
            if 1 <= val <= MAX_V:
                radix_edges.append((3, val))
                radix_edges.append((4, val))
    suite.add("12_numeric", "radix_boundaries", format_pairs(radix_edges))
    suite.add("12_numeric", "all_equal_max_count", format_pairs([(3, MAX_V)] * MAX_N))

    long_run_pairs = [(3 if i % 2 == 0 else 4, MAX_V - (i // 2)) for i in range(MAX_N)]
    suite.add("13_long_run", "max_mixed_200k_events", format_pairs(long_run_pairs))

    extreme_pairs = [(1, MAX_V)] * (MAX_N - 2) + [(4, MAX_V - 1), (4, MAX_V)]
    suite.add("14_extreme", "max_n_max_v_max_out", format_pairs(extreme_pairs))

    suite.add("15_envelope", "no_trailing_nl", "4\n1 10\n2 9\n3 7\n4 4", raw=True)
    suite.add(
        "15_envelope",
        "leading_zeros_tabs_crlf",
        "0004\t\r\n0001\t000000000000000010 \r\n02\t009\r\n003\t000007\t\r\n04\t0004\r\n",
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "No recursion or tree/graph structure exists; the statement lists flat independent inequalities.",
    )

    memory_pairs = [(4, MAX_V - i) for i in range(MAX_N)]
    suite.add("17_memory", "max_200k_distinct_events", format_pairs(memory_pairs))

    suite.skip(
        "18_precision",
        "All inputs and outputs are exact integers with no floating point, division, or rounding.",
    )

    collision_pairs = [(3, 1 + i * 1000000007) for i in range(MAX_N // 2)] + [
        (4, 1 + i * 65536) for i in range(MAX_N // 2)
    ]
    suite.add("19_collision", "mod_prime_and_pow2_keys", format_pairs(collision_pairs))

    greedy_mid = [(2, 1000), (2, 1000), (3, 999), (3, 999), (3, 999)]
    suite.add("20_heuristic_trap", "greedy_midpoint_trap", format_pairs(greedy_mid))
    greedy_gap = [(1, 10), (2, 15), (4, 11), (3, 12), (3, 12)]
    suite.add("20_heuristic_trap", "greedy_tie_zero_trap", format_pairs(greedy_gap))
    greedy_x0 = [(2, 5), (2, 5), (4, 1), (4, 2), (3, 3)]
    suite.add("20_heuristic_trap", "greedy_ignore_x0_trap", format_pairs(greedy_x0))

    suite.write()


if __name__ == "__main__":
    main()
