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

SAMPLE = "2\n3\n4\n"
SAMPLE_OUTPUT = "Ordinary Number\nPsycho Number\n"
LIMIT = 10000000


def classify(number):
    if number <= 1:
        return "Ordinary Number"
    remaining = number
    even = 0
    odd = 0
    divisor = 2
    while divisor * divisor <= remaining:
        if remaining % divisor == 0:
            power = 0
            while remaining % divisor == 0:
                remaining //= divisor
                power += 1
            if power & 1:
                odd += 1
            else:
                even += 1
        divisor += 1
    if remaining > 1:
        odd += 1
    return "Psycho Number" if even > odd else "Ordinary Number"


def sieve_reference(limit):
    factor = list(range(limit + 1))
    for prime in range(2, int(limit ** 0.5) + 1):
        if factor[prime] == prime:
            for multiple in range(prime * prime, limit + 1, prime):
                if factor[multiple] == multiple:
                    factor[multiple] = prime
    answer = [False] * (limit + 1)
    for number in range(2, limit + 1):
        remaining = number
        even = 0
        odd = 0
        while remaining > 1:
            prime = factor[remaining]
            power = 0
            while remaining % prime == 0:
                remaining //= prime
                power += 1
            if power & 1:
                odd += 1
            else:
                even += 1
        answer[number] = even > odd
    return answer


_reference = sieve_reference(5000)
for _number in range(0, 5001):
    assert (classify(_number) == "Psycho Number") == _reference[_number], _number

assert "\n".join(classify(value) for value in (3, 4)) + "\n" == SAMPLE_OUTPUT


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    cases = int(tokens[0])
    lines = []
    cache = {}
    position = 1
    for _ in range(cases):
        if position >= len(tokens):
            break
        number = int(tokens[position])
        position += 1
        result = cache.get(number)
        if result is None:
            result = classify(number)
            cache[number] = result
        lines.append(result)
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == SAMPLE_OUTPUT


def document(values):
    return f"{len(values)}\n" + "\n".join(str(value) for value in values) + "\n"


generator = random.Random(20261213)
MAX_INPUT = document([LIMIT] * 1000000)
MAX_OUTPUT = document([1] * 1000000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_OUTPUT_EXPECTED.encode("ascii")) == 16000000

suite = Suite("PSYCHON", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([0]),
    document([1]),
    document([2]),
    document([3]),
    document([4]),
    document([6]),
    document([8]),
    document([12]),
    document([16]),
    document([36]),
    document([0, 1, 2, 3, 4]),
])
suite.add_many("03_boundary", [
    document([1, 2, 3]),
    document([9999999, 10000000]),
    document([9999991]),
    document([2, 9999991, 10000000]),
])
suite.add_many("04_structured", [
    document(list(range(1, 1001))),
    document(list(range(1000, 0, -1))),
    document([500] * 1000),
    document([2 if index % 2 else 3 for index in range(1000)]),
    document(list(range(1, 501)) * 2),
])
suite.add_many("05_adversarial", [
    document([9999991] * 100000),
    document([8388608] * 1000),
    document([9999999] * 1000),
    document([index * index for index in range(1, 1001) if index * index <= LIMIT]),
    document([2 ** power for power in range(24)]),
    document([9699690, 9699690]),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(1, LIMIT) for _ in range(rng.randint(1, 60))]),
    seeds=32, per_seed=60)


def exhaustive_blocks():
    for start in range(0, 2000, 100):
        yield f"b{start:04d}", document(list(range(start, start + 100)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_max", MAX_INPUT)
suite.add("09_max_output", "all_one", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 3 \n 4 \n",
    "2\n\n3\n\n4\n\n",
    "2 3 4\n",
    "2\n3 4\n",
])
suite.add_many("11_state", [
    document([6, 6, 6, 6]),
    document([6, 28, 6, 28]),
    document([10000000, 10000000]),
    document([2, 4, 2, 4]),
])
suite.add_many("12_numeric", [
    document([LIMIT]),
    document([8388608]),
    document([9765625]),
    document([9699690]),
    document([2147483647]),
])
suite.add("13_long_run", "million_cycle",
          document([index % 1000 + 1 for index in range(500000)]))
suite.add("14_extreme", "alternating_maxima",
          document([LIMIT if index % 2 == 0 else 9999991 for index in range(300000)]))
suite.add("15_envelope", "no_final_newline", "1\n1234567", raw=True)
suite.add_many("15_envelope", [
    "1\n0003\n",
    "1\n\t7\t\n",
    "2\r\n3\r\n4\r\n",
    "1\n12   \n",
])
suite.skip("16_recursion", "the sieve and the queries are a flat iterative loop with no recursion")
suite.skip("17_memory", "the fixed ten million entry sieve is the largest allocation")
suite.skip("18_precision", "only exact integer exponent counts are used, with no floating point")
suite.skip("19_collision", "no hashing or keyed lookup appears in the sieve or the answers")
suite.skip("20_heuristic_trap", "the exponent parity criterion is exact, so no greedy choice exists")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
