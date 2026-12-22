#!/usr/bin/env python3
from __future__ import annotations

import random
import string
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

ALPHABET = string.ascii_lowercase
SHIFT_TABLE = bytes.maketrans(
    b"abcdefghijklmnopqrstuvwxyz",
    b"bcdefghijklmnopqrstuvwxyza",
)
MAX_STRING_LEN = 100000
MAX_OPS = 100000
MAX_CASES = 100
MAX_INPUT_TARGET = 10000000
MAX_OUTPUT_TARGET = 10000100

SAMPLE_INPUT = """4
alazareselfacil 1
3 5 8 15
alazareselfacil 2
3 5 8 15
3 5 8 15
aa 1
1 1 2 2
zabcdefghi 5
1 1 10 10
1 5 6 10
2 4 7 9
1 1 2 10
1 8 9 10
"""

SAMPLE_OUTPUT = """almjdbgmftrebab
alcbcfsugnbgekn
bb
defghgjklm
"""


def run_case(initial_text: str, operations: list[tuple[int, int, int, int]]) -> str:
    buffer = bytearray(initial_text.encode("ascii"))
    for left_start, left_end, right_start, right_end in operations:
        left_slice = buffer[left_start - 1 : left_end][::-1].translate(SHIFT_TABLE)
        right_slice = buffer[right_start - 1 : right_end][::-1].translate(SHIFT_TABLE)
        middle_slice = buffer[left_end : right_start - 1]
        buffer[left_start - 1 : right_end] = right_slice + middle_slice + left_slice
    return buffer.decode("ascii")


def oracle(text: str) -> str:
    tokens = text.split()
    case_count = int(tokens[0])
    cursor = 1
    outputs: list[str] = []
    for _ in range(case_count):
        word = tokens[cursor]
        op_count = int(tokens[cursor + 1])
        cursor += 2
        ops: list[tuple[int, int, int, int]] = []
        for _ in range(op_count):
            left_start = int(tokens[cursor])
            left_end = int(tokens[cursor + 1])
            right_start = int(tokens[cursor + 2])
            right_end = int(tokens[cursor + 3])
            cursor += 4
            ops.append((left_start, left_end, right_start, right_end))
        outputs.append(run_case(word, ops))
    return "\n".join(outputs) + "\n"


def check_oracle() -> None:
    assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
    assert run_case("az", [(1, 1, 2, 2)]) == "ab"
    assert run_case("ab", [(1, 1, 2, 2)] * 26) == "ab"
    assert run_case("abcde", [(1, 2, 3, 5)]) == "fedcb"


def format_case(word: str, ops: list[tuple[int, int, int, int]]) -> str:
    lines = [f"{word} {len(ops)}"]
    lines.extend(f"{i} {j} {k} {l}" for i, j, k, l in ops)
    return "\n".join(lines)


def format_suite(cases: list[tuple[str, list[tuple[int, int, int, int]]]]) -> str:
    lines = [str(len(cases))]
    for word, ops in cases:
        lines.append(format_case(word, ops))
    return "\n".join(lines) + "\n"


def random_op(rng: random.Random, word_len: int) -> tuple[int, int, int, int]:
    mode = rng.randrange(5)
    if mode == 0:
        cut = rng.randint(1, word_len - 1)
        left_start = rng.randint(1, cut)
        right_end = rng.randint(cut + 1, word_len)
        return (left_start, cut, cut + 1, right_end)
    if mode == 1:
        pos_a = rng.randint(1, word_len - 1)
        pos_b = rng.randint(pos_a + 1, word_len)
        return (pos_a, pos_a, pos_b, pos_b)
    if mode == 2:
        pts = sorted(rng.sample(range(1, word_len + 1), 4)) if word_len >= 4 else [1, 1, word_len, word_len]
        return (pts[0], pts[1], pts[2], pts[3])
    left_start = rng.randint(1, word_len - 1)
    right_end = rng.randint(left_start + 1, word_len)
    if right_end == left_start + 1:
        return (left_start, left_start, right_end, right_end)
    left_end = rng.randint(left_start, right_end - 1)
    right_start = rng.randint(left_end + 1, right_end)
    return (left_start, left_end, right_start, right_end)


def random_word(rng: random.Random, length: int) -> str:
    return "".join(rng.choices(ALPHABET, k=length))


def make_random_block(rng: random.Random, per_seed: int) -> str:
    cases: list[tuple[str, list[tuple[int, int, int, int]]]] = []
    remaining = per_seed
    while remaining > 0:
        op_count = min(remaining, rng.randint(1, 35))
        word_len = rng.choice([2, 3, 4, 5, 10, 25, 60, 120, 400])
        if rng.random() < 0.15:
            word = "z" * word_len
        elif rng.random() < 0.15:
            word = "a" * word_len
        else:
            word = random_word(rng, word_len)
        ops = [random_op(rng, word_len) for _ in range(op_count)]
        cases.append((word, ops))
        remaining -= op_count
    return format_suite(cases)


def make_exhaustive() -> list[tuple[str, str]]:
    cases: list[tuple[str, str]] = []
    for length, word in [(2, "az"), (3, "amz")]:
        idx = 0
        for i in range(1, length):
            for j in range(i, length):
                for k in range(j + 1, length + 1):
                    for l in range(k, length + 1):
                        cases.append((f"n{length}_{idx:02d}", format_suite([(word, [(i, j, k, l)])])))
                        idx += 1
    four_cases: list[tuple[str, list[tuple[int, int, int, int]]]] = []
    for i in range(1, 4):
        for j in range(i, 4):
            for k in range(j + 1, 5):
                for l in range(k, 5):
                    four_cases.append(("abmz", [(i, j, k, l)]))
    cases.append(("n4_all", format_suite(four_cases)))
    five_ops: list[tuple[int, int, int, int]] = []
    for i in range(1, 5):
        for j in range(i, 5):
            for k in range(j + 1, 6):
                for l in range(k, 6):
                    five_ops.append((i, j, k, l))
    cases.append(("n5_chain", format_suite([("azbmy", five_ops)])))
    return cases


def repeating_word(pattern: str, length: int) -> str:
    repeats = (length + len(pattern) - 1) // len(pattern)
    return (pattern * repeats)[:length]


def build_suite() -> Suite:
    check_oracle()
    suite = Suite(
        "TAP2014K",
        oracle,
        HERE,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )
    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "len2_once", format_suite([("qz", [(1, 1, 2, 2)])]))
    suite.add("02_tiny", "len2_twice", format_suite([("qz", [(1, 1, 2, 2), (1, 1, 2, 2)])]))
    suite.add("02_tiny", "len2_cycle26", format_suite([("za", [(1, 1, 2, 2)] * 26)]))
    suite.add("02_tiny", "len2_cycle27", format_suite([("za", [(1, 1, 2, 2)] * 27)]))
    suite.add("02_tiny", "len3_edges", format_suite([
        ("abz", [(1, 1, 3, 3)]),
        ("abz", [(1, 1, 2, 3)]),
        ("abz", [(1, 2, 3, 3)]),
    ]))

    suite.add("03_boundary", "single_endpoints", format_suite([
        ("abcdefghij", [(1, 1, 10, 10), (1, 1, 2, 2), (9, 9, 10, 10)]),
    ]))
    suite.add("03_boundary", "adjacent_full", format_suite([
        (repeating_word("abcdefghijklmnop", 1000), [(1, 500, 501, 1000), (1, 1, 2, 1000), (1, 999, 1000, 1000)]),
    ]))
    suite.add("03_boundary", "min_len_max_ops", format_suite([
        ("az", [(1, 1, 2, 2)] * MAX_OPS),
    ]))
    suite.add("03_boundary", "max_len_one_op", format_suite([
        (repeating_word(ALPHABET, MAX_STRING_LEN), [(1, 50000, 50001, MAX_STRING_LEN)]),
    ]))

    suite.add("04_structured", "all_a", format_suite([("a" * 500, [(1, 200, 301, 500)] * 27)]))
    suite.add("04_structured", "all_z", format_suite([("z" * 500, [(1, 250, 251, 500)] * 52)]))
    suite.add("04_structured", "alternating_az", format_suite([
        (repeating_word("az", 1000), [(100, 300, 600, 900)] * 40),
    ]))
    suite.add("04_structured", "sorted_and_reversed", format_suite([
        (repeating_word(ALPHABET, 260), [(1, 130, 131, 260), (20, 80, 150, 240)]),
        (repeating_word(ALPHABET[::-1], 260), [(1, 130, 131, 260), (20, 80, 150, 240)]),
    ]))

    adv_rng = random.Random(20261401)
    rebuild_ops: list[tuple[int, int, int, int]] = []
    for step in range(420):
        pos = (step * 233) % 99000 + 1
        rebuild_ops.append((pos, pos + 20, pos + 50, pos + 90))
    suite.add("05_adversarial", "rebuild_threshold", format_suite([
        (repeating_word(ALPHABET, MAX_STRING_LEN), rebuild_ops),
    ]))
    nested_ops: list[tuple[int, int, int, int]] = []
    for step in range(500):
        span = 1 + (step % 490)
        nested_ops.append((1, span, 1000 - span + 1, 1000))
    suite.add("05_adversarial", "nested_reversed_splits", format_suite([
        (random_word(adv_rng, 1000), nested_ops),
    ]))
    repeat_block_ops = [(3, 400, 600, 998), (1, 500, 501, 1000), (250, 250, 750, 750)] * 400
    suite.add("05_adversarial", "repeated_overlap", format_suite([
        (repeating_word("qwertyz", 1000), repeat_block_ops),
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(make_exhaustive)

    max_in_rng = random.Random(20261408)
    max_in_cases = [
        ("z" * MAX_STRING_LEN, [random_op(max_in_rng, MAX_STRING_LEN)])
        for _ in range(MAX_CASES)
    ]
    suite.add("08_max_input", "t100_max_len_z", format_suite(max_in_cases))

    max_out_rng = random.Random(20261409)
    max_out_cases = [
        (repeating_word(ALPHABET, MAX_STRING_LEN), [(1, 50000 - idx * 100, 50001 + idx * 100, MAX_STRING_LEN)])
        for idx in range(MAX_CASES)
    ]
    for idx in range(10):
        max_out_cases[idx] = (
            repeating_word("zyxwvutsrqponmlkjihgfedcba", MAX_STRING_LEN),
            [random_op(max_out_rng, MAX_STRING_LEN)],
        )
    suite.add("09_max_output", "t100_max_len_mix", format_suite(max_out_cases))

    fmt_text = (
        "\n  3  \n\n"
        "  alazareselfacil   1  \n"
        "  3   5   8   15  \n\n\n"
        "  aa  2 \n"
        " 1 1 2 2 \n"
        " 1   1   2   2 \n\n"
        " zabcdefghi   1 \n"
        " 1 5 6 10 \n\n"
    )
    suite.add("10_format", "blank_and_spaces", fmt_text)

    state_rng = random.Random(20261411)
    suite.add("11_state", "mixed_sizes_and_repeats", format_suite([
        ("alazareselfacil", [(3, 5, 8, 15)]),
        (repeating_word(ALPHABET, 2000), [random_op(state_rng, 2000) for _ in range(300)]),
        ("alazareselfacil", [(3, 5, 8, 15)]),
        ("za", [(1, 1, 2, 2)] * 5),
        (repeating_word("azby", 5000), [random_op(state_rng, 5000) for _ in range(450)]),
        ("za", [(1, 1, 2, 2)] * 5),
    ]))

    suite.add("12_numeric", "mod26_wrap_edges", format_suite([
        (ALPHABET, [(1, 13, 14, 26)] * 25),
        (ALPHABET, [(1, 13, 14, 26)] * 26),
        (ALPHABET, [(1, 13, 14, 26)] * 27),
        (ALPHABET, [(1, 13, 14, 26)] * 51),
        (ALPHABET, [(1, 13, 14, 26)] * 52),
        (ALPHABET, [(1, 13, 14, 26)] * 53),
    ]))

    long_rng = random.Random(20261413)
    long_ops = [random_op(long_rng, MAX_STRING_LEN) for _ in range(MAX_OPS)]
    suite.add("13_long_run", "max_n_max_len_random", format_suite([
        (repeating_word(ALPHABET, MAX_STRING_LEN), long_ops),
    ]))
    alt_ops: list[tuple[int, int, int, int]] = []
    for step in range(MAX_OPS):
        left = 1 + (step * 7) % 40000
        alt_ops.append((left, left + 1000, 99999 - (step * 5) % 40000, MAX_STRING_LEN))
    suite.add("13_long_run", "max_n_max_len_sweep", format_suite([
        (repeating_word("abcdefghijz", MAX_STRING_LEN), alt_ops),
    ]))

    ext_rng = random.Random(20261414)
    ext_ops: list[tuple[int, int, int, int]] = []
    for _ in range(MAX_OPS):
        i = ext_rng.randint(1, 200)
        j = ext_rng.randint(48000, 49999)
        k = ext_rng.randint(50001, 52000)
        l = ext_rng.randint(99800, MAX_STRING_LEN)
        ext_ops.append((i, j, k, l))
    suite.add("14_extreme", "max_len_max_ops_wide_z", format_suite([
        (repeating_word("zzzyxab", MAX_STRING_LEN), ext_ops),
    ]))

    env_crlf = "2\r\nalazareselfacil\t1\r\n3\t5\t8\t15\r\naa 1\r\n1 1 2 2\r\n"
    suite.add("15_envelope", "crlf_and_tabs", env_crlf, expected=oracle(env_crlf), raw=True)
    env_no_eof = "002\n  alazareselfacil  01 \n 03 05 08 015 \n\n  aa 001  \n 01 01 02 02"
    suite.add("15_envelope", "leading_zeros_no_nl", env_no_eof, expected=oracle(env_no_eof), raw=True)
    env_big_token = f"1\n{repeating_word('abz', MAX_STRING_LEN)} 1\n1 1 {MAX_STRING_LEN} {MAX_STRING_LEN}"
    suite.add("15_envelope", "max_token_no_nl", env_big_token, expected=oracle(env_big_token), raw=True)

    mem_rng = random.Random(20261417)
    suite.add("17_memory", "max_buffers_multi_case", format_suite([
        (repeating_word(ALPHABET, MAX_STRING_LEN), [random_op(mem_rng, MAX_STRING_LEN) for _ in range(1500)]),
        (repeating_word(ALPHABET[::-1], MAX_STRING_LEN), [random_op(mem_rng, MAX_STRING_LEN) for _ in range(1500)]),
    ]))

    suite.skip(
        "16_recursion",
        "The statement specifies an iterative sequence of substring operations with no tree or graph requiring recursion.",
    )
    suite.skip(
        "18_precision",
        "All positions, lengths, counts, and alphabet shifts are exact integers modulo 26 with no floating-point arithmetic.",
    )
    suite.skip(
        "19_collision",
        "The statement applies positional substring updates to lowercase letters and needs no hash table or key lookup.",
    )
    suite.skip(
        "20_heuristic_trap",
        "Every operation executes deterministically in exact input order with no optimization or greedy choice.",
    )

    return suite


def main() -> None:
    suite = build_suite()
    report = suite.write()
    print(
        f"wrote {report['case_count']} cases "
        f"({report['total_input_bytes']}B in, {report['total_output_bytes']}B out)"
    )


if __name__ == "__main__":
    main()
