#!/usr/bin/env python3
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

MAX_VALUE = 1_000_000
MAX_N = 100_000
MAX_T = 50
MAX_INPUT_BYTES = len("50\n") + MAX_T * (len("100000\n") + MAX_N * 8)
MAX_OUTPUT_BYTES = MAX_T * 7


def brute_count(values):
    seen = set()
    length = len(values)
    for left_index in range(length):
        running_or = 0
        for right_index in range(left_index, length):
            running_or |= values[right_index]
            seen.add(running_or)
    return len(seen)


def oracle_count(values):
    last_pos = [-1] * 20
    pos_mask = {}
    seen = set()
    has_zero = False
    prev_value = -1
    for index, value in enumerate(values):
        if value == 0:
            has_zero = True
            continue
        if value == prev_value:
            continue
        prev_value = value
        pending = value
        while pending:
            lowest_bit = pending & -pending
            bit_index = lowest_bit.bit_length() - 1
            old_pos = last_pos[bit_index]
            if old_pos >= 0:
                updated_mask = pos_mask[old_pos] ^ lowest_bit
                if updated_mask:
                    pos_mask[old_pos] = updated_mask
                else:
                    del pos_mask[old_pos]
            last_pos[bit_index] = index
            pending ^= lowest_bit
        pos_mask[index] = value
        running_or = 0
        for pos in sorted(pos_mask, reverse=True):
            running_or |= pos_mask[pos]
            seen.add(running_or)
    return len(seen) + (1 if has_zero else 0)


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    cursor = 1
    answers = []
    for _ in range(case_count):
        element_count = int(tokens[cursor])
        cursor += 1
        values = [int(tokens[cursor + offset]) for offset in range(element_count)]
        cursor += element_count
        answers.append(str(oracle_count(values)))
    return "\n".join(answers) + "\n"


def format_cases(cases, sep="\n"):
    lines = [str(len(cases))]
    for values in cases:
        lines.append(str(len(values)))
        lines.append(" ".join(str(v) for v in values))
    return sep.join(lines) + "\n"


def make_perm_case(rng, length):
    bits = [1 << bit for bit in range(20)]
    values = []
    while len(values) < length:
        rng.shuffle(bits)
        values.extend(bits)
    return values[:length]


def make_sparse_case(rng, length, max_bits=2):
    values = []
    for _ in range(length):
        count = rng.randint(1, max_bits)
        mask = 0
        for bit in rng.sample(range(20), count):
            mask |= 1 << bit
        if mask > MAX_VALUE:
            mask ^= 1 << 19
        values.append(mask)
    return values


def make_random_block(rng, per_seed):
    cases = []
    total_elements = 0
    while len(cases) < MAX_T and total_elements < per_seed:
        mode = rng.randrange(4)
        length = rng.randint(1, min(40, max(1, per_seed - total_elements)))
        if mode == 0:
            values = [rng.randint(0, MAX_VALUE) for _ in range(length)]
        elif mode == 1:
            values = [rng.randint(0, 31) for _ in range(length)]
        elif mode == 2:
            values = make_sparse_case(rng, length, max_bits=3)
        else:
            values = [0 if rng.random() < 0.35 else (1 << rng.randrange(20)) for _ in range(length)]
        cases.append(values)
        total_elements += length
    return format_cases(cases)


def make_exhaustive():
    groups = []
    all_len1 = [[v] for v in range(6)]
    groups.append(("len1", format_cases(all_len1)))
    all_len2 = [list(seq) for seq in itertools.product(range(4), repeat=2)]
    groups.append(("len2", format_cases(all_len2)))
    all_len3_bin = [list(seq) for seq in itertools.product((0, 1, 2), repeat=3)]
    groups.append(("len3_ternary", format_cases(all_len3_bin)))
    all_len4_bits = [list(seq) for seq in itertools.product((0, 1), repeat=4)]
    groups.append(("len4_binary", format_cases(all_len4_bits)))
    all_len5_bits = [list(seq) for seq in itertools.product((0, 1), repeat=5)]
    groups.append(("len5_binary", format_cases(all_len5_bits)))
    return groups


def verify_oracle():
    assert oracle_count([1, 2, 0]) == 4
    assert oracle_count([0, 1, 2, 0, 4]) == 7
    assert oracle_count([0]) == 1
    assert oracle_count([MAX_VALUE, MAX_VALUE]) == 1
    rng = random.Random(20261222)
    for _ in range(60):
        sample = [rng.randint(0, 255) for _ in range(rng.randint(1, 25))]
        assert oracle_count(sample) == brute_count(sample)


def build_max_input(rng):
    parts = [f"{MAX_T}\n"]
    template = "1000000"
    for case_idx in range(MAX_T):
        parts.append(f"{MAX_N}\n")
        if case_idx == 0:
            row = [str(MAX_VALUE if i % 5 != 0 else rng.randint(100_000, 999_999)) for i in range(MAX_N)]
        elif case_idx == 1:
            row = [str(MAX_VALUE if i % 4 != 0 else rng.randint(100_000, 999_999)) for i in range(MAX_N)]
        else:
            row = [template if i % 3 != 0 else str(rng.randint(100_000, 999_999)) for i in range(MAX_N)]
        parts.append(" ".join(row) + "\n")
    return "".join(parts)


def build_max_output(rng):
    cases = [make_perm_case(rng, MAX_N) for _ in range(MAX_T)]
    return format_cases(cases)


def build_long_run():
    cycle = [1 << bit for bit in range(20)]
    full_cycle = cycle * (MAX_N // 20)
    line = " ".join(str(v) for v in full_cycle)
    parts = [f"{MAX_T}\n"]
    for _ in range(MAX_T):
        parts.append(f"{MAX_N}\n")
        parts.append(line + "\n")
    return "".join(parts)


def build_extreme(rng):
    parts = [f"{MAX_T}\n"]
    for case_idx in range(MAX_T):
        parts.append(f"{MAX_N}\n")
        if case_idx % 5 == 0:
            row = make_perm_case(rng, MAX_N)
            row[0] = 0
            row[1] = MAX_VALUE
        elif case_idx % 5 == 1:
            row = [0 if i % 50 == 0 else (MAX_VALUE if i % 7 == 0 else (1 << (i % 20))) for i in range(MAX_N)]
        else:
            row = [MAX_VALUE if i % 3 == 0 else rng.randint(100_000, MAX_VALUE) for i in range(MAX_N)]
        parts.append(" ".join(str(v) for v in row) + "\n")
    return "".join(parts)


def main():
    verify_oracle()
    suite = Suite(
        "CDGLF3",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_total_bytes=160 * 1024 * 1024,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("2\n\n3\n\n1 2 0\n\n5 \n\n0 1 2 0 4")

    suite.add("02_tiny", "single_zero", format_cases([[0]]))
    suite.add("02_tiny", "single_one", format_cases([[1]]))
    suite.add("02_tiny", "single_max", format_cases([[MAX_VALUE]]))
    suite.add("02_tiny", "pair_zeros", format_cases([[0, 0]]))
    suite.add("02_tiny", "pair_same", format_cases([[7, 7]]))
    suite.add("02_tiny", "pair_disjoint", format_cases([[1, 2], [2, 1], [0, 5], [5, 0]]))

    suite.add("03_boundary", "power_edges", format_cases([
        [0, MAX_VALUE],
        [524287, 524288],
        [999999, 1000000],
        [1 << b for b in range(20)],
        [1 << b for b in range(19, -1, -1)],
    ]))
    suite.add("03_boundary", "single_case_max_n_zeros", format_cases([[0] * MAX_N]))
    suite.add("03_boundary", "single_case_max_n_max_val", format_cases([[MAX_VALUE] * MAX_N]))

    suite.add("04_structured", "all_equal_and_alt", format_cases([
        [12345] * 200,
        [0 if i % 2 == 0 else MAX_VALUE for i in range(500)],
        [1 if i % 2 == 0 else 2 for i in range(500)],
        [i for i in range(1, 501)],
        [i for i in range(500, 0, -1)],
        [(1 << (i + 1)) - 1 for i in range(20)],
        [(1 << 20) - 1 - (1 << i) for i in range(20)],
    ]))
    suite.add("04_structured", "clustered_zero_runs", format_cases([
        [0] * 100 + [1] + [0] * 100 + [2] + [0] * 100 + [4] + [0] * 100 + [1],
        [1, 0, 1, 0, 1, 0, 2, 0, 2, 0, 4, 0, 4],
    ]))

    adv_rng = random.Random(9001)
    suite.add("05_adversarial", "shift_bits_single_n", format_cases([
        [(1 << (i % 20)) for i in range(MAX_N)]
    ]))
    suite.add("05_adversarial", "random_2bit_max_n", format_cases([
        make_sparse_case(adv_rng, MAX_N, max_bits=2)
    ]))
    suite.add("05_adversarial", "decreasing_subset_chain", format_cases([
        [((1 << 20) - 1) ^ (1 << (i % 20)) if i % 2 == 0 else (1 << (i % 20)) for i in range(2000)]
    ]))
    suite.add("05_adversarial", "zeros_between_bits", format_cases([
        [0 if i % 2 == 0 else (1 << ((i // 2) % 20)) for i in range(MAX_N)]
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(make_exhaustive)

    max_in_rng = random.Random(3008)
    suite.add("08_max_input", "full_50x100k_digits", build_max_input(max_in_rng))

    max_out_rng = random.Random(4009)
    suite.add("09_max_output", "high_distinct_50x100k", build_max_output(max_out_rng))

    suite.add("10_format", "extra_blanks_and_spaces", "  3  \n\n\n  3 \n\n 1   2\t0  \n\n  1\n\n 0 \n\n  4 \n 8\t4\t2\t1  \n\n")
    suite.add("10_format", "repeated_sample_spaced", "2\n\n\n3\n\n1 2 0\n\n\n\n5\n\n0 1 2 0 4\n\n")

    suite.add("11_state", "mixed_reset_check", format_cases([
        [MAX_VALUE, 1, 2, 4, 8],
        [0],
        [1, 2, 4, 8],
        [0, 0, 0],
        [MAX_VALUE],
        [1, 2, 4, 8],
        [0, 1, 2, 4, 8, 0],
        [0, 0],
        [524288],
        [524288, 0, 524288],
    ]))
    suite.add("11_state", "identical_blocks", format_cases([[3, 5, 6, 0, 12]] * MAX_T))

    suite.add("12_numeric", "bit_boundaries", format_cases([
        [0, 1, 2, 3, 4, 7, 8, 15, 16, 31, 32, 63, 64, 65, 127, 128, 255, 256],
        [524287, 524288, 524289, 786432, 999999, 1000000],
        [63, 64, 127, 128, 191, 192, 255, 256],
        [0, 64, 128, 192, 256, 320, 524288, 1000000],
        [(1 << 19) | (1 << 18) | (1 << 17) | (1 << 16) | 32768, 1, 2, 4, 8, 16],
    ]))

    suite.add("13_long_run", "repeated_20bit_cycle", build_long_run())

    extreme_rng = random.Random(5014)
    suite.add("14_extreme", "combined_max_values_and_bits", build_extreme(extreme_rng))

    suite.add(
        "15_envelope",
        "crlf_tabs_leading_zeros_no_eof_nl",
        "0003\r\n\r\n0003\r\n00001\t00002   00000\r\n00005\r\n00000\t00001\t00002\t00000\t00004\r\n00001\r\n01000000",
        raw=True,
        expected="4\n7\n1\n",
    )
    suite.add(
        "15_envelope",
        "leading_zeros_and_blank_only_sep",
        "02\n   \n04\n000 001 002 004\n\t\n01\n0000000",
        raw=True,
        expected="7\n1\n",
    )

    suite.skip(
        "16_recursion",
        "The problem operates on a flat sequence with no graph or tree structure and the solution is strictly iterative.",
    )
    mem_rng = random.Random(6017)
    suite.add("17_memory", "full_20bit_spread", format_cases([
        [mem_rng.randint(0, MAX_VALUE) for _ in range(MAX_N)],
        make_perm_case(mem_rng, MAX_N),
    ]))
    suite.skip(
        "18_precision",
        "All inputs and outputs are exact non-negative integers with no floating-point or rounding operations.",
    )
    suite.skip(
        "19_collision",
        "Output counts distinct 20-bit OR masks bounded by 1048576, so direct bitset indexing needs no hash table.",
    )
    suite.skip(
        "20_heuristic_trap",
        "The statement asks for the exact count of distinct subarray bitwise OR values, not an optimization or heuristic choice.",
    )

    report = suite.write()
    print(
        f"wrote CDGLF3 suite: level={report['suite_level']} "
        f"cases={report['case_count']} seeds={report['random_seed_count']} "
        f"in={report['total_input_bytes']}B out={report['total_output_bytes']}B "
        f"max_in={report['max_input_bytes']}B max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
