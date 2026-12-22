#!/usr/bin/env python3
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

INT32_MAX = 2147483647
MAX_T = 200
MAX_INPUT_BYTES = 4 + MAX_T * 55
MAX_OUTPUT_BYTES = 9 * 29 + 90 * 30 + 101 * 31


def min_weighted_mod(modulus, weight_rem, step, start, weight_step, max_steps):
    if max_steps == 0 or step == 0 or weight_rem * step <= weight_step:
        return weight_rem * start
    if step * 2 > modulus:
        up_step = modulus - step
        first_wrap = (modulus - start + up_step - 1) // up_step
        if max_steps < first_wrap:
            return weight_rem * start
        y0 = start + first_wrap * up_step - modulus
        j_max = (start + up_step * max_steps) // modulus - 1
        sub_best = min_weighted_mod(
            up_step,
            weight_rem * up_step + weight_step,
            modulus % up_step,
            y0,
            weight_step * modulus,
            j_max,
        )
        cand_wrap = (up_step * weight_step * first_wrap - weight_step * y0 + sub_best) // up_step
        cand_zero = weight_rem * start
        return cand_zero if cand_zero < cand_wrap else cand_wrap
    first_drop_steps = start // step
    if max_steps <= first_drop_steps:
        return weight_rem * (start - step * max_steps) + weight_step * max_steps
    rem_at_drop = start - step * first_drop_steps
    end_rem = (start - step * max_steps) % modulus
    cand_end = weight_rem * end_rem + weight_step * max_steps
    k_max = (step * (max_steps - first_drop_steps) - rem_at_drop) // modulus
    sub_best = min_weighted_mod(
        step,
        weight_rem * step - weight_step,
        (-modulus) % step,
        rem_at_drop,
        weight_step * modulus,
        k_max,
    )
    cand_sub = (step * weight_step * first_drop_steps + weight_step * rem_at_drop + sub_best) // step
    return cand_end if cand_end < cand_sub else cand_sub


def solve_euclid(capacity, size1, val1, size2, val2):
    if val1 * size2 < val2 * size1:
        size1, val1, size2, val2 = size2, val2, size1, val1
    common = math.gcd(size1, size2)
    max_take2 = min(capacity // size2, size1 // common - 1)
    penalty = min_weighted_mod(
        size1,
        val1,
        size2 % size1,
        capacity % size1,
        val1 * size2 - val2 * size1,
        max_take2,
    )
    return (capacity * val1 - penalty) // size1


def solve_dp(capacity, size1, val1, size2, val2):
    best = [0] * (capacity + 1)
    for weight in range(1, capacity + 1):
        val = best[weight - 1]
        if weight >= size1:
            cand = best[weight - size1] + val1
            if cand > val:
                val = cand
        if weight >= size2:
            cand = best[weight - size2] + val2
            if cand > val:
                val = cand
        best[weight] = val
    return best[capacity]


def solve_case(capacity, size1, val1, size2, val2):
    return solve_euclid(capacity, size1, val1, size2, val2)


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    lines = []
    pos = 1
    for case_idx in range(1, case_count + 1):
        capacity = int(tokens[pos])
        size1 = int(tokens[pos + 1])
        val1 = int(tokens[pos + 2])
        size2 = int(tokens[pos + 3])
        val2 = int(tokens[pos + 4])
        pos += 5
        lines.append(f"Case #{case_idx}: {solve_case(capacity, size1, val1, size2, val2)}")
    return "\n".join(lines) + "\n" if lines else ""


def format_cases(cases):
    lines = [str(len(cases))]
    for item in cases:
        lines.append(f"{item[0]} {item[1]} {item[2]} {item[3]} {item[4]}")
    return "\n".join(lines) + "\n"


def self_check():
    assert solve_case(100, 1, 1, 2, 2) == 100
    assert solve_case(100, 34, 34, 5, 3) == 86
    assert solve_case(10, 7, 12, 5, 8) == 16
    assert solve_case(INT32_MAX, 1, INT32_MAX, 1, INT32_MAX) == INT32_MAX * INT32_MAX
    assert solve_dp(100, 34, 34, 5, 3) == 86
    for modulus in range(2, 16):
        for step in range(1, modulus):
            for start in range(modulus):
                for max_steps in (0, 1, 2, 5, modulus - 1):
                    for weight_rem in (1, 3, 7):
                        for weight_step in (0, 1, 2, 5):
                            got = min_weighted_mod(modulus, weight_rem, step, start, weight_step, max_steps)
                            exp = min(
                                weight_rem * ((start - step * x) % modulus) + weight_step * x
                                for x in range(max_steps + 1)
                            )
                            assert got == exp
    for cap in range(1, 35):
        for s1 in range(1, 8):
            for s2 in range(1, 8):
                v1 = (cap * 3 + s1 * 5 + s2) % 11 + 1
                v2 = (cap * 7 + s1 + s2 * 3) % 11 + 1
                assert solve_euclid(cap, s1, v1, s2, v2) == solve_dp(cap, s1, v1, s2, v2)


def make_random_block(seed_idx):
    def builder(rng, count):
        cases = []
        mode = seed_idx % 4
        for _ in range(count):
            if mode == 0:
                cap = rng.randint(1, 500)
                s1 = rng.randint(1, 30)
                v1 = rng.randint(1, 100)
                s2 = rng.randint(1, 30)
                v2 = rng.randint(1, 100)
            elif mode == 1:
                cap = rng.randint(1000000, INT32_MAX)
                s1 = rng.randint(40000, 50000)
                s2 = rng.randint(40000, 50000)
                v1 = rng.randint(1, INT32_MAX)
                v2 = rng.randint(1, INT32_MAX)
            elif mode == 2:
                cap = rng.randint(1, INT32_MAX)
                s1 = rng.randint(1, INT32_MAX)
                v1 = rng.randint(1, INT32_MAX)
                s2 = rng.randint(1, INT32_MAX)
                v2 = rng.randint(1, INT32_MAX)
            else:
                cap = rng.randint(1, 100000)
                s1 = rng.randint(1, 500)
                s2 = rng.randint(1, 500)
                v1 = rng.randint(1, 1000)
                v2 = max(1, (v1 * s2) // s1 + rng.randint(-3, 3))
                if v2 > INT32_MAX:
                    v2 = INT32_MAX
            cases.append((cap, s1, v1, s2, v2))
        return format_cases(cases)

    return builder


def main():
    self_check()
    suite = Suite(
        "ZTC",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("2\n100 1 1 2 2\n100 34 34 5 3\n")

    suite.add("02_tiny", "min_all_ones", format_cases([(1, 1, 1, 1, 1)]))
    suite.add("02_tiny", "too_big_items", format_cases([
        (1, 2, 10, 3, 20),
        (5, 6, 100, 7, 200),
        (10, 10, 7, 11, 9),
        (10, 11, 9, 10, 7),
        (2, 1, 3, 2, 5),
        (3, 2, 5, 3, 8),
    ]))
    suite.add("02_tiny", "exact_fit_single", format_cases([
        (7, 7, 13, 8, 100),
        (7, 8, 100, 7, 13),
        (12, 3, 4, 4, 5),
        (12, 4, 5, 3, 4),
    ]))

    suite.add("03_boundary", "extremes", format_cases([
        (1, 1, INT32_MAX, 1, 1),
        (1, INT32_MAX, INT32_MAX, 1, 1),
        (INT32_MAX, INT32_MAX, INT32_MAX, INT32_MAX, INT32_MAX),
        (INT32_MAX, INT32_MAX, 1, INT32_MAX - 1, INT32_MAX),
        (INT32_MAX, 1, 1, INT32_MAX, INT32_MAX),
        (INT32_MAX, 1, INT32_MAX, INT32_MAX, 1),
        (INT32_MAX, 46340, INT32_MAX, 46341, INT32_MAX),
        (INT32_MAX, 46341, INT32_MAX, 46340, INT32_MAX),
        (INT32_MAX, 46340, 46340, 46341, 46341),
        (INT32_MAX, 46341, 46341, 46340, 46340),
        (INT32_MAX - 1, 46340, 1000, 46341, 1000),
        (100, 100, 50, 101, 999),
        (100, 101, 999, 100, 50),
        (100, 99, 50, 100, 51),
    ]))
    suite.add("03_boundary", "sqrt_neighbors", format_cases([
        (INT32_MAX, 46339, 46339, 46340, 46340),
        (INT32_MAX, 46340, 46340, 46342, 46342),
        (INT32_MAX, 46341, 46341, 46342, 46342),
        (46340 * 46340, 46340, 46341, 46339, 46340),
        (46340 * 46340 - 1, 46340, 46341, 46339, 46340),
    ]))

    structured = [
        (100, 10, 20, 20, 40),
        (100, 20, 40, 10, 20),
        (100, 5, 10, 15, 30),
        (100, 15, 30, 5, 10),
        (1000, 8, 16, 16, 32),
        (1000, 16, 32, 32, 64),
        (1000, 13, 21, 21, 34),
        (1000, 21, 34, 34, 55),
        (1000, 34, 55, 55, 89),
        (1000, 7, 7, 11, 11),
        (1000, 11, 11, 7, 7),
        (1000, 12, 15, 18, 22),
        (1000, 18, 22, 12, 15),
        (999, 6, 10, 9, 15),
        (999, 9, 15, 6, 10),
    ]
    for power in range(1, 20):
        val = 1 << power
        structured.append((INT32_MAX, val, val, val + 1, val + 1))
        structured.append((INT32_MAX, val, val * 2, val * 2, val * 4))
    suite.add("04_structured", "patterns", format_cases(structured))
    suite.add("04_structured", "divisible_pairs", format_cases([
        (INT32_MAX, k, k * 3, k * 7, k * 21) for k in range(1, 21)
    ] + [
        (INT32_MAX, k * 7, k * 21, k, k * 3) for k in range(1, 21)
    ]))
    suite.add("04_structured", "fibonacci_pairs", format_cases([
        (INT32_MAX, 21, 34, 34, 55),
        (INT32_MAX, 144, 233, 233, 377),
        (INT32_MAX, 610, 987, 987, 1597),
        (INT32_MAX, 2584, 4181, 4181, 6765),
        (INT32_MAX, 17711, 28657, 28657, 46368),
        (INT32_MAX, 28657, 46368, 46368, 75025),
    ]))
    suite.add("04_structured", "equal_density", format_cases([
        (INT32_MAX, k * 2, k * 3, k * 4, k * 6) for k in range(1, 16)
    ] + [
        (INT32_MAX, k * 4, k * 6, k * 2, k * 3) for k in range(1, 16)
    ]))

    adversarial = []
    coprime_pairs = [
        (46340, 46341),
        (46339, 46341),
        (46337, 46340),
        (46337, 46341),
        (46349, 46351),
        (46327, 46337),
        (46307, 46309),
        (46301, 46307),
        (46273, 46279),
        (46271, 46273),
    ]
    for s1, s2 in coprime_pairs:
        adversarial.append((INT32_MAX, s1, s1 + 1, s2, s2))
        adversarial.append((INT32_MAX, s2, s2, s1, s1 + 1))
        adversarial.append((INT32_MAX, s1, 1000000000, s2, 999978421))
        adversarial.append((INT32_MAX, s1, 1, s2, 2))
        adversarial.append((s1 * s2 - 1, s1, s1 + 1, s2, s2))
        adversarial.append((s1 * s2 + s1 - 1, s1, s1 + 1, s2, s2))
        adversarial.append((INT32_MAX, s1 * 17, s1 * 17 + 1, s2 * 17, s2 * 17))
    suite.add("05_adversarial", "sqrt_coprime", format_cases(adversarial))
    suite.add("05_adversarial", "gcd_scaled", format_cases([
        (INT32_MAX, s1 * g, s1 * g + 1, s2 * g, s2 * g)
        for s1, s2 in coprime_pairs[:5]
        for g in (2, 3, 5, 7, 11, 13)
    ]))
    suite.add("05_adversarial", "near_tie_density", format_cases([
        (INT32_MAX, p, p - 1, p - 2, p - 3)
        for p in (46337, 46349, 46351, 99991, 100003, 1000000007, INT32_MAX)
    ] + [
        (INT32_MAX, p - 2, p - 3, p, p - 1)
        for p in (46337, 46349, 46351, 99991, 100003, 1000000007, INT32_MAX)
    ]))

    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        suite.add("06_random", f"s{seed:02d}", make_random_block(seed)(rng, MAX_T), seed=seed)

    exh_cases = [
        (cap, s1, v1, s2, v2)
        for cap in range(1, 7)
        for s1 in range(1, 4)
        for v1 in range(1, 4)
        for s2 in range(1, 4)
        for v2 in range(1, 4)
    ]
    for chunk_idx in range(0, len(exh_cases), MAX_T):
        chunk = exh_cases[chunk_idx:chunk_idx + MAX_T]
        suite.add("07_exhaustive", f"grid_{chunk_idx // MAX_T:02d}", format_cases(chunk))

    max_in_cases = []
    for idx in range(MAX_T):
        max_in_cases.append((
            INT32_MAX - (idx % 7),
            INT32_MAX - (idx % 13),
            INT32_MAX - (idx % 17),
            INT32_MAX - (idx % 19),
            INT32_MAX - (idx % 23),
        ))
    suite.add("08_max_input", "all_10_digit", format_cases(max_in_cases))

    max_out_cases = []
    for idx in range(MAX_T):
        max_out_cases.append((
            INT32_MAX - idx,
            1,
            INT32_MAX - (idx % 3),
            1 + (idx % 2),
            INT32_MAX - (idx % 5),
        ))
    suite.add("09_max_output", "max_19_digit", format_cases(max_out_cases))

    suite.add(
        "10_format",
        "spaces_blanks",
        "\n  3  \n\n   100   1   1   2   2   \n\n  100  34   34  5  3 \n\n  25 7 9 4 5\n\n",
        raw=True,
        expected="Case #1: 100\nCase #2: 86\nCase #3: 32\n",
    )
    suite.add(
        "10_format",
        "single_leading_nl",
        "\n\n1\n   100 34 34 5 3   \n",
        raw=True,
        expected="Case #1: 86\n",
    )
    suite.add(
        "10_format",
        "wide_spacing",
        "2\n   10     7    12     5     8\n100\t\t1\t\t1\t\t2\t\t2\n",
        raw=True,
        expected="Case #1: 16\nCase #2: 100\n",
    )

    state_cases = []
    for idx in range(MAX_T):
        if idx % 2 == 0:
            state_cases.append((INT32_MAX, 1, INT32_MAX, 2, 1))
        else:
            state_cases.append((1, 2, 1, 2, 1))
    suite.add("11_state", "alternating_max_zero", format_cases(state_cases))
    suite.add("11_state", "identical_repeated", format_cases([(INT32_MAX, 46340, 46341, 46341, 46340)] * MAX_T))

    numeric_cases = [
        (INT32_MAX, 1, INT32_MAX, 1, INT32_MAX),
        (INT32_MAX, 1, INT32_MAX, INT32_MAX, INT32_MAX),
        (INT32_MAX, INT32_MAX, 1, 1, INT32_MAX),
        (INT32_MAX, INT32_MAX, INT32_MAX - 1, INT32_MAX - 2, INT32_MAX - 3),
        (INT32_MAX, INT32_MAX - 2, INT32_MAX - 3, INT32_MAX, INT32_MAX - 1),
        (INT32_MAX, 2147483647, 2147483646, 2147483645, 2147483644),
        (INT32_MAX, 2147483645, 2147483644, 2147483647, 2147483646),
        (INT32_MAX, 1073741824, 2147483647, 1, 1),
        (INT32_MAX, 1, 1, 1073741824, 2147483647),
        (INT32_MAX, 2, INT32_MAX, 3, INT32_MAX),
        (INT32_MAX, 46340, 2147483647, 46341, 2147483647),
        (INT32_MAX, 46341, 2147483647, 46340, 2147483647),
        (INT32_MAX, 46340, 46341, 46341, 46342),
        (INT32_MAX, 46341, 46342, 46340, 46341),
        (INT32_MAX, 1000000007, 1000000009, 1000000009, 1000000011),
        (INT32_MAX, 1, 2, 1000000000, 1999999999),
        (INT32_MAX, 1, 2, 1000000000, 2000000001),
    ]
    suite.add("12_numeric", "int64_and_cross_mul", format_cases(numeric_cases))
    suite.add("12_numeric", "large_quotient_step", format_cases([
        (INT32_MAX, INT32_MAX, INT32_MAX, 1, 1),
        (INT32_MAX, INT32_MAX - 1, INT32_MAX, 1, 1),
        (INT32_MAX, INT32_MAX - 1, INT32_MAX, 2, 1),
        (INT32_MAX, 1000000000, 2000000000, 3, 5),
        (INT32_MAX, 3, 5, 1000000000, 2000000000),
    ]))

    long_run_cases = []
    for idx in range(MAX_T):
        s1 = 46340 - (idx % 30)
        s2 = s1 + 1
        while math.gcd(s1, s2) != 1:
            s2 += 1
        v1 = INT32_MAX - (idx % 100)
        v2 = (v1 * s2) // s1 - 1
        if v2 < 1:
            v2 = 1
        long_run_cases.append((INT32_MAX, s1, v1, s2, v2))
    suite.add("13_long_run", "worst_200_coprime", format_cases(long_run_cases))

    long_run_rev = [
        (item[0], item[3], item[4], item[1], item[2]) for item in long_run_cases
    ]
    suite.add("13_long_run", "worst_200_swapped", format_cases(long_run_rev))

    extreme_cases = []
    for idx in range(MAX_T):
        if idx < 100:
            s1 = 46340 - (idx % 20)
            s2 = s1 + 1
            extreme_cases.append((INT32_MAX, s1, INT32_MAX, s2, INT32_MAX))
        else:
            extreme_cases.append((INT32_MAX, 1, INT32_MAX, 46341, INT32_MAX))
    suite.add("14_extreme", "combined_maxima", format_cases(extreme_cases))

    env_no_nl = "2\n100 1 1 2 2\n100 34 34 5 3"
    suite.add(
        "15_envelope",
        "no_trailing_nl",
        env_no_nl,
        raw=True,
        expected="Case #1: 100\nCase #2: 86\n",
    )
    env_crlf = "\t 3 \t\r\n\r\n\t100\t34\t34\t5\t3 \r\n \t \r\n000100 00001 00001 00002 00002\r\n000000000000000000000000002147483647 00001 00000000002147483647 00002 00001\r\n"
    suite.add(
        "15_envelope",
        "crlf_tabs_zeros",
        env_crlf,
        raw=True,
        expected=f"Case #1: 86\nCase #2: 100\nCase #3: {INT32_MAX * INT32_MAX}\n",
    )

    suite.skip(
        "16_recursion",
        "The problem has only independent two-item knapsack queries solved iteratively with no recursive structure or graph depth.",
    )
    suite.skip(
        "17_memory",
        "Each test case holds five positive 32-bit integers with at most 200 cases, so memory is O(1) per case with no large table.",
    )
    suite.skip(
        "18_precision",
        "All inputs N, S1, V1, S2, V2 and output totals are exact positive integers with no floating-point or rounding requirements.",
    )
    suite.skip(
        "19_collision",
        "Each query has two fixed item types (emerald and sapphire) and needs no hash map, set, or key lookup container.",
    )

    traps = [
        (100, 34, 34, 5, 3),
        (10, 7, 12, 5, 8),
        (11, 5, 6, 4, 4),
        (12, 5, 6, 4, 5),
        (100, 50, 51, 35, 35),
        (100, 51, 100, 50, 99),
        (29, 7, 10, 5, 7),
        (41, 7, 10, 6, 8),
        (1000, 31, 61, 30, 59),
        (1000, 97, 98, 96, 97),
        (1000, 96, 97, 97, 98),
        (69, 10, 11, 7, 7),
        (69, 7, 7, 10, 11),
        (138, 20, 22, 14, 14),
        (INT32_MAX, 2147483647, 2147483646, 2147483645, 2147483644),
        (INT32_MAX, 46340, 2000000000, 46341, 2000043159),
        (INT32_MAX, 46341, 2000043159, 46340, 2000000000),
        (200, 9, 10, 10, 11),
        (200, 10, 11, 9, 10),
        (79, 8, 9, 10, 11),
        (79, 10, 11, 8, 9),
    ]
    suite.add("20_heuristic_trap", "greedy_and_float_traps", format_cases(traps))
    suite.add("20_heuristic_trap", "float64_tie", format_cases([
        (INT32_MAX, 2147483647, 2147483646, 2147483645, 2147483644),
        (INT32_MAX, 2147483645, 2147483644, 2147483647, 2147483646),
        (INT32_MAX, 1000000007, 1000000006, 1000000005, 1000000004),
        (INT32_MAX, 1000000005, 1000000004, 1000000007, 1000000006),
        (2000000000, 999999999, 999999998, 999999997, 999999996),
        (2000000000, 999999997, 999999996, 999999999, 999999998),
    ]))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    main()
