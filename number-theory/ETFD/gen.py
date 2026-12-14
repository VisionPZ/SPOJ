#!/usr/bin/env python3
import random
import sys
from bisect import bisect_left, bisect_right
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

LIMIT = 1000000

SAMPLE = ("5\n"
          "1 3 1\n"
          "1 10 2\n"
          "1 10 3\n"
          "1 100 3\n"
          "1 1000000 17\n")

phi = list(range(LIMIT + 1))
for prime in range(2, LIMIT + 1):
    if phi[prime] == prime:
        for multiple in range(prime, LIMIT + 1, prime):
            phi[multiple] -= phi[multiple] // prime

depth = [0] * (LIMIT + 1)
for value in range(2, LIMIT + 1):
    depth[value] = depth[phi[value]] + 1

positions = [[] for _ in range(max(depth) + 1)]
for value in range(1, LIMIT + 1):
    positions[depth[value]].append(value)
assert sum(len(group) for group in positions) == LIMIT


def naive_phi(value):
    result = value
    rest = value
    factor = 2
    while factor * factor <= rest:
        if rest % factor == 0:
            result -= result // factor
            while rest % factor == 0:
                rest //= factor
        factor += 1
    if rest > 1:
        result -= result // rest
    return result


def naive_depth(value):
    steps = 0
    while value != 1:
        value = naive_phi(value)
        steps += 1
    return steps


generator = random.Random(20261214)
for _ in range(120):
    value = generator.randint(1, LIMIT)
    assert depth[value] == naive_depth(value), value
assert depth[5] == 3
assert depth[1] == 0


def count(m, n, k):
    group = positions[k] if k < len(positions) else []
    return bisect_right(group, n) - bisect_left(group, m)


def oracle(text):
    tokens = text.split()
    cases = int(tokens[0])
    position = 1
    lines = []
    for _ in range(cases):
        m = int(tokens[position])
        n = int(tokens[position + 1])
        k = int(tokens[position + 2])
        position += 3
        lines.append(str(count(m, n, k)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1\n3\n5\n8\n287876\n"


def document(queries):
    text = f"{len(queries)}\n"
    for m, n, k in queries:
        text += f"{m} {n} {k}\n"
    return text


MAX_INPUT = document([(LIMIT, LIMIT, 19)] * 10000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1, LIMIT, 17)] * 10000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ETFD", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1, 0)]),
    document([(1, 2, 1)]),
    document([(2, 2, 0)]),
    document([(1, 1, 5)]),
])
suite.add_many("03_boundary", [
    document([(1, LIMIT, 0)]),
    document([(1, LIMIT, 19)]),
    document([(LIMIT, LIMIT, 19)]),
    document([(LIMIT - 1, LIMIT, 17)]),
    document([(2, 3, 1)]),
])
suite.add_many("04_structured", [
    document([(value, value, 1) for value in range(1, 501)]),
    document([(1, value, 5) for value in range(1000, 0, -1)]),
    document([(index % 7 + 1, LIMIT - index, index % 20) for index in range(200)]),
    document([(500, 500, k) for k in range(20)]),
])
suite.add_many("05_adversarial", [
    document([(1, LIMIT, k) for k in range(20)]),
    document([(m, LIMIT, 17) for m in range(1, 2001, 100)]),
    document([(LIMIT - 1, LIMIT, k) for k in range(20)]),
])
suite.random_cases(lambda rng, count: document([
    (lambda m: (m, rng.randint(m, LIMIT), rng.randint(0, 19)))(rng.randint(1, LIMIT))
    for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    queries = []
    for m in range(1, 6):
        for n in range(m, 6):
            for k in range(4):
                queries.append((m, n, k))
    for index in range(0, len(queries), 15):
        yield f"g{index:03d}", document(queries[index:index + 15])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_thousand_longest_lines", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_thousand_max_counts", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 7 3 \n",
    "2\n\n1 10 2\n\n1 10 3\n",
    "1\n1    10    2\n",
])
suite.add_many("11_state", [
    document([(1, 10, 2), (1, 10, 2)]),
    document([(1, 10, 2), (10, 10, 2)]),
    document([(1, LIMIT, 17), (1, LIMIT, 17), (1, LIMIT, 16)]),
])
suite.add_many("12_numeric", [
    document([(1, LIMIT, 17)]),
    document([(LIMIT, LIMIT, 0)]),
    document([(LIMIT - 1, LIMIT, 19)]),
])
suite.add("13_long_run", "ten_thousand_identical", document([(1, LIMIT, 19)] * 10000))
suite.add("14_extreme", "ten_thousand_full_range",
          document([(1, LIMIT, index % 20) for index in range(10000)]))
suite.add("15_envelope", "no_final_newline", "1\n1 10 2", raw=True)
suite.add("15_envelope", "tabs", "1\n1\t10\t2\n")
suite.add("15_envelope", "crlf", "2\r\n1 10 2\r\n1 10 3\r\n")
suite.add("15_envelope", "leading_zeros", "1\n0001 0010 0002\n")
suite.add("15_envelope", "trailing_spaces", "1\n1 10 2   \n")
suite.skip("16_recursion", "the phi chain has at most 20 steps and is walked iteratively")
suite.skip("17_memory", "the largest table is a few arrays of one million entries")
suite.skip("18_precision", "all counts are exact integers below one million")
suite.skip("19_collision", "the sieve and prefix sums use no hashing at all")
suite.skip("20_heuristic_trap", "the totient sieve is exact and makes no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
