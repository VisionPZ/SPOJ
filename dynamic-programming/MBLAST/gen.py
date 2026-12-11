#!/usr/bin/env python3
import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "cmc\nsnmn\n2\n"
SAMPLE2 = "koiv\nua\n1\n"
SAMPLE3 = "mj\njao\n4\n"


def solve(a, b, k):
    m = len(b)
    code_b = [ord(ch) for ch in b]
    previous = [j * k for j in range(m + 1)]
    for i, ch in enumerate(a):
        code_a = ord(ch)
        current = [0] * (m + 1)
        current[0] = (i + 1) * k
        for j in range(m):
            diff = code_a - code_b[j]
            if diff < 0:
                diff = -diff
            best = previous[j] + diff
            value = previous[j + 1] + k
            if value < best:
                best = value
            value = current[j] + k
            if value < best:
                best = value
            current[j + 1] = best
        previous = current
    return previous[m]


def oracle(text):
    lines = text.split("\n")
    a = lines[0].strip(" \t\r")
    b = lines[1].strip(" \t\r")
    k = int("\n".join(lines[2:]).split()[0])
    return f"{solve(a, b, k)}\n"


assert oracle(SAMPLE) == "10\n"
assert oracle(SAMPLE2) == "5\n"
assert oracle(SAMPLE3) == "12\n"


def document(a, b, k):
    return f"{a}\n{b}\n{k}\n"


MAX_INPUT = document("a" * 2000, "z" * 2000, 100)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_INPUT = document("a" * 2000, "z", 100)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT_INPUT)

suite = Suite("MBLAST", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("01_sample", [SAMPLE2, SAMPLE3])
suite.add_many("02_tiny", [
    document("", "", 1),
    document("a", "", 3),
    document("", "a", 5),
    document("a", "a", 7),
    document("a", "b", 100),
    document("z", "a", 1),
])
suite.add_many("03_boundary", [
    document("a" * 2000, "a" * 2000, 1),
    document("a" * 2000, "a" * 2000, 100),
    document("a" * 2000, "z" * 2000, 1),
    document("z" * 2000, "a" * 2000, 100),
    document("a" * 2000, "", 100),
    document("", "z" * 2000, 100),
])
suite.add_many("04_structured", [
    document("abcde" * 400, "edcba" * 400, 3),
    document("a" * 2000, "a" * 1999, 9),
    document("ab" * 1000, "ba" * 1000, 2),
    document("z" * 1999 + "a", "a" * 1999 + "z", 5),
    document("a" * 1000 + "z" * 1000, "z" * 1000 + "a" * 1000, 4),
])
suite.add_many("05_adversarial", [
    document("az", "za", 1),
    document("za", "az", 1),
    document("a" * 2000, "b" * 2000, 100),
    document("a" * 2000, "a" * 1999 + "b", 1),
    document("mmmm" * 500, "nnnn" * 500, 50),
])


def random_block(rng, count):
    a = "".join(rng.choice("abcdefghijklmnopqrstuvwxyz")
                for _ in range(rng.randint(1, 2000)))
    b = "".join(rng.choice("abcdefghijklmnopqrstuvwxyz")
                for _ in range(rng.randint(1, 2000)))
    return document(a, b, rng.randint(1, 100))


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    strings = [""]
    for length in (1, 2):
        strings.extend("".join(chars)
                       for chars in itertools.product("ab", repeat=length))
    index = 0
    for first in strings:
        for second in strings:
            yield f"e{index:03d}", document(first, second, 2)
            index += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "both_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "six_digits", MAX_OUTPUT_INPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "cmc \nsnmn\t\n2\n",
    "cmc\r\nsnmn\r\n2\r\n",
    "cmc\nsnmn\n002\n",
    " cmc\nsnmn\n 2 \n",
])
suite.add("10_format", "no_final_newline", "cmc\nsnmn\n2", raw=True, expected="10\n")
suite.add_many("11_state", [
    document("ab", "ba", 3),
    document("ba", "ab", 3),
    document("abc", "cba", 2),
    document("cba", "abc", 2),
])
suite.add_many("12_numeric", [
    document("a" * 2000, "z" * 2000, 99),
    document("z" * 2000, "z" * 2000, 100),
    document("m" * 2000, "n" * 2000, 100),
])
suite.add_many("13_long_run", [
    document("abcdefghij" * 200, "jihgfedcba" * 200, 10),
    document("q" * 2000, "q" * 1999, 50),
])
suite.add_many("14_extreme", [
    document("a" * 1999 + "z", "z" * 1999 + "a", 100),
    document("a" * 1000 + "z" * 1000, "z" * 1000 + "a" * 1000, 100),
])
suite.add("15_envelope", "tab_wrapped", "\tcmc\t\nsnmn\n2\n")
suite.add("15_envelope", "trailing_space_no_newline", "cmc\nsnmn\n2 ", raw=True,
          expected="10\n")
suite.add("15_envelope", "extra_blank_line", "cmc\nsnmn\n2\n\n")
suite.add("15_envelope", "crlf_no_final_newline", "cmc\r\nsnmn\r\n2", raw=True,
          expected="10\n")
suite.skip("16_recursion", "the dynamic program is iterative with no recursion")
suite.skip("17_memory", "two rows of at most 2001 integers hold the whole state")
suite.skip("18_precision", "costs are exact integers bounded by 200000 without rounding")
suite.skip("19_collision", "no hashing or keyed lookup is used anywhere in the program")
suite.add_many("20_heuristic_trap", [
    document("a", "z", 1),
    document("ab", "ba", 1),
    document("abc", "cba", 1),
    document("a" * 10, "z" * 10, 1),
    document("az", "za", 2),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
