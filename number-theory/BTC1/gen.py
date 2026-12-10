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

SAMPLE = "5\n00000001\n00000002\n00000003\n5ead085c\n8000b692\n"
PRIME = 2147482663
ORDER = 2147530387
GENERATOR = (1, 1134517394)


def add(first, second):
    if first is None:
        return second
    if second is None:
        return first
    x1, y1 = first
    x2, y2 = second
    if x1 == x2:
        if (y1 + y2) % PRIME == 0:
            return None
        slope = 3 * x1 * x1 * pow(2 * y1, PRIME - 2, PRIME) % PRIME
    else:
        slope = (y2 - y1) * pow((x2 - x1) % PRIME, PRIME - 2, PRIME) % PRIME
    x3 = (slope * slope - x1 - x2) % PRIME
    y3 = (slope * (x1 - x3) - y1) % PRIME
    return (x3, y3)


def multiply(point, scalar):
    result = None
    while scalar:
        if scalar & 1:
            result = add(result, point)
        point = add(point, point)
        scalar >>= 1
    return result


def compress(point):
    x, y = point
    return ('03' if y & 1 else '02') + format(x, '08x')


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    return "\n".join(compress(multiply(GENERATOR, int(tokens[index + 1], 16)))
                     for index in range(count)) + "\n"


assert oracle(SAMPLE) == ("0200000001\n0243fffdf3\n021e5afa66\n020f6d5199\n"
                          "0300000001\n")

for key in range(1, 20):
    point = None
    for _ in range(key):
        point = add(point, GENERATOR)
    assert point == multiply(GENERATOR, key)


def document(keys):
    return f"{len(keys)}\n" + "".join(f"{key:08x}\n" for key in keys)


generator = random.Random(20261210)
MAX_KEYS = [generator.randrange(1, ORDER) for _ in range(2000)]
MAX_INPUT = document(MAX_KEYS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MANY_KEYS = list(range(1, 2001))
MAX_OUTPUT = document(MANY_KEYS)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("BTC1", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
    document([4]),
    document([1, 2, 3, 4]),
])
suite.add_many("03_boundary", [
    document([1, ORDER - 1]),
    document([(ORDER - 1) // 2]),
    document([2 ** 31]),
    document([2 ** 31 - 1]),
    document([ORDER - 2]),
])
suite.add_many("04_structured", [
    document([2 ** power for power in range(31)]),
    document([2 ** power - 1 for power in range(1, 31)]),
    document([ORDER - 1 - power for power in range(10)]),
])
suite.add_many("05_adversarial", [
    document([ORDER - 1, ORDER - 2, ORDER - 3]),
    document([0x55555555, 0x2AAAAAAA, 0x7FFFFFFF]),
    document([0x8000B692, 0x8000B691, 0x40005B49]),
])

suite.random_cases(lambda rng, count: document([rng.randrange(1, ORDER) for _ in range(5)]),
                   seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in range(1, 41, 8):
        yield f"g{start:03d}", document(list(range(start, min(start + 8, 41))))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_thousand_keys", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "two_thousand_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 00000001 \n 00000002 \n 00000003 \n",
    "3\r\n00000001\r\n00000002\r\n00000003\r\n",
    "3\n00000001\n00000002\n00000003",
])
suite.add_many("11_state", [
    document([12345, 12345, 12345]),
    document([ORDER - 1, 1, ORDER - 1]),
    document([1] * 10),
])
suite.add("12_numeric", "scalar_extremes",
          document([1, ORDER - 1, 2 ** 31, 2 ** 31 - 1, 0x40005B49]))
suite.add("13_long_run", "two_thousand_repeats", document([ORDER - 1] * 2000))
suite.add("14_extreme", "combined_maxima",
          document([value for index in range(2000)
                    for value in ([1, ORDER - 1, 2 ** (index % 31) or 1])][:2000]))
suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs", "3\n1\n\t2\n3\n")
suite.skip("16_recursion", "the ladder multiplication is an iterative double-and-add loop")
suite.skip("17_memory", "a few points and 64-bit words are all the state")
suite.skip("18_precision", "field elements use exact modular arithmetic in 128-bit products")
suite.skip("19_collision", "no hashing is used, only exact field arithmetic")
suite.skip("20_heuristic_trap", "double-and-add is exact for every scalar")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
