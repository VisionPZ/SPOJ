#!/usr/bin/env python3
from __future__ import annotations

import pathlib
import random
import sys

ROOT = pathlib.Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


UINT32_MASK = 0xFFFFFFFF
INT32_SIGN = 0x80000000
MAX_EVALS = 100


def to_int32(raw_value: int) -> int:
    masked = raw_value & UINT32_MASK
    return masked - 0x100000000 if masked >= INT32_SIGN else masked


def format_case(initial_values: list[int], start_ptr: int, actions: list[str], eval_hint: int | None = None) -> str:
    if eval_hint is None:
        eval_hint = actions.count("*****")
    lines = [
        f"{len(initial_values)} {start_ptr} {len(actions)} {eval_hint}",
        " ".join(str(val) for val in initial_values),
    ]
    for idx in range(0, len(actions), 7):
        lines.append(" ".join(actions[idx:idx + 7]))
    return "\n".join(lines) + "\n"


def format_eval(values: list[int], pointer_index: int) -> str:
    lines = []
    for idx, raw_val in enumerate(values):
        prefix = "*" if idx == pointer_index else ""
        lines.append(f"{prefix}{idx} --> {to_int32(raw_val)}")
    return "\n".join(lines)


def format_evals(snapshots: list[tuple[list[int], int]]) -> str:
    if not snapshots:
        return ""
    return "\n\n".join(format_eval(vals, ptr) for vals, ptr in snapshots) + "\n"


def oracle(text: str) -> str:
    tokens = text.split()
    initial_count = int(tokens[0])
    pointer_index = int(tokens[1])
    action_count = int(tokens[2])
    values = [int(tok) & UINT32_MASK for tok in tokens[4:4 + initial_count]]
    actions = tokens[4 + initial_count:4 + initial_count + action_count]
    assert len(actions) == action_count

    brackets: dict[int, int] = {}
    stack: list[int] = []
    for idx, op in enumerate(actions):
        if op == "CHECKPOINT":
            stack.append(idx)
        elif op == "MEMORY":
            open_idx = stack.pop()
            brackets[open_idx] = idx
            brackets[idx] = open_idx
    assert not stack

    tape = {idx: val for idx, val in enumerate(values)}
    max_visited = initial_count - 1
    snapshots: list[str] = []
    ip = 0
    steps = 0
    step_cap = 2_000_000

    while ip < action_count and len(snapshots) < MAX_EVALS:
        steps += 1
        assert steps <= step_cap, f"oracle step cap hit at ip={ip}"
        op = actions[ip]
        if op == "DEEP":
            pointer_index += 1
            if pointer_index > max_visited:
                max_visited = pointer_index
        elif op == "FLOAT":
            pointer_index -= 1
            assert pointer_index >= 0
        elif op == "INCREASE":
            tape[pointer_index] = (tape.get(pointer_index, 0) + 1) & UINT32_MASK
        elif op == "DECREASE":
            tape[pointer_index] = (tape.get(pointer_index, 0) - 1) & UINT32_MASK
        elif op == "CHECKPOINT":
            if tape.get(pointer_index, 0) == 0:
                ip = brackets[ip]
        elif op == "MEMORY":
            if tape.get(pointer_index, 0) != 0:
                ip = brackets[ip]
        elif op == "*****":
            lines = []
            for idx in range(max_visited + 1):
                prefix = "*" if idx == pointer_index else ""
                lines.append(f"{prefix}{idx} --> {to_int32(tape.get(idx, 0))}")
            snapshots.append("\n".join(lines))
        else:
            raise ValueError(f"unknown action {op}")
        ip += 1

    if not snapshots:
        return ""
    return "\n\n".join(snapshots) + "\n"


def divmod10_expected(number: int) -> str:
    digits = []
    cur = number
    while cur > 0:
        digits.append(cur % 10)
        cur //= 10
    base = [0] * (11 + len(digits))
    snapshots = []
    for pos in range(len(digits)):
        base[8 + pos] = 48 + digits[pos]
    for step in range(len(digits)):
        ptr = 8 + len(digits) - 1 - step
        snapshots.append(format_eval(base[:], ptr))
        base[ptr] = 0
    return "\n\n".join(snapshots) + "\n"


def make_double_actions(times: int) -> list[str]:
    one_double = [
        "CHECKPOINT", "DECREASE", "DEEP", "DEEP", "INCREASE", "INCREASE", "FLOAT", "FLOAT", "MEMORY",
        "DEEP", "DEEP",
        "CHECKPOINT", "DECREASE", "FLOAT", "FLOAT", "INCREASE", "DEEP", "DEEP", "MEMORY",
        "FLOAT", "FLOAT",
    ]
    return one_double * times


def make_max_output_case(cell_limit: int, eval_count: int) -> tuple[str, str]:
    ops = [
        "CHECKPOINT",
        "CHECKPOINT", "DECREASE", "DEEP", "INCREASE", "FLOAT", "MEMORY",
        "INCREASE",
    ]
    ops += make_double_actions(31)
    ops += ["DEEP", "DECREASE", "MEMORY"]
    ops += ["*****"] * eval_count
    text = format_case([cell_limit], 0, ops, eval_count)
    values = [-2147483648] * cell_limit + [0, 0]
    block = format_eval(values, cell_limit)
    expected = "\n\n".join([block] * eval_count) + "\n"
    return text, expected


def make_extreme_case() -> tuple[str, str]:
    initial = [-2147483648] * 48 + [9951]
    ops = [
        "CHECKPOINT",
        "CHECKPOINT", "DECREASE", "DEEP", "INCREASE", "FLOAT", "MEMORY",
        "INCREASE",
    ]
    ops += make_double_actions(31)
    ops += ["DEEP", "DECREASE", "MEMORY"]
    ops += ["*****"] * 100
    pad_pairs = (999 - len(ops)) // 2
    ops += ["INCREASE", "DECREASE"] * pad_pairs
    text = format_case(initial, 48, ops, 99)
    values = [-2147483648] * 9999 + [0, 0]
    block = format_eval(values, 9999)
    expected = "\n\n".join([block] * 100) + "\n"
    return text, expected


def make_random_program(rng: random.Random, action_target: int) -> str:
    initial_count = rng.randint(2, 12)
    start_ptr = rng.randint(0, initial_count - 1)
    initial_values = []
    for _ in range(initial_count):
        mode = rng.randrange(3)
        if mode == 0:
            initial_values.append(0)
        elif mode == 1:
            initial_values.append(rng.randint(-12, 12))
        else:
            initial_values.append(rng.randint(1, 20))

    tape = {idx: val for idx, val in enumerate(initial_values)}
    cur_ptr = start_ptr
    ops: list[str] = []
    depth_bias = rng.randint(1, 3)

    def run_short(seq: list[str]) -> bool:
        nonlocal cur_ptr
        if len(ops) + len(seq) >= action_target - 1:
            return False
        saved_ptr = cur_ptr
        saved_tape = dict(tape)
        stack: list[int] = []
        brackets: dict[int, int] = {}
        for idx, op in enumerate(seq):
            if op == "CHECKPOINT":
                stack.append(idx)
            elif op == "MEMORY":
                open_idx = stack.pop()
                brackets[open_idx] = idx
                brackets[idx] = open_idx
        ip = 0
        steps = 0
        while ip < len(seq):
            steps += 1
            if steps > 500:
                cur_ptr = saved_ptr
                tape.clear()
                tape.update(saved_tape)
                return False
            op = seq[ip]
            if op == "DEEP":
                cur_ptr += 1
            elif op == "FLOAT":
                cur_ptr -= 1
                if cur_ptr < 0:
                    cur_ptr = saved_ptr
                    tape.clear()
                    tape.update(saved_tape)
                    return False
            elif op == "INCREASE":
                tape[cur_ptr] = to_int32(tape.get(cur_ptr, 0) + 1)
            elif op == "DECREASE":
                tape[cur_ptr] = to_int32(tape.get(cur_ptr, 0) - 1)
            elif op == "CHECKPOINT":
                if tape.get(cur_ptr, 0) == 0:
                    ip = brackets[ip]
            elif op == "MEMORY":
                if tape.get(cur_ptr, 0) != 0:
                    ip = brackets[ip]
            ip += 1
        ops.extend(seq)
        return True

    def clear_seq(val: int) -> list[str]:
        if val >= 0:
            return ["CHECKPOINT", "DECREASE", "MEMORY"]
        return ["CHECKPOINT", "INCREASE", "MEMORY"]

    attempts = 0
    while len(ops) < action_target - 1 and attempts < action_target * 4:
        attempts += 1
        roll = rng.randrange(100)
        cur_val = tape.get(cur_ptr, 0)
        if roll < 22:
            seq = ["INCREASE"]
        elif roll < 44:
            seq = ["DECREASE"]
        elif roll < 58:
            seq = ["DEEP"]
        elif roll < 70 and cur_ptr > 0:
            seq = ["FLOAT"]
        elif roll < 78:
            seq = ["*****"]
        elif roll < 90:
            choice = rng.randrange(4)
            if choice == 0:
                seq = clear_seq(cur_val)
            elif choice == 1:
                delta = rng.randint(1, 3)
                step_op = "DECREASE" if cur_val >= 0 else "INCREASE"
                seq = ["CHECKPOINT", step_op] + ["DEEP"] * delta + ["INCREASE", "INCREASE"] + ["FLOAT"] * delta + ["MEMORY"]
            elif choice == 2:
                seq = clear_seq(cur_val) + ["INCREASE"] * rng.randint(1, 5)
            else:
                step_op = "DECREASE" if cur_val >= 0 else "INCREASE"
                seq = ["CHECKPOINT", step_op, "DEEP", "INCREASE", "INCREASE", "FLOAT", "MEMORY"]
        else:
            shift = min(depth_bias, 2)
            seq = clear_seq(cur_val) + ["INCREASE"] * rng.randint(1, 4) + [
                "CHECKPOINT", "DECREASE",
            ] + ["DEEP"] * shift + ["INCREASE", "*****"] + ["FLOAT"] * shift + ["MEMORY"]
        run_short(seq)

    ops.append("*****")
    return format_case(initial_values, start_ptr, ops)


EX1_TEXT = "1 0 7 1\n5\nDEEP CHECKPOINT MEMORY FLOAT INCREASE DECREASE *****\n"
EX2_TEXT = (
    "5 2 15 4\n"
    "0 1 2 3 4\n"
    "INCREASE INCREASE CHECKPOINT DECREASE DEEP ***** INCREASE\n"
    "INCREASE FLOAT MEMORY ***** DEEP ***** DECREASE\n"
    "*****\n"
)
EX3_TEXT = (
    "1 0 82 11\n"
    "0\n"
    "INCREASE INCREASE INCREASE INCREASE INCREASE INCREASE INCREASE\n"
    "INCREASE INCREASE CHECKPOINT DECREASE DEEP INCREASE INCREASE\n"
    "INCREASE INCREASE INCREASE INCREASE INCREASE INCREASE DEEP\n"
    "DEEP DEEP INCREASE INCREASE INCREASE INCREASE INCREASE\n"
    "FLOAT FLOAT FLOAT FLOAT MEMORY DEEP CHECKPOINT\n"
    "DECREASE DEEP INCREASE DEEP INCREASE FLOAT FLOAT\n"
    "MEMORY DEEP DECREASE ***** DEEP DECREASE DECREASE\n"
    "DECREASE ***** ***** FLOAT INCREASE INCREASE INCREASE\n"
    "INCREASE ***** DEEP DEEP ***** FLOAT FLOAT\n"
    "INCREASE INCREASE INCREASE INCREASE ***** DEEP DEEP\n"
    "***** FLOAT DECREASE DECREASE ***** FLOAT *****\n"
    "DEEP INCREASE ***** INCREASE *****\n"
)
EX4_ACTIONS = (
    "CHECKPOINT CHECKPOINT CHECKPOINT DECREASE DEEP INCREASE FLOAT "
    "CHECKPOINT DECREASE DEEP INCREASE FLOAT CHECKPOINT DECREASE "
    "DEEP INCREASE FLOAT CHECKPOINT DECREASE DEEP INCREASE "
    "FLOAT CHECKPOINT DECREASE DEEP INCREASE FLOAT CHECKPOINT "
    "DECREASE DEEP INCREASE FLOAT CHECKPOINT DECREASE DEEP "
    "INCREASE FLOAT CHECKPOINT DECREASE DEEP INCREASE FLOAT "
    "CHECKPOINT DECREASE DEEP INCREASE FLOAT CHECKPOINT DECREASE "
    "DEEP INCREASE FLOAT FLOAT INCREASE DEEP DEEP "
    "CHECKPOINT DECREASE MEMORY FLOAT CHECKPOINT DECREASE DEEP "
    "DEEP INCREASE FLOAT FLOAT MEMORY MEMORY MEMORY "
    "MEMORY MEMORY MEMORY MEMORY MEMORY MEMORY MEMORY "
    "MEMORY DEEP DEEP CHECKPOINT DECREASE FLOAT FLOAT "
    "INCREASE DEEP DEEP MEMORY FLOAT FLOAT MEMORY "
    "FLOAT CHECKPOINT DECREASE DEEP DEEP DEEP INCREASE "
    "FLOAT FLOAT FLOAT MEMORY DEEP DEEP CHECKPOINT "
    "INCREASE INCREASE INCREASE INCREASE INCREASE INCREASE INCREASE "
    "INCREASE INCREASE INCREASE INCREASE INCREASE INCREASE INCREASE "
    "INCREASE INCREASE INCREASE INCREASE INCREASE INCREASE INCREASE "
    "INCREASE INCREASE INCREASE INCREASE INCREASE INCREASE INCREASE "
    "INCREASE INCREASE INCREASE INCREASE INCREASE INCREASE INCREASE "
    "INCREASE INCREASE INCREASE INCREASE INCREASE INCREASE INCREASE "
    "INCREASE INCREASE INCREASE INCREASE INCREASE INCREASE CHECKPOINT "
    "DECREASE FLOAT FLOAT INCREASE DEEP DEEP MEMORY "
    "MEMORY DEEP CHECKPOINT DECREASE FLOAT INCREASE DEEP "
    "MEMORY FLOAT MEMORY FLOAT FLOAT CHECKPOINT ***** "
    "CHECKPOINT DECREASE MEMORY FLOAT MEMORY"
).split()


def verify_oracle_constants() -> None:
    assert oracle(EX1_TEXT) == "*0 --> 5\n1 --> 0\n"
    assert oracle(format_case([0], 0, ["DECREASE", "*****"])) == "*0 --> -1\n"
    assert oracle(format_case([2147483647], 0, ["INCREASE", "*****"])) == "*0 --> -2147483648\n"
    assert oracle(format_case([-2147483648], 0, ["DECREASE", "*****"])) == "*0 --> 2147483647\n"
    assert oracle(format_case([5], 0, ["CHECKPOINT", "DECREASE", "MEMORY", "*****"])) == "*0 --> 0\n"


def build_suite() -> None:
    verify_oracle_constants()
    max_input_bytes = 9592
    max_output_bytes = 20891399
    suite = Suite(
        "MOSTYCOD",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_input_bytes,
        max_output_bytes=max_output_bytes,
    )

    suite.sample(EX1_TEXT)

    suite.add("02_tiny", "no_print", format_case([0], 0, ["INCREASE"]))
    suite.add("02_tiny", "single_print_zero", format_case([0], 0, ["*****"]))
    suite.add("02_tiny", "single_inc_print", format_case([1], 0, ["INCREASE", "INCREASE", "*****"]))
    suite.add("02_tiny", "single_dec_wrap", format_case([0, 0], 0, ["DECREASE", "*****"]))
    suite.add("02_tiny", "deep_float_visit", format_case([7], 0, ["DEEP", "FLOAT", "*****"]))
    suite.add("02_tiny", "skip_loop_no_visit", format_case([0], 0, ["CHECKPOINT", "DEEP", "FLOAT", "MEMORY", "*****"]))
    suite.add("02_tiny", "enter_noop_loop_visit", format_case([1], 0, ["CHECKPOINT", "DECREASE", "DEEP", "FLOAT", "MEMORY", "*****"]))

    suite.add("03_boundary", "example2", EX2_TEXT)
    suite.add("03_boundary", "example3", EX3_TEXT)
    suite.add("03_boundary", "example4_13986", format_case([0] * 9 + [13986], 9, EX4_ACTIONS, 1), expected=divmod10_expected(13986))
    suite.add("03_boundary", "max_m_49", format_case(list(range(49)), 48, ["INCREASE", "FLOAT", "*****"]))
    suite.add("03_boundary", "ptr_at_0_and_max", format_case([1, 2, 3, 4], 0, ["DEEP", "DEEP", "DEEP", "*****", "FLOAT", "FLOAT", "FLOAT", "*****"]))
    suite.add("03_boundary", "eval_cap_100", format_case([105], 0, ["CHECKPOINT", "*****", "DECREASE", "MEMORY"], 1))
    suite.add("03_boundary", "eval_cap_100_exact", format_case([100], 0, ["CHECKPOINT", "*****", "DECREASE", "MEMORY"], 1))
    suite.add("03_boundary", "eval_cap_101", format_case([101], 0, ["CHECKPOINT", "*****", "DECREASE", "MEMORY"], 1))

    suite.add("04_structured", "clear_plus_loop", format_case([-5], 0, ["CHECKPOINT", "INCREASE", "MEMORY", "*****"]))
    suite.add("04_structured", "clear_minus_loop", format_case([5], 0, ["CHECKPOINT", "DECREASE", "MEMORY", "*****"]))
    suite.add("04_structured", "clear_odd_step_neg3", format_case([12], 0, ["CHECKPOINT", "DECREASE", "DECREASE", "DECREASE", "MEMORY", "*****"]))
    suite.add("04_structured", "clear_odd_step_pos5", format_case([0, 1], 0, ["DECREASE", "DECREASE", "DECREASE", "DECREASE", "DECREASE", "CHECKPOINT", "INCREASE", "INCREASE", "INCREASE", "INCREASE", "INCREASE", "MEMORY", "*****"]))
    suite.add("04_structured", "muladd_even_step_2", format_case([8, 0], 0, ["CHECKPOINT", "DECREASE", "DECREASE", "DEEP", "INCREASE", "FLOAT", "MEMORY", "*****"]))
    suite.add("04_structured", "muladd_even_step_6_neg", format_case([-18, 5], 0, ["CHECKPOINT", "INCREASE", "INCREASE", "INCREASE", "INCREASE", "INCREASE", "INCREASE", "DEEP", "DECREASE", "FLOAT", "MEMORY", "*****"]))
    suite.add("04_structured", "muladd_mixed_offsets", format_case([0, 10, 0, 3], 1, ["CHECKPOINT", "DECREASE", "FLOAT", "INCREASE", "INCREASE", "DEEP", "DEEP", "INCREASE", "INCREASE", "INCREASE", "DEEP", "DECREASE", "FLOAT", "FLOAT", "MEMORY", "*****"]))
    suite.add("04_structured", "scan_right_loop", format_case([1, 2, 3, 4, 0, 9], 0, ["CHECKPOINT", "DEEP", "MEMORY", "*****"]))
    suite.add("04_structured", "scan_left_loop", format_case([0, 1, 2, 3, 4], 4, ["CHECKPOINT", "FLOAT", "MEMORY", "*****"]))
    suite.add("04_structured", "scan_stride_2_with_visit", format_case([1, 0, 1, 0], 0, ["CHECKPOINT", "DEEP", "DEEP", "DEEP", "FLOAT", "MEMORY", "*****"]))
    suite.add("04_structured", "all_equal_negative", format_case([-42] * 10, 5, ["CHECKPOINT", "INCREASE", "INCREASE", "MEMORY", "*****"]))
    suite.add("04_structured", "cancel_noop_block", format_case([5], 0, ["INCREASE", "DECREASE", "DEEP", "FLOAT", "*****"]))

    suite.add("05_adversarial", "muladd_wrap_odd_neg1_max", format_case([1, 0], 0, ["CHECKPOINT", "INCREASE", "DEEP", "INCREASE", "FLOAT", "MEMORY", "*****"]), expected=format_eval([0, -1], 0) + "\n")
    suite.add("05_adversarial", "muladd_i32max_copy", format_case([2147483647, 0], 0, ["CHECKPOINT", "DECREASE", "DEEP", "INCREASE", "FLOAT", "MEMORY", "*****"]), expected=format_eval([0, 2147483647], 0) + "\n")
    suite.add("05_adversarial", "muladd_i32min_clear", format_case([-2147483648], 0, ["CHECKPOINT", "DECREASE", "MEMORY", "*****"]), expected=format_eval([0], 0) + "\n")
    suite.add("05_adversarial", "muladd_i32min_copy", format_case([-2147483648, 0], 0, ["CHECKPOINT", "DECREASE", "DEEP", "INCREASE", "FLOAT", "MEMORY", "*****"]), expected=format_eval([0, -2147483648], 0) + "\n")
    suite.add("05_adversarial", "muladd_step_plus3_wrap", format_case([-1, 0], 0, ["CHECKPOINT", "INCREASE", "INCREASE", "INCREASE", "DEEP", "INCREASE", "FLOAT", "MEMORY", "*****"]), expected=format_eval([0, -1431655765], 0) + "\n")
    suite.add("05_adversarial", "muladd_step_minus2_i32min", format_case([-2147483648, 0], 0, ["CHECKPOINT", "DECREASE", "DECREASE", "DEEP", "INCREASE", "FLOAT", "MEMORY", "*****"]), expected=format_eval([0, 1073741824], 0) + "\n")
    suite.add("05_adversarial", "skip_inner_loop_max_visit", format_case([0, 1], 0, ["CHECKPOINT", "DEEP", "DEEP", "CHECKPOINT", "DECREASE", "MEMORY", "FLOAT", "FLOAT", "MEMORY", "DEEP", "CHECKPOINT", "DECREASE", "DEEP", "DEEP", "FLOAT", "FLOAT", "MEMORY", "*****"]))
    suite.add("05_adversarial", "scan_right_touches_deepest", format_case([1, 0], 0, ["CHECKPOINT", "DEEP", "DEEP", "DEEP", "FLOAT", "FLOAT", "MEMORY", "*****"]))
    suite.add("05_adversarial", "nested_skip_inside_entered", format_case([1, 0], 0, ["CHECKPOINT", "DECREASE", "DEEP", "CHECKPOINT", "DEEP", "DEEP", "DEEP", "FLOAT", "FLOAT", "FLOAT", "MEMORY", "FLOAT", "MEMORY", "*****"]))

    suite.random_cases(make_random_program, seeds=32, per_seed=200)

    def make_exhaustive():
        for start_val in range(-2, 3):
            for seq_code in range(16):
                ops = []
                bits = seq_code
                if bits & 1:
                    ops.append("INCREASE")
                    after_val = start_val + 1
                else:
                    ops.append("DECREASE")
                    after_val = start_val - 1
                if bits & 2:
                    ops.extend(["DEEP", "INCREASE", "FLOAT"])
                if bits & 4:
                    if after_val >= 0 and (bits & 1):
                        ops.extend(["CHECKPOINT", "DECREASE", "DEEP", "INCREASE", "FLOAT", "MEMORY"])
                    elif after_val >= 0:
                        ops.extend(["CHECKPOINT", "DECREASE", "MEMORY"])
                    else:
                        ops.extend(["CHECKPOINT", "INCREASE", "MEMORY"])
                if bits & 8:
                    ops.append("*****")
                ops.append("*****")
                yield f"v{start_val + 2}_c{seq_code:02d}", format_case([start_val], 0, ops)

    suite.exhaustive_cases(make_exhaustive)

    max_in_ops = ["INCREASE"] * 998 + ["*****"]
    suite.add("08_max_input", "max_bytes_999_ops", format_case([-2147483648] * 49, 48, max_in_ops, 1))

    max_out_text, max_out_expected = make_max_output_case(9999, 100)
    suite.add("09_max_output", "i32min_100x9999", max_out_text, expected=max_out_expected)

    suite.add(
        "10_format",
        "blank_lines_and_crlf",
        "3 1 8 2\r\n\r\n  10\t-5   0  \r\n\r\nINCREASE\tINCREASE\r\nDEEP   *****\r\n\r\nFLOAT\tDECREASE\r\nMEMORY\t*****\r\n"
        .replace("MEMORY", "DECREASE"),
        raw=True,
        expected=oracle("3 1 8 2\n10 -5 0\nINCREASE INCREASE DEEP ***** FLOAT DECREASE DECREASE *****\n"),
    )
    suite.add(
        "10_format",
        "leading_spaces_irregular_rows",
        "  2   0   6   2 \n  5  9 \n  DEEP\nINCREASE\n*****\nFLOAT\nDECREASE\n*****\n",
    )

    suite.add(
        "11_state",
        "repeated_evaluations_mutate",
        format_case([3, 0], 0, ["*****", "CHECKPOINT", "DECREASE", "DEEP", "INCREASE", "INCREASE", "FLOAT", "*****", "MEMORY", "*****", "INCREASE", "*****"]),
    )
    suite.add(
        "11_state",
        "repeated_loops_clear_reuse",
        format_case([4, 0, 2], 0, ["CHECKPOINT", "DECREASE", "DEEP", "INCREASE", "FLOAT", "MEMORY", "DEEP", "CHECKPOINT", "DECREASE", "DEEP", "INCREASE", "FLOAT", "MEMORY", "*****"]),
    )

    suite.add("12_numeric", "int32_max_overflow_wrap", format_case([2147483647, -2147483648], 0, ["INCREASE", "*****", "DECREASE", "*****", "DEEP", "DECREASE", "*****", "INCREASE", "*****"]))
    suite.add("12_numeric", "double_to_i32min", format_case([1, 0, 0], 0, make_double_actions(31) + ["*****"]), expected=format_eval([-2147483648, 0, 0], 0) + "\n")
    suite.add("12_numeric", "neg_step_wrap_minus1_plus1", format_case([0, 0], 0, ["INCREASE", "CHECKPOINT", "INCREASE", "INCREASE", "INCREASE", "DEEP", "DECREASE", "FLOAT", "MEMORY", "*****"]), expected=format_eval([0, -1431655765], 0) + "\n")
    suite.add("12_numeric", "muladd_step_plus4_valid", format_case([12, 0], 0, ["CHECKPOINT", "INCREASE", "INCREASE", "INCREASE", "INCREASE", "DEEP", "INCREASE", "FLOAT", "MEMORY", "*****"]), expected=format_eval([0, 1073741821], 0) + "\n")
    suite.add("12_numeric", "muladd_step_minus4_valid", format_case([12, 0], 0, ["CHECKPOINT", "DECREASE", "DECREASE", "DECREASE", "DECREASE", "DEEP", "INCREASE", "FLOAT", "MEMORY", "*****"]), expected=format_eval([0, 3], 0) + "\n")

    suite.add("13_long_run", "example4_123456", format_case([0] * 9 + [123456], 9, EX4_ACTIONS, 1), expected=divmod10_expected(123456))
    suite.add("13_long_run", "example4_1234567", format_case([0] * 9 + [1234567], 9, EX4_ACTIONS, 1), expected=divmod10_expected(1234567))

    extreme_text, extreme_expected = make_extreme_case()
    suite.add("14_extreme", "max_m_max_a_max_out", extreme_text, expected=extreme_expected)

    suite.add(
        "15_envelope",
        "no_trailing_newline_leading_zeros_tabs",
        "003\t001\t005\t001\r\n000\t-0000001\t000000002\r\nDEEP\tINCREASE\r\nFLOAT\tFLOAT\t*****",
        raw=True,
        expected=oracle("3 1 5 1\n0 -1 2\nDEEP INCREASE FLOAT FLOAT *****\n"),
    )

    depth_100_ops = ["CHECKPOINT"] * 100 + ["DECREASE", "DEEP", "INCREASE", "FLOAT"] + ["MEMORY"] * 100 + ["*****"]
    suite.add("16_recursion", "nested_depth_100_entered", format_case([3, 0], 0, depth_100_ops))
    suite.add("16_recursion", "nested_depth_100_skipped", format_case([0, 0], 0, depth_100_ops))

    visit_10000_ops = ["CHECKPOINT", "CHECKPOINT", "DECREASE", "DEEP", "INCREASE", "FLOAT", "MEMORY", "DEEP", "DECREASE", "MEMORY", "*****"]
    visit_10000_expected = format_eval([0] * 10001, 10000) + "\n"
    suite.add("17_memory", "visit_10000_cells", format_case([10000], 0, visit_10000_ops, 1), expected=visit_10000_expected)

    suite.skip(
        "18_precision",
        "MOSTYCOD stores only 32-bit signed wrapping integers with unit increment and decrement actions and has no floating-point values or rounding",
    )
    suite.skip(
        "19_collision",
        "MOSTYCOD uses a positional integer-indexed mind array with no string keys, hashing, or hash-table lookups anywhere in the specification",
    )
    suite.skip(
        "20_heuristic_trap",
        "MOSTYCOD is a deterministic instruction-stream simulation with one exact state transition per action and no optimization or greedy choice",
    )

    suite.write()


if __name__ == "__main__":
    build_suite()
