#!/usr/bin/env python3
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def validate_case(p, m, v, s, k, d):
    assert 1 <= p <= 10000, f"P out of range: {p}"
    assert 1 <= m <= 10000, f"M out of range: {m}"
    assert 1 <= v <= m, f"V out of range: {v} > {m}"
    assert 1 <= s <= m, f"S out of range: {s} > {m}"
    assert 1 <= k <= 100, f"K out of range: {k}"
    assert 1 <= d <= k, f"D out of range: {d} > {k}"


def solve_case_dp(rival_time, finish_distance, normal_speed, boost_gain, max_compound, restore_rate):
    max_allowed = rival_time - 1
    if max_allowed < 1:
        return None
    boost_speed = normal_speed + boost_gain
    dp = [-1] * (max_compound + 1)
    dp[max_compound] = 0
    for elapsed in range(1, max_allowed + 1):
        next_dp = [-1] * (max_compound + 1)
        best_dist = 0
        for comp in range(max_compound + 1):
            dist = dp[comp]
            if dist < 0:
                continue
            if comp > 0:
                cand = dist + boost_speed
                if cand > next_dp[comp - 1]:
                    next_dp[comp - 1] = cand
                if cand > best_dist:
                    best_dist = cand
            cand_walk = dist + normal_speed
            if cand_walk > next_dp[comp]:
                next_dp[comp] = cand_walk
            if cand_walk > best_dist:
                best_dist = cand_walk
            restored = comp + restore_rate
            if restored > max_compound:
                restored = max_compound
            if dist > next_dp[restored]:
                next_dp[restored] = dist
        if best_dist >= finish_distance:
            return elapsed
        dp = next_dp
    return None


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    case_count = int(tokens[0])
    assert 1 <= case_count <= 20, f"T out of range: {case_count}"
    pos = 1
    lines = []
    for idx in range(1, case_count + 1):
        p = int(tokens[pos])
        m = int(tokens[pos + 1])
        v = int(tokens[pos + 2])
        s = int(tokens[pos + 3])
        k = int(tokens[pos + 4])
        d = int(tokens[pos + 5])
        pos += 6
        validate_case(p, m, v, s, k, d)
        ans = solve_case_dp(p, m, v, s, k, d)
        if ans is None:
            lines.append(f"Scenario #{idx}: Ronny will be annihilated")
        else:
            lines.append(f"Scenario #{idx}: Ronny wins in time {ans}")
    return "\n".join(lines) + ("\n" if lines else "")


def format_cases(cases):
    lines = [str(len(cases))]
    for case in cases:
        validate_case(*case)
        lines.append(" ".join(str(x) for x in case))
    return "\n".join(lines) + "\n"


def self_check():
    assert solve_case_dp(10, 500, 40, 40, 5, 1) == 8
    assert solve_case_dp(7, 1000, 40, 40, 5, 1) is None
    assert solve_case_dp(8, 500, 40, 40, 5, 1) is None
    assert solve_case_dp(10, 400, 100, 60, 2, 2) == 3
    assert solve_case_dp(10, 505, 1, 100, 2, 2) == 7


def make_random_block(rng, count):
    cases = []
    for idx in range(count):
        mode = idx % 5
        if mode == 0:
            p = rng.randint(1, 200)
            m = rng.randint(1, 500)
            v = rng.randint(1, min(m, 50))
            s = rng.randint(1, min(m, 100))
            k = rng.randint(1, 20)
            d = rng.randint(1, k)
        elif mode == 1:
            p = rng.randint(1, 200)
            m = rng.randint(1, 10000)
            v = rng.randint(1, m)
            s = rng.randint(1, m)
            k = rng.randint(1, 100)
            d = rng.randint(1, k)
        elif mode == 2:
            p = rng.randint(2, 150)
            v = rng.randint(1, 30)
            d = rng.randint(1, 12)
            k = rng.randint(d, 25)
            s = rng.randint(max(1, v // d), max(2, (v // d) + 25))
            m = rng.randint(max(v, s), min(10000, max(v, s, p * (v + s))))
        elif mode == 3:
            p = rng.randint(1, 500)
            m = rng.randint(500, 10000)
            v = rng.randint(1, 40)
            s = rng.randint(1, 40)
            k = rng.randint(1, 100)
            d = rng.randint(1, k)
        else:
            p = rng.randint(1, 30)
            m = rng.randint(1, 300)
            v = rng.randint(1, min(m, 20))
            s = rng.randint(1, min(m, 60))
            k = rng.randint(1, 10)
            d = rng.randint(1, k)
        cases.append((p, m, v, s, k, d))
    return format_cases(cases)


def make_exhaustive():
    items = []
    for k in (1, 2, 3):
        group = []
        for d in range(1, k + 1):
            for v in (1, 3):
                for s in (1, 4):
                    group.append((6, 12, v, s, k, d))
        items.append((f"k{k}_small_grid", format_cases(group[:20])))
        if len(group) > 20:
            items.append((f"k{k}_small_grid_part2", format_cases(group[20:])))
    for d_val in (1, 2):
        group = []
        for p in (1, 2, 3, 4, 5):
            for m in (3, 5, 10, 20):
                group.append((p, m, 2, 3, 2, d_val))
        items.append((f"pm_grid_d{d_val}", format_cases(group)))
    return items


def build_suite():
    self_check()
    suite = Suite(
        "CDC12_D",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=643,
        max_output_bytes=791,
    )

    suite.sample("2\n10 500 40 40 5 1\n7 1000 40 40 5 1\n")

    suite.add("02_tiny", "min_all_ones_lose", format_cases([(1, 1, 1, 1, 1, 1)]))
    suite.add("02_tiny", "min_win_in_one", format_cases([(2, 1, 1, 1, 1, 1)]))
    suite.add("02_tiny", "two_seconds_needed", format_cases([(3, 3, 1, 1, 1, 1)]))
    suite.add("02_tiny", "small_rest_wins", format_cases([(10, 10, 1, 2, 2, 2)]))

    suite.add(
        "03_boundary",
        "tie_and_off_by_one",
        format_cases([
            (8, 500, 40, 40, 5, 1),
            (9, 500, 40, 40, 5, 1),
            (1, 10000, 10000, 10000, 100, 100),
            (2, 10000, 10000, 10000, 100, 100),
            (2, 10000, 5000, 5000, 1, 1),
            (2, 10000, 5000, 4999, 1, 1),
            (3, 10000, 5000, 4999, 1, 1),
            (10000, 10000, 1, 1, 1, 1),
            (10000, 10000, 1, 1, 100, 1),
            (10000, 10000, 1, 1, 100, 100),
        ]),
    )
    suite.add(
        "03_boundary",
        "compound_edges",
        format_cases([
            (200, 10000, 1, 10000, 1, 1),
            (200, 10000, 1, 10000, 100, 1),
            (200, 10000, 1, 10000, 100, 100),
            (500, 10000, 100, 1, 100, 1),
            (500, 10000, 100, 1, 100, 100),
            (101, 10000, 50, 50, 100, 1),
            (102, 10000, 50, 50, 100, 1),
            (102, 10000, 50, 50, 100, 100),
            (100, 10000, 100, 1, 100, 100),
            (101, 10000, 100, 1, 100, 100),
        ]),
    )
    suite.add(
        "03_boundary",
        "p_equals_one_and_two",
        format_cases([
            (1, 1, 1, 1, 1, 1),
            (1, 500, 10, 20, 5, 2),
            (2, 1, 1, 1, 1, 1),
            (2, 2, 1, 1, 1, 1),
            (2, 3, 1, 1, 1, 1),
            (2, 10000, 1, 9999, 1, 1),
            (2, 10000, 1, 9998, 1, 1),
            (2, 10000, 9999, 1, 1, 1),
            (2, 10000, 9998, 1, 1, 1),
            (2, 10000, 10000, 1, 1, 1),
        ]),
    )

    suite.add(
        "04_structured",
        "slope_thresholds",
        format_cases([
            (100, 500, 10, 5, 2, 1),
            (100, 500, 10, 5, 2, 2),
            (100, 500, 10, 6, 2, 2),
            (100, 500, 10, 4, 2, 2),
            (100, 500, 12, 3, 4, 3),
            (100, 500, 12, 3, 4, 4),
            (100, 500, 12, 4, 4, 3),
            (100, 500, 12, 4, 4, 4),
            (100, 1000, 20, 10, 5, 1),
            (100, 1000, 20, 10, 5, 2),
            (100, 1000, 20, 10, 5, 3),
            (100, 1000, 20, 10, 5, 4),
            (100, 1000, 20, 10, 5, 5),
        ]),
    )
    suite.add(
        "04_structured",
        "monotone_d_sweep",
        format_cases([(50, 400, 10, 3, 10, d) for d in range(1, 11)]),
    )
    suite.add(
        "04_structured",
        "monotone_k_sweep",
        format_cases([(50, 400, 10, 8, k, 1) for k in range(1, 21)]),
    )

    suite.add(
        "05_adversarial",
        "floor_vs_ceil_crossover",
        format_cases([
            (20, 406, 1, 100, 2, 2),
            (20, 407, 1, 100, 2, 2),
            (20, 505, 1, 100, 2, 2),
            (20, 506, 1, 100, 2, 2),
            (20, 1000, 1, 100, 5, 5),
            (20, 1001, 1, 100, 5, 5),
            (50, 2000, 1, 100, 7, 7),
            (50, 2001, 1, 100, 7, 7),
            (50, 1500, 5, 200, 4, 4),
            (50, 1501, 5, 200, 4, 4),
            (50, 3000, 10, 500, 3, 3),
            (50, 3001, 10, 500, 3, 3),
        ]),
    )
    suite.add(
        "05_adversarial",
        "exact_distance_boundaries",
        format_cases([
            (20, 520, 40, 40, 5, 1),
            (20, 521, 40, 40, 5, 1),
            (20, 480, 40, 40, 5, 1),
            (20, 481, 40, 40, 5, 1),
            (20, 440, 40, 40, 5, 1),
            (20, 441, 40, 40, 5, 1),
            (20, 400, 40, 40, 5, 1),
            (20, 401, 40, 40, 5, 1),
            (20, 80, 40, 40, 5, 1),
            (20, 81, 40, 40, 5, 1),
            (20, 79, 40, 40, 5, 1),
        ]),
    )
    suite.add(
        "05_adversarial",
        "large_rest_beats_walk_tight",
        format_cases([
            (100, 9999, 10, 11, 1, 1),
            (100, 10000, 10, 11, 1, 1),
            (500, 9999, 10, 11, 1, 1),
            (600, 10000, 10, 11, 1, 1),
            (700, 10000, 10, 11, 1, 1),
            (1000, 10000, 10, 11, 1, 1),
            (200, 10000, 2, 100, 1, 1),
            (201, 10000, 2, 100, 1, 1),
            (200, 10000, 1, 50, 2, 2),
            (150, 10000, 1, 50, 3, 3),
        ]),
    )

    suite.random_cases(make_random_block, seeds=32, per_seed=20)
    suite.exhaustive_cases(make_exhaustive)

    max_in_cases = [(10000, 10000, 10000, 10000, 100, 100) for _ in range(20)]
    suite.add("08_max_input", "all_max_digits", format_cases(max_in_cases))

    max_out_cases = [(1, 10000, 1, 1, 1, 1) for _ in range(20)]
    suite.add("09_max_output", "all_annihilated", format_cases(max_out_cases))

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "\n  3  \n\n  10   500   40  40   5  1  \n\n  7  1000   40   40  5  1\n   20   505   1   100   2   2   \n\n",
    )
    suite.add(
        "10_format",
        "compact_with_extra_blank",
        "4\n\n10 500 40 40 5 1\n\n\n8 500 40 40 5 1\n1 1 1 1 1 1\n\n8 505 1 100 2 2\n",
    )

    suite.add(
        "11_state",
        "repeated_identical_twenty",
        format_cases([(10, 500, 40, 40, 5, 1) for _ in range(20)]),
    )
    suite.add(
        "11_state",
        "alternating_win_lose",
        format_cases([
            (10, 500, 40, 40, 5, 1) if i % 2 == 0 else (8, 500, 40, 40, 5, 1)
            for i in range(20)
        ]),
    )

    suite.add(
        "12_numeric",
        "large_distance_products",
        format_cases([
            (10000, 10000, 1, 1, 100, 100),
            (10000, 10000, 1, 2, 100, 1),
            (10000, 10000, 2, 1, 100, 100),
            (10000, 10000, 1, 10000, 1, 1),
            (10000, 10000, 10000, 10000, 100, 100),
            (9999, 10000, 1, 1, 1, 1),
            (10000, 10000, 1, 1, 1, 1),
            (10000, 9999, 1, 1, 1, 1),
            (5000, 10000, 1, 2, 1, 1),
            (5001, 10000, 1, 2, 1, 1),
        ]),
    )
    suite.add(
        "12_numeric",
        "zero_margin_boundaries",
        format_cases([
            (5000, 10000, 2, 2, 100, 1),
            (4901, 10000, 2, 2, 100, 1),
            (4902, 10000, 2, 2, 100, 1),
            (4900, 10000, 2, 2, 100, 1),
            (1000, 10000, 10, 10000, 1, 1),
            (100, 10000, 100, 10000, 1, 1),
            (2, 10000, 5000, 5000, 100, 100),
            (2, 10000, 5000, 4999, 100, 100),
            (10000, 10000, 1, 99, 100, 100),
            (10000, 10000, 99, 1, 100, 100),
        ]),
    )

    suite.add(
        "13_long_run",
        "twenty_full_horizon",
        format_cases([(10000, 10000, 1, 1, 100, 1 + (i % 5)) for i in range(20)]),
    )
    suite.add(
        "13_long_run",
        "twenty_mixed_long_races",
        format_cases([(10000, 10000, 1, 2 + (i % 3), 100, 1 + (i % 4)) for i in range(20)]),
    )

    suite.add(
        "14_extreme",
        "combined_max_all_lose",
        format_cases([(10000, 10000, 1, 1, 100, 1) for _ in range(20)]),
    )
    suite.add(
        "14_extreme",
        "combined_max_all_fields",
        format_cases([
            (10000, 10000, 10000, 10000, 100, 100) if i % 2 == 0 else (10000, 10000, 1, 10000, 100, 100)
            for i in range(20)
        ]),
    )

    env_no_nl = "2\n10 500 40 40 5 1\n7 1000 40 40 5 1"
    suite.add("15_envelope", "no_trailing_newline", env_no_nl, expected=oracle(env_no_nl), raw=True)
    env_crlf = "2\r\n10 500 40 40 5 1\r\n7 1000 40 40 5 1\r\n"
    suite.add("15_envelope", "crlf_endings", env_crlf, expected=oracle(env_crlf), raw=True)
    env_tabs = "2\t\n\t10\t500\t40\t40\t5\t1\t\n\t7\t1000\t40\t40\t5\t1\n"
    suite.add("15_envelope", "tabs_and_trailing_spaces", env_tabs, expected=oracle(env_tabs), raw=True)
    env_leading_zeros = "00003\n00010 00500 00040 00040 005 001\n00007 01000 00040 00040 005 001\n00008 00505 00001 00100 002 002\n"
    suite.add("15_envelope", "leading_zeros", env_leading_zeros, expected=oracle(env_leading_zeros), raw=True)
    env_blanks = "\r\n   \t  \r\n2\r\n\r\n  10  500  40  40  5  1  \r\n\t\r\n  8  505  1  100  2  2  \r\n  "
    suite.add("15_envelope", "mixed_blank_crlf_no_eof_nl", env_blanks, expected=oracle(env_blanks), raw=True)

    suite.skip(
        "16_recursion",
        "CDC12_D defines flat six-integer tuples (P, M, V, S, K, D) with no graph, tree, or nested structure requiring recursion.",
    )
    suite.skip(
        "17_memory",
        "CDC12_D caps T<=20, P<=10000, M<=10000, K<=100 with six scalar integers per case, using O(1) working state and no large input-sized table.",
    )
    suite.skip(
        "18_precision",
        "CDC12_D specifies only exact integer inputs (P, M, V, S, K, D) and exact integer output R with no floating-point values or rounding tolerances.",
    )
    suite.skip(
        "19_collision",
        "CDC12_D processes independent six-integer tuples sequentially with no keys, strings, or hash-based containers.",
    )

    suite.add(
        "20_heuristic_trap",
        "greedy_always_rest_fails",
        format_cases([
            (10, 400, 100, 60, 2, 2),
            (10, 420, 100, 60, 2, 2),
            (4, 400, 100, 60, 2, 2),
            (10, 650, 100, 40, 3, 3),
            (10, 720, 100, 40, 3, 3),
            (10, 300, 80, 50, 2, 2),
        ]),
    )
    suite.add(
        "20_heuristic_trap",
        "greedy_never_rest_and_rounding_traps",
        format_cases([
            (20, 160, 10, 10, 3, 3),
            (10, 505, 1, 100, 2, 2),
            (10, 406, 1, 100, 2, 2),
            (8, 500, 40, 40, 5, 1),
            (20, 500, 10, 50, 10, 2),
            (20, 1000, 5, 100, 5, 4),
            (10, 90, 40, 40, 1, 1),
            (10, 200, 10, 20, 3, 2),
        ]),
    )

    suite.write()


if __name__ == "__main__":
    build_suite()
