#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
while ROOT != ROOT.parent and not (ROOT / "skills" / "spoj").is_dir():
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def apply_swap(seq, left_start, left_end, right_end):
    return (
        seq[:left_start - 1]
        + seq[left_end:right_end]
        + seq[left_start - 1:left_end]
        + seq[right_end:]
    )


def verify_plan(length, ops):
    if len(ops) > 50:
        raise ValueError(f"n={length}: {len(ops)} operations exceed limit 50")
    seq = list(range(length, 0, -1))
    for left_start, left_end, right_end in ops:
        if not (1 <= left_start <= left_end < right_end <= length):
            raise ValueError(f"n={length}: invalid op {(left_start, left_end, right_end)}")
        seq = apply_swap(seq, left_start, left_end, right_end)
    if seq != list(range(1, length + 1)):
        raise ValueError(f"n={length}: final sequence {seq} is not sorted")


def build_odd_plan(odd_len):
    half = odd_len // 2
    ops = [(half, 2 * half - 1, odd_len), (1, half, odd_len - 1)]
    for pos in range(half, 1, -1):
        ops.append((pos, pos + 1, pos + half + 1))
    return ops


def build_plan(length):
    if length == 2:
        return [(1, 1, 2)]
    if length % 2 == 0:
        return [(1, 1, length)] + build_odd_plan(length - 1)
    return build_odd_plan(length)


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    length = int(tokens[0])
    ops = build_plan(length)
    verify_plan(length, ops)
    return "".join(f"{a} {b} {c}\n" for a, b, c in ops)


def self_check():
    sample_out = oracle("5\n")
    assert sample_out == "2 3 5\n1 2 4\n2 3 5\n"
    for length in range(2, 100):
        ops = build_plan(length)
        verify_plan(length, ops)
    assert max(len(build_plan(n)) for n in range(2, 100)) == 50
    assert build_plan(2) == [(1, 1, 2)]


def main():
    self_check()
    suite = Suite(
        "REVSEQ",
        oracle,
        Path(__file__).resolve().parent,
        level=2,
        max_input_bytes=3,
        max_output_bytes=434,
    )
    used = set()

    suite.sample("5")
    used.add(5)

    for val in (2, 3, 4):
        suite.add("02_tiny", f"n{val}", str(val))
        used.add(val)

    for val in (6, 7, 96, 97):
        suite.add("03_boundary", f"n{val}", str(val))
        used.add(val)

    for val in (8, 16, 32, 64):
        suite.add("04_structured", f"n{val}", str(val))
        used.add(val)

    for val in (95, 98):
        suite.add("05_adversarial", f"n{val}", str(val))
        used.add(val)

    used.add(99)
    pool = [val for val in range(2, 100) if val not in used]
    rng = random.Random(20260405)
    rng.shuffle(pool)
    for seed in range(32):
        val = pool[seed]
        suite.add("06_random", f"s{seed:02d}", str(val), seed=seed)
        used.add(val)

    remaining = [val for val in range(2, 100) if val not in used]
    suite.exhaustive_cases(lambda: [(f"n{val:02d}", str(val)) for val in remaining])

    suite.add("08_max_input", "n99", "99")
    suite.add("09_max_output", "n99_padded", "99 \n", raw=True)

    suite.add("10_format", "spaces", "  5  \n", raw=True)
    suite.add("10_format", "blanks", "\n\n12\n\n", raw=True)
    suite.add("10_format", "leading_spaces", "   7\n", raw=True)

    suite.add("11_state", "zero_prefixed_5", "05\n", raw=True)
    suite.add("11_state", "zero_prefixed_9", "009\n", raw=True)

    suite.add("12_numeric", "lead_zero_98", "098\n", raw=True)
    suite.add("12_numeric", "lead_zero_2", "0002\n", raw=True)

    suite.add("13_long_run", "max_zero_99", "0099\n", raw=True)
    suite.add("13_long_run", "max_padded_98", "   98\n", raw=True)

    suite.add("14_extreme", "full_envelope_99", "  0099  \r\n", raw=True)

    suite.add("15_envelope", "no_eof_nl", "99", raw=True)
    suite.add("15_envelope", "crlf_99", "99\r\n", raw=True)
    suite.add("15_envelope", "tab_crlf_98", "\t98 \r\n", raw=True)
    suite.add("15_envelope", "many_zeros_99", "00099\n", raw=True)
    suite.add("15_envelope", "mixed_ws_3", "\n\t  03\t \r\n", raw=True)

    suite.skip(
        "16_recursion",
        "iterative closed-form emits at most 50 operations with zero recursion for N < 100",
    )
    suite.skip(
        "17_memory",
        "statement caps input at single integer N < 100 so solution uses constant buffer memory",
    )
    suite.skip(
        "18_precision",
        "problem uses exact integer indices in 1..99 with no floating point or big arithmetic",
    )
    suite.skip(
        "19_collision",
        "solution takes one integer N < 100 and never uses hashing or keyed lookup structures",
    )
    suite.skip(
        "20_heuristic_trap",
        "deterministic constructive formula is exact for every N in 2..99 with no greedy search",
    )

    report = suite.write()
    print(f"generated {report['case_count']} cases")


if __name__ == "__main__":
    main()
