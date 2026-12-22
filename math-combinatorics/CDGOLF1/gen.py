#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_CASES = 1024
MAX_LENGTH = 512
MAX_INPUT_BYTES = 5 + MAX_CASES * (4 + MAX_LENGTH + 1)
MAX_OUTPUT_BYTES = MAX_CASES * len("Alice 255\n")


def direct_hamming(bits):
    length = len(bits)
    alice_best = length
    bob_best = length
    for split in range(length + 1):
        alice_target = ("1" * split) + ("0" * (length - split))
        bob_target = ("0" * split) + ("1" * (length - split))
        alice_cost = sum(1 for left, right in zip(bits, alice_target) if left != right)
        bob_cost = sum(1 for left, right in zip(bits, bob_target) if left != right)
        if alice_cost < alice_best:
            alice_best = alice_cost
        if bob_cost < bob_best:
            bob_best = bob_cost
    return alice_best, bob_best


def solve_bits(bits):
    length = len(bits)
    if length == 0:
        return "Draw"
    value = int(bits, 2)
    full_mask = (1 << length) - 1
    alice_best = length
    bob_best = length
    alice_target = 0
    for split in range(length + 1):
        bob_target = full_mask ^ alice_target
        alice_cost = bin(value ^ alice_target).count("1")
        bob_cost = bin(value ^ bob_target).count("1")
        if alice_cost < alice_best:
            alice_best = alice_cost
        if bob_cost < bob_best:
            bob_best = bob_cost
        alice_target = (alice_target >> 1) | (1 << (length - 1))
    if alice_best < bob_best:
        return f"Alice {alice_best}"
    if bob_best < alice_best:
        return f"Bob {bob_best}"
    return "Draw"


def oracle(text):
    cursor = 0
    total = len(text)

    def next_int():
        nonlocal cursor
        while cursor < total and text[cursor] <= " ":
            cursor += 1
        if cursor >= total:
            return None
        start = cursor
        while cursor < total and "0" <= text[cursor] <= "9":
            cursor += 1
        return int(text[start:cursor])

    def next_bits(count):
        nonlocal cursor
        chars = []
        while len(chars) < count:
            while cursor < total and text[cursor] <= " ":
                cursor += 1
            chars.append(text[cursor])
            cursor += 1
        return "".join(chars)

    case_count = next_int()
    lines = []
    for _ in range(case_count):
        length = next_int()
        bits = next_bits(length) if length > 0 else ""
        lines.append(solve_bits(bits))
    return "\n".join(lines) + "\n"


def format_cases(items):
    parts = [str(len(items))]
    for bits in items:
        parts.append(str(len(bits)))
        parts.append(bits)
    return "\n".join(parts) + "\n"


def self_check():
    assert solve_bits("11100") == "Alice 0"
    assert solve_bits("0001111") == "Bob 0"
    assert solve_bits("011010010") == "Alice 3"
    assert solve_bits("") == "Draw"
    assert solve_bits("0110") == "Draw"
    for sample in ("0", "1", "01", "10", "0101", "1010", "01100", "00110110"):
        alice_best, bob_best = direct_hamming(sample)
        expected = f"Alice {alice_best}" if alice_best < bob_best else (
            f"Bob {bob_best}" if bob_best < alice_best else "Draw"
        )
        assert solve_bits(sample) == expected


def make_random_block(rng, per_seed):
    items = []
    biases = (0.0, 0.1, 0.25, 0.5, 0.75, 0.9, 1.0)
    for index in range(per_seed):
        if index < 8:
            length = index
        elif index < 24:
            length = rng.randint(1, 32)
        elif index < 40:
            length = rng.randint(MAX_LENGTH - 16, MAX_LENGTH)
        else:
            length = rng.randint(0, MAX_LENGTH)
        prob = biases[index % len(biases)]
        if prob == 0.0:
            bits = "0" * length
        elif prob == 1.0:
            bits = "1" * length
        else:
            bits = "".join("1" if rng.random() < prob else "0" for _ in range(length))
        items.append(bits)
    return format_cases(items)


def make_exhaustive():
    items = []
    for length in range(9):
        for mask in range(1 << length):
            items.append(format(mask, f"0{length}b") if length > 0 else "")
    return [("len0_to_8", format_cases(items))]


def make_pattern_with_outcome(length, rng):
    return "".join(rng.choice("01") for _ in range(length))


def build_suite():
    self_check()
    suite = Suite(
        "CDGOLF1",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("3\n5\n11100\n7\n0001111\n9\n011010010\n")

    suite.add("02_tiny", "empty_line", "1\n0\n\n")
    suite.add("02_tiny", "empty_packed", "3\n0\n0\n0\n")
    suite.add("02_tiny", "single_zero", format_cases(["0"]))
    suite.add("02_tiny", "single_one", format_cases(["1"]))
    suite.add("02_tiny", "len2_all", format_cases(["00", "01", "10", "11"]))

    suite.add("03_boundary", "min_t_max_n", format_cases(["10" * 256]))
    suite.add("03_boundary", "min_t_min_n", "1\n0\n")
    suite.add("03_boundary", "max_n_odd", format_cases(["01" * 255 + "0", "10" * 255 + "1"]))
    suite.add("03_boundary", "max_n_uniform", format_cases(["0" * 512, "1" * 512]))
    suite.add("03_boundary", "max_t_tiny", format_cases(["", "0", "1", "01"] * 256))

    suite.add("04_structured", "all_zeros", format_cases(["0" * length for length in range(1, 21)]))
    suite.add("04_structured", "all_ones", format_cases(["1" * length for length in range(1, 21)]))
    suite.add("04_structured", "alice_sorted", format_cases(["1" * ones + "0" * (16 - ones) for ones in range(17)]))
    suite.add("04_structured", "bob_sorted", format_cases(["0" * zeros + "1" * (16 - zeros) for zeros in range(17)]))
    suite.add("04_structured", "alternating", format_cases(["01" * k for k in range(1, 21)] + ["10" * k for k in range(1, 21)]))
    suite.add("04_structured", "blocks", format_cases([("0011" * k) for k in range(1, 13)] + [("1100" * k) for k in range(1, 13)]))
    suite.add("04_structured", "palindromes", format_cases(["0110", "1001", "001100", "110011", "01010", "10101", "0" + "1" * 255 + "0", "1" + "0" * 255 + "1"]))

    suite.add("05_adversarial", "nonzero_draws", format_cases(["0110", "1001", "0011100", "1100011", "0" + "1" * 255 + "0" * 255 + "1", "1" + "0" * 255 + "1" * 255 + "0"]))
    suite.add("05_adversarial", "diff_by_one", format_cases(["10" * 256, "01" * 256, "1100" * 128, "0011" * 128]))
    suite.add("05_adversarial", "edge_splits", format_cases(["0" * 511 + "1", "1" + "0" * 511, "1" * 511 + "0", "0" + "1" * 511]))
    suite.add("05_adversarial", "single_outlier", format_cases(["0" * 200 + "1" + "0" * 311, "1" * 200 + "0" + "1" * 311, "0" * 10 + "1" + "0" * 501, "1" * 10 + "0" + "1" * 501]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(make_exhaustive)

    rng_max = random.Random(20261222)
    suite.add("08_max_input", "full_529kb", format_cases([make_pattern_with_outcome(MAX_LENGTH, rng_max) for _ in range(MAX_CASES)]))

    suite.add("09_max_output", "all_alice_255", format_cases(["10" * 256 for _ in range(MAX_CASES)]))

    suite.add("10_format", "blank_lines", "\n3\n\n5\n\n11100\n\n7\n0001111\n\n9\n011010010\n\n")
    suite.add("10_format", "extra_spaces", "  3  \n  5 \n   11100  \n 7\n0001111   \n  9  \n  011010010\n")
    suite.add("10_format", "spaced_bits", "3\n5\n1 1 1 0 0\n7\n0 0 0 1 1 1 1\n9\n0 1 1 0 1 0 0 1 0\n")
    suite.add("10_format", "empty_mixed", "5\n0\n\n4\n0110\n0\n5\n11100\n0\n\n")

    suite.add("11_state", "mixed_reset", format_cases(["11100", "0001111", "10" * 256, "01" * 256, "0" * 512, "1" * 512, "", "0110", "011010010"] * 100))
    suite.add("11_state", "shrinking_lengths", format_cases([("10" * 256)[:length] for length in range(512, -1, -1)]))

    suite.add("12_numeric", "max_moves_sweep", format_cases([("10" * k) + ("0" * (512 - 2 * k)) for k in range(1, 257)]))
    suite.add("12_numeric", "bob_moves_sweep", format_cases([("01" * k) + ("1" * (512 - 2 * k)) for k in range(1, 257)]))

    rng_long = random.Random(99887766)
    suite.add("13_long_run", "max_random_walk", format_cases([make_pattern_with_outcome(MAX_LENGTH, rng_long) for _ in range(MAX_CASES)]))
    suite.add("13_long_run", "all_bob_255", format_cases(["01" * 256 for _ in range(MAX_CASES)]))

    extreme_cases = ["10" * 256 for _ in range(MAX_CASES - 1)] + ["01" * 256]
    suite.add("14_extreme", "combined_max", format_cases(extreme_cases))

    raw_no_nl = "3\n5\n11100\n7\n0001111\n9\n011010010"
    suite.add("15_envelope", "no_trailing_nl", raw_no_nl, expected="Alice 0\nBob 0\nAlice 3\n", raw=True)
    raw_crlf = "0004\r\n\t005\r\n11100 \r\n\r\n000\r\n007\t\r\n0 0 0 1 1 1 1\r\n00009\r\n011010010"
    suite.add("15_envelope", "crlf_tabs_zeros", raw_crlf, expected="Alice 0\nDraw\nBob 0\nAlice 3\n", raw=True)
    raw_leading_zeros = "0002\n0000\n0004\n0110\n"
    suite.add("15_envelope", "leading_zeros", raw_leading_zeros, expected="Draw\nDraw\n", raw=True)

    suite.skip("16_recursion", "iterative single-pass scan over binary arrays uses zero recursion and constant stack depth")
    suite.skip("17_memory", "maximum array length is 512 and full input fits in 530 KB versus a 1536 MB memory limit")
    suite.skip("18_precision", "all counts and move totals are exact non-negative integers with zero floating-point operations")
    suite.skip("19_collision", "single sequential counter scan uses no hash table, dictionary, or associative key container")

    suite.add("20_heuristic_trap", "majority_and_endpoints", format_cases(["01100", "10011", "01100100", "10011011", "001110000", "110001111", "101010", "010101"]))
    suite.add("20_heuristic_trap", "interior_optimum", format_cases(["1" * 17 + "0" + "1" + "0" * 493, "0" * 17 + "1" + "0" + "1" * 493, "1" * 400 + "0" * 20 + "1" * 20 + "0" * 72]))

    suite.write()


if __name__ == "__main__":
    build_suite()
