#!/usr/bin/env python3
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

PRIME_MOD = 1000003
MAX_CASES = 10000
MAX_SIDES = 1000000000
MAX_INPUT_BYTES = len(f"{MAX_CASES}\n") + MAX_CASES * len(f"{MAX_SIDES} {MAX_SIDES}\n")
MAX_OUTPUT_BYTES = MAX_CASES * len(f"{PRIME_MOD - 1}\n")

FACT_MOD = [1] * PRIME_MOD
for idx in range(1, PRIME_MOD):
    FACT_MOD[idx] = (FACT_MOD[idx - 1] * idx) % PRIME_MOD


def factorial_padic(value):
    exponent = 0
    unit = 1
    current = value
    while current > 0:
        quotient, remainder = divmod(current, PRIME_MOD)
        if quotient & 1:
            unit = PRIME_MOD - unit if unit != 0 else 0
        unit = (unit * FACT_MOD[remainder]) % PRIME_MOD
        exponent += quotient
        current = quotient
    return exponent, unit


def oracle_single(side_count, diag_count):
    if diag_count == 0:
        return 1
    if diag_count < 0 or diag_count > side_count - 3:
        return 0
    exp_a, unit_a = factorial_padic(side_count - 3)
    exp_b, unit_b = factorial_padic(side_count + diag_count - 1)
    exp_c, unit_c = factorial_padic(diag_count + 1)
    exp_d, unit_d = factorial_padic(diag_count)
    exp_e, unit_e = factorial_padic(side_count - 3 - diag_count)
    exp_f, unit_f = factorial_padic(side_count - 1)
    total_exp = exp_a + exp_b - exp_c - exp_d - exp_e - exp_f
    assert total_exp >= 0
    if total_exp > 0:
        return 0
    numerator = (unit_a * unit_b) % PRIME_MOD
    denominator = (unit_c * unit_d) % PRIME_MOD
    denominator = (denominator * unit_e) % PRIME_MOD
    denominator = (denominator * unit_f) % PRIME_MOD
    return (numerator * pow(denominator, PRIME_MOD - 2, PRIME_MOD)) % PRIME_MOD


def oracle_text(text):
    tokens = text.split()
    case_count = int(tokens[0])
    out_lines = []
    pos = 1
    for _ in range(case_count):
        side_count = int(tokens[pos])
        diag_count = int(tokens[pos + 1])
        pos += 2
        out_lines.append(str(oracle_single(side_count, diag_count)))
    return "\n".join(out_lines) + "\n"


def brute_count_non_crossing(side_count, diag_count):
    diagonals = []
    for left_vertex in range(side_count):
        for right_vertex in range(left_vertex + 2, side_count):
            if left_vertex == 0 and right_vertex == side_count - 1:
                continue
            diagonals.append((left_vertex, right_vertex))
    chosen = []
    total = 0

    def walk(start_idx):
        nonlocal total
        if len(chosen) == diag_count:
            total += 1
            return
        if len(diagonals) - start_idx < diag_count - len(chosen):
            return
        for idx in range(start_idx, len(diagonals)):
            left_a, right_a = diagonals[idx]
            intersects = False
            for left_b, right_b in chosen:
                if (left_a < left_b < right_a < right_b) or (left_b < left_a < right_b < right_a):
                    intersects = True
                    break
            if not intersects:
                chosen.append((left_a, right_a))
                walk(idx + 1)
                chosen.pop()

    walk(0)
    return total


def self_check_oracle():
    assert oracle_single(4, 1) == 2
    assert oracle_single(5, 2) == 5
    assert oracle_single(5, 3) == 0
    assert oracle_single(6, 3) == 14
    for side_count in range(4, 9):
        for diag_count in range(1, side_count + 1):
            assert oracle_single(side_count, diag_count) == brute_count_non_crossing(side_count, diag_count) % PRIME_MOD
    assert oracle_single(PRIME_MOD + 2, PRIME_MOD - 1) == 2
    assert oracle_single(2 * PRIME_MOD + 2, PRIME_MOD - 1) == 3


def format_pairs(pairs):
    lines = [str(len(pairs))]
    lines.extend(f"{side_count} {diag_count}" for side_count, diag_count in pairs)
    return "\n".join(lines) + "\n"


def build_max_output_pairs():
    seed_roots = (
        (1, 1),
        (2, 1),
        (177253, 1),
        (822753, 1),
        (12513, 2),
        (107498, 2),
        (892508, 2),
        (987493, 2),
        (171620, 3),
        (828386, 3),
        (116267, 4),
        (138597, 4),
        (143727, 4),
        (856279, 4),
    )
    pairs = []
    for base_side, diag_count in seed_roots:
        for mult in range(1, 999):
            side_count = mult * PRIME_MOD + base_side
            if 4 <= side_count <= MAX_SIDES:
                pairs.append((side_count, diag_count))
                if len(pairs) == MAX_CASES:
                    return pairs
    raise RuntimeError("insufficient max-output pairs")


def main():
    self_check_oracle()
    suite = Suite(
        "CODESPTH",
        oracle_text,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("3\n4 1\n5 2\n5 3\n")

    suite.add("02_tiny", "min_single", format_pairs([(4, 1)]))
    suite.add("02_tiny", "small_all", format_pairs([
        (side_count, diag_count)
        for side_count in range(4, 9)
        for diag_count in range(1, side_count + 1)
    ]))
    suite.add("02_tiny", "quad_zero", format_pairs([(4, 2), (4, 3), (4, 4)]))

    boundary_pairs = [
        (4, 1),
        (4, 4),
        (MAX_SIDES, 1),
        (MAX_SIDES, 2),
        (MAX_SIDES, MAX_SIDES - 3),
        (MAX_SIDES, MAX_SIDES - 2),
        (MAX_SIDES, MAX_SIDES - 1),
        (MAX_SIDES, MAX_SIDES),
        (MAX_SIDES - 1, MAX_SIDES - 4),
        (MAX_SIDES - 2, MAX_SIDES - 5),
        (PRIME_MOD - 1, 1),
        (PRIME_MOD, 1),
        (PRIME_MOD + 1, 1),
        (PRIME_MOD + 2, 1),
        (PRIME_MOD + 3, 1),
        (PRIME_MOD + 2, PRIME_MOD - 2),
        (PRIME_MOD + 2, PRIME_MOD - 1),
        (PRIME_MOD + 2, PRIME_MOD),
        (PRIME_MOD + 3, PRIME_MOD - 1),
        (PRIME_MOD + 3, PRIME_MOD),
        (PRIME_MOD + 4, PRIME_MOD),
        (PRIME_MOD + 4, PRIME_MOD + 1),
        (2 * PRIME_MOD, PRIME_MOD - 1),
        (2 * PRIME_MOD + 1, PRIME_MOD - 1),
        (2 * PRIME_MOD + 2, PRIME_MOD - 1),
        (2 * PRIME_MOD + 2, PRIME_MOD),
        (2 * PRIME_MOD + 2, 2 * PRIME_MOD - 1),
        (999 * PRIME_MOD + 2, 998 * PRIME_MOD - 1),
    ]
    suite.add("03_boundary", "limits_and_prime", format_pairs(boundary_pairs))
    suite.add("03_boundary", "just_around_triangulation", format_pairs([
        (side_count, diag_count)
        for side_count in (10, 100, 1000, PRIME_MOD, PRIME_MOD + 10, 500000000, MAX_SIDES)
        for diag_count in (max(1, side_count - 4), side_count - 3, side_count - 2, side_count - 1, side_count)
    ]))

    suite.add("04_structured", "fixed_k1_progression", format_pairs([(4 + idx * 17, 1) for idx in range(500)]))
    suite.add("04_structured", "catalan_diagonal", format_pairs([(4 + idx, 1 + idx) for idx in range(500)]))
    suite.add("04_structured", "fixed_n_sweep", format_pairs([(1000, diag_count) for diag_count in range(1, 1001)]))
    suite.add("04_structured", "reverse_sorted", format_pairs([(MAX_SIDES - idx * 1234, 1 + (idx * 7) % 500) for idx in range(500)]))
    suite.add("04_structured", "alternating_valid_zero", format_pairs([
        (50 + idx, (25 + idx) if idx % 2 == 0 else (50 + idx)) for idx in range(400)
    ]))

    adv_pairs = []
    for side_off in (-1, 0, 1, 2, 3):
        for diag_off in (-2, -1, 0, 1, 2):
            for side_mul in (1, 2, 3, 5, 10, 500, 999):
                for diag_mul in (1, 2, 3, 5, 10):
                    if diag_mul > side_mul:
                        continue
                    side_count = side_mul * PRIME_MOD + side_off
                    diag_count = diag_mul * PRIME_MOD + diag_off
                    if 4 <= side_count <= MAX_SIDES and 1 <= diag_count <= side_count:
                        adv_pairs.append((side_count, diag_count))
    suite.add("05_adversarial", "prime_residue_matrix", format_pairs(adv_pairs))

    digit_carry_pairs = []
    for mult in range(1, 60):
        side_count = mult * PRIME_MOD + 2
        for delta in (-3, -2, -1, 0, 1, 2, 3):
            diag_count = mult * PRIME_MOD + delta
            if 1 <= diag_count <= side_count:
                digit_carry_pairs.append((side_count, diag_count))
    for mult in range(2, 60):
        side_count = mult * PRIME_MOD + 3
        diag_count = (mult - 1) * PRIME_MOD - 1
        digit_carry_pairs.append((side_count, diag_count))
        digit_carry_pairs.append((side_count, diag_count + 1))
        digit_carry_pairs.append((side_count, diag_count + 2))
    suite.add("05_adversarial", "base_p_carries", format_pairs(digit_carry_pairs))

    def make_random_block(rng, count):
        pairs = []
        for idx in range(count):
            mode = idx % 5
            if mode == 0:
                side_count = rng.randint(4, MAX_SIDES)
                diag_count = rng.randint(1, side_count - 3)
            elif mode == 1:
                side_count = rng.randint(4, MAX_SIDES)
                diag_count = rng.randint(1, side_count)
            elif mode == 2:
                side_count = rng.randint(4, 120)
                diag_count = rng.randint(1, side_count)
            elif mode == 3:
                side_mul = rng.randint(1, 999)
                diag_mul = rng.randint(0, side_mul)
                side_count = min(MAX_SIDES, max(4, side_mul * PRIME_MOD + rng.randint(-4, 4)))
                diag_count = min(side_count, max(1, diag_mul * PRIME_MOD + rng.randint(-4, 4)))
            else:
                side_count = rng.randint(MAX_SIDES - 500000, MAX_SIDES)
                diag_count = rng.randint(1, side_count - 3)
            pairs.append((side_count, diag_count))
        return format_pairs(pairs)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(lambda: [
        (
            f"n{side_count:02d}",
            format_pairs([(side_count, diag_count) for diag_count in range(1, side_count + 1)]),
        )
        for side_count in range(4, 24)
    ])

    suite.add("08_max_input", "all_max_tokens", format_pairs([(MAX_SIDES, MAX_SIDES)] * MAX_CASES))
    suite.add("08_max_input", "varied_large_tokens", format_pairs([
        (MAX_SIDES - (idx % 100), MAX_SIDES - 3 - idx) for idx in range(MAX_CASES)
    ]))

    max_out_pairs = build_max_output_pairs()
    suite.add("09_max_output", "all_seven_digit", format_pairs(max_out_pairs))

    suite.add(
        "10_format",
        "crlf_and_blanks",
        "  5  \r\n\r\n   4    1   \r\n\r\n5\t2\r\n  10   4 \r\n\r\n 1000000000   1 \r\n  6  3  \r\n",
        raw=True,
        expected=f"2\n5\n{oracle_single(10, 4)}\n{oracle_single(1000000000, 1)}\n14\n",
    )
    suite.add(
        "10_format",
        "single_line_tokens",
        "4 4 1 5 2 6 3 7 4\n",
    )

    state_pairs = []
    block = [
        (4, 1),
        (5, 3),
        (PRIME_MOD + 2, PRIME_MOD - 1),
        (2 * PRIME_MOD + 2, PRIME_MOD - 1),
        (2 * PRIME_MOD + 3, PRIME_MOD - 1),
        (MAX_SIDES, MAX_SIDES - 3),
        (MAX_SIDES, MAX_SIDES),
        (6, 2),
        (7, 1),
    ]
    for _ in range(100):
        state_pairs.extend(block)
    suite.add("11_state", "repeated_mixed_blocks", format_pairs(state_pairs))

    numeric_pairs = [
        (MAX_SIDES, 500000000),
        (MAX_SIDES, 499999999),
        (MAX_SIDES, 999999997),
        (536870912, 268435456),
        (536870911, 268435455),
        (999 * PRIME_MOD, 1),
        (999 * PRIME_MOD + 2, 1),
        (999 * PRIME_MOD + 2, 500 * PRIME_MOD - 1),
        (998 * PRIME_MOD + 2, 997 * PRIME_MOD - 1),
        (998 * PRIME_MOD + 2, 499 * PRIME_MOD - 1),
    ]
    for mult in range(2, 999, 7):
        side_count = mult * PRIME_MOD + 2
        diag_count = (mult // 2) * PRIME_MOD - 1
        if 1 <= diag_count <= side_count - 3:
            numeric_pairs.append((side_count, diag_count))
    for mult in range(1, 500, 3):
        side_count = mult * PRIME_MOD + 1
        diag_count = mult * PRIME_MOD - 2
        if 1 <= diag_count <= side_count - 3:
            numeric_pairs.append((side_count, diag_count))
    suite.add("12_numeric", "divisible_by_prime", format_pairs(numeric_pairs))

    long_branch_mix = []
    for idx in range(MAX_CASES):
        branch = idx % 3
        if branch == 0:
            side_count = 900 * PRIME_MOD + 100 + (idx % 5000)
            diag_count = 400 * PRIME_MOD + 200 + (idx % 7000)
        elif branch == 1:
            side_count = 900 * PRIME_MOD + 50 + (idx % 5000)
            diag_count = 300 * PRIME_MOD - 1
        else:
            side_count = (400 + (idx % 500)) * PRIME_MOD + 2
            diag_count = (100 + (idx % 250)) * PRIME_MOD - 1
        long_branch_mix.append((side_count, diag_count))
    suite.add("13_long_run", "branch_mix_10000", format_pairs(long_branch_mix))

    long_branch_three = [
        ((2 + idx % 990) * PRIME_MOD + 2, (1 + (idx // 3) % (1 + idx % 990)) * PRIME_MOD - 1)
        for idx in range(MAX_CASES)
    ]
    suite.add("13_long_run", "branch_three_10000", format_pairs(long_branch_three))

    extreme_pairs = []
    for idx in range(MAX_CASES):
        side_count = MAX_SIDES - (idx * 97) % 100000
        diag_count = 100000000 + (idx * 131) % 800000000
        if diag_count > side_count - 3:
            diag_count = side_count - 3
        extreme_pairs.append((side_count, diag_count))
    suite.add("14_extreme", "max_n_k_t_combined", format_pairs(extreme_pairs))

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "4\n4 1\n5 2\n6 3\n5 3",
        raw=True,
        expected="2\n5\n14\n0\n",
    )
    suite.add(
        "15_envelope",
        "leading_zeros_tabs_crlf",
        "\t  00004 \r\n\r\n  00000004\t00000001  \r\n 0000000005  0000000002\t\r\n  0000000006   0000000003 \r\n 0000001000000000   0000000000000001  \r\n",
        raw=True,
        expected=f"2\n5\n14\n{oracle_single(1000000000, 1)}\n",
    )
    suite.add(
        "15_envelope",
        "blank_lines_and_spaces",
        "\n\n  3  \n\n\n   4    1   \n\n\t\n5    2\n\n   5\t\t3   \n\n",
        raw=True,
        expected="2\n5\n0\n",
    )

    memory_pairs = []
    for idx in range(MAX_CASES):
        if idx % 4 == 0:
            side_count = (idx % 900 + 2) * PRIME_MOD + 2
            diag_count = PRIME_MOD - 1
        elif idx % 4 == 1:
            side_count = (idx % 900 + 3) * PRIME_MOD + 1
            diag_count = PRIME_MOD - 2
        elif idx % 4 == 2:
            side_count = (idx % 900 + 2) * PRIME_MOD + 3
            diag_count = 0 + 1
        else:
            side_count = (idx % 900 + 2) * PRIME_MOD + 1000002
            diag_count = (idx % 400 + 1) * PRIME_MOD + 1000001
        if side_count > MAX_SIDES:
            side_count = MAX_SIDES
        if diag_count > side_count - 3:
            diag_count = side_count - 3
        memory_pairs.append((side_count, diag_count))
    suite.add("17_memory", "full_factorial_table_edges", format_pairs(memory_pairs))

    suite.skip(
        "16_recursion",
        "The statement asks for closed-form counts of polygon diagonals with no graph, tree, or recursive input structure; the solution uses only iterative loops.",
    )
    suite.skip(
        "18_precision",
        "All inputs and outputs are exact integers modulo 1000003; the statement contains no floating-point numbers, ratios, or rounding tolerances.",
    )
    suite.skip(
        "19_collision",
        "The solution indexes direct flat arrays over 0..1000002 with no hash map, hash set, or associative container subject to key collisions.",
    )
    suite.skip(
        "20_heuristic_trap",
        "The problem has an exact closed-form combinatorial formula modulo 1000003 with no greedy choice, local search, or heuristic approximation.",
    )

    report = suite.write()
    print(
        f"wrote level={report['suite_level']} cases={report['case_count']} "
        f"seeds={report['random_seed_count']} max_in={report['max_input_bytes']}/{MAX_INPUT_BYTES} "
        f"max_out={report['max_output_bytes']}/{MAX_OUTPUT_BYTES}"
    )


if __name__ == "__main__":
    main()
