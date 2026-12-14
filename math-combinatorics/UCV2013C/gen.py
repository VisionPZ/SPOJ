#!/usr/bin/env python3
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

SAMPLE = ("160 1 70 30\n"
          "500 3 50 100\n"
          "250000 40 300 5000\n"
          "0 0 0 0\n")
SAMPLE_OUTPUT = ("The firm is trying to bankrupt Farmer Cream by 10 Bsf.\n"
                 "Farmer Cream will have 150 Bsf to spend.\n"
                 "The firm is trying to bankrupt Farmer Cream by 1300 Bsf.\n")


def plots(fences):
    return fences * (fences + 1) // 2 + 1


def solve(d, f, b, m):
    total = b * plots(f)
    if total + m > d:
        return f"The firm is trying to bankrupt Farmer Cream by {total + m - d} Bsf."
    return f"Farmer Cream will have {d - total} Bsf to spend."


def oracle(text):
    tokens = text.split()
    lines = []
    for index in range(0, len(tokens) - 3, 4):
        d, f, b, m = (int(tokens[index + offset]) for offset in range(4))
        if d == 0 and f == 0 and b == 0 and m == 0:
            break
        lines.append(solve(d, f, b, m))
    return "\n".join(lines) + ("\n" if lines else "")


assert oracle(SAMPLE) == SAMPLE_OUTPUT
assert plots(1) == 2 and plots(2) == 4 and plots(3) == 7 and plots(40) == 821


def document(cases, terminator=True):
    text = "".join(f"{d} {f} {b} {m}\n" for d, f, b, m in cases)
    if terminator:
        text += "0 0 0 0\n"
    return text


def random_case(rng):
    f = rng.randint(1, 10 ** 6)
    b = rng.randint(1, 10 ** 6)
    m = rng.randint(1, 10 ** 6)
    total = b * plots(f)
    mode = rng.randrange(4)
    if mode == 0:
        d = rng.randint(1, 10 ** 18)
    elif mode == 1:
        d = total + m + rng.randint(-2, 2)
    elif mode == 2:
        d = total + rng.randint(0, 10 ** 6)
    else:
        d = rng.choice([1, 10 ** 18, total, total + m, total + m - 1,
                        total + m + 1, total - 1])
    return (min(10 ** 18, max(1, d)), f, b, m)


generator = random.Random(20261214)
MAX_CASES = []
for _ in range(60000):
    MAX_CASES.append((generator.randint(1, 10 ** 18),
                      generator.randint(1, 10 ** 6),
                      generator.randint(1, 10 ** 6),
                      generator.randint(1, 10 ** 6)))
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

OUTPUT_CASES = []
for index in range(60000):
    if index % 5 == 0:
        OUTPUT_CASES.append((10 ** 18, 1, 1, 1))
    else:
        OUTPUT_CASES.append((index + 1, 10 ** 6, 10 ** 6, 10 ** 6))
MAX_OUTPUT = document(OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_OUTPUT_EXPECTED) >= len(MAX_INPUT_EXPECTED)

suite = Suite("UCV2013C", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([]),
    document([(1, 1, 1, 1)]),
    document([(2, 1, 1, 1)]),
    document([(1, 1, 1, 2)]),
    document([(4, 2, 1, 1)]),
    document([(5, 2, 2, 1)]),
])
suite.add_many("03_boundary", [
    document([(10 ** 18, 10 ** 6, 10 ** 6, 10 ** 6)]),
    document([(10 ** 18, 1, 10 ** 6, 10 ** 6)]),
    document([(10 ** 18, 10 ** 6, 1, 10 ** 6)]),
    document([(10 ** 18, 10 ** 6, 10 ** 6, 1)]),
    document([(500000500002000000, 10 ** 6, 10 ** 6, 10 ** 6)]),
    document([(500000500001999999, 10 ** 6, 10 ** 6, 10 ** 6)]),
    document([(500000500002000001, 10 ** 6, 10 ** 6, 10 ** 6)]),
])
suite.add_many("04_structured", [
    document([(index * 1000 + 1, index + 1, index + 1, index + 1)
              for index in range(30)]),
    document([(index * 1000 + 1, 30 - index, 30 - index, 1)
              for index in range(30)]),
    document([(10 ** 18, 7, 7, 7)] * 10),
    document([(123456789, 5, 5, 5), (123456789, 5, 5, 5),
              (987654321, 3, 9, 2)]),
    document([(10 ** 6, 10 ** 6, 1, 1), (10 ** 6, 1, 10 ** 6, 1),
              (10 ** 6, 1, 1, 10 ** 6)]),
])
suite.add_many("05_adversarial", [
    document([(1, 10 ** 6, 10 ** 6, 10 ** 6)]),
    document([(10 ** 18 - 1, 10 ** 6, 10 ** 6, 10 ** 6)]),
    document([(10 ** 18, 999999, 999999, 999999)]),
    document([(10 ** 18, 10 ** 6 - 1, 10 ** 6, 10 ** 6)]),
    document([(10 ** 18, 10 ** 6, 10 ** 6, 10 ** 6),
              (1, 10 ** 6, 10 ** 6, 10 ** 6),
              (10 ** 18, 1, 1, 1)]),
])

suite.random_cases(lambda rng, count: document(
    [random_case(rng) for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(d, f, b, m) for d in range(1, 9) for f in range(1, 4)
             for b in range(1, 3) for m in range(1, 3)]
    for index in range(0, len(cases), 8):
        yield f"e{index:03d}", document(cases[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "random_max_cases", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "long_messages", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 160 1 70 30 \n\n500 3 50 100\n250000 40 300 5000\n0 0 0 0 \n",
    "000160 0001 0070 0030\n0 0 0 0\n",
    "160 1 70 30\n500 3 50 100\n\n\n0 0 0 0\n",
    "   160    1   70   30\n0 0 0 0\n",
    "160 1 70 30\n0 0 0 0\n\n",
])
suite.add_many("11_state", [
    document([(160, 1, 70, 30)] * 3),
    document([(500, 3, 50, 100), (160, 1, 70, 30), (500, 3, 50, 100)]),
    document([(1, 1, 1, 1), (10 ** 18, 10 ** 6, 10 ** 6, 10 ** 6),
              (1, 1, 1, 1)]),
    document([(10 ** 18, 10 ** 6, 10 ** 6, 10 ** 6),
              (500000500002000000, 10 ** 6, 10 ** 6, 10 ** 6)]),
])
suite.add_many("12_numeric", [
    document([(10 ** 18, 999998, 999999, 1000000)]),
    document([(10 ** 18, 1, 1, 10 ** 6)]),
    document([(10 ** 6, 1, 1, 1)]),
    document([(10 ** 18, 500000, 500000, 500000),
              (10 ** 18 - 1, 500000, 500000, 500000)]),
    document([(3, 2, 2, 2)]),
    document([(10 ** 18, 10 ** 6, 10 ** 6, 10 ** 6 - 1)]),
])
suite.add("13_long_run", "max_case_repeated",
          document([(10 ** 18, 10 ** 6, 10 ** 6, 10 ** 6)] * 20000))
suite.add("14_extreme", "combined_maxima",
          document([(10 ** 18, 10 ** 6, 10 ** 6, 10 ** 6),
                    (10 ** 18, 10 ** 6, 10 ** 6 - 1, 10 ** 6 - 1)]))
suite.add_many("15_envelope", [
    ("tabs", "160\t1\t70\t30\n0 0 0 0\n", ""),
    ("crlf", "160 1 70 30\r\n0 0 0 0\r\n", ""),
    ("no_terminator", document([(160, 1, 70, 30), (500, 3, 50, 100)],
                               terminator=False), ""),
    ("trailing_spaces", "160 1 70 30 \n0 0 0 0 \n", ""),
    ("blank_lines", "160 1 70 30\n\n\n0 0 0 0\n", ""),
])
suite.add("15_envelope", "no_final_newline", "160 1 70 30\n0 0 0 0", raw=True)
suite.skip("16_recursion", "there is no recursion: the plot count is a closed formula")
suite.skip("17_memory", "the program keeps four 64-bit scalars and no data structure")
suite.skip("18_precision", "all arithmetic is exact integer work below 2^63, with no rounding")
suite.skip("19_collision", "no hashing or keyed container appears anywhere in the solution")
suite.skip("20_heuristic_trap", "the region count F(F+1)/2+1 is exact, so no heuristic can be wrong")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
