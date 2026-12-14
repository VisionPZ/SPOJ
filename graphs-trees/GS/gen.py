#!/usr/bin/env python3
import random
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "1\n3 2 3\n1 2 1\n2 3 1\n"


def exact_expected(n, edges, st, en):
    if st == en:
        return Fraction(0)
    adj = [[] for _ in range(n + 1)]
    for u, v, c in edges:
        adj[u].append((v, c))
        adj[v].append((u, c))
    parent = [0] * (n + 1)
    pweight = [0] * (n + 1)
    order = []
    seen = [False] * (n + 1)
    seen[en] = True
    stack = [en]
    while stack:
        x = stack.pop()
        order.append(x)
        for y, c in adj[x]:
            if not seen[y]:
                seen[y] = True
                parent[y] = x
                pweight[y] = c
                stack.append(y)
    volume = [0] * (n + 1)
    for x in reversed(order):
        volume[x] = sum(c for _, c in adj[x]) + sum(
            volume[y] for y, _ in adj[x] if parent[y] == x)
    total = Fraction(0)
    x = st
    while x != en:
        total += Fraction(volume[x], pweight[x])
        x = parent[x]
    return total


def brute(n, edges, st, en):
    if st == en:
        return Fraction(0)
    adj = [[] for _ in range(n + 1)]
    wsum = [0] * (n + 1)
    for u, v, c in edges:
        adj[u].append((v, c))
        adj[v].append((u, c))
        wsum[u] += c
        wsum[v] += c
    nodes = [x for x in range(1, n + 1) if x != en]
    index = {x: i for i, x in enumerate(nodes)}
    m = len(nodes)
    a = [[Fraction(0)] * (m + 1) for _ in range(m)]
    for x in nodes:
        r = index[x]
        a[r][r] = Fraction(1)
        a[r][m] = Fraction(1)
        for y, c in adj[x]:
            if y != en:
                a[r][index[y]] -= Fraction(c, wsum[x])
    for col in range(m):
        piv = next(r for r in range(col, m) if a[r][col] != 0)
        a[col], a[piv] = a[piv], a[col]
        for r in range(col + 1, m):
            if a[r][col] == 0:
                continue
            factor = a[r][col] / a[col][col]
            for k in range(col, m + 1):
                a[r][k] -= factor * a[col][k]
    x = [Fraction(0)] * m
    for r in range(m - 1, -1, -1):
        s = a[r][m]
        for k in range(r + 1, m):
            s -= a[r][k] * x[k]
        x[r] = s / a[r][r]
    return x[index[st]]


for trial in range(150):
    generator = random.Random(9000 + trial)
    count = generator.randint(2, 5)
    tree = [(generator.randint(1, v - 1), v, generator.randint(1, 100))
            for v in range(2, count + 1)]
    start = generator.randint(1, count)
    finish = generator.randint(1, count)
    assert exact_expected(count, tree, start, finish) == brute(
        count, tree, start, finish), (count, tree, start, finish)


def rounding_distance(value):
    scaled = value * 100000
    floor = scaled.numerator // scaled.denominator
    return abs((scaled - floor) - Fraction(1, 2))


def parse(text):
    tokens = text.split()
    position = 0
    cases = []
    count = int(tokens[position])
    position += 1
    for _ in range(count):
        n = int(tokens[position])
        st = int(tokens[position + 1])
        en = int(tokens[position + 2])
        position += 3
        edges = []
        for _ in range(n - 1):
            u = int(tokens[position])
            v = int(tokens[position + 1])
            c = int(tokens[position + 2])
            position += 3
            edges.append((u, v, c))
        cases.append((n, edges, st, en))
    return cases


def oracle(text):
    lines = []
    for n, edges, st, en in parse(text):
        value = exact_expected(n, edges, st, en)
        if rounding_distance(value) <= Fraction(1, 1000):
            raise ValueError(f"case too close to a rounding boundary: {value}")
        lines.append(f"{float(value):.5f}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "3.00000\n"


def case_text(n, st, en, edges):
    text = f"{n} {st} {en}\n"
    for u, v, c in edges:
        text += f"{u} {v} {c}\n"
    return text


def document(cases):
    return f"{len(cases)}\n" + "".join(case_text(*case) for case in cases)


def path(n, weights, start=1, finish=None):
    finish = n if finish is None else finish
    edges = [(i, i + 1, weights[i - 1]) for i in range(1, n)]
    return (n, start, finish, edges)


def star(n, weights, start=1, finish=2):
    edges = [(1, v, weights[v - 2]) for v in range(2, n + 1)]
    return (n, start, finish, edges)


def random_case(rng):
    while True:
        n = rng.randint(2, 15)
        edges = []
        for v in range(2, n + 1):
            if rng.random() < 0.5:
                c = rng.choice([1, 2, 3, 5, 10, 50, 100])
            else:
                c = rng.randint(1, 100)
            edges.append((rng.randint(1, v - 1), v, c))
        start = rng.randint(1, n)
        finish = rng.randint(1, n)
        if rounding_distance(exact_expected(n, edges, start, finish)) > Fraction(1, 1000):
            return (n, start, finish, edges)


MAX_INPUT_CASES = []
for _ in range(20):
    MAX_INPUT_CASES.append((15, 15, 14, [
        (1, 10, 100), (2, 10, 100), (3, 11, 100), (4, 11, 100), (5, 12, 100),
        (6, 12, 100), (7, 13, 100), (8, 13, 100), (9, 14, 100),
        (10, 11, 100), (11, 12, 100), (12, 13, 100), (13, 14, 100), (14, 15, 100),
    ]))
MAX_INPUT = document(MAX_INPUT_CASES)

OUT_WEIGHTS = [100] * 7 + [1] * 7
MAX_OUTPUT = document([path(15, OUT_WEIGHTS)] * 20)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("GS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1, 1, [])]),
    document([(2, 1, 2, [(1, 2, 1)])]),
    document([(2, 1, 1, [(1, 2, 100)])]),
    document([(3, 2, 2, [(1, 2, 5), (2, 3, 7)])]),
])
suite.add_many("03_boundary", [
    document([(15, 1, 15, [(i, i + 1, 1) for i in range(1, 15)])]),
    document([(15, 15, 1, [(i, i + 1, 100) for i in range(1, 15)])]),
    document([(15, 7, 7, [(i, i + 1, 100) for i in range(1, 15)])]),
])
suite.add_many("04_structured", [
    document([path(15, [7] * 14)]),
    document([path(15, list(range(1, 15)))]),
    document([star(15, [100] * 14, start=2, finish=3)]),
])
suite.add_many("05_adversarial", [
    document([path(15, OUT_WEIGHTS)]),
    document([star(15, [100, 1] * 7, start=2, finish=3)]),
    document([(8, 1, 2, [(1, 3, 1), (3, 2, 1)] + [(3, v, 100) for v in range(4, 9)])]),
])
suite.random_cases(lambda rng, count: document(
    [random_case(rng) for _ in range(rng.randint(2, 5))]),
    seeds=32, per_seed=1)


def exhaustive_blocks():
    cases = []
    for weight in (1, 2):
        for start, finish in ((1, 2), (2, 1)):
            cases.append((2, start, finish, [(1, 2, weight)]))
    for first in (1, 2, 3):
        for second in (1, 2, 3):
            for start, finish in ((1, 3), (3, 2), (2, 1), (1, 1)):
                cases.append((3, start, finish, [(1, 2, first), (2, 3, second)]))
    for index in range(0, len(cases), 6):
        yield f"g{index:03d}", document(cases[index:index + 6])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_max_cases", MAX_INPUT)
suite.add("09_max_output", "largest_expected", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "  1 \n 3   2 3 \n 1  2  1 \n 2 3   1 \n",
    "1\r\n3 2 3\r\n1 2 1\r\n2 3 1\r\n",
])
suite.add_many("11_state", [
    document([path(5, [1, 2, 3, 4]), path(5, [1, 2, 3, 4])]),
    document([path(5, [1, 2, 3, 4]), path(5, [1, 2, 3, 4], start=5, finish=1)]),
])
suite.add("12_numeric", "hundred_weights",
          document([path(15, [100] * 14), star(15, [100] * 14, start=2, finish=3)]))
suite.add("13_long_run", "twenty_unit_paths", document([path(15, [1] * 14)] * 20))
suite.add("14_extreme", "combined_maxima", document(
    [path(15, [100] * 14, start=8, finish=9), star(15, [100] * 14, start=15, finish=14)] * 10))
suite.add("15_envelope", "no_final_newline", "1\n3 2 3\n1 2 1\n2 3 1", raw=True)
suite.add_many("15_envelope", [
    "1\n3\t2\t3\n1\t2\t1\n2\t3\t1\n",
    "1\n003 02 03\n01 02 001\n02 03 001\n",
])
suite.add_many("18_precision", [
    document([path(4, [1, 3, 7])]),
    document([path(6, [2, 3, 5, 7, 11])]),
    document([star(5, [1, 2, 3, 4], start=5, finish=2)]),
])
suite.add("20_heuristic_trap", "detour_beats_distance",
          document([(8, 1, 2, [(1, 3, 1), (3, 2, 1)] + [(3, v, 50) for v in range(4, 9)])]))
suite.skip("16_recursion", "the expected value is a flat linear system with no recursion")
suite.skip("17_memory", "fifteen junctions need only a 15 by 16 matrix of doubles")
suite.skip("19_collision", "no hashing or keyed lookup is used in this linear algebra")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
