#!/usr/bin/env python3
import random
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_VALUE = 10 ** 16
MAX_QUERIES = 499


@lru_cache(maxsize=None)
def digit_totals(limit):
    if limit <= 0:
        return (0,) * 9
    digits = [ord(char) - 48 for char in str(limit)]
    length = len(digits)

    @lru_cache(maxsize=None)
    def walk(position, tight):
        if position == length:
            return (0,) * 9
        cap = digits[position] if tight else 9
        totals = [0] * 9
        for choice in range(cap + 1):
            stays_tight = tight and choice == cap
            if stays_tight:
                suffix_text = "".join(str(value) for value in digits[position + 1:])
                completions = int(suffix_text) + 1 if suffix_text else 1
            else:
                completions = 10 ** (length - position - 1)
            if choice:
                totals[choice - 1] += completions
            lower = walk(position + 1, stays_tight)
            for digit in range(1, 10):
                totals[digit - 1] += lower[digit - 1]
        return tuple(totals)

    return walk(0, True)


def oracle(text):
    tokens = text.split()
    cursor = 0
    lines = []
    while cursor + 1 < len(tokens):
        start = int(tokens[cursor])
        end = int(tokens[cursor + 1])
        cursor += 2
        if start == 0:
            break
        if start > end:
            start, end = end, start
        upper = digit_totals(end)
        lower = digit_totals(start - 1)
        counts = [upper[digit - 1] - lower[digit - 1] for digit in range(1, 10)]
        lines.append(" ".join(str(value) for value in counts))
    return "\n".join(lines) + ("\n" if lines else "")


def brute(text):
    tokens = text.split()
    cursor = 0
    lines = []
    while cursor + 1 < len(tokens):
        start = int(tokens[cursor])
        end = int(tokens[cursor + 1])
        cursor += 2
        if start == 0:
            break
        if start > end:
            start, end = end, start
        counts = [0] * 9
        for number in range(start, end + 1):
            for char in str(number):
                digit = ord(char) - 48
                if digit:
                    counts[digit - 1] += 1
        lines.append(" ".join(str(value) for value in counts))
    return "\n".join(lines) + ("\n" if lines else "")


def block(pairs, stop=True):
    rows = [f"{start} {end}\n" for start, end in pairs]
    if stop:
        rows.append("0 0\n")
    return "".join(rows)


def random_block(rng, count):
    pairs = []
    for index in range(count):
        mode = index % 5
        if mode == 0:
            start = rng.randint(1, MAX_VALUE)
            end = rng.randint(1, MAX_VALUE)
        elif mode == 1:
            start = rng.randint(1, 1000)
            end = rng.randint(1, 1000)
        elif mode == 2:
            power = 10 ** rng.randint(1, 16)
            start = max(1, power - rng.randint(0, 50))
            end = min(MAX_VALUE, power + rng.randint(0, 50))
        elif mode == 3:
            value = rng.randint(1, MAX_VALUE)
            start, end = value, value
        else:
            start = rng.randint(1, MAX_VALUE)
            end = min(MAX_VALUE, start + rng.randint(0, 10 ** 9))
            if rng.randint(0, 1):
                start, end = end, start
        pairs.append((start, end))
    return block(pairs)


def exhaustive_blocks():
    pairs = [(start, end) for start in range(1, 11) for end in range(1, 11)]
    for offset in range(0, len(pairs), 25):
        yield f"g{offset // 25:02d}", block(pairs[offset:offset + 25])


assert oracle("1 10\n0 0\n") == "2 1 1 1 1 1 1 1 1\n"
assert oracle("10 1\n0 0\n") == "2 1 1 1 1 1 1 1 1\n"
assert oracle("1024 1032\n0 0\n") == "10 7 3 1 1 1 1 1 1\n"
assert oracle("1 10\n0 0\n") == brute("1 10\n0 0\n")
assert oracle("1024 1032\n0 0\n") == brute("1024 1032\n0 0\n")
assert oracle("99 101\n998 1005\n1 250\n0 0\n") == brute("99 101\n998 1005\n1 250\n0 0\n")
assert oracle("0 0\n") == ""
assert digit_totals(99) == (20,) * 9
assert digit_totals(MAX_VALUE) == (16 * 10 ** 15 + 1,) + (16 * 10 ** 15,) * 8

max_input_case = block([(MAX_VALUE, MAX_VALUE)] * MAX_QUERIES)
max_output_case = block([(1, MAX_VALUE)] * MAX_QUERIES)
max_input_bytes = len(max_input_case.encode("utf-8"))
max_output_bytes = len(oracle(max_output_case).encode("utf-8"))

suite = Suite(
    "DIGCNT",
    oracle,
    ROOT,
    level=2,
    max_input_bytes=max_input_bytes,
    max_output_bytes=max_output_bytes,
)

suite.sample("1 10\n0 0\n")

suite.add_many("02_tiny", [
    "0 0\n",
    "1 1\n0 0\n",
    "9 9\n0 0\n",
    "10 10\n0 0\n",
    "2 1\n0 0\n",
    "0 7\n",
])

suite.add_many("03_boundary", [
    block([(1, 9)]),
    block([(9, 10), (10, 9)]),
    block([(99, 100), (100, 99)]),
    block([(MAX_VALUE - 1, MAX_VALUE), (MAX_VALUE, MAX_VALUE - 1)]),
    block([(MAX_VALUE, MAX_VALUE), (1, MAX_VALUE), (MAX_VALUE, 1)]),
    block([(max(1, 10 ** exp - 1), min(MAX_VALUE, 10 ** exp + 1)) for exp in range(1, 17)]),
])

suite.add_many("04_structured", [
    block([(value, value) for value in range(1, 41)]),
    block([(index, index + 10) for index in range(1, 41)]),
    block([(index + 10, index) for index in range(40, 0, -1)]),
    block([(1, MAX_VALUE) if index % 2 == 0 else (MAX_VALUE, 1) for index in range(40)]),
    block([(10 ** exp, 10 ** exp) for exp in range(17)]),
    block([(1, 10 ** exp - 1) for exp in range(1, 17)]),
])

suite.add_many("05_adversarial", [
    block([(1, MAX_VALUE - 1)] * MAX_QUERIES),
    block([(10 ** (index % 17), min(MAX_VALUE, 10 ** (index % 17) + 9)) for index in range(MAX_QUERIES)]),
    block([(MAX_VALUE, 1 + index) for index in range(MAX_QUERIES)]),
    block([(10 ** 15 + index * 111111111111, MAX_VALUE - index * 111111111111) for index in range(MAX_QUERIES)]),
])

suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "full", max_input_case)
suite.add("09_max_output", "full", max_output_case)

suite.add_many("10_format", [
    "1 10\n\n1024 1032\n\n0 0\n",
    "  1   10  \n  1024    1032  \n  0   0  \n",
    "1 10\r\n1024 1032\r\n0 0\r\n",
    "1 10\n0 99\n5 5\n",
    "1 10\n10 1\n1024 1032\n0 0\n\n",
])

suite.add_many("11_state", [
    block([(1024, 1032)] * 50),
    block([(1, MAX_VALUE), (1, 1), (MAX_VALUE, 1), (9, 9)] * 25),
    block([(10 ** exp - 1, 10 ** exp) for exp in range(1, 17)] * 10),
])

suite.add_many("12_numeric", [
    block([(10 ** exp, 10 ** exp + 99) for exp in range(1, 16)]),
    block([(MAX_VALUE - 10 ** 15, MAX_VALUE), (10 ** 15, MAX_VALUE), (MAX_VALUE - 1, MAX_VALUE)]),
    block([(1, 10 ** 15 - 1), (10 ** 15, 10 ** 16 - 1), (1, 10 ** 16)]),
])

suite.add("13_long_run", "max_span_varying", block([(1 + index, MAX_VALUE - index) for index in range(MAX_QUERIES)]))
suite.add("13_long_run", "max_span_reversed", block([(MAX_VALUE - index, 1 + index) for index in range(MAX_QUERIES)]))

suite.add("14_extreme", "reversed_max_io", block([(MAX_VALUE, 10 ** 15)] * MAX_QUERIES))

suite.add("15_envelope", "no_newline", "1 10\n1024 1032\n0 0", raw=True)
suite.add("15_envelope", "tabs", "1\t10\n1024\t1032\n0\t0\n", raw=True)
suite.add("15_envelope", "leading_zeros", "00001 00010\n001024 001032\n00000 00000\n", raw=True)
suite.add("15_envelope", "crlf", "1 9\r\n9 1\r\n0 0\r\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "1 10   \n1024 1032   \n0 0   \n", raw=True)
suite.add("15_envelope", "blank_only_separators", "\n\n1 10\n\n\n1024 1032\n\n0 0\n\n", raw=True)
suite.add("15_envelope", "single_line_tokens", "1 10 1024 1032 9 1 0 0\n", raw=True)
suite.add("15_envelope", "extra_after_zero", "1 9\n0 123\n1 100\n", raw=True)
suite.add("15_envelope", "eof_without_zero", "1 9\n1024 1032\n", raw=True)
suite.add("15_envelope", "lone_zero_eof", "1 10\n0", raw=True)

suite.skip("16_recursion", "Each input pair uses flat positional digit counting over at most 17 decimal digits; the statement has no recursive graph or tree depth.")
suite.skip("17_memory", "The statement caps input at 500 lines of two integers up to 10^16 and uses only scalar counters with constant working memory.")
suite.skip("18_precision", "All endpoints and digit counts are exact integers up to 10^16; the statement contains no floating-point values or rounding.")
suite.skip("19_collision", "Each query updates nine fixed digit positions with no hash map, set, or key lookup structure that could collide.")
suite.skip("20_heuristic_trap", "The statement asks for exact occurrence counts of digits 1 through 9; there is no greedy, search, or heuristic choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
