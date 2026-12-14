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

SAMPLE = "3\n2 1 0 0 3 3\n1 1 1 1 1 2\n1 0 2 3 4 6\n"
LIMIT = 1000000000


def ext_gcd(a, b):
    old_r, r = a, b
    old_s, s = 1, 0
    old_t, t = 0, 1
    while r:
        q = old_r // r
        old_r, r = r, old_r - q * r
        old_s, s = s, old_s - q * s
        old_t, t = t, old_t - q * t
    if old_r < 0:
        return -old_r, -old_s, -old_t
    return old_r, old_s, old_t


def basis_of(vectors):
    rows = [vector for vector in vectors if vector != (0, 0)]
    if not rows:
        return (0, 0), (0, 0)
    cur = rows[0]
    tails = []
    for vector in rows[1:]:
        a, b = cur
        c, d = vector
        g, s, t = ext_gcd(a, c)
        cur = (g, s * b + t * d)
        if g:
            tails.append((c // g) * b - (a // g) * d)
        else:
            tails.append(d)
    h = 0
    for tail in tails:
        h = math.gcd(h, tail)
    g, y = cur
    g = abs(g)
    h = abs(h)
    if h:
        y %= h
    return (g, y), (0, h)


def in_lattice(basis, point):
    (g, y), (_, h) = basis
    x, w = point
    if g == 0:
        if x != 0:
            return False
        return w % h == 0 if h else w == 0
    if x % g != 0:
        return False
    m = x // g
    if h == 0:
        return w == m * y
    return (w - m * y) % h == 0


def movable(k, n, dx, dy):
    return in_lattice(basis_of([(k, n), (k, -n), (n, k), (n, -k)]), (dx, dy))


def formula(k, n, dx, dy):
    d = math.gcd(k, n)
    if dx % d != 0 or dy % d != 0:
        return False
    a, b = k // d, n // d
    if (a + b) % 2 != 0:
        return True
    return (dx // d - dy // d) % 2 == 0


for k in range(0, 7):
    for n in range(0, 7):
        if k + n == 0:
            continue
        for dx in range(-6, 7):
            for dy in range(-6, 7):
                assert formula(k, n, dx, dy) == movable(k, n, dx, dy), (k, n, dx, dy)

probe = random.Random(20261211)
for _ in range(4000):
    k = probe.randint(0, 60)
    n = probe.randint(0, 60)
    if k + n == 0:
        k = 1
    dx = probe.randint(-80, 80)
    dy = probe.randint(-80, 80)
    assert formula(k, n, dx, dy) == movable(k, n, dx, dy), (k, n, dx, dy)


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    position = 1
    lines = []
    for _ in range(count):
        k, n, x1, y1, x2, y2 = (int(tokens[position + offset]) for offset in range(6))
        position += 6
        lines.append("TAK" if movable(k, n, x2 - x1, y2 - y1) else "NIE")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "TAK\nNIE\nTAK\n"


def document(cases):
    text = f"{len(cases)}\n"
    for case in cases:
        text += " ".join(str(value) for value in case) + "\n"
    return text


MAX_CASE = (LIMIT, LIMIT, -LIMIT, -LIMIT, LIMIT, LIMIT)
MAX_INPUT = document([MAX_CASE] * 20000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1, 0, 0, 0, 1, 1)] * 20000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_OUTPUT_EXPECTED) == 80000
assert set(MAX_OUTPUT_EXPECTED.split()) == {"TAK"}

suite = Suite("AE2B", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(0, 1, 0, 0, 0, 0)]),
    document([(1, 0, 0, 0, 0, 1)]),
    document([(1, 1, 0, 0, 1, 1)]),
    document([(1, 1, 0, 0, 1, 0)]),
    document([(2, 1, 0, 0, 1, 0)]),
])
suite.add_many("03_boundary", [
    document([(LIMIT, LIMIT, -LIMIT, -LIMIT, LIMIT, LIMIT)]),
    document([(LIMIT, 0, 0, 0, LIMIT, LIMIT - 1)]),
    document([(0, LIMIT, 0, 0, LIMIT, -LIMIT)]),
    document([(999999999, 999999998, -LIMIT, LIMIT, LIMIT, -LIMIT)]),
    document([(LIMIT, 999999998, 0, 0, 2, 2)]),
    document([(1, 1, -LIMIT, -LIMIT, LIMIT, LIMIT)]),
])
suite.add_many("04_structured", [
    document([(i + 1, i, 0, 0, i, i) for i in range(1, 21)]),
    document([(i + 1, i, 0, 0, i, i - 1) for i in range(20, 0, -1)]),
    document([(12, 8, 3, -7, 3, -7)] * 3),
    document([(2 * i, i, -i, i, i, -i) for i in range(1, 21)]),
])
suite.add_many("05_adversarial", [
    document([(2, 2, 0, 0, 2, 0), (2, 2, 0, 0, 2, 2), (2, 2, 0, 0, 0, 2)]),
    document([(3, 1, 0, 0, 1, 1), (3, 1, 0, 0, 1, 0), (3, 1, 0, 0, 2, 0)]),
    document([(6, 10, 0, 0, 1, 1), (6, 10, 0, 0, 1, 0), (6, 10, 0, 0, 2, 2)]),
    document([(0, 7, 1, 2, 15, 16), (7, 0, 1, 2, 15, 16), (0, 7, 1, 2, 15, 17)]),
])


def random_case(rng):
    kind = rng.randrange(6)
    if kind == 0:
        k = rng.randint(0, 10)
        n = rng.randint(0, 10)
        if k + n == 0:
            k = 1
        span = 6
    elif kind == 1:
        k = rng.randint(0, LIMIT)
        n = rng.randint(0, LIMIT)
        if k + n == 0:
            n = 1
        span = LIMIT
    elif kind == 2:
        base = rng.randint(1, 1000)
        k = base * rng.randint(1, 1000)
        n = base * rng.randint(1, 1000)
        span = LIMIT
    elif kind == 3:
        k = rng.choice([0, 1, 2, LIMIT, LIMIT - 1, 2 * (LIMIT // 2)])
        n = rng.choice([0, 1, 2, LIMIT, LIMIT - 1, 2 * (LIMIT // 2)])
        if k + n == 0:
            k = 1
        span = LIMIT
    elif kind == 4:
        k = rng.randint(1, 50)
        n = rng.randint(1, 50)
        span = 200
    else:
        k = rng.randint(1, LIMIT)
        n = rng.randint(1, LIMIT)
        span = rng.choice([2, 3, 10])
    x1 = rng.randint(-LIMIT, LIMIT)
    y1 = rng.randint(-LIMIT, LIMIT)
    if rng.random() < 0.5 and span < LIMIT:
        x2 = x1 + rng.randint(-span, span)
        y2 = y1 + rng.randint(-span, span)
    else:
        x2 = rng.randint(-LIMIT, LIMIT)
        y2 = rng.randint(-LIMIT, LIMIT)
    x2 = max(-LIMIT, min(LIMIT, x2))
    y2 = max(-LIMIT, min(LIMIT, y2))
    if rng.random() < 0.3:
        d = math.gcd(k, n)
        x2 = x1 + d * rng.randint(-span // max(d, 1) - 1, span // max(d, 1) + 1)
        y2 = y1 + d * rng.randint(-span // max(d, 1) - 1, span // max(d, 1) + 1)
        x2 = max(-LIMIT, min(LIMIT, x2))
        y2 = max(-LIMIT, min(LIMIT, y2))
    return (k, n, x1, y1, x2, y2)


def random_block(rng, count):
    return document([random_case(rng) for _ in range(count)])


suite.random_cases(random_block, seeds=32, per_seed=30)


def exhaustive_blocks():
    cases = []
    for k in range(0, 5):
        for n in range(0, 5):
            if k + n == 0:
                continue
            for dx in range(-2, 3):
                for dy in range(-2, 3):
                    cases.append((k, n, 0, 0, dx, dy))
    for index in range(0, len(cases), 30):
        yield f"g{index:03d}", document(cases[index:index + 30])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_thousand_maximum_lines", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "twenty_thousand_yes_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2  1  0  0  3  3 \n",
    "1\n1\t1\t0\t0\t1\t1\n",
    "2\n1 1 0 0 1 1\n1 1 0 0 1 0\n",
])
suite.add_many("11_state", [
    document([(3, 1, 0, 0, 1, 1), (3, 1, 0, 0, 1, 1), (3, 1, 0, 0, 1, 1)]),
    document([(3, 1, 0, 0, 1, 1), (3, 1, 0, 0, 1, 0), (3, 1, 0, 0, 1, 1)]),
    document([(2, 2, 0, 0, 2, 0), (2, 2, 0, 0, 2, 2), (2, 2, 0, 0, 2, 0)]),
])
suite.add_many("12_numeric", [
    document([(LIMIT, LIMIT, -LIMIT, LIMIT, LIMIT, -LIMIT)]),
    document([(LIMIT, 1, -LIMIT, -LIMIT, LIMIT, LIMIT)]),
    document([(1, LIMIT, LIMIT, LIMIT, -LIMIT, -LIMIT)]),
    document([(0, LIMIT, -LIMIT, -LIMIT, LIMIT, LIMIT)]),
    document([(LIMIT, 0, -LIMIT, -LIMIT, LIMIT, LIMIT)]),
])
suite.add("13_long_run", "twenty_thousand_alternating", document(
    [(3, 1, 0, 0, 1, 1), (3, 1, 0, 0, 1, 0)] * 10000))
suite.add("14_extreme", "combined_maxima", document([
    (LIMIT, LIMIT, -LIMIT, -LIMIT, LIMIT, LIMIT),
    (LIMIT, LIMIT - 1, -LIMIT, LIMIT, LIMIT, -LIMIT),
    (LIMIT - 1, LIMIT, LIMIT, LIMIT, -LIMIT, -LIMIT),
    (1, 0, -LIMIT, -LIMIT, LIMIT, LIMIT),
    (0, 1, -LIMIT, LIMIT, LIMIT, -LIMIT),
    (2, 2, -LIMIT, -LIMIT, LIMIT, LIMIT),
]))
suite.add("15_envelope", "no_final_newline", "1\n2 1 0 0 3 3", raw=True)
suite.add("15_envelope", "tabs", "1\n2\t1\t0\t0\t3\t3\n", raw=True)
suite.add("15_envelope", "crlf", "2\r\n2 1 0 0 3 3\r\n1 1 1 1 1 2\r\n", raw=True)
suite.add("15_envelope", "leading_zeros", "1\n0002 0001 0000 0000 0003 0003\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "1\n2 1 0 0 3 3   \n", raw=True)
suite.skip("16_recursion", "there is no recursion at all; the solution is one gcd loop")
suite.skip("17_memory", "the whole state is six 64-bit integers; no allocation exists")
suite.add_many("18_precision", [
    document([(LIMIT, 1, -LIMIT, -LIMIT, LIMIT - 1, LIMIT)]),
    document([(LIMIT, 2, -LIMIT, LIMIT, LIMIT, -LIMIT)]),
    document([(999999999, 999999998, -LIMIT, -999999999, 999999999, LIMIT)]),
])
suite.skip("19_collision", "no hashing or keyed containers are used, only integer gcd")
suite.add_many("20_heuristic_trap", [
    document([(3, 1, 0, 0, 1, 1)]),
    document([(2, 2, 0, 0, 2, 0)]),
    document([(5, 5, 0, 0, 5, 0)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
