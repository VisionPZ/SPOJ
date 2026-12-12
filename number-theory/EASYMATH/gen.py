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

SAMPLE = "3\n1 10 2 2\n20 100 3 3\n100 1000 4 5\n"
LIMIT = 1 << 32


def divisors(a, d):
    return [a + k * d for k in range(5)]


def count_free(n, m, a, d):
    total = m - n + 1
    union = 0
    for mask in range(1, 32):
        lcm = 1
        bits = 0
        for k in range(5):
            if mask >> k & 1:
                bits += 1
                lcm = lcm * divisors(a, d)[k] // math.gcd(lcm, divisors(a, d)[k])
        multiples = m // lcm - (n - 1) // lcm
        union += multiples if bits % 2 else -multiples
    return total - union


def brute(n, m, a, d):
    values = divisors(a, d)
    return sum(1 for x in range(n, m + 1) if all(x % v for v in values))


for trial in range(200):
    generator = random.Random(9300 + trial)
    n = generator.randint(1, 40)
    m = generator.randint(n, 60)
    a = generator.randint(1, 12)
    d = generator.randint(1, 8)
    assert count_free(n, m, a, d) == brute(n, m, a, d), (n, m, a, d)


def oracle(text):
    tokens = text.split()
    position = 0
    cases = int(tokens[position])
    position += 1
    lines = []
    for _ in range(cases):
        n, m, a, d = (int(tokens[position + offset]) for offset in range(4))
        position += 4
        lines.append(str(count_free(n, m, a, d)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "5\n54\n543\n"


def document(cases):
    text = f"{len(cases)}\n"
    for case in cases:
        text += " ".join(map(str, case)) + "\n"
    return text


MAX_CASES = [[LIMIT, LIMIT, LIMIT, LIMIT] for _ in range(100)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[1, LIMIT, LIMIT, 1] for _ in range(100)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("EASYMATH", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1, 1, 1, 1]]),
    document([[1, 1, 2, 1]]),
    document([[1, 2, 2, 2]]),
    document([[2, 2, 2, 1]]),
])
suite.add_many("03_boundary", [
    document([[LIMIT, LIMIT, LIMIT, LIMIT]]),
    document([[1, LIMIT, LIMIT, 1]]),
    document([[1, LIMIT, 1, 1]]),
    document([[LIMIT, LIMIT, 1, LIMIT]]),
    document([[1, 1, LIMIT, LIMIT]]),
    document([[LIMIT - 1, LIMIT, LIMIT, 1]]),
])
suite.add_many("04_structured", [
    document([[1, 1000000, 2, 2]]),
    document([[1, 1000000, 999983, 1]]),
    document([[1000000, 1000000, 7, 7]]),
    document([[1, LIMIT, 12345, 1], [1, LIMIT, 1, 12345]]),
    document([[1, 100, 2, 1], [1, 100, 3, 1]]),
])
suite.add_many("05_adversarial", [
    document([[1, LIMIT, 1, 2]]),
    document([[1, LIMIT, 2, 1]]),
    document([[1, LIMIT, 4294967291, 13]]),
    document([[1, LIMIT, 2147483647, 2147483647]]),
    document([[1, LIMIT, LIMIT - 1, 1]]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        n = rng.randint(1, LIMIT)
        m = rng.randint(n, LIMIT)
        cases.append([n, m, rng.randint(1, LIMIT), rng.randint(1, LIMIT)])
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [[n, m, a, d]
             for n in range(1, 4)
             for m in range(n, 5)
             for a in range(1, 4)
             for d in range(1, 3)]
    for index in range(0, len(cases), 6):
        yield f"g{index:03d}", document(cases[index:index + 6])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_ten_digits", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 1  10  2  2 \n 20 100 3 3\n 100 1000 4 5 \n",
    "3\r\n1 10 2 2\r\n20 100 3 3\r\n100 1000 4 5\r\n",
    "3\n1\t10\t2\t2\n20\t100\t3\t3\n100\t1000\t4\t5\n",
])
suite.add_many("11_state", [
    document([[1, 10, 2, 2], [1, 10, 2, 2]]),
    document([[1, 10, 2, 2], [1, 10, 3, 2]]),
    document([[123456789, 987654321, 97, 89]] * 50),
])
suite.add_many("12_numeric", [
    document([[LIMIT, LIMIT, LIMIT, LIMIT - 1]]),
    document([[1, LIMIT, LIMIT, LIMIT]]),
    document([[1, LIMIT, 2, 2]]),
    document([[LIMIT - 1, LIMIT, LIMIT - 1, LIMIT]]),
])
suite.add("13_long_run", "hundred_repeats",
          document([[123456789, 987654321, 97, 89]] * 100))
suite.add("14_extreme", "combined_maxima",
          document([[1, LIMIT, 1, LIMIT], [LIMIT, LIMIT, LIMIT, LIMIT],
                    [1, LIMIT, LIMIT - 1, LIMIT - 1]]))
suite.add("15_envelope", "no_final_newline", "2\n1 10 2 2\n20 100 3 3", raw=True)
suite.add("15_envelope", "leading_zeros", "2\n0001 0010 02 02\n0020 0100 03 03\n")
suite.skip("16_recursion", "inclusion-exclusion over five fixed divisors uses no recursion")
suite.skip("17_memory", "five divisors and a 32-bit mask are the whole state")
suite.skip("18_precision", "all counts are exact integers below 2^33 in 64-bit arithmetic")
suite.skip("19_collision", "no hashing is used anywhere in this arithmetic")
suite.skip("20_heuristic_trap", "inclusion-exclusion is exact, with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
