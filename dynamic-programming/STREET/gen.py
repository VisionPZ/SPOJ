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

SAMPLE = "10 2 4\n7\n3\n12\n11\n13\n4\n8\n6\n6\n20\n"
SAMPLE_TWO = "10 3 4\n7 3 12 11 13 4 8 6 6 20\n"


def dp_solve(n, k, t, r):
    prev = [0] * (n + 1)
    for _ in range(k):
        cur = [0] * (n + 1)
        for i in range(1, n + 1):
            best = cur[i - 1]
            lowest = 101
            limit = min(t, i)
            for length in range(1, limit + 1):
                value = r[i - length]
                if value < lowest:
                    lowest = value
                candidate = prev[i - length] + lowest * length
                if candidate > best:
                    best = candidate
            cur[i] = best
        if cur == prev:
            break
        prev = cur
    return prev[n]


def brute(n, k, t, r):
    @lru_cache(maxsize=None)
    def go(pos, left):
        if pos >= n or left == 0:
            return 0
        best = go(pos + 1, left)
        lowest = 101
        for end in range(pos, min(n, pos + t)):
            lowest = min(lowest, r[end])
            candidate = lowest * (end - pos + 1) + go(end + 1, left - 1)
            if candidate > best:
                best = candidate
        return best

    return go(0, k)


for trial in range(300):
    generator = random.Random(9000 + trial)
    n = generator.randint(1, 7)
    k = generator.randint(1, n)
    t = generator.randint(1, n)
    r = [generator.randint(1, 10) for _ in range(n)]
    assert dp_solve(n, k, t, r) == brute(n, k, t, r), (n, k, t, r)


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position < len(tokens):
        n = int(tokens[position])
        k = int(tokens[position + 1])
        t = int(tokens[position + 2])
        position += 3
        r = [int(value) for value in tokens[position:position + n]]
        position += n
        lines.append(str(dp_solve(n, k, t, r)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "57\n"
assert oracle(SAMPLE_TWO) == "71\n"


def document(n, k, t, r, separator=" "):
    return f"{n} {k} {t}\n" + separator.join(map(str, r)) + "\n"


MAX_INPUT = document(500, 500, 500, [100] * 500)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(500, 1, 500, [100] * 500)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_INPUT_EXPECTED == "50000\n"
assert MAX_OUTPUT_EXPECTED == "50000\n"

suite = Suite("STREET", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(1, 1, 1, [7]),
    document(1, 1, 1, [100]),
    document(2, 1, 1, [3, 9]),
    document(2, 2, 1, [3, 9]),
    document(2, 1, 2, [3, 9]),
])
suite.add_many("03_boundary", [
    document(500, 500, 500, [1] * 500),
    document(500, 1, 1, [100] * 500),
    document(500, 250, 500, [100] * 500),
    document(3, 3, 3, [100, 100, 100]),
])
suite.add_many("04_structured", [
    document(500, 2, 500, [index % 100 + 1 for index in range(500)]),
    document(500, 2, 500, [100 - index % 100 for index in range(500)]),
    document(500, 3, 500, [7] * 500),
    document(500, 100, 500, [100 if index % 2 == 0 else 1 for index in range(500)]),
    document(500, 4, 250, [50] * 250 + [100] * 250),
])
suite.add_many("05_adversarial", [
    document(500, 500, 1, [index % 100 + 1 for index in range(500)]),
    document(500, 250, 2, [100 if index % 2 == 0 else 1 for index in range(500)]),
    document(500, 1, 500, [min(index + 1, 500 - index, 100) for index in range(500)]),
    document(500, 500, 500, [1 + index % 3 for index in range(500)]),
    document(500, 125, 4, [1, 100, 100, 1] * 125),
])
def random_block(rng, count):
    n = rng.randint(1, 12)
    k = rng.randint(1, n)
    t = rng.randint(1, n)
    return document(n, k, t, [rng.randint(1, 100) for _ in range(n)])


suite.random_cases(random_block, seeds=32, per_seed=1)


def exhaustive_blocks():
    index = 0
    for n in range(1, 4):
        for values in range(3 ** n):
            digits = []
            rest = values
            for _ in range(n):
                digits.append(rest % 3 + 1)
                rest //= 3
            yield f"a{index:03d}", document(n, 1, n, digits)
            index += 1
    for values in range(27):
        digits = []
        rest = values
        for _ in range(3):
            digits.append(rest % 3 + 1)
            rest //= 3
        yield f"b{index:03d}", document(3, 2, 2, digits)
        index += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_case", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "max_answer", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "  10   2   4  \n 7  3 12 11 13 4 8 6 6 20 \n",
    "10\n2\n4\n7\n3\n12\n11\n13\n4\n8\n6\n6\n20\n",
    "10 2 4\n\n7\n\n3 12\n11 13 4\n8 6\n6 20\n\n",
])
suite.add("10_format", "tabs", "10\t2\t4\n7\t3\t12\t11\t13\t4\t8\t6\t6\t20\n", raw=True)
suite.add("10_format", "crlf", "10 2 4\r\n7 3 12 11 13 4 8 6 6 20\r\n", raw=True)
suite.add_many("11_state", [
    document(3, 1, 3, [5, 1, 5]),
    document(5, 1, 5, [2, 1, 1, 1, 2]),
    document(6, 2, 3, [9, 9, 1, 9, 9, 1]),
])
suite.add_many("12_numeric", [
    document(500, 1, 499, [100] * 500),
    document(499, 499, 499, [100] * 499),
])
suite.add_many("13_long_run", [
    document(500, 500, 1, [1 + index * 37 % 100 for index in range(500)]),
    document(500, 500, 500, [2] * 500),
])
suite.add("14_extreme", "combined_maxima",
          document(500, 2, 500, [100] * 250 + [99] * 250))
suite.add("15_envelope", "no_final_newline",
          "10 2 4\n7\n3\n12\n11\n13\n4\n8\n6\n6\n20", raw=True)
suite.add("15_envelope", "trailing_spaces",
          "10 2 4 \n7 3 12 11 13 4 8 6 6 20 \n", raw=True)
suite.add("15_envelope", "leading_zeros", "03 02 02\n05\n3\n05\n")
suite.add("20_heuristic_trap", "wide_low_first",
          document(8, 2, 3, [3, 3, 3, 100, 100, 3, 3, 3]))
suite.skip("16_recursion", "the DP is iterative with two rolling arrays, so no recursion depth exists")
suite.skip("17_memory", "two arrays of 501 ints are the whole state, so allocation is trivial")
suite.skip("18_precision", "every value is an exact integer bounded by 100 times 500, with no rounding")
suite.skip("19_collision", "no hashing is used; the DP indexes flat arrays by position")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
