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

SAMPLE = "7\n1\n10\n100\n1000\n10000\n100000\n1000000\n"


class PrimeTable:
    def __init__(self):
        self.primes = [2]

    def ensure(self, count):
        if count <= len(self.primes):
            return
        if count < 6:
            limit = 32
        else:
            limit = int(count * (math.log(count) + math.log(math.log(count)))) + 10
        while True:
            flags = bytearray([1]) * (limit + 1)
            flags[0] = 0
            flags[1] = 0
            for prime in range(2, int(limit ** 0.5) + 1):
                if flags[prime]:
                    start = prime * prime
                    flags[start::prime] = bytearray((limit - start) // prime + 1)
            primes = [value for value in range(2, limit + 1) if flags[value]]
            if len(primes) >= count:
                self.primes = primes
                return
            limit *= 2

    def __getitem__(self, index):
        self.ensure(index + 1)
        return self.primes[index]


TABLE = PrimeTable()


def oracle(text):
    tokens = text.split()
    position = 0
    count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(count):
        k = int(tokens[position])
        position += 1
        lines.append(str(TABLE[k - 1]))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "2\n29\n541\n7919\n104729\n1299709\n15485863\n"


def document(queries):
    return f"{len(queries)}\n" + "\n".join(map(str, queries)) + "\n"


generator = random.Random(20261216)
MAX_QUERIES = [generator.randint(1, 5000000) for _ in range(49999)] + [5000000]
MAX_INPUT = document(MAX_QUERIES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([5000000] * 50000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("TDKPRIME", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([1, 2]),
    document([2, 3, 4]),
    document([5]),
])
suite.add_many("03_boundary", [
    document([5000000]),
    document([4999999, 5000000]),
    document([1, 5000000]),
])
suite.add_many("04_structured", [
    document(list(range(1, 1001))),
    document(list(range(1000, 0, -1))),
    document([12345] * 1000),
    document([index % 100 + 1 for index in range(1000)]),
])
suite.add_many("05_adversarial", [
    document([5000000] * 1000),
    document([4999999] * 1000),
    document(list(range(4999000, 5000000))),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 5000000) for _ in range(rng.randint(1, count))]),
    seeds=32, per_seed=100)


def exhaustive_blocks():
    orders = []
    values = list(range(1, 11))
    orders.append(values)
    orders.append(list(reversed(values)))
    for index in range(2, 10):
        orders.append(values[:index] + values[index:][::-1] + values[:index])
    for index, order in enumerate(orders):
        yield f"g{index:03d}", document(order)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "fifty_thousand_queries", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "largest_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 1 \n 2 \n 3 \n",
    "3\r\n1\r\n2\r\n3\r\n",
    "3\n\t1\n\t2\n\t3\n",
])
suite.add_many("11_state", [
    document([7, 7]),
    document([7, 8, 7]),
])
suite.add("12_numeric", "extreme_indices", document([1, 5000000, 1, 5000000]))
suite.add("13_long_run", "sequential_run", document(list(range(1, 50001))))
suite.add("14_extreme", "combined_maxima",
          document([5000000] * 25000 + [1] * 25000))
suite.add("15_envelope", "no_final_newline", "2\n1\n2", raw=True)
suite.skip("16_recursion", "the sieve and the prime scan are both iterative loops")
suite.add("17_memory", "largest_sieve",
          document([5000000 - index % 2 for index in range(50000)]))
suite.skip("18_precision", "prime indices are exact integers, with no rounding")
suite.skip("19_collision", "the sieve is indexed by value, never by a hash")
suite.add("20_heuristic_trap", "one_is_not_prime", document([1, 2, 3]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
