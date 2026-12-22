#!/usr/bin/env python3
"""Generate the level-2 test suite for SPOJ LCPC12C (Johnny Listens to Music)."""
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MOD_BASE = 835454957
MAX_H = MOD_BASE - 1
STEP_ADDEND = 13
MAX_N = 10000000
MAX_M = 50
MAX_T = 200
MAX_INPUT_BYTES = 4 + MAX_T * 512
MAX_OUTPUT_BYTES = 3400


def parse_cases(text):
    tokens = text.split()
    case_count = int(tokens[0])
    pos = 1
    cases = []
    for _ in range(case_count):
        day_count = int(tokens[pos])
        ring_size = int(tokens[pos + 1])
        pos += 2
        ring = [int(tokens[pos + idx]) for idx in range(ring_size)]
        pos += ring_size
        cases.append((day_count, ring))
    return cases


def simulate_bruteforce(day_count, initial_ring):
    ring = list(initial_ring)
    ring_size = len(ring)
    ring_index = 0
    tracks = []
    total_sum = 0
    for _ in range(day_count):
        current_value = ring[ring_index]
        next_index = (ring_index + 1) % ring_size
        ring[ring_index] = ((current_value ^ ring[next_index]) + STEP_ADDEND) % MOD_BASE
        ring_index = next_index
        action = current_value % 3
        if action == 0:
            if tracks:
                total_sum += min(tracks)
        elif action == 1:
            if tracks:
                tracks.pop()
        else:
            tracks.append(current_value)
    return total_sum


def simulate_rle(day_count, initial_ring):
    ring = list(initial_ring)
    ring_size = len(ring)
    ring_index = 0
    min_values = []
    min_counts = []
    stack_size = 0
    total_sum = 0
    mod_base = MOD_BASE
    step_addend = STEP_ADDEND
    for _ in range(day_count):
        current_value = ring[ring_index]
        next_index = ring_index + 1
        if next_index == ring_size:
            next_index = 0
        ring[ring_index] = ((current_value ^ ring[next_index]) + step_addend) % mod_base
        ring_index = next_index
        action = current_value % 3
        if action == 0:
            if stack_size:
                total_sum += min_values[-1]
        elif action == 1:
            if stack_size:
                stack_size -= 1
                count = min_counts[-1]
                if count == 1:
                    min_values.pop()
                    min_counts.pop()
                else:
                    min_counts[-1] = count - 1
        else:
            if stack_size == 0 or current_value < min_values[-1]:
                min_values.append(current_value)
                min_counts.append(1)
            else:
                min_counts[-1] += 1
            stack_size += 1
    return total_sum


def oracle(text):
    cases = parse_cases(text)
    lines = []
    for case_index, (day_count, ring) in enumerate(cases, start=1):
        if day_count <= 2000:
            ans = simulate_bruteforce(day_count, ring)
        else:
            ans = simulate_rle(day_count, ring)
        lines.append(f"{case_index}. {ans}")
    return "\n".join(lines) + "\n"


def format_cases(cases):
    lines = [str(len(cases))]
    for day_count, ring in cases:
        lines.append(f"{day_count} {len(ring)}")
        lines.append(" ".join(str(val) for val in ring))
    return "\n".join(lines) + "\n"


def self_check():
    assert simulate_bruteforce(6, [8, 5, 2, 4, 8, 9]) == 5
    assert simulate_bruteforce(10, [9, 4, 3, 10]) == 52
    assert simulate_rle(6, [8, 5, 2, 4, 8, 9]) == 5
    assert simulate_rle(10, [9, 4, 3, 10]) == 52
    checks = [
        (5, [8, 2, 4, 9, 3]),
        (5, [5, 5, 4, 9, 3]),
        (6, [1, 4, 7, 5, 9, 3]),
        (50, [835454944, 0]),
        (50, [835454945, 0]),
        (50, [835454954]),
        (80, [536870912, 536870911]),
    ]
    for day_count, ring in checks:
        assert simulate_bruteforce(day_count, ring) == simulate_rle(day_count, ring)


def make_random_block(rng, per_seed):
    cases = []
    for idx in range(per_seed):
        mode = idx % 8
        if mode == 0:
            day_count = rng.randint(1, 10)
            ring_size = rng.randint(1, 5)
            max_val = 20
        elif mode == 1:
            day_count = rng.randint(1, 40)
            ring_size = rng.randint(1, 10)
            max_val = 100
        elif mode == 2:
            day_count = rng.randint(1, 25)
            ring_size = rng.randint(1, MAX_M)
            max_val = 1000
        elif mode == 3:
            day_count = rng.randint(10, 60)
            ring_size = 1
            max_val = MAX_H
        elif mode == 4:
            day_count = rng.randint(10, 60)
            ring_size = 2
            max_val = MAX_H
        elif mode == 5:
            day_count = rng.randint(1, 30)
            ring_size = rng.randint(1, MAX_M)
            max_val = MAX_H
        elif mode == 6:
            day_count = rng.randint(1, 20)
            ring_size = rng.randint(1, 15)
            min_val = MAX_H - 1000
            ring = [rng.randint(min_val, MAX_H) for _ in range(ring_size)]
            cases.append((day_count, ring))
            continue
        else:
            day_count = rng.randint(1, 50)
            ring_size = rng.randint(1, 20)
            max_val = 100000
        ring = [rng.randint(0, max_val) for _ in range(ring_size)]
        cases.append((day_count, ring))
    return format_cases(cases)


def build_suite():
    self_check()
    suite = Suite(
        "LCPC12C",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample_text = "2\n6 6\n8 5 2 4 8 9\n10 4\n9 4 3 10\n"
    suite.sample(sample_text)

    suite.add("02_tiny", "n1_m1_all_ops", format_cases([
        (1, [0]),
        (1, [1]),
        (1, [2]),
        (1, [3]),
        (1, [4]),
        (1, [5]),
    ]))
    suite.add("02_tiny", "n2_m1_wrap", format_cases([
        (2, [0]),
        (2, [1]),
        (2, [2]),
        (2, [835454954]),
        (2, [835454955]),
        (2, [835454956]),
    ]))
    suite.add("02_tiny", "n1_n2_m2", format_cases([
        (1, [2, 0]),
        (2, [2, 0]),
        (2, [2, 3]),
        (2, [2, 1]),
        (2, [5, 2]),
        (3, [5, 2, 0]),
    ]))

    suite.add("03_boundary", "n1_m50_extremes", format_cases([
        (1, [0] * MAX_M),
        (1, [MAX_H] * MAX_M),
        (1, [MAX_H - 1] * MAX_M),
        (1, [MAX_H - 2] * MAX_M),
        (MAX_M, [0] * MAX_M),
        (MAX_M, [MAX_H] * MAX_M),
    ]))
    suite.add("03_boundary", "m1_long", format_cases([
        (1000, [MAX_H - 2]),
        (1000, [MAX_H - 1]),
        (1000, [MAX_H]),
        (1000, [0]),
    ]))
    suite.add("03_boundary", "max_n_m1_push", format_cases([
        (MAX_N, [MAX_H - 2]),
    ]))
    suite.add("03_boundary", "max_n_m1_zero", format_cases([
        (MAX_N, [0]),
    ]))

    suite.add("04_structured", "sorted_asc_desc", format_cases([
        (200, list(range(MAX_M))),
        (200, list(range(MAX_M - 1, -1, -1))),
        (200, [2 + 3 * i for i in range(MAX_M)]),
        (200, [MAX_H - 2 - 3 * i for i in range(MAX_M)]),
    ]))
    suite.add("04_structured", "all_equal_and_alt", format_cases([
        (500, [0] * MAX_M),
        (500, [1] * MAX_M),
        (500, [2] * MAX_M),
        (500, [2 if i % 2 == 0 else 0 for i in range(MAX_M)]),
        (500, [2 if i % 2 == 0 else 1 for i in range(MAX_M)]),
        (500, [0 if i % 2 == 0 else 1 for i in range(MAX_M)]),
    ]))
    suite.add("04_structured", "op_groups", format_cases([
        (150, [3 * i for i in range(MAX_M)]),
        (150, [1 + 3 * i for i in range(MAX_M)]),
        (150, [2 + 3 * i for i in range(MAX_M)]),
    ]))

    suite.add("05_adversarial", "symmetry_break_m50", format_cases([
        (100000, [MAX_H - 2] * MAX_M),
    ]))
    suite.add("05_adversarial", "xor_high_bits_m50", format_cases([
        (100000, [536870912 if i % 2 == 0 else 536870911 for i in range(MAX_M)]),
    ]))
    suite.add("05_adversarial", "descending_pushes", format_cases([
        (500000, [MAX_H - 2 - 3 * i for i in range(MAX_M)]),
    ]))
    suite.add("05_adversarial", "m2_high_xor", format_cases([
        (1000000, [536870912, 536870911]),
    ]))
    suite.add("05_adversarial", "max_n_m50_big_sum", format_cases([
        (MAX_N, [MAX_H - 2] + [MAX_H - 1] * (MAX_M - 1)),
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        for first_val in range(6):
            for second_val in range(6):
                yield f"m2_{first_val}_{second_val}", format_cases([(8, [first_val, second_val])])
        for single_val in range(6):
            yield f"m1_{single_val}", format_cases([(6, [single_val])])

    suite.exhaustive_cases(make_exhaustive)

    rng_in = random.Random(20261222)
    max_in_cases = []
    for _ in range(MAX_T):
        ring = [rng_in.randint(100000000, MAX_H) for _ in range(MAX_M)]
        max_in_cases.append((100, ring))
    suite.add("08_max_input", "t200_m50_9digit", format_cases(max_in_cases))

    max_out_cases = []
    for idx in range(MAX_T):
        head_val = MAX_H - 2 - 3 * idx
        ring = [head_val] + [MAX_H - 1] * (MAX_M - 1)
        max_out_cases.append((1000, ring))
    suite.add("09_max_output", "t200_big_sums", format_cases(max_out_cases))

    suite.add("10_format", "blank_lines_and_spaces",
              "\n\n  2  \n\n  6   6  \n\n  8  5  2  4  8  9  \n\n\n"
              "  10  4  \n  9  4  3  10  \n\n")
    suite.add("10_format", "split_h_lines",
              "2\n6\n6\n8 5\n2 4\n8 9\n10 4\n9\n4\n3\n10\n")

    repeated_cases = [(6, [8, 5, 2, 4, 8, 9]), (10, [9, 4, 3, 10])] * 10
    suite.add("11_state", "repeated_samples", format_cases(repeated_cases))
    suite.add("11_state", "big_then_tiny", format_cases([
        (100000, [MAX_H - 2 - 3 * i for i in range(MAX_M)]),
        (1, [0]),
        (1, [1]),
        (2, [2, 0]),
        (50000, [MAX_H - 2] + [MAX_H - 1] * (MAX_M - 1)),
        (3, [1, 4, 7]),
        (4, [8, 5, 2, 0]),
    ]))

    suite.add("12_numeric", "mod_wrap_edges", format_cases([
        (20, [835454944, 0]),
        (20, [835454943, 0]),
        (20, [835454945, 0]),
        (20, [536870912, 536870911]),
        (20, [MAX_H, MAX_H]),
    ]))
    suite.add("12_numeric", "sum_over_int32", format_cases([
        (1000, [MAX_H - 2] + [MAX_H - 1] * (MAX_M - 1)),
        (10000, [MAX_H - 2 - 3 * i for i in range(MAX_M)]),
    ]))
    suite.add("12_numeric", "huge_sum_max_n", format_cases([
        (MAX_N, [MAX_H - 2 - 3 * i for i in range(MAX_M)]),
    ]))

    suite.add("13_long_run", "two_max_n", format_cases([
        (MAX_N, [MAX_H - 2 - 3 * i for i in range(MAX_M)]),
        (MAX_N, [536870912 if i % 2 == 0 else 536870911 for i in range(MAX_M)]),
    ]))

    rng_ext = random.Random(20269999)
    mixed_big = []
    for _ in range(MAX_T):
        ring = [rng_ext.randint(MAX_H - 1000, MAX_H) for _ in range(MAX_M)]
        mixed_big.append((50000, ring))
    suite.add("14_extreme", "t200_n50k_m50_maxh", format_cases(mixed_big))
    suite.add("14_extreme", "max_n_m50_max_h", format_cases([
        (MAX_N, [MAX_H - (i % 57) for i in range(MAX_M)]),
    ]))

    suite.add("15_envelope", "crlf",
              "2\r\n6 6\r\n8 5 2 4 8 9\r\n10 4\r\n9 4 3 10\r\n",
              expected="1. 5\n2. 52\n", raw=True)
    suite.add("15_envelope", "no_eof_newline",
              "2\n6 6\n8 5 2 4 8 9\n10 4\n9 4 3 10",
              expected="1. 5\n2. 52\n", raw=True)
    suite.add("15_envelope", "leading_zeros",
              "00002\n00006 00006\n008 005 002 004 008 009\n00010 00004\n009 004 003 010\n")
    suite.add("15_envelope", "tabs_trailing_spaces",
              "\t2 \t\n\t6\t6   \n8\t5  2\t4 8\t9  \n10\t4\t\n9 4\t3 10 \t\n")
    suite.add("15_envelope", "crlf_blank_trailing",
              "2   \r\n\r\n6 6   \r\n8 5 2 4 8 9   \r\n\r\n10 4   \r\n9 4 3 10   \r\n",
              expected="1. 5\n2. 52\n", raw=True)

    suite.skip(
        "16_recursion",
        "The input describes a flat sequence of stack push, pop, and minimum queries with no graph, tree, or recursive structure.",
    )

    suite.add("17_memory", "max_n_stack_alloc", format_cases([
        (MAX_N, [2 + 3 * i for i in range(MAX_M)]),
    ]))

    suite.skip(
        "18_precision",
        "All generated values, track lengths, and summed listening times are exact integers with no floating-point math or rounding.",
    )
    suite.skip(
        "19_collision",
        "The solution uses a flat array min-stack and a fixed 50-element ring buffer with no hashing or key collisions.",
    )

    suite.add("20_heuristic_trap", "delete_restores_old_min", format_cases([
        (5, [8, 2, 4, 9, 3]),
    ]))
    suite.add("20_heuristic_trap", "duplicate_min_delete", format_cases([
        (5, [5, 5, 4, 9, 3]),
    ]))
    suite.add("20_heuristic_trap", "empty_pop_before_push", format_cases([
        (6, [1, 4, 7, 5, 9, 3]),
    ]))
    suite.add("20_heuristic_trap", "read_before_update", format_cases([
        (4, [8, 9]),
    ]))

    suite.write()


if __name__ == "__main__":
    build_suite()
