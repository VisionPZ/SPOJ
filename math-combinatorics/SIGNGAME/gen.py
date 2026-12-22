#!/usr/bin/env python3
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

SAMPLE_INPUT = """1
5
2 -3 4 5 -2
4
0 0 2
1 0 2
1 1 3
0 1 1
"""


def kadane_subrange(values, left, right):
    best = values[left]
    current = values[left]
    for index in range(left + 1, right + 1):
        val = values[index]
        if current > 0:
            current += val
        else:
            current = val
        if current > best:
            best = current
    return best


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    pos = 0
    case_count = int(tokens[pos])
    pos += 1
    results = []
    for _ in range(case_count):
        ball_count = int(tokens[pos])
        pos += 1
        masses = [int(tokens[pos + i]) for i in range(ball_count)]
        pos += ball_count
        query_count = int(tokens[pos])
        pos += 1
        for _ in range(query_count):
            op_kind = int(tokens[pos])
            left = int(tokens[pos + 1])
            right = int(tokens[pos + 2])
            pos += 3
            if op_kind == 0:
                for index in range(left, right + 1):
                    masses[index] = -masses[index]
            else:
                results.append(str(kadane_subrange(masses, left, right)))
    if not results:
        return ""
    return "\n".join(results) + "\n"


def format_case(ball_masses, operations):
    mass_line = " ".join(str(value) for value in ball_masses)
    op_lines = [f"{kind} {left} {right}" for kind, left, right in operations]
    return "\n".join([str(len(ball_masses)), mass_line, str(len(operations))] + op_lines)


def format_suite(cases):
    return "\n".join([str(len(cases))] + [format_case(m, ops) for m, ops in cases]) + "\n"


def apply_flip_to_runs(runs, left, right):
    new_runs = []
    for start, end, val in runs:
        if end < left or start > right:
            new_runs.append((start, end, val))
        else:
            if start < left:
                new_runs.append((start, left - 1, val))
            overlap_left = max(start, left)
            overlap_right = min(end, right)
            new_runs.append((overlap_left, overlap_right, -val))
            if end > right:
                new_runs.append((right + 1, end, val))
    merged = []
    for start, end, val in new_runs:
        if merged and merged[-1][2] == val and merged[-1][1] + 1 == start:
            prev_start, _, _ = merged[-1]
            merged[-1] = (prev_start, end, val)
        else:
            merged.append((start, end, val))
    return merged


def kadane_runs(runs, left, right):
    best = None
    current = 0
    for start, end, val in runs:
        if end < left:
            continue
        if start > right:
            break
        seg_left = max(start, left)
        seg_right = min(end, right)
        length = seg_right - seg_left + 1
        if val >= 0:
            current += val * length
            if best is None or current > best:
                best = current
        else:
            if best is None or val > best:
                best = val
            current += val * length
            if current < 0:
                current = 0
    return best


def build_max_input():
    rng = random.Random(20260808)
    ball_count = 99999
    query_count = 99999
    case_count = 9
    parts = [f"{case_count}\n"]
    answers = []
    mass_str = " ".join(["-999"] * ball_count) + "\n"
    for _ in range(case_count):
        parts.append(f"{ball_count}\n")
        parts.append(mass_str)
        parts.append(f"{query_count}\n")
        diff = bytearray(ball_count + 1)
        op_lines = []
        flip_count = query_count - 10
        for _ in range(flip_count):
            left = rng.randint(10000, 49999)
            right = rng.randint(50000, ball_count - 1)
            diff[left] ^= 1
            diff[right + 1] ^= 1
            op_lines.append(f"0 {left} {right}")
        final_masses = [0] * ball_count
        parity = 0
        for index in range(ball_count):
            parity ^= diff[index]
            final_masses[index] = 999 if parity else -999
        for _ in range(10):
            left = rng.randint(10000, 49999)
            right = rng.randint(50000, ball_count - 1)
            op_lines.append(f"1 {left} {right}")
            answers.append(str(kadane_subrange(final_masses, left, right)))
        parts.append("\n".join(op_lines) + "\n")
    return "".join(parts), "\n".join(answers) + "\n"


def build_max_output():
    rng = random.Random(20260909)
    ball_count = 99999
    query_count = 99999
    case_count = 9
    parts = [f"{case_count}\n"]
    answers = []
    mass_str = " ".join(["999"] * ball_count) + "\n"
    for _ in range(case_count):
        parts.append(f"{ball_count}\n")
        parts.append(mass_str)
        parts.append(f"{query_count}\n")
        op_lines = []
        for _ in range(query_count):
            left = rng.randint(0, 500)
            right = rng.randint(99000, ball_count - 1)
            op_lines.append(f"1 {left} {right}")
            answers.append(str((right - left + 1) * 999))
        parts.append("\n".join(op_lines) + "\n")
    return "".join(parts), "\n".join(answers) + "\n"


def build_long_run():
    rng = random.Random(20261313)
    ball_count = 99999
    query_count = 99999
    case_count = 9
    parts = [f"{case_count}\n"]
    answers = []
    mass_str = " ".join(["1"] * ball_count) + "\n"
    for _ in range(case_count):
        parts.append(f"{ball_count}\n")
        parts.append(mass_str)
        parts.append(f"{query_count}\n")
        vals = [1] * 10
        op_lines = []
        for _ in range(query_count):
            left = rng.randint(0, 9)
            right = rng.randint(left, 9)
            if rng.random() < 0.5:
                op_lines.append(f"0 {left} {right}")
                for index in range(left, right + 1):
                    vals[index] = -vals[index]
            else:
                op_lines.append(f"1 {left} {right}")
                answers.append(str(kadane_subrange(vals, left, right)))
        parts.append("\n".join(op_lines) + "\n")
    return "".join(parts), "\n".join(answers) + "\n"


def build_extreme():
    rng = random.Random(20261414)
    ball_count = 99999
    query_count = 99999
    case_count = 9
    parts = [f"{case_count}\n"]
    answers = []
    mass_str = " ".join(["999"] * ball_count) + "\n"
    for case_idx in range(case_count):
        parts.append(f"{ball_count}\n")
        parts.append(mass_str)
        parts.append(f"{query_count}\n")
        runs = [(0, ball_count - 1, 999)]
        active = []
        op_lines = []
        for step in range(query_count):
            if step % 3 != 0:
                if len(active) < 3:
                    left = rng.randint(0, 999)
                    right = rng.randint(50000, ball_count - 1)
                    active.append((left, right))
                else:
                    pick = rng.randrange(len(active))
                    left, right = active.pop(pick)
                runs = apply_flip_to_runs(runs, left, right)
                op_lines.append(f"0 {left} {right}")
            else:
                left = rng.randint(0, 999)
                right = rng.randint(50000, ball_count - 1)
                if case_idx % 3 == 2 and step % 9 == 0 and active:
                    seg_left, seg_right = active[0]
                    left = seg_left
                    right = seg_right
                op_lines.append(f"1 {left} {right}")
                answers.append(str(kadane_runs(runs, left, right)))
        parts.append("\n".join(op_lines) + "\n")
    return "".join(parts), "\n".join(answers) + "\n"


def build_random_block(rng, _per_seed):
    case_count = rng.randint(1, 3)
    cases = []
    for _ in range(case_count):
        ball_count = rng.randint(1, 80)
        masses = [rng.randint(-999, 999) for _ in range(ball_count)]
        query_count = rng.randint(1, 120)
        ops = []
        for _ in range(query_count):
            left = rng.randint(0, ball_count - 1)
            right = rng.randint(left, ball_count - 1)
            kind = rng.randint(0, 1)
            ops.append((kind, left, right))
        cases.append((masses, ops))
    return format_suite(cases)


def main():
    assert oracle(SAMPLE_INPUT) == "3\n5\n"
    assert oracle("1\n1\n-7\n3\n1 0 0\n0 0 0\n1 0 0\n") == "-7\n7\n"
    assert oracle("1\n3\n-5 -2 -9\n1\n1 0 2\n") == "-2\n"
    assert oracle("1\n4\n2 -1 2 -5\n3\n1 0 3\n0 1 1\n1 0 3\n") == "3\n5\n"

    max_input_text, max_input_expected = build_max_input()
    max_output_text, max_output_expected = build_max_output()
    long_run_text, long_run_expected = build_long_run()
    extreme_text, extreme_expected = build_extreme()

    suite = Suite(
        "SIGNGAME",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=len(max_input_text.encode("utf-8")),
        max_output_bytes=len(max_output_expected.encode("utf-8")),
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "single_pos", format_suite([([5], [(1, 0, 0), (0, 0, 0), (1, 0, 0)])]))
    suite.add("02_tiny", "single_neg", format_suite([([-7], [(1, 0, 0), (0, 0, 0), (1, 0, 0)])]))
    suite.add("02_tiny", "single_zero", format_suite([([0], [(1, 0, 0), (0, 0, 0), (1, 0, 0)])]))
    suite.add(
        "02_tiny",
        "pair_ops",
        format_suite([([-5, 3], [(1, 0, 1), (0, 0, 0), (1, 0, 1), (0, 0, 1), (1, 0, 1), (1, 0, 0), (1, 1, 1)])]),
    )
    suite.add("02_tiny", "only_flips", format_suite([([1, -2, 3], [(0, 0, 2), (0, 1, 1)])]))

    suite.add("03_boundary", "max_neg_single", format_suite([([-999], [(1, 0, 0), (0, 0, 0), (1, 0, 0)])]))
    suite.add("03_boundary", "max_pos_single", format_suite([([999], [(1, 0, 0), (0, 0, 0), (1, 0, 0)])]))
    suite.add(
        "03_boundary",
        "pow2_exact_16",
        format_suite([
            (
                [(i * 7 - 50) for i in range(16)],
                [(1, 0, 15), (0, 0, 7), (1, 0, 15), (0, 7, 8), (1, 6, 9), (0, 15, 15), (1, 8, 15), (0, 0, 0), (1, 0, 0)],
            )
        ]),
    )
    suite.add(
        "03_boundary",
        "pow2_plus_one_17",
        format_suite([
            (
                [(i * 11 - 80) for i in range(17)],
                [(1, 0, 16), (0, 0, 16), (1, 0, 16), (0, 8, 16), (1, 7, 16), (1, 16, 16), (0, 16, 16), (1, 15, 16)],
            )
        ]),
    )
    suite.add(
        "03_boundary",
        "pow2_minus_one_31",
        format_suite([
            (
                [((-1) ** i) * (i + 1) * 3 for i in range(31)],
                [(1, 0, 30), (0, 1, 29), (1, 0, 30), (0, 15, 16), (1, 14, 17), (1, 30, 30)],
            )
        ]),
    )

    suite.add(
        "04_structured",
        "all_positive",
        format_suite([([100] * 50, [(1, 0, 49), (0, 10, 39), (1, 0, 49), (1, 15, 35), (0, 20, 25), (1, 15, 35)])]),
    )
    suite.add(
        "04_structured",
        "all_negative",
        format_suite([([-100] * 50, [(1, 0, 49), (1, 12, 20), (0, 15, 15), (1, 12, 20), (0, 0, 49), (1, 0, 49)])]),
    )
    suite.add(
        "04_structured",
        "alternating",
        format_suite([
            (
                [10 if i % 2 == 0 else -10 for i in range(60)],
                [(1, 0, 59), (0, 1, 1), (1, 0, 5), (0, 10, 49), (1, 0, 59), (0, 20, 30), (1, 15, 35)],
            )
        ]),
    )
    suite.add(
        "04_structured",
        "sorted_inc",
        format_suite([([i - 25 for i in range(50)], [(1, 0, 49), (0, 0, 24), (1, 0, 49), (0, 25, 49), (1, 0, 49)])]),
    )
    suite.add(
        "04_structured",
        "sorted_dec",
        format_suite([([24 - i for i in range(50)], [(1, 0, 49), (0, 10, 40), (1, 5, 45), (0, 0, 49), (1, 0, 49)])]),
    )
    suite.add(
        "04_structured",
        "all_zeros",
        format_suite([([0] * 40, [(1, 0, 39), (0, 5, 25), (1, 0, 39), (1, 10, 10)])]),
    )

    nested_ops = [
        (0, 0, 63),
        (0, 1, 62),
        (0, 2, 61),
        (0, 10, 50),
        (0, 15, 45),
        (0, 31, 32),
        (1, 0, 63),
        (1, 1, 62),
        (1, 10, 50),
        (1, 15, 45),
        (1, 30, 33),
        (0, 0, 31),
        (1, 0, 63),
        (0, 32, 63),
        (1, 0, 63),
    ]
    suite.add("05_adversarial", "nested_lazy_flips", format_suite([([(i * 13 % 201) - 100 for i in range(64)], nested_ops)]))
    cancel_ops = [
        (0, 5, 50),
        (0, 10, 40),
        (0, 5, 50),
        (1, 0, 63),
        (1, 5, 50),
        (0, 10, 40),
        (1, 0, 63),
        (0, 20, 45),
        (0, 20, 45),
        (1, 18, 47),
    ]
    suite.add("05_adversarial", "double_flip_cancel", format_suite([([(i * 19 % 501) - 250 for i in range(64)], cancel_ops)]))
    neg_sea = [-999] * 100
    neg_sea[63] = 1
    suite.add(
        "05_adversarial",
        "single_pos_in_neg_sea",
        format_suite([
            (
                neg_sea,
                [(1, 0, 99), (1, 0, 62), (1, 64, 99), (0, 63, 63), (1, 0, 99), (0, 10, 20), (1, 0, 99), (0, 10, 20), (1, 0, 99)],
            )
        ]),
    )
    bridge = [0] * 128
    for i in range(128):
        bridge[i] = -50
    for i in range(58, 70):
        bridge[i] = 30
    bridge[63] = -20
    bridge[64] = -20
    suite.add(
        "05_adversarial",
        "cross_midpoint_bridge",
        format_suite([
            (
                bridge,
                [(1, 0, 127), (0, 63, 64), (1, 0, 127), (0, 60, 67), (1, 55, 72), (0, 58, 69), (1, 50, 77)],
            )
        ]),
    )

    suite.random_cases(build_random_block, seeds=32)

    exhaustive_cases = []
    for mask in range(8):
        masses = [5 if (mask >> bit) & 1 else -5 for bit in range(3)]
        ops = []
        for left in range(3):
            for right in range(left, 3):
                ops.append((1, left, right))
        for left in range(3):
            for right in range(left, 3):
                ops.append((0, left, right))
                for ql in range(3):
                    for qr in range(ql, 3):
                        ops.append((1, ql, qr))
        exhaustive_cases.append((masses, ops))
    suite.add("07_exhaustive", "all_sign_triples", format_suite(exhaustive_cases))

    suite.add("08_max_input", "max_t9_n99999_q99999", max_input_text, expected=max_input_expected)
    suite.add("09_max_output", "max_output_8mb", max_output_text, expected=max_output_expected)

    format_text = "\n\n  2  \n\n  5 \n\n  2   -3   4   5   -2  \n  3 \n  0   0   2 \n  1   0   2 \n\n  1   1   3 \n\n 1 \n -10 \n 2 \n 1 0 0 \n 0 0 0 \n\n"
    suite.add("10_format", "blank_lines_extra_spaces", format_text)

    state_sizes = [200, 1, 128, 3, 129, 2, 64, 5, 100]
    state_cases = []
    rng_state = random.Random(20261111)
    for size in state_sizes:
        masses = [rng_state.randint(-999, 999) for _ in range(size)]
        ops = [(0, 0, size - 1), (1, 0, size - 1)]
        if size > 1:
            ops.append((0, 0, size // 2 - 1))
            ops.append((1, 0, size - 1))
            ops.append((0, size // 2, size - 1))
            ops.append((1, 0, size - 1))
        state_cases.append((masses, ops))
    suite.add("11_state", "leaked_lazy_across_cases", format_suite(state_cases))

    num_count = 99999
    num_masses = [999] * num_count
    num_text = format_suite([
        (
            num_masses,
            [
                (1, 0, num_count - 1),
                (0, 0, num_count - 1),
                (1, 0, num_count - 1),
                (0, 0, 49999),
                (1, 0, num_count - 1),
                (1, 50000, num_count - 1),
            ],
        )
    ])
    num_expected = "\n".join([
        str(999 * num_count),
        "-999",
        str(999 * 50000),
        "-999",
    ]) + "\n"
    suite.add("12_numeric", "max_positive_negative_sum", num_text, expected=num_expected)

    suite.add("13_long_run", "t9_n99999_q99999_short", long_run_text, expected=long_run_expected)
    suite.add("14_extreme", "t9_n99999_q99999_wide", extreme_text, expected=extreme_expected)

    envelope_text = "1\r\n005\t \r\n002 -003\t004  005 -002  \r\n004\r\n000\t000 002 \r\n001 000 002\t\r\n001 001 003\r\n000 001 001   "
    suite.add("15_envelope", "crlf_tabs_leading_zeros_no_eof_nl", envelope_text, expected="3\n5\n", raw=True)

    suite.skip(
        "16_recursion",
        "Problem operates on a flat 1D array with range flips and queries, with no recursive structure or depth parameter.",
    )

    mem_rng = random.Random(20261717)
    mem_count = 99999
    mem_masses = [mem_rng.choice([-999, -500, -1, 1, 500, 999]) for _ in range(mem_count)]
    mem_ops = []
    for _ in range(200):
        left = mem_rng.randint(0, mem_count - 1)
        right = mem_rng.randint(left, mem_count - 1)
        mem_ops.append((mem_rng.randint(0, 1), left, right))
    mem_text = format_suite([(mem_masses, mem_ops)])
    suite.add("17_memory", "max_array_allocation", mem_text)

    suite.skip(
        "18_precision",
        "All inputs and outputs are exact integers bounded by 99899001 with no floating point, rounding, or division.",
    )
    suite.skip(
        "19_collision",
        "Balls are indexed directly by contiguous integers 0 to N minus 1 with no hashing or key clustering required.",
    )

    suite.add(
        "20_heuristic_trap",
        "skip_bridge_and_all_neg",
        format_suite([
            ([50, -40, 50, -100, 60], [(1, 0, 4), (1, 0, 2), (0, 1, 1), (1, 0, 4), (0, 0, 4), (1, 0, 4)]),
            ([-50, -10, -30, -5, -40], [(1, 0, 4), (1, 0, 2), (1, 2, 4)]),
            ([10, -2, 10, -2, 10], [(1, 0, 4), (0, 1, 3), (1, 0, 4)]),
        ]),
    )

    suite.write()


if __name__ == "__main__":
    main()
