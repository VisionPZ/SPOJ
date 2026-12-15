#!/usr/bin/env python3
import random
import sys
from decimal import Decimal, getcontext
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

getcontext().prec = 50

SAMPLE = "3\n4 6\n6 4\n2 10\n"


@lru_cache(maxsize=None)
def level(radius, height):
    r = Decimal(radius)
    h_max = Decimal(height)
    slant = (r * r + h_max * h_max).sqrt()

    def surplus(h):
        return r * h * h * h / 3 + slant * h * h - 2 * slant * h_max * h_max

    if surplus(h_max) < 0:
        return h_max
    low = Decimal(0)
    high = h_max
    for _ in range(120):
        mid = (low + high) / 2
        if surplus(mid) < 0:
            low = mid
        else:
            high = mid
    return (low + high) / 2


def formatted(radius, height):
    return format(level(radius, height), ".6f")


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    lines = []
    position = 1
    for _ in range(count):
        lines.append(formatted(int(tokens[position]), int(tokens[position + 1])))
        position += 2
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "5.874692\n3.916461\n10.000000\n"


def document(hats):
    return f"{len(hats)}\n" + "".join(f"{r} {h}\n" for r, h in hats)


MAX_INPUT = document([(100, 100)] * 10000)
MAX_OUTPUT = document([(1, 100)] * 10000)

suite = Suite("BLCONE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(oracle(MAX_OUTPUT).encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1)]),
    document([(1, 1), (1, 1)]),
    document([(1, 2)]),
    document([(2, 1)]),
])
suite.add_many("03_boundary", [
    document([(100, 100)]),
    document([(1, 100)]),
    document([(100, 1)]),
    document([(1, 1), (100, 100)]),
])
suite.add_many("04_structured", [
    document([(value, value) for value in range(1, 101)]),
    document([(value, value) for value in range(100, 0, -1)]),
    document([(50, 50)] * 40),
    document([(1, 100), (100, 1)] * 20),
])
suite.add_many("05_adversarial", [
    document([(1, 100), (2, 100), (3, 100)]),
    document([(1, 99), (1, 98), (1, 97)]),
    document([(99, 100), (100, 99), (2, 99)]),
])

suite.random_cases(lambda rng, count: document(
    [(rng.randint(1, 100), rng.randint(1, 100)) for _ in range(rng.randint(1, count))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [(r, h) for r in range(1, 6) for h in range(1, 6)]
    for index in range(0, len(pairs), 5):
        yield f"g{index:03d}", document(pairs[index:index + 5])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_thousand_max_hats", MAX_INPUT)
suite.add("09_max_output", "ten_thousand_full_hats", MAX_OUTPUT)
suite.add_many("10_format", [
    " 3 \n 4 6 \n 6 4\n 2 10 \n",
    "3\r\n4 6\r\n6 4\r\n2 10\r\n",
    "3\n4\t6\n6\t4\n2\t10\n",
])
suite.add_many("11_state", [
    document([(4, 6), (4, 6), (4, 6)]),
    document([(4, 6), (6, 4), (4, 6), (6, 4)]),
])
suite.add_many("12_numeric", [
    document([(100, 100), (1, 1), (100, 1), (1, 100)]),
    document([(99, 100), (100, 99)]),
])
suite.add("13_long_run", "sample_cycle",
          document([(4, 6), (6, 4), (2, 10), (1, 1)] * 2500))
suite.add("14_extreme", "combined_maxima",
          document([(100, 100), (1, 100), (100, 1), (1, 1)] * 2500))
suite.add("15_envelope", "no_final_newline", "1\n4 6", raw=True)
suite.add("15_envelope", "tabs", "2\n4\t6\n2\t10\n")
suite.add("15_envelope", "leading_zeros", "2\n004 006\n01 02\n")
suite.add("15_envelope", "crlf", "2\r\n4 6\r\n2 10\r\n")
suite.skip("16_recursion", "bisection is an iterative loop over one hat, with no recursion or chain")
suite.skip("17_memory", "only a few scalar doubles per hat are held, nothing grows with the input")
suite.add_many("18_precision", [
    ("closest_rounding", document([(78, 96)]), ""),
    ("closest_neighbours", document([(77, 96), (79, 96), (78, 95), (78, 97)]), ""),
])
suite.skip("19_collision", "no hashing, map or keyed lookup is used in this numeric computation")
suite.skip("20_heuristic_trap", "the equation is monotone, so bisection is exact and no greedy choice exists")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
