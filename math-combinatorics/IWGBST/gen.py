#!/usr/bin/env python3
from __future__ import annotations

import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_N = 500_000
MAX_B = 10**12


def factorize_int(value: int) -> dict[int, int]:
    factors: dict[int, int] = {}
    divisor = 2
    remaining = value
    while divisor * divisor <= remaining:
        if remaining % divisor == 0:
            exponent = 0
            while remaining % divisor == 0:
                remaining //= divisor
                exponent += 1
            factors[divisor] = exponent
        divisor = 3 if divisor == 2 else divisor + 2
    if remaining > 1:
        factors[remaining] = 1
    return factors


def oracle(text: str) -> str:
    tokens = text.split()
    card_count = int(tokens[0])
    first_row = int(tokens[1])
    last_row = int(tokens[2])
    cut_left = int(tokens[3])
    cut_right = int(tokens[4])

    inverse_map = [0] * (card_count + 1)
    for position in range(1, card_count + 1):
        target = int(tokens[4 + position])
        inverse_map[target] = position

    visited = bytearray(card_count + 1)
    seen_lengths: set[int] = set()
    left_visible = cut_left + 1
    right_visible = card_count - cut_right

    for start in range(left_visible, right_visible + 1):
        if visited[start]:
            continue
        cursor = start
        length = 0
        while not visited[cursor]:
            visited[cursor] = 1
            cursor = inverse_map[cursor]
            length += 1
        seen_lengths.add(length)

    max_shuffles = last_row - 1
    max_exponents: dict[int, int] = {}
    for length in seen_lengths:
        if length <= 1:
            continue
        for prime, exponent in factorize_int(length).items():
            if exponent > max_exponents.get(prime, 0):
                max_exponents[prime] = exponent

    exact_lcm = 1
    exceeds = False
    for prime, exponent in max_exponents.items():
        power = prime**exponent
        if exact_lcm > max_shuffles // power:
            exceeds = True
            break
        exact_lcm *= power

    if exceeds:
        answer = 1 if first_row == 1 else 0
    else:
        answer = (last_row - 1) // exact_lcm - (first_row - 2) // exact_lcm
    return f"{answer}\n"


def simulate_oracle(text: str) -> str:
    tokens = text.split()
    card_count = int(tokens[0])
    first_row = int(tokens[1])
    last_row = int(tokens[2])
    cut_left = int(tokens[3])
    cut_right = int(tokens[4])
    shuffle = [0] + [int(tokens[4 + idx]) for idx in range(1, card_count + 1)]
    initial = list(range(card_count + 1))
    current = list(initial)
    matches = 0
    left_visible = cut_left + 1
    right_visible = card_count - cut_right
    for row in range(1, last_row + 1):
        if row >= first_row:
            if all(current[pos] == initial[pos] for pos in range(left_visible, right_visible + 1)):
                matches += 1
        if row < last_row:
            current = [0] + [current[shuffle[pos]] for pos in range(1, card_count + 1)]
    return f"{matches}\n"


def format_case(first_row: int, last_row: int, cut_left: int, cut_right: int, perm: list[int]) -> str:
    card_count = len(perm)
    return f"{card_count} {first_row} {last_row} {cut_left} {cut_right}\n" + " ".join(map(str, perm))


def perm_from_cycles(cycles: list[list[int]]) -> list[int]:
    total = sum(len(cycle) for cycle in cycles)
    perm = [0] * total
    for cycle in cycles:
        size = len(cycle)
        for idx, value in enumerate(cycle):
            perm[value - 1] = cycle[(idx + 1) % size]
    return perm


def perm_from_lengths(lengths: list[int], total_n: int | None = None, rng: random.Random | None = None) -> list[int]:
    size = sum(lengths) if total_n is None else total_n
    if size < sum(lengths):
        raise ValueError("total_n smaller than sum of cycle lengths")
    nodes = list(range(1, size + 1))
    if rng is not None:
        rng.shuffle(nodes)
    cycles: list[list[int]] = []
    offset = 0
    for length in lengths:
        cycles.append(nodes[offset:offset + length])
        offset += length
    while offset < size:
        cycles.append([nodes[offset]])
        offset += 1
    return perm_from_cycles(cycles)


def make_single_random_cycle(size: int, seed: int) -> list[int]:
    rng = random.Random(seed)
    nodes = list(range(1, size + 1))
    rng.shuffle(nodes)
    return perm_from_cycles([nodes])


def make_random_block(rng: random.Random, per_seed: int) -> str:
    card_count = rng.randint(per_seed, per_seed + 600)
    mode = rng.randrange(5)
    if mode == 0:
        perm = list(range(1, card_count + 1))
        rng.shuffle(perm)
    elif mode == 1:
        lengths = []
        remaining = card_count
        while remaining > 0:
            step = min(remaining, rng.randint(1, 15))
            lengths.append(step)
            remaining -= step
        perm = perm_from_lengths(lengths, card_count, rng)
    elif mode == 2:
        lengths = []
        remaining = card_count
        choices = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12]
        while remaining > 0:
            pick = rng.choice(choices)
            step = pick if pick <= remaining else remaining
            lengths.append(step)
            remaining -= step
        perm = perm_from_lengths(lengths, card_count, rng)
    elif mode == 3:
        first_len = rng.randint(1, card_count)
        perm = perm_from_lengths([first_len, card_count - first_len] if first_len < card_count else [first_len], card_count, rng)
    else:
        perm = list(range(1, card_count + 1))
        swaps = rng.randint(1, card_count // 2)
        for _ in range(swaps):
            left_idx = rng.randrange(card_count)
            right_idx = rng.randrange(card_count)
            perm[left_idx], perm[right_idx] = perm[right_idx], perm[left_idx]

    cut_left = rng.randint(0, card_count - 1)
    cut_right = rng.randint(0, card_count - 1 - cut_left)
    if rng.random() < 0.3:
        cut_left = 0
        cut_right = 0

    b_mode = rng.randrange(4)
    if b_mode == 0:
        last_row = rng.randint(1, 100)
        first_row = rng.randint(1, last_row)
    elif b_mode == 1:
        last_row = rng.randint(10**6, 10**9)
        first_row = rng.randint(1, last_row)
    elif b_mode == 2:
        last_row = MAX_B
        first_row = 1 if rng.random() < 0.5 else rng.randint(2, MAX_B)
    else:
        last_row = rng.randint(1, MAX_B)
        first_row = last_row
    return format_case(first_row, last_row, cut_left, cut_right, perm)


def make_exhaustive() -> list[tuple[str, str]]:
    items: list[tuple[str, str]] = []
    items.append(("n1_c0_d0", format_case(1, 6, 0, 0, [1])))
    for perm in itertools.permutations([1, 2]):
        plist = list(perm)
        tag = "".join(map(str, plist))
        for cut_left, cut_right in ((0, 0), (1, 0), (0, 1)):
            items.append((f"n2_{tag}_c{cut_left}_d{cut_right}", format_case(1, 6, cut_left, cut_right, plist)))
    for perm in itertools.permutations([1, 2, 3]):
        plist = list(perm)
        tag = "".join(map(str, plist))
        items.append((f"n3_{tag}_full", format_case(1, 12, 0, 0, plist)))
    return items


def check_oracle_asserts() -> None:
    sample = "4 1 5 0 1\n1 3 4 2\n"
    assert oracle(sample) == "2\n"
    assert simulate_oracle(sample) == oracle(sample)
    case_b = format_case(2, 17, 1, 1, perm_from_lengths([3, 4, 2])) + "\n"
    assert oracle(case_b) == simulate_oracle(case_b)
    case_c = format_case(1, 25, 2, 2, perm_from_cycles([[1, 6], [2, 7], [3, 8], [4, 5]])) + "\n"
    assert oracle(case_c) == simulate_oracle(case_c)
    case_d = format_case(1, 1, 0, 0, [5, 1, 2, 3, 4]) + "\n"
    assert oracle(case_d) == "1\n"
    assert simulate_oracle(case_d) == "1\n"


def main() -> None:
    check_oracle_asserts()

    max_input_bytes = len(format_case(MAX_B - 1, MAX_B, 249_999, 250_000, list(range(1, MAX_N + 1)))) + 1
    max_output_bytes = len(f"{MAX_B}\n")

    suite = Suite(
        "IWGBST",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_input_bytes,
        max_output_bytes=max_output_bytes,
    )

    suite.sample("4 1 5 0 1\n1 3 4 2\n")

    suite.add("02_tiny", "n1_only", format_case(1, 1, 0, 0, [1]))
    suite.add("02_tiny", "n1_a2_b10", format_case(2, 10, 0, 0, [1]))
    suite.add("02_tiny", "n2_swap_full", format_case(1, 10, 0, 0, [2, 1]))
    suite.add("02_tiny", "n2_swap_left", format_case(1, 10, 1, 0, [2, 1]))
    suite.add("02_tiny", "n2_swap_right", format_case(1, 10, 0, 1, [2, 1]))

    suite.add("03_boundary", "a1_b1_non_id", format_case(1, 1, 0, 0, [2, 3, 4, 5, 1]))
    suite.add("03_boundary", "a_eq_b_hit", format_case(7, 7, 0, 0, perm_from_lengths([3, 3])))
    suite.add("03_boundary", "a_eq_b_miss", format_case(8, 8, 0, 0, perm_from_lengths([3, 3])))
    suite.add("03_boundary", "bmax_eq_hit_id", format_case(MAX_B, MAX_B, 0, 0, [1, 2, 3]))
    suite.add("03_boundary", "bmax_eq_hit_len3", format_case(MAX_B, MAX_B, 0, 0, [2, 3, 1]))
    suite.add("03_boundary", "bmax_eq_miss_len2", format_case(MAX_B, MAX_B, 0, 0, [2, 1, 3]))
    suite.add("03_boundary", "single_visible_left", format_case(1, 100, 9, 0, perm_from_lengths([5, 5])))
    suite.add("03_boundary", "single_visible_right", format_case(1, 100, 0, 9, perm_from_lengths([5, 5])))
    suite.add("03_boundary", "single_visible_mid", format_case(1, 100, 4, 5, perm_from_lengths([4, 6])))
    suite.add("03_boundary", "torn_off_huge_cycles", format_case(1, MAX_B, 5, 5, perm_from_cycles([[1, 2, 3, 4, 5, 12, 13, 14, 15, 16, 17], [6], [7], [8], [9], [10], [11]])))

    suite.add("04_structured", "identity_100", format_case(1, 1000, 0, 0, list(range(1, 101))))
    suite.add("04_structured", "reverse_100", format_case(1, 1000, 0, 0, list(range(100, 0, -1))))
    shift_pos = list(range(2, 101)) + [1]
    shift_neg = [100] + list(range(1, 100))
    suite.add("04_structured", "shift_plus1_100", format_case(1, 1000, 0, 0, shift_pos))
    suite.add("04_structured", "shift_minus1_100", format_case(1, 1000, 0, 0, shift_neg))
    suite.add("04_structured", "two_cycles_50_50", format_case(1, 1000, 0, 0, perm_from_lengths([50, 50])))
    suite.add("04_structured", "coprime_3_5_7_11", format_case(1, 10000, 0, 0, perm_from_lengths([3, 5, 7, 11])))
    alt_full = list(range(1, 101))
    for idx in range(2, 100, 4):
        alt_full[idx - 1], alt_full[idx + 1] = alt_full[idx + 1], alt_full[idx - 1]
    suite.add("04_structured", "alternating_fixed_swap", format_case(1, 1000, 0, 0, alt_full))

    primes_small = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71]
    suite.add("05_adversarial", "prime_cycles_overflow", format_case(1, MAX_B, 0, 0, perm_from_lengths(primes_small)))
    suite.add("05_adversarial", "prime_cycles_overflow_a2", format_case(2, MAX_B, 0, 0, perm_from_lengths(primes_small)))
    suite.add("05_adversarial", "random_huge_cycle_500k", format_case(1, MAX_B, 0, 0, make_single_random_cycle(MAX_N, 50001)))
    hidden_link_perm = perm_from_cycles([list(range(1, 200_000))])
    suite.add("05_adversarial", "visible_hits_torn_cycle", format_case(1, MAX_B, 0, 199_998, hidden_link_perm))
    rng_pairs = random.Random(50002)
    suite.add("05_adversarial", "all_pairs_500k", format_case(1, MAX_B, 0, 0, perm_from_lengths([2] * (MAX_N // 2), MAX_N, rng_pairs)))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "max_500k_identity", format_case(1, MAX_B, 0, 0, list(range(1, MAX_N + 1))))
    suite.add("08_max_input", "max_500k_reverse_wide_cuts", format_case(MAX_B - 1, MAX_B, 249_999, 250_000, list(range(MAX_N, 0, -1))))

    suite.add("09_max_output", "max_out_n1", format_case(1, MAX_B, 0, 0, [1]))
    rng_out = random.Random(90001)
    hidden_scrambled = list(range(1, 51))
    part = list(range(31, 51))
    rng_out.shuffle(part)
    hidden_scrambled[30:50] = part
    suite.add("09_max_output", "max_out_hidden_scrambled", format_case(1, MAX_B, 0, 20, hidden_scrambled))

    suite.add("10_format", "blank_lines_and_spaces", "  4   1   5   0   1  \n\n  1   3   4   2  \n", raw=True, expected="2\n")
    suite.add("10_format", "crlf_endings", "4 1 5 0 1\r\n1 3 4 2\r\n", raw=True, expected="2\n")
    suite.add("10_format", "multi_spaces", "4    1  5   0    1\n1    3    4    2\n", raw=True, expected="2\n")

    suite.add("11_state", "mirror_cycle_a", format_case(1, 500, 1, 1, perm_from_cycles([[1, 2, 3], [4, 5, 6, 7], [8, 9]])))
    suite.add("11_state", "mirror_cycle_b", format_case(1, 500, 1, 1, perm_from_cycles([[9, 4, 2], [1, 8, 5, 3], [6, 7]])))

    factors_b_minus_1 = [27, 7, 11, 13, 37, 101, 9901]
    suite.add("12_numeric", "lcm_b_minus_1_a1", format_case(1, MAX_B, 0, 0, perm_from_lengths(factors_b_minus_1)))
    suite.add("12_numeric", "lcm_b_minus_1_a2", format_case(2, MAX_B, 0, 0, perm_from_lengths(factors_b_minus_1)))
    suite.add("12_numeric", "lcm_b_minus_1_miss", format_case(2, MAX_B - 1, 0, 0, perm_from_lengths(factors_b_minus_1)))
    suite.add("12_numeric", "lcm_double_b_minus_1_a1", format_case(1, MAX_B, 0, 0, perm_from_lengths(factors_b_minus_1 + [2])))
    suite.add("12_numeric", "lcm_double_b_minus_1_a2", format_case(2, MAX_B, 0, 0, perm_from_lengths(factors_b_minus_1 + [2])))
    suite.add("12_numeric", "lcm_just_over_uint32", format_case(1, MAX_B, 0, 0, perm_from_lengths([65521, 65519])))
    suite.add("12_numeric", "lcm_two_large_primes", format_case(1, MAX_B, 0, 0, perm_from_lengths([249989, 250007])))
    suite.add("12_numeric", "lcm_huge_overflow_trap", format_case(1, MAX_B, 0, 0, perm_from_lengths([2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83])))

    suite.add("13_long_run", "long_500k_single_cycle_a2", format_case(2, MAX_B, 0, 0, make_single_random_cycle(MAX_N, 130001)))
    rng_many = random.Random(130002)
    divisors = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]
    many_lengths = []
    remaining = MAX_N
    idx = 0
    while remaining > 0:
        pick = divisors[idx % len(divisors)]
        step = pick if pick <= remaining else remaining
        many_lengths.append(step)
        remaining -= step
        idx += 1
    suite.add("13_long_run", "long_500k_many_cycles", format_case(1, MAX_B, 0, 0, perm_from_lengths(many_lengths, MAX_N, rng_many)))

    suite.add("14_extreme", "extreme_500k_a2_bmax_id", format_case(2, MAX_B, 0, 0, list(range(1, MAX_N + 1))))

    suite.add("15_envelope", "no_trailing_newline", "4 1 5 0 1\n1 3 4 2", raw=True, expected="2\n")
    suite.add("15_envelope", "leading_zeros", "00004 00001 00005 00000 00001\n001 003 004 002\n", raw=True, expected="2\n")
    suite.add("15_envelope", "tabs_crlf_trailing_spaces", "4\t1\t5\t0\t1  \r\n1\t3\t4\t2  ", raw=True, expected="2\n")
    suite.add("15_envelope", "leading_trailing_blanks", "\n\n4 1 5 0 1\n1 3 4 2\n\n\n", raw=True, expected="2\n")

    suite.skip(
        "16_recursion",
        "statement permutation cycles are strictly iterative linear walks with no tree, graph DFS, or recursive structure",
    )

    rng_mem = random.Random(170001)
    mem_perm = list(range(1, MAX_N + 1))
    rng_mem.shuffle(mem_perm)
    suite.add("17_memory", "max_alloc_500k_random_perm", format_case(1, MAX_B, 0, 0, mem_perm))

    suite.skip(
        "18_precision",
        "statement uses only exact integer counts, card indices, and row bounds with zero floating-point arithmetic",
    )
    suite.skip(
        "19_collision",
        "statement permutation maps dense indices 1..N directly in a flat array with no hashing or key lookup container",
    )

    suite.add("20_heuristic_trap", "visible_subset_leaves_cycle", format_case(1, 20, 2, 5, perm_from_cycles([[3, 6, 7, 8], [4, 9], [5, 10], [1], [2]])))
    suite.add("20_heuristic_trap", "lcm_not_product", format_case(1, 100, 0, 0, perm_from_lengths([6, 10])))
    suite.add("20_heuristic_trap", "row1_counts_when_lcm_gt_b", format_case(1, 5, 0, 0, perm_from_lengths([100])))

    report = suite.write()
    print(f"IWGBST generated: {report['case_count']} cases, {report['total_input_bytes']} B in, {report['total_output_bytes']} B out")


if __name__ == "__main__":
    main()
