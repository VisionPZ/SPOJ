#!/usr/bin/env python3
import math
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

from sympy.solvers.diophantine.diophantine import diop_DN


_CACHE = {}


def fundamental(n):
    if n in _CACHE:
        return _CACHE[n]
    for candidate in diop_DN(n, 1):
        if candidate[0] > 0 and candidate[1] > 0:
            _CACHE[n] = candidate
            return candidate
    raise ValueError(n)


def oracle(text):
    tokens = [int(value) for value in text.split()]
    case_count = tokens[0]
    answers = []
    for index in range(case_count):
        value = tokens[index + 1]
        x_value, y_value = fundamental(value)
        answers.append(f"{x_value} {y_value}")
    return "\n".join(answers) + "\n"


SAMPLE = "3\n2\n6\n61\n"
SAMPLE_OUT = "3 2\n5 2\n1766319049 226153980\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert fundamental(2) == (3, 2)
assert fundamental(6) == (5, 2)
assert fundamental(13) == (649, 180)
assert fundamental(19) == (170, 39)
assert fundamental(61) == (1766319049, 226153980)

NON_SQUARES = [value for value in range(2, 1001) if math.isqrt(value) ** 2 != value]
LONG_OUTPUT = sorted(NON_SQUARES, key=lambda value: len(str(fundamental(value)[0])), reverse=True)


def case_text(values):
    return str(len(values)) + "\n" + "".join(str(value) + "\n" for value in values)


def main():
    cases = []

    def add(cls, label, text, expected=None, seed="", raw=False):
        cases.append((cls, label, text, expected, seed, raw))

    add("01_sample", "sample", SAMPLE, SAMPLE_OUT, raw=True)
    add("02_tiny", "single_two", case_text([2]))
    add("02_tiny", "single_three", case_text([3]))
    add("02_tiny", "two_values", case_text([2, 3]))
    add("02_tiny", "max_n", case_text([1000]))

    add("03_boundary", "lowest", case_text([2, 3, 5, 6, 7, 8, 10]))
    add("03_boundary", "highest", case_text([997, 998, 999, 1000]))
    add("03_boundary", "one_below_1000", case_text([999, 1000]))
    add("03_boundary", "max_solution", case_text([991]))

    add("04_structured", "ascending", case_text([value for value in range(2, 41) if value in NON_SQUARES]))
    add("04_structured", "descending", case_text([value for value in range(40, 1, -1) if value in NON_SQUARES]))
    add("04_structured", "repeated", case_text([2] * 30))
    add("04_structured", "repeated_hard", case_text([991] * 29 + [994]))
    add("04_structured", "alternating", case_text([2 if index % 2 == 0 else 991 for index in range(30)]))

    add("05_adversarial", "largest_x", case_text(LONG_OUTPUT[:30]))
    add("05_adversarial", "largest_y", case_text(sorted(NON_SQUARES, key=lambda value: len(str(fundamental(value)[1])), reverse=True)[:30]))
    add("05_adversarial", "descending_solutions", case_text(sorted(NON_SQUARES, key=lambda value: fundamental(value)[0], reverse=True)[:30]))

    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        values = [rng.choice(NON_SQUARES) for _ in range(200)]
        add("06_random", f"s{seed:02d}", case_text(values), seed=seed)

    add("07_exhaustive", "all_domain", case_text(NON_SQUARES))

    add("08_max_input", "thirty_cases", case_text([2, 3, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15, 17, 18, 19, 20,
                                                  21, 22, 23, 24, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35]))
    add("09_max_output", "max_digits", case_text([991] * 30))
    add("10_format", "blank_lines", "3\n\n2\n\n6\n61\n", raw=True)
    add("10_format", "spaces", "3\n  2  \n 6\n  61\n", raw=True)
    add("10_format", "crlf", "3\r\n2\r\n6\r\n61\r\n", raw=True)
    add("11_state", "repeat_pair", case_text([2, 6] * 15))
    add("11_state", "mixed_blocks", case_text([2, 3, 2, 3] * 8))
    add("12_numeric", "max_and_min", case_text([2, 991, 1000, 2, 991]))
    add("12_numeric", "long_pair", case_text([991, 991, 994, 994]))
    add("13_long_run", "large_answers", case_text(([991, 994, 181, 109] * 8)[:30]))
    add("14_extreme", "combined", case_text([991] * 15 + [1000] * 15))
    add("15_envelope", "no_newline", "3\n2\n6\n61", raw=True)
    add("15_envelope", "tabs", "3\n2\t\n6\t\n61\t\n", raw=True)
    add("15_envelope", "leading_zeros", "3\n0002\n0000006\n0061\n", raw=True)
    add("15_envelope", "crlf", "4\r\n2\r\n6\r\n61\r\n10\r\n", raw=True)
    add("17_memory", "max_cached", case_text([value for value in range(2, 32) if value in NON_SQUARES]))

    expected_outputs = []
    for cls, label, text, expected, seed, raw in cases:
        if expected is None:
            expected = oracle(text)
        expected_outputs.append(expected)
    max_input = max(len(text.encode("utf-8")) for (cls, _, text, _, _, _), value in zip(cases, expected_outputs) if cls == "08_max_input")
    max_output = max(len(value.encode("utf-8")) for (cls, _, _, _, _, _), value in zip(cases, expected_outputs) if cls == "09_max_output")

    suite = Suite("EQU2", oracle, ROOT, level=2,
                  max_input_bytes=max_input, max_output_bytes=max_output)
    for (cls, label, text, expected, seed, raw), computed in zip(cases, expected_outputs):
        suite.add(cls, label, text, seed=seed,
                  expected=expected if expected is not None else computed, raw=raw)
    suite.skip("16_recursion", "The continued fraction runs as a loop; the statement has no recursive input shape.")
    suite.skip("18_precision", "All values are exact integers; the statement asks for no floating-point output.")
    suite.skip("19_collision", "The solution uses an array cache indexed by n and no hash container.")
    suite.skip("20_heuristic_trap", "The convergent test is exact; the statement offers no heuristic choice.")

    report = suite.write()
    print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")


if __name__ == "__main__":
    main()
