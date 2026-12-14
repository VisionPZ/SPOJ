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

SAMPLE = "5\n7\n986244509\n"
BEST = 826408505


def formula(n):
    if n == 0:
        return 1
    rest = n
    while rest % 2 == 0:
        rest //= 2
    ways = 1
    divisor = 3
    while divisor * divisor <= rest:
        exponent = 0
        while rest % divisor == 0:
            rest //= divisor
            exponent += 1
        if exponent and divisor % 4 == 3 and exponent % 2:
            return 0
        if divisor % 4 == 1:
            ways *= exponent + 1
        divisor += 2
    if rest > 1:
        if rest % 4 == 3:
            return 0
        ways *= 2
    return (ways + 1) // 2


def brute(n):
    count = 0
    a = 0
    while 2 * a * a <= n:
        rest = n - a * a
        b = int(rest ** 0.5)
        while b * b > rest:
            b -= 1
        while (b + 1) * (b + 1) <= rest:
            b += 1
        if b * b == rest and b >= a:
            count += 1
        a += 1
    return count


for value in range(0, 3000):
    assert formula(value) == brute(value), value
for value in (999999999, 999999937, 999950884, 826408505, 986244509):
    assert formula(value) == brute(value), value


def oracle(text):
    return "".join(f"{formula(int(token))}\n" for token in text.split())


assert oracle(SAMPLE) == "1\n0\n2\n"


def document(values):
    return "".join(f"{value}\n" for value in values)


MAX_INPUT = document([999999999] * 50)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([BEST] * 50)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("SQUAREV1", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([1, 2]),
    document([4, 5]),
])
suite.add_many("03_boundary", [
    document([999999999]),
    document([999999937]),
    document([999950884]),
    document([999999998]),
    document([100000000]),
    document([31622]),
])
suite.add_many("04_structured", [
    document(range(1, 101, 2)),
    document(range(100, 0, -2)),
    document([123456789] * 50),
    document([index * 19753 for index in range(50)]),
    document([index % 2 for index in range(50)]),
])
suite.add_many("05_adversarial", [
    document([999999999 - index for index in range(50)]),
    document([999999937 - 4 * index for index in range(50)]),
    document([999950884 - index for index in range(50)]),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 999999999) for _ in range(rng.randint(1, count))]),
    seeds=32, per_seed=50)


def exhaustive_blocks():
    values = list(range(1, 501))
    for index in range(0, len(values), 50):
        yield f"g{index:03d}", document(values[index:index + 50])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "fifty_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "best_number", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 5 \n 7 \n 986244509 \n",
    "5\r\n7\r\n986244509\r\n",
    "5\n\n7\n\n986244509\n",
    "5\t7\t986244509\n",
])
suite.add_many("11_state", [
    document([50, 50, 50]),
    document([BEST, BEST]),
    document([BEST, 50, BEST, 50]),
])
suite.add_many("12_numeric", [
    document([999999999, 999999937, 999999998]),
    document([999950884, 999950883, 999950885]),
])
suite.add("13_long_run", "same_value", document([1105] * 50))
suite.add("14_extreme", "combined_maxima",
          document([999999999, BEST, 999999937, 999950884] * 12 + [999999999, BEST]))
suite.add("15_envelope", "no_final_newline", "5\n7\n986244509", raw=True)
suite.add_many("15_envelope", [
    "0005\n0007\n",
    "5 \n7 \n986244509 \n",
    "\t5\t\n\t7\t\n",
])
suite.add_many("18_precision", [
    document([31621 * 31621, 31622 * 31622, 31623 * 31623 - 1]),
    document([31622 * 31622 - 2, 31622 * 31622 - 1, 31622 * 31622 + 1]),
    document([2 * 31621 * 31621 + 1, 2 * 31621 * 31621 - 1]),
])
suite.add_many("20_heuristic_trap", [
    document([50, 65, 325, 1105]),
    document([4225, 5525, 9425, 105625]),
    document([BEST, 986244509]),
])
suite.skip("16_recursion", "the algorithm is a flat loop over at most 22361 candidates")
suite.skip("17_memory", "only a few scalars are held; the largest state is one 64-bit integer")
suite.skip("19_collision", "no hashing or keyed containers exist in this exact arithmetic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
