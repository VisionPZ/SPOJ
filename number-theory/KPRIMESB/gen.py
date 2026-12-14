#!/usr/bin/env python3
import random
import sys
from bisect import bisect_right
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

LIMIT = 1000000
PRIMES = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]
SAMPLE = "2\n1000 3\n2 3 5\n49 3\n2 3 5\n"

is_prime = bytearray([1]) * (LIMIT + 1)
is_prime[0] = 0
is_prime[1] = 0
for value in range(2, int(LIMIT ** 0.5) + 1):
    if is_prime[value]:
        start = value * value
        is_prime[start::value] = bytearray(len(range(start, LIMIT + 1, value)))
PRIME_LIST = [value for value in range(2, LIMIT + 1) if is_prime[value]]


def prime_pi(n):
    return bisect_right(PRIME_LIST, n)


terms_cache = {}


def subset_terms(primes):
    key = tuple(sorted(set(primes)))
    if key not in terms_cache:
        terms = []
        for mask in range(1, 1 << len(key)):
            product = 1
            bits = 0
            for index, value in enumerate(key):
                if mask >> index & 1:
                    product *= value
                    bits += 1
                    if product > LIMIT:
                        break
            if product <= LIMIT:
                terms.append((product, bits))
        terms_cache[key] = terms
    return terms_cache[key]


def count_almost(n, primes):
    if n < 4:
        return 0
    total = (n - 1) - prime_pi(n)
    for product, bits in subset_terms(primes):
        if product > n:
            continue
        term = n // product - (1 if bits == 1 else 0)
        if bits % 2:
            total -= term
        else:
            total += term
    return total


def brute(n, primes):
    count = 0
    for value in range(2, n + 1):
        if is_prime[value]:
            continue
        if any(value % prime == 0 for prime in primes):
            continue
        count += 1
    return count


for trial in range(300):
    generator = random.Random(9100 + trial)
    n = generator.randint(0, 300)
    chosen = generator.sample(PRIMES, generator.randint(1, 4))
    assert count_almost(n, chosen) == brute(n, chosen), (n, chosen)


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for case in range(1, int(tokens[0]) + 1):
        n = int(tokens[position])
        k = int(tokens[position + 1])
        position += 2
        primes = [int(tokens[position + offset]) for offset in range(k)]
        position += k
        lines.append(f"Case {case}: {count_almost(n, primes)}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Case 1: 100\nCase 2: 1\n"


def document(cases):
    text = f"{len(cases)}\n"
    for n, primes in cases:
        text += f"{n} {len(primes)}\n" + " ".join(map(str, primes)) + "\n"
    return text


generator = random.Random(20261214)
MAX_INPUT = document([(LIMIT, [13, 17, 19, 23, 29, 31, 37, 41, 43, 47])] * 1000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(LIMIT, [47])] * 1000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("KPRIMESB", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(0, [2])]),
    document([(1, [2])]),
    document([(2, [2])]),
    document([(3, [2, 3])]),
    document([(4, [2])]),
    document([(4, [3])]),
])
suite.add_many("03_boundary", [
    document([(LIMIT - 1, [2]), (LIMIT, [2])]),
    document([(LIMIT, PRIMES[:10])]),
    document([(999999, [47]), (1000000, [47])]),
    document([(0, [47]), (1, [47]), (2, [47]), (3, [47])]),
])
suite.add_many("04_structured", [
    document([(n, PRIMES[:k]) for k, n in enumerate([100, 1000, 10000, 100000, 1000000], 1)]),
    document([(n, PRIMES[:10]) for n in [1000000, 100000, 10000, 1000, 100, 10]]),
    document([(LIMIT, [2, 2, 2]), (LIMIT, [47, 47]), (LIMIT, [2, 47, 2, 47])]),
    document([(0 if index % 2 == 0 else LIMIT, [7]) for index in range(8)]),
])
suite.add_many("05_adversarial", [
    document([(LIMIT, [47, 43, 41, 37, 31, 29, 23, 19, 17, 13])] * 1000),
    document([(LIMIT - index, PRIMES[:10]) for index in range(1000)]),
    document([(LIMIT, [13, 17, 19, 23, 29, 31, 37, 41, 43, 47])] * 999 + [(999983, [2])]),
])

suite.random_cases(lambda rng, count: document(
    [(rng.randint(0, LIMIT), rng.sample(PRIMES, rng.randint(1, 10)))
     for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [(n, [2]) for n in range(0, 10)]
    cases += [(n, [2, 3]) for n in range(0, 10)]
    cases += [(n, [3, 5]) for n in range(0, 10)]
    cases += [(n, [2, 3, 5]) for n in range(0, 10)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "thousand_wide_cases", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 1000 3 \n 2 3 5 \n 49 3\n 2 3 5 \n",
    "2\r\n1000 3\r\n2 3 5\r\n49 3\r\n2 3 5\r\n",
    "2\n1000\t3\n2\t3\t5\n49\t3\n2\t3\t5\n",
])
suite.add_many("11_state", [
    document([(1000, [2, 3, 5]), (1000, [2, 3, 5])]),
    document([(1000, [2, 3, 5]), (1000, [5, 3, 2])]),
    document([(LIMIT, [47]), (0, [47]), (LIMIT, [47])]),
])
suite.add_many("12_numeric", [
    document([(LIMIT, [2]), (LIMIT, [3]), (LIMIT, [47])]),
    document([(LIMIT, [13, 17, 19, 23, 29, 31, 37, 41, 43, 47])]),
    document([(LIMIT, [29, 31]), (LIMIT, [43, 47])]),
])
suite.add("13_long_run", "thousand_repeats", document([(LIMIT, [43])] * 1000))
suite.add("14_extreme", "combined_maxima",
          document([(LIMIT, [2, 3, 5, 7, 11, 13, 17, 19, 23, 29])] * 1000))
suite.add("15_envelope", "no_final_newline", "1\n1000 3\n2 3 5", raw=True)
suite.add("15_envelope", "leading_zeros", "1\n01000 03\n02 03 05\n")
suite.add("15_envelope", "trailing_spaces", "1 \n1000 3 \n2 3 5 \n")
suite.add("17_memory", "single_max_case", document([(LIMIT, PRIMES[:10][::-1])]))
suite.add_many("18_precision", [
    document([(value, [7]) for value in [999995, 999996, 999997, 999998, 999999, 1000000]]),
    document([(value, [2]) for value in [999998, 999999, 1000000]]),
    document([(value, [13, 17]) for value in [999999, 1000000]]),
])
suite.skip("16_recursion", "the solution is an iterative sieve with bitmask enumeration")
suite.skip("19_collision", "no hashing, sorting or keyed containers are used")
suite.skip("20_heuristic_trap", "the inclusion-exclusion count is exact, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
