#!/usr/bin/env python3
import random
import sys
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite


def rows():
    result = []
    dp = {(0, 0): 1}
    for n in range(1, 64):
        nxt = {}
        for (longest, run), count in dp.items():
            nxt[(longest, 0)] = nxt.get((longest, 0), 0) + count
            grown = run + 1
            reached = max(longest, grown)
            nxt[(reached, grown)] = nxt.get((reached, grown), 0) + count
        dp = nxt
        row = [0] * (n + 1)
        for (longest, _run), count in dp.items():
            row[longest] += count
        result.append(row)
    return result


ROWS = rows()
TABLE = "\n".join(" ".join(map(str, row)) for row in ROWS) + "\n"


def brute_row(n):
    row = [0] * (n + 1)
    for bits in product((0, 1), repeat=n):
        longest = run = 0
        for bit in bits:
            run = run + 1 if bit else 0
            longest = max(longest, run)
        row[longest] += 1
    return row


for n in range(1, 13):
    assert ROWS[n - 1] == brute_row(n), n
assert ROWS[0] == [1, 1]
assert ROWS[1] == [1, 2, 1]
assert ROWS[2] == [1, 4, 2, 1]
assert ROWS[3] == [1, 7, 5, 2, 1]
assert len(ROWS) == 63
assert max(max(row) for row in ROWS) < 2 ** 63
assert len(TABLE.encode("ascii")) == 16744


def oracle(text):
    return TABLE


assert oracle("") == TABLE
assert oracle("63\n1 2 3\n") == TABLE


def junk(rng, length):
    pieces = []
    for _ in range(length):
        roll = rng.random()
        if roll < 0.3:
            pieces.append(rng.choice("0123456789"))
        elif roll < 0.6:
            pieces.append(rng.choice("abcdefghijklmnopqrstuvwxyz"))
        elif roll < 0.8:
            pieces.append(rng.choice(" \n\t\r"))
        else:
            pieces.append(rng.choice("-+."))
    return "".join(pieces)


def random_block(rng, count):
    return junk(rng, rng.randint(1, count * 3))


MAX_INPUT = "\n".join(f"{index} {index * 7 % 1000} {index * 13 % 1000}"
                      for index in range(40000)) + "\n"

suite = Suite("STRCOUNT", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(TABLE.encode("ascii")))
suite.sample("")
suite.add_many("02_tiny", ["\n", " ", "\r\n", "0", "2\n"])
suite.add_many("03_boundary", [
    "1", "100", "63", "62", "00\n",
])
suite.add_many("04_structured", [
    "".join(f"{value}\n" for value in range(1, 101)),
    "a b c d\na b c d\n", "1\n2\n3\n4\n5\n",
])
suite.add_many("05_adversarial", [
    "a" * 100000,
    "9" * 100000,
    ("0 " * 50000),
])
suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_blocks():
    words = []
    for length in range(0, 6):
        for value in range(2 ** length):
            digits = []
            current = value
            for _ in range(length):
                digits.append("a" if current % 2 == 0 else "0")
                current //= 2
            words.append("".join(reversed(digits)))
    for start in range(0, len(words), 20):
        yield f"g{start:03d}", "\n".join(words[start:start + 20]) + "\n"


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "table_columns", MAX_INPUT)
suite.add("09_max_output", "fixed_answer", "x")
suite.add_many("10_format", [
    "\r\n\r\n123\r\n456\r\n",
    "   1   2   3   \n",
    "\t\t\t",
])
suite.add_many("11_state", [
    "0 0 0\n" * 1000,
    ("1 2 3\n4 5 6\n" * 500),
])
suite.add_many("12_numeric", [
    "2147483647 2147483648 4294967296\n",
    "-2147483648 9223372036854775807\n",
    "18446744073709551615\n",
])
suite.add("13_long_run", "repeated_lines", "100 100 100\n" * 60000)
suite.add("14_extreme", "combined", ("".join(f"{value} {value ** 2} {value ** 3}\n"
                                            for value in range(1, 1001))))
suite.add("15_envelope", "no_final_newline", "junk without newline", raw=True)
suite.add("15_envelope", "huge_single_token", "a" * 500000, raw=True)
suite.add("15_envelope", "tabs_crlf", "1\t2\t3\r\n4\t5\t6\r\n", raw=True)
suite.skip("16_recursion",
           "the program runs one flat 63-step table loop with no recursion at all")
suite.skip("17_memory",
           "two fixed 64 by 64 counter arrays are the whole state, far below the limit")
suite.skip("18_precision",
           "every count is an exact integer below 2^63 held in unsigned 64-bit")
suite.skip("19_collision",
           "the states are direct arrays indexed by run length, with no hashing")
suite.skip("20_heuristic_trap",
           "the table is filled by exhaustive counting, so no greedy choice exists")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
