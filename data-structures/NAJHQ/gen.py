from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_INPUT_BYTES = 31000252
MAX_OUTPUT_BYTES = 14850090
MAX_VAL = 1000000000
MAX_N = 100000
MAX_Q = 100000

SAMPLE_INPUT = """2
10 3 3
find 4
add 3 7 3
find 5
10 10 3
find 4
add 3 7 2
find 6
minus 3 4 1
find 4
addin 4 5
find 4
minusin 4 2
find 4
find 10
"""


def brute_case(size, init_val, ops):
    values = [init_val] * (size + 1)
    answers = []
    for op in ops:
        cmd = op[0]
        if cmd == "add":
            left, right, delta = op[1], op[2], op[3]
            for idx in range(left, right + 1):
                values[idx] += delta
        elif cmd == "minus":
            left, right, delta = op[1], op[2], op[3]
            for idx in range(left, right + 1):
                values[idx] -= delta
        elif cmd == "addin":
            values[op[1]] += op[2]
        elif cmd == "minusin":
            values[op[1]] -= op[2]
        elif cmd == "reset":
            values[op[1]] = op[2]
        elif cmd == "find":
            answers.append(str(values[op[1]]))
    return answers


def segtree_case(size, init_val, ops):
    if not any(op[0] == "find" for op in ops):
        return []
    tree_size = 1
    while tree_size < size:
        tree_size <<= 1
    tree = [0] * (tree_size * 2)
    answers = []
    for op in ops:
        cmd = op[0]
        if cmd == "add" or cmd == "minus":
            delta = op[3] if cmd == "add" else -op[3]
            left = op[1] - 1 + tree_size
            right = op[2] - 1 + tree_size
            while left <= right:
                if left & 1:
                    tree[left] += delta
                    left += 1
                if not (right & 1):
                    tree[right] += delta
                    right -= 1
                left >>= 1
                right >>= 1
        elif cmd == "addin" or cmd == "minusin":
            delta = op[2] if cmd == "addin" else -op[2]
            tree[op[1] - 1 + tree_size] += delta
        elif cmd == "reset":
            node = op[1] - 1 + tree_size
            cur = init_val
            walk = node
            while walk > 0:
                cur += tree[walk]
                walk >>= 1
            tree[node] += op[2] - cur
        elif cmd == "find":
            walk = op[1] - 1 + tree_size
            cur = init_val
            while walk > 0:
                cur += tree[walk]
                walk >>= 1
            answers.append(str(cur))
    return answers


def parse_tokens(text):
    return text.split()


def oracle(text):
    tokens = parse_tokens(text)
    if not tokens:
        return ""
    pos = 0
    case_count = int(tokens[pos])
    pos += 1
    chunks = []
    for case_num in range(1, case_count + 1):
        size = int(tokens[pos])
        query_count = int(tokens[pos + 1])
        init_val = int(tokens[pos + 2])
        pos += 3
        ops = []
        range_work = 0
        has_find = False
        for _ in range(query_count):
            cmd = tokens[pos]
            pos += 1
            if cmd == "add" or cmd == "minus":
                left = int(tokens[pos])
                right = int(tokens[pos + 1])
                val = int(tokens[pos + 2])
                pos += 3
                ops.append((cmd, left, right, val))
                range_work += right - left + 1
            elif cmd == "addin" or cmd == "minusin" or cmd == "reset":
                idx = int(tokens[pos])
                val = int(tokens[pos + 1])
                pos += 2
                ops.append((cmd, idx, val))
            elif cmd == "find":
                idx = int(tokens[pos])
                pos += 1
                ops.append((cmd, idx))
                has_find = True
            else:
                raise ValueError(f"unknown command: {cmd}")
        if not has_find:
            answers = []
        elif range_work <= 200000:
            answers = brute_case(size, init_val, ops)
        else:
            answers = segtree_case(size, init_val, ops)
        prefix = f"\nCase #{case_num}\n" if case_num > 1 else f"Case #{case_num}\n"
        if answers:
            chunks.append(prefix + "\n".join(answers) + "\n")
        else:
            chunks.append(prefix)
    return "".join(chunks)


def format_case(size, init_val, lines):
    return f"{size} {len(lines)} {init_val}\n" + "\n".join(lines) + "\n"


def format_suite(cases):
    return f"{len(cases)}\n" + "".join(cases)


def make_random_case(rng, size, query_count, max_val, reset_bias=False):
    init_val = rng.randint(0, max_val)
    lines = []
    for _ in range(query_count):
        roll = rng.randint(0, 99)
        if reset_bias and roll < 30:
            cmd = "reset"
        elif roll < 20:
            cmd = "add"
        elif roll < 40:
            cmd = "minus"
        elif roll < 54:
            cmd = "addin"
        elif roll < 68:
            cmd = "minusin"
        elif roll < 80:
            cmd = "reset"
        else:
            cmd = "find"
        if cmd == "add" or cmd == "minus":
            left = rng.randint(1, size)
            right = rng.randint(left, size)
            val = rng.randint(0, max_val)
            lines.append(f"{cmd} {left} {right} {val}")
        elif cmd == "addin" or cmd == "minusin" or cmd == "reset":
            idx = rng.randint(1, size)
            val = rng.randint(0, max_val)
            lines.append(f"{cmd} {idx} {val}")
        else:
            idx = rng.randint(1, size)
            lines.append(f"find {idx}")
    if not any(line.startswith("find ") for line in lines):
        lines[-1] = f"find {rng.randint(1, size)}"
    return format_case(size, init_val, lines)


def self_check():
    expected_sample = (
        "Case #1\n3\n6\n\n"
        "Case #2\n3\n5\n4\n9\n7\n3\n"
    )
    assert oracle(SAMPLE_INPUT) == expected_sample
    ops_check = [
        ("add", 1, 5, 10),
        ("minus", 2, 4, 3),
        ("reset", 3, 100),
        ("addin", 3, 7),
        ("minusin", 3, 20),
        ("add", 2, 5, 5),
        ("find", 1),
        ("find", 2),
        ("find", 3),
        ("find", 4),
        ("find", 5),
    ]
    assert brute_case(5, 2, ops_check) == segtree_case(5, 2, ops_check)
    assert brute_case(5, 2, ops_check) == ["12", "14", "92", "14", "17"]
    rng = random.Random(4242)
    for _ in range(5):
        text = make_random_case(rng, 25, 80, 1000)
        tokens = text.split()
        size = int(tokens[0])
        q_count = int(tokens[1])
        init_val = int(tokens[2])
        pos = 3
        ops = []
        for _ in range(q_count):
            cmd = tokens[pos]
            pos += 1
            if cmd in ("add", "minus"):
                ops.append((cmd, int(tokens[pos]), int(tokens[pos + 1]), int(tokens[pos + 2])))
                pos += 3
            elif cmd in ("addin", "minusin", "reset"):
                ops.append((cmd, int(tokens[pos]), int(tokens[pos + 1])))
                pos += 2
            else:
                ops.append((cmd, int(tokens[pos])))
                pos += 1
        assert brute_case(size, init_val, ops) == segtree_case(size, init_val, ops)


def build_suite():
    self_check()
    suite = Suite(
        "NAJHQ",
        oracle,
        HERE,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "n1_q1_find", format_suite([format_case(1, 0, ["find 1"])]))
    suite.add("02_tiny", "n1_q1_add", format_suite([format_case(1, 5, ["add 1 1 1"])]))
    suite.add(
        "02_tiny",
        "n1_all_ops",
        format_suite([
            format_case(1, 0, [
                "find 1",
                "add 1 1 10",
                "find 1",
                "minus 1 1 15",
                "find 1",
                "addin 1 20",
                "find 1",
                "minusin 1 3",
                "find 1",
                "reset 1 7",
                "find 1",
            ])
        ]),
    )
    suite.add(
        "02_tiny",
        "zero_values",
        format_suite([
            format_case(5, 0, [
                "add 1 5 0",
                "minus 2 4 0",
                "addin 3 0",
                "minusin 3 0",
                "reset 1 0",
                "find 1",
                "find 3",
                "find 5",
            ])
        ]),
    )

    suite.add(
        "03_boundary",
        "endpoints_max_n",
        format_suite([
            format_case(MAX_N, 123, [
                "add 1 1 50",
                "add 1 100000 7",
                "minus 100000 100000 20",
                "find 1",
                "find 2",
                "find 99999",
                "find 100000",
                "reset 1 0",
                "reset 100000 1000000000",
                "addin 1 1",
                "minusin 100000 1",
                "find 1",
                "find 100000",
            ])
        ]),
    )
    suite.add(
        "03_boundary",
        "c_k_extremes",
        format_suite([
            format_case(10, MAX_VAL, [
                "find 1",
                f"add 1 10 {MAX_VAL}",
                "find 5",
                f"minus 1 10 {MAX_VAL}",
                f"minus 1 10 {MAX_VAL}",
                f"minus 1 10 {MAX_VAL}",
                "find 5",
                "reset 5 0",
                "find 5",
                f"reset 5 {MAX_VAL}",
                "find 5",
            ])
        ]),
    )
    suite.add(
        "03_boundary",
        "reset_neighbor_isolation",
        format_suite([
            format_case(8, 10, [
                "add 2 6 100",
                "reset 4 0",
                "add 3 5 5",
                "minus 4 4 2",
                "find 1",
                "find 2",
                "find 3",
                "find 4",
                "find 5",
                "find 6",
                "find 7",
            ])
        ]),
    )
    suite.add(
        "03_boundary",
        "t_ten_tiny",
        format_suite([
            format_case(1, idx, [f"add 1 1 {idx}", "find 1"]) for idx in range(1, 11)
        ]),
    )

    lines_alt = []
    for idx in range(1, 101):
        lines_alt.append(f"add 1 100 {idx}" if idx & 1 else f"minus 1 100 {idx}")
    for idx in (1, 25, 50, 75, 100):
        lines_alt.append(f"find {idx}")
    suite.add("04_structured", "alternating_full", format_suite([format_case(100, 50, lines_alt)]))

    lines_nest = []
    for step in range(1, 41):
        lines_nest.append(f"add {step} {101 - step} {step * 3}")
    for step in range(1, 101, 5):
        lines_nest.append(f"find {step}")
    suite.add("04_structured", "nested_ranges", format_suite([format_case(100, 0, lines_nest)]))

    lines_sweep = []
    for idx in range(1, 51):
        lines_sweep.append(f"add 1 {idx} 10")
        lines_sweep.append(f"minus {idx} 50 4")
    for idx in range(1, 51):
        lines_sweep.append(f"find {idx}")
    suite.add("04_structured", "prefix_suffix_sweep", format_suite([format_case(50, 20, lines_sweep)]))

    lines_reset = []
    for idx in range(1, 51):
        lines_reset.append(f"reset {idx} {idx * 100}")
    for idx in range(50, 0, -1):
        lines_reset.append(f"reset {idx} {idx}")
    for idx in range(1, 51):
        lines_reset.append(f"find {idx}")
    suite.add("04_structured", "reverse_reset_all", format_suite([format_case(50, 999, lines_reset)]))

    powers = [1, 2, 3, 4, 7, 8, 15, 16, 31, 32, 63, 64, 127, 128, 255, 256, 1023, 1024, 32767, 32768, 65535, 65536, 99999, 100000]
    lines_pow = []
    for idx, pos in enumerate(powers):
        lines_pow.append(f"add {pos} {MAX_N} {idx + 1}")
        lines_pow.append(f"minus 1 {pos} {idx + 2}")
        lines_pow.append(f"reset {pos} {idx * 1000000}")
        lines_pow.append(f"addin {pos} {idx + 5}")
        lines_pow.append(f"minusin {pos} {idx + 1}")
    for pos in powers:
        lines_pow.append(f"find {pos}")
    suite.add("05_adversarial", "bit_power_boundaries", format_suite([format_case(MAX_N, 777, lines_pow)]))

    lines_inter = []
    for step in range(1, 2001):
        val = step * 100000
        if step % 3 == 0:
            lines_inter.append(f"add 1 {MAX_N} {val}")
        elif step % 3 == 1:
            lines_inter.append(f"minus 1 {MAX_N} {val}")
        else:
            lines_inter.append(f"reset 50000 {val}")
            lines_inter.append("find 50000")
            lines_inter.append("find 49999")
            lines_inter.append("find 50001")
    suite.add("05_adversarial", "interleaved_reset_full", format_suite([format_case(MAX_N, 1, lines_inter)]))

    def make_random_block(rng, per_seed):
        size_choices = (1, 2, 7, 16, 100, 500, 2000, 10000)
        case_count = 2
        cases = []
        for idx in range(case_count):
            size = rng.choice(size_choices)
            val_cap = MAX_VAL if idx == 0 else rng.choice((1, 5, 100, 100000))
            cases.append(make_random_case(rng, size, per_seed // case_count, val_cap, reset_bias=(idx == 1)))
        return format_suite(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        items = []
        op_templates = (
            ("add12", "add 1 2 1"),
            ("add11", "add 1 1 1"),
            ("min12", "minus 1 2 1"),
            ("adin2", "addin 2 1"),
            ("mnin1", "minusin 1 1"),
            ("rst1", "reset 1 0"),
            ("rst2", "reset 2 3"),
        )
        for init_val in (0, 2):
            for first_name, first_line in op_templates:
                for second_name, second_line in op_templates:
                    label = f"n2_c{init_val}_{first_name}_{second_name}"
                    text = format_suite([
                        format_case(2, init_val, [first_line, second_line, "find 1", "find 2"])
                    ])
                    items.append((label, text))
        return items[:12]

    suite.exhaustive_cases(make_exhaustive)

    max_in_case = f"{MAX_N} {MAX_Q} {MAX_VAL}\n" + ("minus 100000 100000 1000000000\n" * MAX_Q)
    suite.add("08_max_input", "ten_by_100k_minus", "10\n" + max_in_case * 10)

    max_out_case = f"{MAX_N} {MAX_Q} 0\n" + ("minus 1 1 1000000000\n" * 1000) + ("find 1\n" * 99000)
    suite.add("09_max_output", "ten_by_99k_neg_find", "10\n" + max_out_case * 10)

    suite.add(
        "10_format",
        "blank_lines_spaces",
        "\n2\n\n  5   4   10  \n\n  add   1   3   5 \n  find   2\n  reset   2   99\n  find   2\n\n\n  3  2  0\n  minusin  3  4\n  find  3\n\n",
        expected="Case #1\n15\n99\n\nCase #2\n-4\n",
    )
    suite.add(
        "10_format",
        "crlf_newlines",
        "2\r\n3 2 1\r\nadd 1 3 4\r\nfind 2\r\n3 2 9\r\nminus 2 3 10\r\nfind 3\r\n",
        expected="Case #1\n5\n\nCase #2\n-1\n",
        raw=True,
    )
    suite.add(
        "10_format",
        "mixed_no_find_cases",
        format_suite([
            format_case(5, 0, ["add 1 5 3"]),
            format_case(5, 2, ["find 1"]),
            format_case(5, 0, ["reset 3 9"]),
            format_case(5, 4, ["minusin 2 10", "find 2"]),
        ]),
    )

    state_cases = []
    for idx in range(10):
        size = (100000 if idx % 3 == 0 else (1 if idx % 3 == 1 else 50))
        lines = [f"add 1 {size} 1000000", f"addin {size} 77", f"find {size}"]
        if size > 1:
            lines.append("reset 1 5")
            lines.append("find 1")
        state_cases.append(format_case(size, idx * 10, lines))
    suite.add("11_state", "varying_n_no_leak", format_suite(state_cases))

    identical = format_case(10, 5, [
        "add 2 8 100",
        "minus 4 6 30",
        "addin 5 7",
        "minusin 5 2",
        "reset 6 1",
        "find 1",
        "find 5",
        "find 6",
    ])
    suite.add("11_state", "repeated_identical_ten", format_suite([identical] * 10))

    pos_lines = [f"add 1 5 {MAX_VAL}"] * 10000 + ["find 1", "find 5"]
    suite.add("12_numeric", "large_positive_sum", format_suite([format_case(5, MAX_VAL, pos_lines)]))

    neg_lines = [f"minus 1 5 {MAX_VAL}"] * 10000 + ["find 1", "find 5"]
    suite.add("12_numeric", "large_negative_sum", format_suite([format_case(5, 0, neg_lines)]))

    suite.add(
        "12_numeric",
        "int32_crossings",
        format_suite([
            format_case(4, 0, [
                "add 1 4 1000000000",
                "add 1 4 1000000000",
                "add 1 4 147483647",
                "find 1",
                "addin 1 1",
                "find 1",
                "add 2 2 1000000000",
                "add 2 2 1000000000",
                "add 2 2 147483649",
                "find 2",
                "minus 3 3 1000000000",
                "minus 3 3 1000000000",
                "minus 3 3 1000000000",
                "minus 3 3 1000000000",
                "minus 3 3 294967295",
                "find 3",
                "minusin 3 1",
                "find 3",
                "minusin 3 1",
                "find 3",
            ])
        ]),
    )

    rng_long = random.Random(20261313)
    single_heavy_lines = []
    for step in range(80000):
        roll = step % 6
        if roll == 0:
            left = rng_long.randint(1, 50000)
            right = rng_long.randint(50001, MAX_N)
            single_heavy_lines.append(f"add {left} {right} {rng_long.randint(0, MAX_VAL)}")
        elif roll == 1:
            left = rng_long.randint(1, 50000)
            right = rng_long.randint(50001, MAX_N)
            single_heavy_lines.append(f"minus {left} {right} {rng_long.randint(0, MAX_VAL)}")
        elif roll == 2:
            single_heavy_lines.append(f"addin {rng_long.randint(1, MAX_N)} {rng_long.randint(0, MAX_VAL)}")
        elif roll == 3:
            single_heavy_lines.append(f"minusin {rng_long.randint(1, MAX_N)} {rng_long.randint(0, MAX_VAL)}")
        elif roll == 4:
            single_heavy_lines.append(f"reset {rng_long.randint(1, MAX_N)} {rng_long.randint(0, MAX_VAL)}")
        else:
            single_heavy_lines.append(f"find {rng_long.randint(1, MAX_N)}")
    suite.add("13_long_run", "heavy_mixed_80k", format_suite([format_case(MAX_N, MAX_VAL, single_heavy_lines)]))

    rng_ten = random.Random(20261314)
    ten_cases = [make_random_case(rng_ten, MAX_N, 15000, MAX_VAL, reset_bias=(i % 2 == 0)) for i in range(10)]
    suite.add("13_long_run", "ten_cases_15k_mixed", format_suite(ten_cases))

    rng_ext = random.Random(20261414)
    ext_cases = []
    for _ in range(10):
        lines = []
        for step in range(10000):
            mode = step % 5
            if mode == 0:
                lines.append(f"add 1 {MAX_N} {MAX_VAL}")
            elif mode == 1:
                lines.append(f"minus 1 {MAX_N} {MAX_VAL}")
            elif mode == 2:
                lines.append(f"reset {rng_ext.randint(1, MAX_N)} {MAX_VAL}")
            elif mode == 3:
                lines.append(f"minusin {rng_ext.randint(1, MAX_N)} {MAX_VAL}")
            else:
                lines.append(f"find {rng_ext.randint(1, MAX_N)}")
        ext_cases.append(format_case(MAX_N, MAX_VAL, lines))
    suite.add("14_extreme", "combined_max_ten_cases", format_suite(ext_cases))

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "1\n4 3 10\nadd 1 4 5\nminusin 2 3\nfind 2",
        expected="Case #1\n12\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "leading_zeros",
        "01\n00005 00004 0000007\nadd 01 05 00003\nminus 002 004 001\nreset 003 000000\nfind 00003\n",
        expected="Case #1\n0\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "tabs_and_trailing_spaces",
        "1\t \r\n5\t4\t2   \r\nadd\t1\t5\t8\t\r\naddin\t4\t5  \r\nfind\t4\t\r\nfind\t1   \r\n",
        expected="Case #1\n15\n10\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "blank_whitespace_lines",
        "   \n\t\n2\n  \n3 2 1\n\t\nadd 1 2 4\n   \nfind 2\n\t \n3 2 5\nminus 1 3 10\nfind 3\n  ",
        expected="Case #1\n5\n\nCase #2\n-5\n",
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "Flat array queries require no recursion; the statement defines only point and range updates on a linear 1-indexed array.",
    )

    mem_lines = [
        f"add 1 {MAX_N} 1",
        f"add 1 1 2",
        f"add {MAX_N} {MAX_N} 3",
        f"addin {MAX_N // 2} 4",
        f"reset {MAX_N} 999999",
        "find 1",
        f"find {MAX_N // 2}",
        f"find {MAX_N}",
    ]
    suite.add("17_memory", "full_100k_array_bounds", format_suite([format_case(MAX_N, 10, mem_lines)]))

    suite.skip(
        "18_precision",
        "All inputs and operations use exact integer addition, subtraction, and assignment with no floating-point values or rounding.",
    )
    suite.skip(
        "19_collision",
        "Array indices are dense integers from 1 to N, so the solution uses direct flat array indexing with no hash containers.",
    )
    suite.skip(
        "20_heuristic_trap",
        "Every query is a deterministic state update or lookup on the array with no optimization objective or heuristic choice.",
    )

    return suite.write()


if __name__ == "__main__":
    report = build_suite()
    print(
        f"NAJHQ suite: level={report['suite_level']} cases={report['case_count']} "
        f"seeds={report['random_seed_count']} "
        f"in={report['total_input_bytes']}B out={report['total_output_bytes']}B"
    )
