#!/usr/bin/env python3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

LIMIT = 10000
SAMPLE = "20\n1\n9747\n-1\n"


def answers(limit):
    ways = [0] * (limit + 1)
    ways[0] = 1
    b = 0
    while b * b <= limit:
        for c in range(0, b + 1):
            if b + c == 0:
                continue
            a = b
            while a * (b + c) + b * c <= limit:
                ways[a * (b + c) + b * c] += 1
                a += 1
        b += 1
    return ways


WAYS = answers(LIMIT)


def brute(n):
    total = 0
    for a in range(0, n + 1):
        for b in range(0, a + 1):
            for c in range(0, b + 1):
                if a * b + a * c + b * c == n:
                    total += 1
    return total


for n in range(1, 101):
    assert WAYS[n] == brute(n), n


def oracle(text):
    lines = []
    for token in text.split():
        n = int(token)
        if n == -1:
            break
        lines.append(str(WAYS[n]))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "5\n1\n57\n"


def document(cases):
    return "".join(f"{n}\n" for n in cases) + "-1\n"


MAX_CASES = 100000
MAX_INPUT = document([LIMIT] * MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_N = max(range(1, LIMIT + 1), key=lambda n: (len(str(WAYS[n])), WAYS[n]))
MAX_OUTPUT = document([MAX_OUTPUT_N] * MAX_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("TAP2012B", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [document([1]), document([2]), document([3]), document([4])])
suite.add_many("03_boundary", [
    document([1, LIMIT]),
    document([LIMIT - 1]),
    document([LIMIT]),
    document([LIMIT - 2]),
])
suite.add_many("04_structured", [
    document(list(range(1, 101))),
    document(list(range(100, 0, -1))),
    document([5000] * 50),
    document([index % 7 + 1 for index in range(100)]),
])
suite.add_many("05_adversarial", [
    document([9973]),
    document([1, LIMIT, 1, LIMIT]),
    document([MAX_OUTPUT_N] * 3),
    document([LIMIT, LIMIT - 1, LIMIT - 2]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, LIMIT) for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    values = list(range(1, 101))
    for index in range(0, len(values), 10):
        yield f"g{index:03d}", document(values[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "widest_answer", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 20 \n 1 \n 9747 \n -1 \n",
    "20\r\n1\r\n9747\r\n-1\r\n",
])
suite.add_many("11_state", [
    document([9747, 20]),
    document([20, 9747]),
])
suite.add_many("12_numeric", [
    document([LIMIT] * 5),
    document([LIMIT - 1] * 5),
])
suite.add("13_long_run", "ascending_all", document(list(range(1, LIMIT + 1))))
suite.add("14_extreme", "combined_maxima", document([LIMIT] * 9999 + [1]))
suite.add("15_envelope", "no_final_newline", "20\n1\n9747\n-1", raw=True)
suite.add("15_envelope", "tabs", "20\t1\t9747\t-1\n")
suite.add("15_envelope", "leading_zeros", "0020\n0001\n9747\n-1\n")
suite.skip("16_recursion", "the enumeration is two bounded loops, with no recursion")
suite.skip("17_memory", "a single static table of 10001 counters is the whole state")
suite.skip("18_precision", "all arithmetic is exact integer counting")
suite.skip("19_collision", "no hashing is used anywhere")
suite.skip("20_heuristic_trap", "the enumeration covers every triple exactly once")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
