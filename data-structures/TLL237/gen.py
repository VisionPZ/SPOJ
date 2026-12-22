#!/usr/bin/env python3
"""Generate the level-2 test suite for SPOJ TLL237 (Addicted)."""
import heapq
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_N = 100000
MAX_S = 100000


def parse_input(text):
    pos = 0
    length = len(text)
    while pos < length and not ("0" <= text[pos] <= "9"):
        pos += 1
    bank_count = 0
    while pos < length and "0" <= text[pos] <= "9":
        bank_count = bank_count * 10 + ord(text[pos]) - 48
        pos += 1
    moves = [ch for ch in text[pos:] if ch == "1" or ch == "2"]
    return bank_count, moves


def oracle(text):
    bank_count, moves = parse_input(text)
    heap = [(0, idx) for idx in range(bank_count)]
    heapq.heapify(heap)
    for ch in moves:
        if ch == "1":
            val, idx = heap[0]
            heapq.heapreplace(heap, (val + 1, idx))
        else:
            first = heapq.heappop(heap)
            val, idx = heap[0]
            heapq.heapreplace(heap, (val + 1, idx))
            heapq.heappush(heap, first)
    smallest = heapq.heappop(heap)[0]
    second = heap[0][0]
    return f"{smallest} {second}\n"


def format_case(bank_count, seq_str):
    return f"{bank_count}\n{seq_str}\n"


def make_random_case(rng, idx):
    mode = idx % 8
    if mode == 0:
        bank_count = rng.randint(2, 12)
        seq_len = rng.randint(bank_count, 40)
        p1 = rng.choice([0.1, 0.25, 0.5, 0.75, 0.9])
    elif mode == 1:
        bank_count = rng.randint(2, 200)
        seq_len = rng.randint(bank_count, 2000)
        p1 = rng.random()
    elif mode == 2:
        bank_count = rng.randint(2, 5000)
        seq_len = rng.randint(bank_count, 20000)
        p1 = rng.choice([0.02, 0.05, 0.2, 0.5, 0.8, 0.95, 0.98])
    elif mode == 3:
        bank_count = rng.randint(2, 50)
        seq_len = rng.randint(50000, MAX_S)
        p1 = rng.choice([0.05, 0.3, 0.5, 0.7, 0.95])
    elif mode == 4:
        bank_count = rng.randint(1000, MAX_N)
        seq_len = rng.randint(bank_count, MAX_S)
        p1 = rng.random()
    elif mode == 5:
        bank_count = rng.randint(50000, MAX_N)
        seq_len = MAX_S
        p1 = rng.choice([0.1, 0.5, 0.9])
    elif mode == 6:
        bank_count = rng.randint(2, MAX_N)
        seq_len = bank_count
        p1 = rng.choice([0.0, 0.25, 0.5, 0.75, 1.0])
    else:
        bank_count = rng.randint(10, 500)
        seq_len = MAX_S
        p1 = rng.uniform(0.01, 0.99)
    chars = ["1" if rng.random() < p1 else "2" for _ in range(seq_len)]
    return format_case(bank_count, "".join(chars))


def build_suite():
    suite = Suite(
        "TLL237",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=100008,
        max_output_bytes=12,
    )
    suite.sample("3\n111112\n")

    suite.add("02_tiny", "n2_11", format_case(2, "11"))
    suite.add("02_tiny", "n2_12", format_case(2, "12"))
    suite.add("02_tiny", "n2_21", format_case(2, "21"))
    suite.add("02_tiny", "n2_22", format_case(2, "22"))
    suite.add("02_tiny", "n3_111", format_case(3, "111"))
    suite.add("02_tiny", "n3_222", format_case(3, "222"))
    suite.add("02_tiny", "n3_121", format_case(3, "121"))
    suite.add("02_tiny", "n3_212", format_case(3, "212"))

    suite.add("03_boundary", "n2_all1_max", format_case(2, "1" * MAX_S))
    suite.add("03_boundary", "n2_all2_max", format_case(2, "2" * MAX_S))
    suite.add("03_boundary", "nmax_all1_max", format_case(MAX_N, "1" * MAX_S))
    suite.add("03_boundary", "nmax_all2_max", format_case(MAX_N, "2" * MAX_S))
    suite.add("03_boundary", "nmax_m1_all1", format_case(MAX_N - 1, "1" * (MAX_S - 1)))
    suite.add("03_boundary", "nmax_m1_all2", format_case(MAX_N - 1, "2" * MAX_S))
    suite.add("03_boundary", "nhalf_all1_max", format_case(MAX_N // 2, "1" * MAX_S))
    suite.add("03_boundary", "nhalf_all2_max", format_case(MAX_N // 2, "2" * MAX_S))

    suite.add("04_structured", "alt12_n3", format_case(3, "12" * (MAX_S // 2)))
    suite.add("04_structured", "alt21_n4", format_case(4, "21" * (MAX_S // 2)))
    suite.add("04_structured", "ones_then_twos", format_case(5, "1" * 50000 + "2" * 50000))
    suite.add("04_structured", "twos_then_ones", format_case(5, "2" * 50000 + "1" * 50000))
    suite.add("04_structured", "block_100", format_case(100, ("1" * 100 + "2" * 100) * 500))
    suite.add("04_structured", "n_eq_s_1000", format_case(1000, "12" * 500))
    suite.add("04_structured", "ramp_runs", format_case(10, "".join(("1" if k % 2 == 0 else "2") * k for k in range(1, 447))[:MAX_S]))

    suite.add("05_adversarial", "n2_gap_then_1", format_case(2, "2" * (MAX_S - 1) + "1"))
    suite.add("05_adversarial", "n3_tie_flip", format_case(3, "12" * 49999 + "11"))
    suite.add("05_adversarial", "n4_staircase", format_case(4, "2" * 30000 + "1" * 30000 + "2" * 40000))
    suite.add("05_adversarial", "nmax_one_short", format_case(MAX_N, "2" * 99998 + "12"))
    suite.add("05_adversarial", "n2_alt_end_1", format_case(2, "12" * 49999 + "1"))
    suite.add("05_adversarial", "n3_two_gap_catchup", format_case(3, "2" * 40000 + "1" * 60000))

    seed_counter = [0]

    def make_block(rng, _per_seed):
        idx = seed_counter[0]
        seed_counter[0] += 1
        return make_random_case(rng, idx)

    suite.random_cases(make_block, seeds=32, per_seed=1)

    def make_exhaustive():
        for seq_len in (5,):
            for mask in range(1 << seq_len):
                bits = "".join("1" if (mask >> k) & 1 else "2" for k in range(seq_len))
                yield f"n3_l{seq_len}_{bits}", format_case(3, bits)

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "nmax_alt", format_case(MAX_N, "12" * (MAX_S // 2)))
    suite.add("08_max_input", "nmax_mostly2", format_case(MAX_N, "2" * 99990 + "1" * 10))

    suite.add("09_max_output", "n2_50000_50000", format_case(2, "12" * (MAX_S // 2)))
    suite.add("09_max_output", "n2_49999_50001", format_case(2, "1" * 99998 + "22"))

    suite.add("10_format", "leading_spaces", "   3\n   111112   \n")
    suite.add("10_format", "blank_lines", "\n\n3\n\n\n111112\n\n")
    suite.add("10_format", "split_lines", "3\n111\n112\n")
    suite.add("10_format", "spaced_digits", "4\n1 2 1 2 1 2\n")

    suite.skip(
        "11_state",
        "The statement specifies a single data set per run, so no state can leak across cases inside one execution.",
    )

    suite.add("12_numeric", "out_1_99999", format_case(2, "2" * 99998 + "12"))
    suite.add("12_numeric", "out_0_99999", format_case(2, "2" * 99999))
    suite.add("12_numeric", "out_1_1_nmax_m1", format_case(MAX_N - 1, "1" * MAX_S))
    suite.add("12_numeric", "out_49999_50000", format_case(2, "1" * 99999))

    suite.add("13_long_run", "n2_half_switch", format_case(2, "1" * 50000 + "2" * 50000))
    suite.add("13_long_run", "n10_all2", format_case(10, "2" * MAX_S))
    suite.add("13_long_run", "n100000_quarter", format_case(MAX_N, "1" * 25000 + "2" * 75000))

    suite.add("14_extreme", "nmax_smax_1122", format_case(MAX_N, "1122" * (MAX_S // 4)))
    suite.add("14_extreme", "nmax_smax_2_then_1", format_case(MAX_N, "2" * (MAX_S - 1) + "1"))

    suite.add("15_envelope", "crlf", "3\r\n111112\r\n", expected="1 2\n", raw=True)
    suite.add("15_envelope", "no_eof_newline", "3\n111112", expected="1 2\n", raw=True)
    suite.add("15_envelope", "leading_zeros", "00003\n111112\n")
    suite.add("15_envelope", "tabs_spaces", "\t3 \t\n\t111112 \t\n")
    suite.add("15_envelope", "crlf_trailing_spaces", "3   \r\n111112   \r\n", expected="1 2\n", raw=True)

    suite.skip(
        "16_recursion",
        "The algorithm is a flat single-pass loop over s with no graph, tree, or recursive calls.",
    )

    suite.add("17_memory", "nmax_smax_2_50k_1_50k", format_case(MAX_N, "2" * 50000 + "1" * 50000))
    suite.add("17_memory", "n2_max_index_100k", format_case(2, "2" * (MAX_S - 3) + "112"))

    suite.skip(
        "18_precision",
        "All piggy bank values and counts are exact integers at most 100000 with no floating-point or modular arithmetic.",
    )
    suite.skip(
        "19_collision",
        "Counts live in a directly indexed array of size at most size(s) + 2 with no hashing or key collisions.",
    )

    suite.add("20_heuristic_trap", "n2_all2_five", format_case(2, "22222"))
    suite.add("20_heuristic_trap", "n3_all2_six", format_case(3, "222222"))
    suite.add("20_heuristic_trap", "n4_one_then_fivetwos", format_case(4, "122222"))
    suite.add("20_heuristic_trap", "n5_two_ones_many_twos", format_case(5, "112222222"))

    suite.write()


if __name__ == "__main__":
    build_suite()
