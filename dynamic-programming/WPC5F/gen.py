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

MOD = 1000000009
MAX_N = 700
MAX_INPUT_BYTES = len("700 699\n") + len(" ".join(str(x) for x in range(2, MAX_N + 1))) + 1
MAX_OUTPUT_BYTES = len("1000000008\n")

SAMPLE_INPUT = """3 1
2
"""

FACT = [1] * (MAX_N + 1)
for idx in range(1, MAX_N + 1):
    FACT[idx] = (FACT[idx - 1] * idx) % MOD
INV_FACT = [1] * (MAX_N + 1)
INV_FACT[MAX_N] = pow(FACT[MAX_N], MOD - 2, MOD)
for idx in range(MAX_N, 0, -1):
    INV_FACT[idx - 1] = (INV_FACT[idx] * idx) % MOD


def count_inclusion_exclusion(participant_count: int, descents: list[int]) -> int:
    cuts = [0] + sorted(pos - 1 for pos in set(descents) if 2 <= pos <= participant_count) + [participant_count]
    cut_count = len(cuts) - 1
    signed_sum = [0] * (cut_count + 1)
    signed_sum[0] = 1
    for right in range(1, cut_count + 1):
        acc = 0
        end_cut = cuts[right]
        for left in range(right):
            term = (signed_sum[left] * INV_FACT[end_cut - cuts[left]]) % MOD
            if (right - 1 - left) & 1:
                acc = (acc - term) % MOD
            else:
                acc = (acc + term) % MOD
        signed_sum[right] = acc
    return (FACT[participant_count] * signed_sum[cut_count]) % MOD


def count_brute_force(participant_count: int, descents: list[int]) -> int:
    descent_set = set(descents)
    total = 0
    for perm in itertools.permutations(range(1, participant_count + 1)):
        valid = True
        for pos in range(2, participant_count + 1):
            if (perm[pos - 1] < perm[pos - 2]) != (pos in descent_set):
                valid = False
                break
        if valid:
            total += 1
    return total


def self_check_oracle() -> None:
    assert count_inclusion_exclusion(3, [2]) == 2
    assert count_inclusion_exclusion(1, []) == 1
    euler_numbers = [1, 1, 2, 5, 16, 61, 272, 1385]
    for size in range(1, 9):
        alt_descents = list(range(2, size + 1, 2))
        assert count_inclusion_exclusion(size, alt_descents) == euler_numbers[size - 1]
    for size in range(1, 7):
        positions = list(range(2, size + 1))
        for mask in range(1 << len(positions)):
            subset = [positions[bit] for bit in range(len(positions)) if (mask >> bit) & 1]
            assert count_inclusion_exclusion(size, subset) == count_brute_force(size, subset)


def oracle(text: str) -> str:
    tokens = text.split()
    participant_count = int(tokens[0])
    descent_count = int(tokens[1])
    descents = [int(tok) for tok in tokens[2 : 2 + descent_count]]
    assert len(descents) == descent_count
    answer = count_inclusion_exclusion(participant_count, descents)
    return f"{answer}\n"


def format_case(participant_count: int, descents: list[int]) -> str:
    if not descents:
        return f"{participant_count} 0\n"
    return f"{participant_count} {len(descents)}\n" + " ".join(str(pos) for pos in descents) + "\n"


def build_suite() -> None:
    self_check_oracle()
    suite = Suite(
        "WPC5F",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.add("01_sample", "sample", SAMPLE_INPUT)

    suite.add("02_tiny", "n1_k0", format_case(1, []))
    suite.add("02_tiny", "n2_k0", format_case(2, []))
    suite.add("02_tiny", "n2_k1", format_case(2, [2]))
    suite.add("02_tiny", "n3_k0", format_case(3, []))
    suite.add("02_tiny", "n3_k1_pos3", format_case(3, [3]))
    suite.add("02_tiny", "n3_k2", format_case(3, [2, 3]))

    suite.add("03_boundary", "n700_k0", format_case(700, []))
    suite.add("03_boundary", "n700_k699", format_case(700, list(range(2, 701))))
    suite.add("03_boundary", "n700_k1_min_idx", format_case(700, [2]))
    suite.add("03_boundary", "n700_k1_max_idx", format_case(700, [700]))
    suite.add("03_boundary", "n700_k698_skip_first", format_case(700, list(range(3, 701))))
    suite.add("03_boundary", "n700_k698_skip_last", format_case(700, list(range(2, 700))))

    suite.add("04_structured", "alt_even_700", format_case(700, list(range(2, 701, 2))))
    suite.add("04_structured", "alt_odd_700", format_case(700, list(range(3, 701, 2))))
    suite.add("04_structured", "block_first_half_700", format_case(700, list(range(2, 351))))
    suite.add("04_structured", "block_second_half_700", format_case(700, list(range(351, 701))))
    suite.add("04_structured", "reverse_order_700", format_case(700, list(range(700, 1, -1))))
    suite.add("04_structured", "every_third_700", format_case(700, list(range(3, 701, 3))))
    suite.add("04_structured", "two_runs_700", format_case(700, [351]))
    block10 = [pos for pos in range(2, 701) if ((pos - 2) // 10) % 2 == 0]
    suite.add("04_structured", "blocks_of_10_700", format_case(700, block10))

    shuffled_rng = random.Random(20261222)
    shuffled_all = list(range(2, 701))
    shuffled_rng.shuffle(shuffled_all)
    suite.add("05_adversarial", "unsorted_shuffled_699", format_case(700, shuffled_all))
    suite.add("05_adversarial", "zigzag_699", format_case(699, list(range(2, 700, 2))))
    suite.add("05_adversarial", "zigzag_698", format_case(698, list(range(2, 699, 2))))
    suite.add("05_adversarial", "middle_peak_700", format_case(700, list(range(352, 701))))
    fibs = []
    fib_a, fib_b = 2, 3
    while fib_a <= 700:
        fibs.append(fib_a)
        fib_a, fib_b = fib_b, fib_a + fib_b
    suite.add("05_adversarial", "fib_descents_700", format_case(700, fibs))

    for seed in range(36):
        rng = random.Random(10000 + seed)
        if seed < 6:
            participant_count = rng.randint(4, 25)
        elif seed < 12:
            participant_count = rng.randint(26, 120)
        elif seed < 24:
            participant_count = rng.randint(121, 699)
        else:
            participant_count = 700
        mode = seed % 4
        if mode == 0:
            descent_count = rng.randint(0, participant_count - 1)
        elif mode == 1:
            descent_count = rng.randint(0, max(1, (participant_count - 1) // 5))
        elif mode == 2:
            descent_count = rng.randint(max(0, (participant_count - 1) * 4 // 5), participant_count - 1)
        else:
            descent_count = (participant_count - 1) // 2
        descents = rng.sample(range(2, participant_count + 1), descent_count)
        suite.add("06_random", f"seed_{seed:02d}", format_case(participant_count, descents), seed=str(seed))

    for mask in range(8):
        descents = [pos for bit, pos in enumerate((2, 3, 4)) if (mask >> bit) & 1]
        suite.add("07_exhaustive", f"n4_mask_{mask:02d}", format_case(4, descents))

    max_in_descents = list(range(2, 701))
    max_in_descents = max_in_descents[100:] + max_in_descents[:100]
    suite.add("08_max_input", "rotated_700_699", format_case(700, max_in_descents))

    max_out_case = format_case(700, [pos for pos in range(2, 701) if pos % 2 == 0 or pos % 11 == 0])
    if len(oracle(max_out_case)) < 10:
        for trial in range(1, 500):
            cand = format_case(700, list(range(2, 701, 2)) + ([trial] if trial % 2 == 1 and trial >= 3 else []))
            if len(oracle(cand)) >= 10:
                max_out_case = cand
                break
    suite.add("09_max_output", "nine_digit_mod", max_out_case)

    suite.add("10_format", "k0_no_second_line", "5 0\n", raw=True)
    suite.add("10_format", "k0_blank_second_line", "5 0\n\n", raw=True)
    suite.add("10_format", "extra_spaces_blank_lines", "   7   3   \n\n  2    5    7  \n", raw=True)

    alt_blocks = [pos for pos in range(2, 701) if ((pos - 2) // 7) % 2 == 1]
    suite.add("11_state", "blocks_of_7_700", format_case(700, alt_blocks))
    suite.add("11_state", "stride_7_700", format_case(700, list(range(2, 701, 7))))

    suite.add("12_numeric", "euler_n15", format_case(15, list(range(2, 16, 2))))
    suite.add("12_numeric", "euler_n16", format_case(16, list(range(2, 17, 2))))
    suite.add("12_numeric", "euler_n20", format_case(20, list(range(2, 21, 2))))
    suite.add("12_numeric", "euler_n50", format_case(50, list(range(2, 51, 2))))
    suite.add("12_numeric", "euler_n300", format_case(300, list(range(2, 301, 2))))

    stride3_perm = [pos for rem in range(3) for pos in range(2 + rem, 701, 3)]
    suite.add("13_long_run", "stride3_700_699", format_case(700, stride3_perm))
    suite.add("13_long_run", "alt_even_697", format_case(697, list(range(2, 698, 2))))

    even_desc = list(range(700, 1, -2))
    odd_desc = list(range(699, 2, -2))
    suite.add("14_extreme", "evens_then_odds_700_699", format_case(700, even_desc + odd_desc))

    suite.add("15_envelope", "no_trailing_newline", "3 1\n2", raw=True)
    suite.add("15_envelope", "leading_zeros", "0004 0002\n002 004\n", raw=True)
    suite.add("15_envelope", "tabs_and_crlf", "5\t2\r\n2\t4\r\n", raw=True)
    suite.add("15_envelope", "trailing_spaces_crlf_no_eof_nl", "6 3   \r\n   \r\n2   4\t6   ", raw=True)
    suite.add("15_envelope", "one_token_per_line", "5\n3\n2\n4\n5\n", raw=True)
    suite.add("15_envelope", "n700_k0_no_eof_nl", "700 0", raw=True)

    suite.skip(
        "16_recursion",
        "The problem counts permutations with an iterative rank DP over n <= 700 and has no recursive graph or tree input.",
    )

    prime_descents = []
    for candidate in range(2, 701):
        is_prime = True
        divisor = 2
        while divisor * divisor <= candidate:
            if candidate % divisor == 0:
                is_prime = False
                break
            divisor += 1
        if is_prime:
            prime_descents.append(candidate)
    suite.add("17_memory", "prime_descents_700", format_case(700, prime_descents))

    suite.skip(
        "18_precision",
        "The problem uses exact integer arithmetic modulo 1000000009 with no floating-point values, division, or rounding.",
    )
    suite.skip(
        "19_collision",
        "The problem indexes a fixed boolean array of size 701 directly by position and uses no hash table or key-based map.",
    )
    suite.skip(
        "20_heuristic_trap",
        "The problem computes an exact permutation count modulo 1000000009 with no greedy choice, heuristic, or optimization objective.",
    )

    suite.write()


if __name__ == "__main__":
    build_suite()
