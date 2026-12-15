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

U64 = (1 << 64) - 1

SAMPLE = "1\n4 64 511\n"


def iroot(q, k):
    if k == 1:
        return q
    r = int(q ** (1.0 / k))
    if r < 1:
        r = 1
    while r > 1 and r ** k > q:
        r -= 1
    while (r + 1) ** k <= q:
        r += 1
    return r


def series_ok(a, r, n, third_last, total_sum):
    term = a
    total = 0
    for i in range(n):
        total += term
        if total > total_sum:
            return False
        if i == n - 3 and term != third_last:
            return False
        if i + 1 < n:
            if term != 0 and r > total_sum // term:
                return False
            term *= r
    return total == total_sum


def solve_case(third, third_last, total_sum):
    if third == third_last and third != 0 and total_sum % third == 0:
        candidate = total_sum // third
        if candidate >= 6:
            return candidate, third, 1
    if third == 0 and third_last == 0:
        return 6, total_sum, 0
    if third != 0 and third_last >= third and third_last % third == 0:
        q = third_last // third
        if q >= 2:
            for k in range(1, 64):
                root = iroot(q, k)
                if root < 2 or root ** k != q:
                    continue
                if third % (root * root) != 0:
                    continue
                base = third // (root * root)
                if base == 0:
                    continue
                length = k + 5
                if series_ok(base, root, length, third_last, total_sum):
                    return length, base, root
    return 6, third, 1


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        third = int(tokens[position])
        third_last = int(tokens[position + 1])
        total_sum = int(tokens[position + 2])
        position += 3
        n, a, r = solve_case(third, third_last, total_sum)
        values = [str(a)]
        term = a
        for _ in range(n - 1):
            term *= r
            values.append(str(term))
        lines.append(str(n))
        lines.append(" ".join(values))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "9\n1 2 4 8 16 32 64 128 256\n"


def document(cases):
    text = f"{len(cases)}\n"
    for third, third_last, total_sum in cases:
        text += f"{third} {third_last} {total_sum}\n"
    return text


def series(a, r, n):
    values = []
    term = a
    for _ in range(n):
        values.append(term)
        term *= r
    return values


def case_of(a, r, n):
    values = series(a, r, n)
    total = sum(values)
    assert values[-1] <= U64 and total <= U64, (a, r, n)
    return values[2], values[-3], total


def random_case(rng):
    while True:
        r = rng.choice([1, 1, 2, 2, 3, 4, 5, 6, 7, 10, rng.randint(2, 1000)])
        if r == 1:
            n = rng.randint(6, 400)
            a = rng.randint(1, U64 // n)
            return case_of(a, 1, n)
        n = rng.randint(6, 64)
        geometric = (r ** n - 1) // (r - 1)
        if geometric > U64:
            continue
        a = rng.randint(1, U64 // geometric)
        return case_of(a, r, n)


large_pool = []
for n in range(6, 65):
    large_pool.append(case_of(1, 2, n))
for n in range(6, 41):
    large_pool.append(case_of(1, 3, n))
for n in range(6, 28):
    large_pool.append(case_of(1, 5, n))
for n in range(6, 23):
    large_pool.append(case_of(1, 7, n))
for a in ((1 << 60), (1 << 61), (1 << 61) + 12345, 3000000000000000000, U64 // 6):
    large_pool.append(case_of(a, 1, 6))


def line_length(case):
    return len(f"{case[0]} {case[1]} {case[2]}")


large_pool.sort(key=line_length, reverse=True)
MAX_CASES = large_pool[:100]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_INPUT = document([case_of(987654321, 1, 100000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT_INPUT)

suite = Suite("GP1", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([case_of(1, 1, 6)]),
    document([case_of(1, 2, 6)]),
    document([case_of(1, 3, 6)]),
    document([(0, 0, 0)]),
    document([(0, 0, 5)]),
])
suite.add_many("03_boundary", [
    document([case_of(1, 2, 64)]),
    document([case_of(1, 2, 63)]),
    document([case_of(1 << 60, 1, 6)]),
    document([case_of(1, 2, 7)]),
])
suite.add_many("04_structured", [
    document([case_of(7, 1, 50)]),
    document([case_of(3, 2, 30)]),
    document([case_of(1, 10, 12)]),
    document([case_of(2, 3, 10), case_of(2, 3, 10)]),
    document([case_of(5, 5, 10)]),
])
suite.add_many("05_adversarial", [
    document([case_of(1, 2, 17)]),
    document([case_of(1, 4, 8)]),
    document([case_of(1, 8, 7)]),
    document([case_of(1, 1000, 6)]),
])
suite.random_cases(lambda rng, count: document(
    [random_case(rng) for _ in range(count)]), seeds=32, per_seed=8)


def exhaustive_blocks():
    cases = []
    for a in range(1, 4):
        for r in range(1, 4):
            for n in (6, 7):
                cases.append(case_of(a, r, n))
    for index in range(0, len(cases), 6):
        yield f"g{index:03d}", document(cases[index:index + 6])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_large_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "long_equal_series", MAX_OUTPUT_INPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 4  64  511 \n",
    "1\r\n4 64 511\r\n",
    "1\n004 0064 0511\n",
])
suite.add_many("11_state", [
    "2\n4 64 511\n4 64 511\n",
    "2\n4 64 511\n1 1 6\n",
    "2\n1 1 6\n4 64 511\n",
])
suite.add_many("12_numeric", [
    document([case_of(U64 // 6, 1, 6)]),
    document([case_of(1, 2, 64), case_of(1, 2, 63)]),
    document([case_of(1, 2, 62), case_of(1, 3, 40)]),
])
suite.add("13_long_run", "hundred_repeats", document([case_of(1, 2, 20)] * 100))
suite.add("14_extreme", "hundred_maxima", document([case_of(1, 2, 64)] * 100))
suite.add("15_envelope", "no_final_newline", "1\n4 64 511", raw=True)
suite.add("15_envelope", "tabs", "1\n4\t64\t511\n")
suite.add("15_envelope", "trailing_spaces", "1 \n4 64 511 \n")
suite.skip("16_recursion", "the solution is iterative, with no recursion or call chain to deepen")
suite.skip("17_memory", "memory is constant: one series is streamed term by term")
suite.add_many("18_precision", [
    document([case_of(1, 3, 40)]),
    document([case_of(1, 5, 27)]),
    document([case_of(1, 7, 22)]),
])
suite.skip("19_collision", "no hashing or keyed containers are used, only exact integer arithmetic")
suite.add_many("20_heuristic_trap", [
    document([case_of(2 ** 22, 2, 17)]),
    document([case_of(1, 16, 8)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
