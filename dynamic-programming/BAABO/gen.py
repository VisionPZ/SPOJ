#!/usr/bin/env python3
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def parse_instance(text):
    tokens = text.split()
    count = int(tokens[0])
    accordion = [int(tokens[1 + idx]) for idx in range(count)]
    banjo = [int(tokens[1 + count + idx]) for idx in range(count)]
    return count, accordion, banjo


def format_instance(accordion, banjo):
    lines = [str(len(accordion))]
    lines.extend(str(val) for val in accordion)
    lines.extend(str(val) for val in banjo)
    return "\n".join(lines) + "\n"


def brute_force(accordion, banjo):
    count = len(accordion)
    acc_pref = [0]
    for val in accordion:
        acc_pref.append(acc_pref[-1] + val)
    ban_pref = [0]
    for val in banjo:
        ban_pref.append(ban_pref[-1] + val)
    best = -(acc_pref[count] ** 2 + ban_pref[count] ** 2)

    def dfs(prev_i, prev_j, current):
        nonlocal best
        tail_cost = (acc_pref[count] - acc_pref[prev_i]) ** 2 + (ban_pref[count] - ban_pref[prev_j]) ** 2
        if current - tail_cost > best:
            best = current - tail_cost
        for next_i in range(prev_i + 1, count + 1):
            skip_a = (acc_pref[next_i - 1] - acc_pref[prev_i]) ** 2
            for next_j in range(prev_j + 1, count + 1):
                skip_b = (ban_pref[next_j - 1] - ban_pref[prev_j]) ** 2
                gain = accordion[next_i - 1] * banjo[next_j - 1]
                dfs(next_i, next_j, current + gain - skip_a - skip_b)

    dfs(0, 0, 0)
    return best


def quartic_dp(accordion, banjo):
    count = len(accordion)
    acc_pref = [0]
    for val in accordion:
        acc_pref.append(acc_pref[-1] + val)
    ban_pref = [0]
    for val in banjo:
        ban_pref.append(ban_pref[-1] + val)
    dp = [[0] * (count + 1) for _ in range(count + 1)]
    best = None
    for row in range(1, count + 1):
        for col in range(1, count + 1):
            cur = accordion[row - 1] * banjo[col - 1] - acc_pref[row - 1] ** 2 - ban_pref[col - 1] ** 2
            for prev_r in range(1, row):
                pen_a = (acc_pref[row - 1] - acc_pref[prev_r]) ** 2
                for prev_c in range(1, col):
                    pen_b = (ban_pref[col - 1] - ban_pref[prev_c]) ** 2
                    cand = dp[prev_r][prev_c] + accordion[row - 1] * banjo[col - 1] - pen_a - pen_b
                    if cand > cur:
                        cur = cand
            dp[row][col] = cur
            total = cur - (acc_pref[count] - acc_pref[row]) ** 2 - (ban_pref[count] - ban_pref[col]) ** 2
            if best is None or total > best:
                best = total
    return best


def oracle_reverse_hull(accordion, banjo):
    count = len(accordion)
    rev_a = accordion[::-1]
    rev_b = banjo[::-1]
    pref_a = [0]
    for val in rev_a:
        pref_a.append(pref_a[-1] + val)
    pref_b = [0]
    for val in rev_b:
        pref_b.append(pref_b[-1] + val)

    def push_line(slopes, intercepts, slope, intercept):
        if slopes and slopes[-1] == slope:
            if intercept <= intercepts[-1]:
                return
            slopes.pop()
            intercepts.pop()
        while len(slopes) >= 2:
            m1, m2, m3 = slopes[-2], slopes[-1], slope
            b1, b2, b3 = intercepts[-2], intercepts[-1], intercept
            if (b1 - b2) * (m3 - m2) >= (b2 - b3) * (m2 - m1):
                slopes.pop()
                intercepts.pop()
            else:
                break
        slopes.append(slope)
        intercepts.append(intercept)

    def eval_hull(slopes, intercepts, x_val):
        lo = 0
        hi = len(slopes) - 1
        while lo < hi:
            mid = (lo + hi) >> 1
            if slopes[mid] * x_val + intercepts[mid] <= slopes[mid + 1] * x_val + intercepts[mid + 1]:
                lo = mid + 1
            else:
                hi = mid
        return slopes[lo] * x_val + intercepts[lo]

    col_m = [[] for _ in range(count + 1)]
    col_b = [[] for _ in range(count + 1)]
    total_a = pref_a[count]
    total_b = pref_b[count]
    best = None

    for row in range(1, count + 1):
        pa_prev = pref_a[row - 1]
        pa_prev_sq = pa_prev * pa_prev
        rem_a = total_a - pref_a[row]
        rem_a_sq = rem_a * rem_a
        a_val = rev_a[row - 1]
        row_m = [0]
        row_b = [-pa_prev_sq]
        row_vals = [0] * (count + 1)

        for col in range(1, count + 1):
            pb_prev = pref_b[col - 1]
            best_prev = eval_hull(row_m, row_b, pb_prev)
            cur = a_val * rev_b[col - 1] - pb_prev * pb_prev + best_prev
            row_vals[col] = cur
            rem_b = total_b - pref_b[col]
            total = cur - rem_a_sq - rem_b * rem_b
            if best is None or total > best:
                best = total
            if row > 1:
                c_best = eval_hull(col_m[col], col_b[col], pa_prev) - pa_prev_sq
                pb_cur = pref_b[col]
                push_line(row_m, row_b, 2 * pb_cur, c_best - pb_cur * pb_cur)

        pa_cur = pref_a[row]
        pa_cur_m = 2 * pa_cur
        pa_cur_sq = pa_cur * pa_cur
        for col in range(1, count + 1):
            push_line(col_m[col], col_b[col], pa_cur_m, row_vals[col] - pa_cur_sq)

    return best


def oracle(text):
    _, accordion, banjo = parse_instance(text)
    return str(oracle_reverse_hull(accordion, banjo)) + "\n"


def check_oracles():
    assert brute_force([1, 1, 5], [5, 1, 1]) == 17
    assert quartic_dp([1, 1, 5], [5, 1, 1]) == 17
    assert oracle_reverse_hull([1, 1, 5], [5, 1, 1]) == 17
    assert oracle_reverse_hull([0, 0, 0], [0, 0, 0]) == 0
    assert oracle_reverse_hull([1000] * 10, [1000] * 10) == 10000000
    assert oracle_reverse_hull([1000, 0, 1000], [0, 1000, 0]) == 1000000
    rng = random.Random(123456)
    for _ in range(40):
        size = rng.randint(3, 5)
        acc = [rng.randint(0, 10) for _ in range(size)]
        ban = [rng.randint(0, 10) for _ in range(size)]
        expected = brute_force(acc, ban)
        assert quartic_dp(acc, ban) == expected
        assert oracle_reverse_hull(acc, ban) == expected
    for _ in range(20):
        size = rng.randint(6, 12)
        acc = [rng.randint(0, 1000) for _ in range(size)]
        ban = [rng.randint(0, 1000) for _ in range(size)]
        assert quartic_dp(acc, ban) == oracle_reverse_hull(acc, ban)


def main():
    check_oracles()
    suite = Suite(
        "BAABO",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=10005,
        max_output_bytes=11,
    )

    sample_text = format_instance([1, 1, 5], [5, 1, 1])
    suite.sample(sample_text)

    suite.add("02_tiny", "n3_all_fives", format_instance([5, 5, 5], [5, 5, 5]))
    suite.add("02_tiny", "n3_single_mid", format_instance([0, 7, 0], [0, 7, 0]))
    suite.add("02_tiny", "n4_all_zeros", format_instance([0, 0, 0, 0], [0, 0, 0, 0]))
    suite.add("02_tiny", "n4_sparse_ends", format_instance([9, 0, 0, 9], [9, 0, 0, 9]))

    suite.add("03_boundary", "n3_a_zero_b_max", format_instance([0, 0, 0], [1000, 1000, 1000]))
    suite.add("03_boundary", "n3_a_max_b_zero", format_instance([1000, 1000, 1000], [0, 0, 0]))
    suite.add("03_boundary", "n3_corners_max", format_instance([1000, 0, 1000], [1000, 0, 1000]))
    suite.add("03_boundary", "n4_cross_max", format_instance([0, 1000, 0, 1000], [1000, 0, 1000, 0]))

    suite.add("04_structured", "ascending_20", format_instance(list(range(1, 21)), list(range(1, 21))))
    suite.add("04_structured", "reverse_20", format_instance(list(range(1, 21)), list(range(20, 0, -1))))
    suite.add("04_structured", "equal_500_25", format_instance([500] * 25, [500] * 25))
    suite.add("04_structured", "alt_0_1000_24", format_instance([0 if idx % 2 == 0 else 1000 for idx in range(24)], [1000 if idx % 2 == 0 else 0 for idx in range(24)]))
    suite.add("04_structured", "palindrome_21", format_instance([abs(10 - idx) * 90 for idx in range(21)], [1000 - abs(10 - idx) * 90 for idx in range(21)]))
    suite.add("04_structured", "dup_blocks_24", format_instance([100, 100, 100, 900, 900, 900] * 4, [900, 900, 900, 100, 100, 100] * 4))

    suite.add("05_adversarial", "convex_prefix_60", format_instance([idx * 15 for idx in range(1, 61)], [idx * 15 for idx in range(1, 61)]))
    suite.add("05_adversarial", "parallel_zeros_60", format_instance([0 if idx % 3 else 500 for idx in range(60)], [0 if idx % 4 else 500 for idx in range(60)]))
    suite.add("05_adversarial", "collinear_ties_40", format_instance([10, 0, 10, 0, 20, 0, 20, 0] * 5, [10, 0, 20, 0, 10, 0, 20, 0] * 5))
    suite.add("05_adversarial", "late_spike_50", format_instance([1] * 49 + [1000], [1000] + [1] * 49))

    def make_random(rng, per_seed):
        mode = rng.randrange(8)
        size = per_seed if mode < 4 else rng.randint(50, per_seed)
        if mode == 0:
            acc = [rng.randint(0, 1000) for _ in range(size)]
            ban = [rng.randint(0, 1000) for _ in range(size)]
        elif mode == 1:
            acc = [rng.randint(0, 5) for _ in range(size)]
            ban = [rng.randint(0, 5) for _ in range(size)]
        elif mode == 2:
            acc = [0 if rng.random() < 0.7 else rng.randint(1, 1000) for _ in range(size)]
            ban = [0 if rng.random() < 0.7 else rng.randint(1, 1000) for _ in range(size)]
        elif mode == 3:
            acc = [rng.choice([0, 1000]) for _ in range(size)]
            ban = [rng.choice([0, 1000]) for _ in range(size)]
        elif mode == 4:
            acc = sorted(rng.randint(0, 1000) for _ in range(size))
            ban = sorted((rng.randint(0, 1000) for _ in range(size)), reverse=True)
        elif mode == 5:
            acc = [rng.choice([0, 1]) for _ in range(size)]
            ban = [rng.choice([0, 1]) for _ in range(size)]
        elif mode == 6:
            acc = [rng.randint(950, 1000) for _ in range(size)]
            ban = [rng.randint(950, 1000) for _ in range(size)]
        else:
            acc = [rng.randint(0, 1000) if rng.random() < 0.1 else rng.randint(0, 10) for _ in range(size)]
            ban = [rng.randint(0, 1000) if rng.random() < 0.1 else rng.randint(0, 10) for _ in range(size)]
        return format_instance(acc, ban)

    suite.random_cases(make_random, seeds=32, per_seed=200)

    def make_exhaustive():
        for mask in range(64):
            acc = [(mask >> idx) & 1 for idx in range(3)]
            ban = [(mask >> (idx + 3)) & 1 for idx in range(3)]
            yield f"b{mask:02d}", format_instance(acc, ban)

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "n1000_max_bytes", format_instance([1000] * 500 + [0] + [1000] * 499, [1000] * 1000))
    suite.add("09_max_output", "n1000_max_profit", format_instance([1000] * 1000, [1000] * 1000))

    suite.add("10_format", "blank_lines", "3\n\n1\n\n1\n\n5\n\n5\n\n1\n\n1\n")
    suite.add("10_format", "spaces_single_line", "  3   1   1   5   5   1   1  \n")
    suite.add("10_format", "mixed_spaces", " 4\n  2  4\n6\n 8 \n\n8\t6\n4\n2  \n")

    suite.add("11_state", "repeated_pattern_a", format_instance([1, 5, 0, 1, 5, 0, 1, 5, 0], [5, 0, 1, 5, 0, 1, 5, 0, 1]))
    suite.add("11_state", "repeated_pattern_b", format_instance([0, 0, 1000, 0, 0, 1000, 0, 0, 1000], [1000, 0, 0, 1000, 0, 0, 1000, 0, 0]))

    suite.add("12_numeric", "max_product_sum", format_instance([1000] * 50, [1000] * 50))
    suite.add("12_numeric", "cross_overflow_trap", format_instance([1000] * 999 + [0], [0] + [1000] * 999))
    suite.add("12_numeric", "big_diff_intercepts", format_instance([1000] * 400 + [0] * 200 + [1000] * 400, [0] * 500 + [1000] * 500))

    rng_long = random.Random(998877)
    suite.add("13_long_run", "n1000_random_full", format_instance([rng_long.randint(0, 1000) for _ in range(1000)], [rng_long.randint(0, 1000) for _ in range(1000)]))
    suite.add("13_long_run", "n1000_increasing", format_instance([idx % 1001 for idx in range(1, 1001)], [(idx * 3) % 1001 for idx in range(1, 1001)]))
    suite.add("13_long_run", "n1000_alt_0_1000", format_instance([0 if idx % 2 == 0 else 1000 for idx in range(1000)], [1000 if idx % 2 == 0 else 0 for idx in range(1000)]))

    suite.add("14_extreme", "n1000_max_plus_zeros", format_instance([0 if idx % 10 == 0 else 1000 for idx in range(1000)], [1000 if idx % 10 == 0 else 999 for idx in range(1000)]))
    suite.add("14_extreme", "n1000_rev_extreme", format_instance([idx for idx in range(1000)], [1000 - idx for idx in range(1000)]))

    suite.add("15_envelope", "no_trailing_nl", "3\n2\n3\n4\n4\n3\n2", expected=oracle("3\n2\n3\n4\n4\n3\n2\n"), raw=True)
    suite.add("15_envelope", "crlf", "3\r\n2\r\n3\r\n4\r\n4\r\n3\r\n2\r\n", expected=oracle("3\n2\n3\n4\n4\n3\n2\n"), raw=True)
    suite.add("15_envelope", "leading_zeros", "0003\n0001\n0001\n0005\n0005\n0001\n0001\n")
    suite.add("15_envelope", "tabs_and_blanks", "\t\n3\t \n 1 \n\t\n1\n5\n5\n1\n1 \t\n  \n")

    suite.skip("16_recursion", "The problem is a flat array DP with N<=1000 and no tree, graph, or recursive structure.")
    suite.add("17_memory", "n1000_full_hulls", format_instance([idx for idx in range(1, 1001)], [idx for idx in range(1, 1001)]))
    suite.skip("18_precision", "All talents, products, squared sums, and outputs are exact integers without floating point.")
    suite.skip("19_collision", "The algorithm indexes dense integer arrays from 1 to N with no hash table or string keys.")

    suite.add("20_heuristic_trap", "skip_beats_pair_all", format_instance([1, 1, 100], [100, 1, 1]))
    suite.add("20_heuristic_trap", "two_pairs_beat_one_max", format_instance([10, 0, 10], [10, 0, 10]))
    suite.add("20_heuristic_trap", "pair_middle_beats_max_ends", format_instance([50, 10, 10, 50], [10, 50, 50, 10]))

    report = suite.write()
    print(f"generated {report['case_count']} cases across {len({c['class'] for c in report['cases']})} active classes")


if __name__ == "__main__":
    main()
