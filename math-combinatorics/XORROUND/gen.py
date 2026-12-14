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

SAMPLE = "2\n3 1\n1 2 3\n5 100\n1 11 111 1111 11111\n"
SAMPLE_OUT = "0 0 0\n11117 101 1075 12127 12081\n"


def simulate(values, rounds):
    n = len(values)
    current = list(values)
    for _ in range(rounds):
        current = [current[(i - 1) % n] ^ current[i] ^ current[(i + 1) % n]
                   for i in range(n)]
    return current


def rotate(value, shift, n):
    shift %= n
    return ((value << shift) | (value >> (n - shift))) & ((1 << n) - 1)


def multiply(left, right, n):
    result = 0
    shift = 0
    while right:
        if right & 1:
            result ^= rotate(left, shift, n)
        right >>= 1
        shift += 1
    return result


@lru_cache(maxsize=None)
def kernel(n, rounds):
    base = 1 | 2 | (1 << (n - 1))
    result = 1
    exponent = rounds
    while exponent:
        if exponent & 1:
            result = multiply(result, base, n)
        base = multiply(base, base, n)
        exponent >>= 1
    return result


def apply_kernel(values, bits):
    n = len(values)
    out = [0] * n
    shift = 0
    while bits:
        if bits & 1:
            for i in range(n):
                out[i] ^= values[(i - shift) % n]
        bits >>= 1
        shift += 1
    return out


@lru_cache(maxsize=None)
def solve(values, rounds):
    if rounds <= 64:
        return tuple(simulate(list(values), rounds))
    return tuple(apply_kernel(list(values), kernel(len(values), rounds)))


for trial in range(300):
    generator = random.Random(7700 + trial)
    n = generator.randint(3, 9)
    rounds = generator.randint(0, 40)
    values = [generator.randint(0, 1023) for _ in range(n)]
    assert apply_kernel(values, kernel(n, rounds)) == simulate(values, rounds), (
        n, rounds, values)
    assert solve(tuple(values), rounds) == tuple(simulate(values, rounds))


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(case_count):
        n = int(tokens[position])
        rounds = int(tokens[position + 1])
        position += 2
        values = tuple(int(tokens[position + offset]) for offset in range(n))
        position += n
        lines.append(" ".join(str(v) for v in solve(values, rounds)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == SAMPLE_OUT


def document(cases):
    text = f"{len(cases)}\n"
    for n, rounds, values in cases:
        text += f"{n} {rounds}\n" + " ".join(map(str, values)) + "\n"
    return text


generator = random.Random(20261214)
MAX_VALUES = [1000000000] * 500
MAX_INPUT = document([(500, 1000000000, MAX_VALUES)] * 50)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

rng = random.Random(424242)
candidates = [
    [1000000000] * 500,
    [rng.randint(0, 1000000000) for _ in range(500)],
    [rng.randint(536870912, 1000000000) for _ in range(500)],
    [rng.randint(999000000, 1000000000) for _ in range(500)],
]
best_values = max(
    candidates,
    key=lambda values: len(" ".join(str(v) for v in solve(tuple(values), 1000000000))))
MAX_OUTPUT = document([(500, 999999999, best_values)] * 50)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("XORROUND", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1\n3 1\n0 0 0\n",
    "1\n3 1\n1 0 0\n",
    "1\n3 2\n1 2 3\n",
    "1\n3 1000000000\n0 0 1\n",
])
suite.add_many("03_boundary", [
    document([(3, 1000000000, [1000000000] * 3)]),
    document([(500, 1, [0] * 500)]),
    document([(4, 1, [1, 2, 4, 8])]),
    document([(499, 999999999, [1000000000 - i for i in range(499)])]),
])
suite.add_many("04_structured", [
    document([(64, 12345, [7] * 64)]),
    document([(100, 777, list(range(100)))]),
    document([(100, 777, list(range(99, -1, -1)))]),
    document([(200, 1, [0 if i % 2 else 1000000000 for i in range(200)])]),
    document([(50, 999999999, [i % 7 for i in range(50)])]),
])
suite.add_many("05_adversarial", [
    document([(3, 536870912, [1000000000, 1, 0])]),
    document([(3, 999999999, [5, 6, 7])]),
    document([(4, 1000000000, [1, 2, 4, 8])]),
    document([(7, 1000000000, [1000000000 - i for i in range(7)])]),
    document([(500, 999999937, [i * 1000003 % 1000000000 for i in range(500)])]),
])

def random_case(rng):
    n = rng.randint(3, 60)
    return (n, rng.randint(1, 1000000000),
            [rng.randint(0, 1000000000) for _ in range(n)])


suite.random_cases(lambda rng, count: document([random_case(rng) for _ in range(count)]),
                   seeds=32, per_seed=5)


def exhaustive_blocks():
    blocks = []
    cases = [(3, k, [a, b, c]) for k in range(1, 6)
             for a in range(2) for b in range(2) for c in range(2)]
    cases += [(4, k, [a, b, c, d]) for k in range(1, 4)
              for a in range(2) for b in range(2) for c in range(2) for d in range(2)]
    cases += [(3, 1000000000, [a, b, c]) for a in (0, 1, 7)
              for b in (0, 1, 7) for c in (0, 1, 7)]
    for index in range(0, len(cases), 10):
        blocks.append((f"g{index:03d}", document(cases[index:index + 10])))
    return blocks


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "fifty_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "widest_numbers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3  1 \n 1  2  3 \n",
    "2\r\n3 1\r\n1 2 3\r\n3 2\r\n4 5 6\r\n",
    "\n1\n\n3 1\n1 2 3\n\n",
])
suite.add_many("11_state", [
    document([(500, 5, list(range(500))), (3, 5, [1, 2, 3]),
              (500, 5, list(range(500)))]),
    document([(3, 1, [1, 2, 3]), (3, 1, [1, 2, 3])]),
    document([(4, 2, [1, 2, 3, 4]), (4, 3, [1, 2, 3, 4]), (4, 4, [1, 2, 3, 4])]),
])
suite.add_many("12_numeric", [
    document([(500, 1000000000, [1000000000] * 500)]),
    document([(500, 1000000000, [0] * 500)]),
    document([(3, 999999937, [1000000000, 1000000000, 0])]),
])
suite.add_many("13_long_run", [
    document([(500, 1000000000, [(i * 7919) % 1000000000 for i in range(500)])]
             * 10),
])
suite.add_many("14_extreme", [
    document([(500, 1000000000,
                [999999999 if i % 2 else 1000000000 for i in range(500)])] * 10),
])
suite.add("15_envelope", "no_final_newline", "1\n3 1\n1 2 3", raw=True)
suite.add("15_envelope", "tabs", "1\n3 1\n1\t2\t3\n")
suite.add("15_envelope", "crlf", "1\r\n3 1\r\n1 2 3\r\n")
suite.add("15_envelope", "trailing_spaces", "1 \n3 1 \n1 2 3 \n")
suite.skip("16_recursion", "no recursion: the kernel uses iterative binary exponentiation")
suite.add("17_memory", "fifty_zero_cases",
          document([(500, 1000000000, [0] * 500)] * 50))
suite.skip("18_precision", "XOR is exact on integers, so there is no rounding to lose")
suite.skip("19_collision", "no hashing or keyed lookup appears anywhere in the solution")
suite.add_many("20_heuristic_trap", [
    document([(3, 536870912, [1, 2, 4])]),
    document([(8, 1000000000, list(range(8)))]),
    document([(16, 999999999, [i * 65537 % 1000000000 for i in range(16)])]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
