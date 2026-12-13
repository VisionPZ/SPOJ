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

SAMPLE = """2
3 3
1 3 4 3
3 4 3 1
3 1 5 1
1 2
1 3
2 2
3 3
1 1 3 1
2 1 3 1
3 2 4 1
1 2
1 3
2 3
"""


def orient(ax, ay, bx, by, cx, cy):
    return (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)


def on_segment(ax, ay, bx, by, px, py):
    return min(ax, bx) <= px <= max(ax, bx) and min(ay, by) <= py <= max(ay, by)


def segments_intersect(first, second):
    ax1, ay1, bx1, by1 = first
    ax2, ay2, bx2, by2 = second
    if max(ax1, bx1) < min(ax2, bx2) or max(ax2, bx2) < min(ax1, bx1):
        return False
    if max(ay1, by1) < min(ay2, by2) or max(ay2, by2) < min(ay1, by1):
        return False
    d1 = orient(ax2, ay2, bx2, by2, ax1, ay1)
    d2 = orient(ax2, ay2, bx2, by2, bx1, by1)
    d3 = orient(ax1, ay1, bx1, by1, ax2, ay2)
    d4 = orient(ax1, ay1, bx1, by1, bx2, by2)
    if ((d1 > 0 > d2) or (d1 < 0 < d2)) and ((d3 > 0 > d4) or (d3 < 0 < d4)):
        return True
    if d1 == 0 and on_segment(ax2, ay2, bx2, by2, ax1, ay1):
        return True
    if d2 == 0 and on_segment(ax2, ay2, bx2, by2, bx1, by1):
        return True
    if d3 == 0 and on_segment(ax1, ay1, bx1, by1, ax2, ay2):
        return True
    if d4 == 0 and on_segment(ax1, ay1, bx1, by1, bx2, by2):
        return True
    return False


def reference_intersect(first, second):
    ax1, ay1, bx1, by1 = first
    ax2, ay2, bx2, by2 = second
    if (ax1, ay1) == (bx1, by1):
        return (min(ax2, bx2) <= ax1 <= max(ax2, bx2)
                and min(ay2, by2) <= ay1 <= max(ay2, by2)
                and orient(ax2, ay2, bx2, by2, ax1, ay1) == 0)
    if (ax2, ay2) == (bx2, by2):
        return (min(ax1, bx1) <= ax2 <= max(ax1, bx1)
                and min(ay1, by1) <= ay2 <= max(ay1, by1)
                and orient(ax1, ay1, bx1, by1, ax2, ay2) == 0)
    dx1, dy1 = bx1 - ax1, by1 - ay1
    dx2, dy2 = bx2 - ax2, by2 - ay2
    wx, wy = ax2 - ax1, ay2 - ay1
    denominator = dx1 * dy2 - dy1 * dx2
    if denominator != 0:
        t = Fraction(wx * dy2 - wy * dx2, denominator)
        u = Fraction(wx * dy1 - wy * dx1, denominator)
        return 0 <= t <= 1 and 0 <= u <= 1
    if wx * dy1 - wy * dx1 != 0:
        return False
    if dx1 != 0:
        return (max(min(ax1, bx1), min(ax2, bx2))
                <= min(max(ax1, bx1), max(ax2, bx2)))
    return (max(min(ay1, by1), min(ay2, by2))
            <= min(max(ay1, by1), max(ay2, by2)))


checker = random.Random(424242)
for _ in range(4000):
    first = tuple(checker.randint(-3, 3) for _ in range(4))
    second = tuple(checker.randint(-3, 3) for _ in range(4))
    assert segments_intersect(first, second) == reference_intersect(first, second), (first, second)


def oracle(text):
    tokens = text.split()
    position = 0

    def take(count):
        nonlocal position
        values = [int(token) for token in tokens[position:position + count]]
        position += count
        return values

    lines = []
    for _ in range(take(1)[0]):
        n, m = take(2)
        segments = [tuple(take(4)) for _ in range(n)]
        queries = [tuple(take(2)) for _ in range(m)]
        component = [-1] * n
        current = 0
        for start in range(n):
            if component[start] != -1:
                continue
            component[start] = current
            pending = [index for index in range(n) if component[index] == -1]
            stack = [start]
            while stack:
                source = stack.pop()
                remaining = []
                for target in pending:
                    if segments_intersect(segments[source], segments[target]):
                        component[target] = current
                        stack.append(target)
                    else:
                        remaining.append(target)
                pending = remaining
            current += 1
        for x, y in queries:
            lines.append("YES" if component[x - 1] == component[y - 1] else "NO")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "YES\nYES\nYES\nYES\nNO\nNO\n"


def document(tests):
    parts = [f"{len(tests)}\n"]
    for segments, queries in tests:
        parts.append(f"{len(segments)} {len(queries)}\n")
        for segment in segments:
            parts.append(" ".join(str(value) for value in segment) + "\n")
        for x, y in queries:
            parts.append(f"{x} {y}\n")
    return "".join(parts)


generator = random.Random(20261213)


def random_test(rng, n, m, span=10000):
    segments = [(rng.randint(-span, span), rng.randint(-span, span),
                 rng.randint(-span, span), rng.randint(-span, span))
                for _ in range(n)]
    queries = [(rng.randint(1, n), rng.randint(1, n)) for _ in range(m)]
    return segments, queries


MAX_INPUT = document([random_test(generator, 1000, 1000) for _ in range(100)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([([(1, 1, 2, 2)] * 1000,
                        [(generator.randint(1, 1000), generator.randint(1, 1000))
                         for _ in range(1000)])
                       for _ in range(100)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "YES\n" * 100000

suite = Suite("ANTTT", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([([(0, 0, 0, 0)], [(1, 1)])]),
    document([([(0, 0, 5, 5), (5, 5, 0, 10)], [(1, 2), (2, 1)])]),
    document([([(0, 0, 1, 0), (0, 1, 1, 1)], [(1, 2)])]),
    document([([(0, 0, 10, 0), (5, 0, 5, 9)], [(1, 2)])]),
])
suite.add_many("03_boundary", [
    document([([(-10000, -10000, 10000, 10000), (-10000, 10000, 10000, -10000)], [(1, 2)])]),
    document([([(10000, 10000, 10000, 10000), (0, 0, 10000, 10000)], [(1, 2)])]),
    document([([(0, 0, 5, 0), (5, 0, 10, 0)], [(1, 2)])]),
    document([([(0, 0, 5, 0), (0, 1, 5, 1)], [(1, 2)])]),
])
suite.add_many("04_structured", [
    document([([(1, 1, 2, 2)] * 10, [(1, 10), (5, 5), (10, 1)])]),
    document([([(0, 0, 4, 4), (4, 4, 0, 0), (0, 4, 4, 0), (4, 0, 0, 4)],
               [(1, 2), (1, 3), (2, 4)])]),
    document([([(0, 0, 0, 100), (0, 0, 100, 0), (0, 50, 100, 50), (50, 0, 50, 100)],
               [(1, 2), (3, 4), (1, 3)])]),
    document([([(index, 0, index, 100) for index in range(20)],
               [(1, 20), (3, 7), (20, 20)])]),
    document([([(0, 0, 100, 100), (100, 100, 0, 0), (0, 100, 100, 0), (100, 0, 0, 100),
                (50, 50, 60, 40)], [(1, 5), (2, 5), (3, 4)])]),
])
near_parallel = [(-10000, 10000 - index, 10000, -10000 - index) for index in range(1000)]
star = [(-10000, -index, 10000, index) for index in range(1000)]
overlapping_chain = [(index, 0, index + 100, 0) for index in range(1000)]
suite.add_many("05_adversarial", [
    document([(near_parallel, [(1, 1000), (500, 501), (1, 2)])]),
    document([(star, [(1, 1000), (250, 750), (1, 1)])]),
    document([(overlapping_chain, [(1, 1000), (1, 500), (500, 1000)])]),
])


def random_document(rng, count):
    tests = []
    for _ in range(rng.randint(1, 3)):
        n = rng.randint(1, 40)
        m = rng.randint(1, 40)
        span = rng.choice([5, 30, 200, 10000])
        tests.append(random_test(rng, n, m, span))
    return document(tests)


suite.random_cases(random_document, seeds=32, per_seed=20)


def exhaustive_blocks():
    points = [(x, y) for x in range(3) for y in range(3)]
    segments = [(a[0], a[1], b[0], b[1])
                for index, a in enumerate(points) for b in points[index:]]
    pairs = [(segments[first], segments[second])
             for first in range(len(segments)) for second in range(first + 1, len(segments))]
    for offset in range(0, len(pairs), 33):
        yield f"g{offset:03d}", document([(list(pair), [(1, 2)]) for pair in pairs[offset:offset + 33]])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_tests", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_connected", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2  2 \n 0 0 5 5 \n 5 5 0 0 \n 1 2 \n 2 1 \n",
    document([([(0, 0, 5, 5), (5, 5, 0, 0)], [(1, 2)])]).replace("\n", "\r\n"),
    "1\n2\t2\n0\t0\t5\t5\n5\t5\t0\t0\n1\t2\n2\t1\n",
    "2\n2 2\n000 000 005 005\n005 005 000 000\n01 02\n02 02\n1 1\n-0 -0 1 1\n1 1\n",
])
connected = ([(0, 0, 10, 0), (5, -5, 5, 5), (0, 5, 10, 5)], [(1, 2), (1, 3), (2, 3)])
separated = ([(0, 0, 1, 0), (0, 2, 1, 2)], [(1, 2), (1, 1)])
suite.add_many("11_state", [
    document([connected, connected]),
    document([connected, separated]),
    document([separated, connected]),
])
suite.add_many("12_numeric", [
    document([([(-10000, -10000, 10000, 10000), (-10000, 10000, 10000, -10000)], [(2, 1)])]),
    document([([(-10000, -9999, 10000, 9999), (-10000, -10000, 10000, 10000)], [(1, 2)])]),
    document([([(-10000, 0, 10000, 0), (10000, 0, 10000, 0)], [(1, 2)])]),
    document([([(0, 0, 0, 10000), (0, 5000, 0, 10000)], [(1, 2)])]),
])
chain = [(2 * index, 0, 2 * index + 1, 0) for index in range(500)]
chain += [(2 * index + 1, 0, 2 * index + 2, 0) for index in range(500)]
suite.add("13_long_run", "repeated_chain",
          document([(chain, [(1, 1000), (1, 500), (500, 1000)])] * 10))
extreme = [(-10000, -10000, 10000, 10000)] * 500
extreme += [(-10000 + index, -10000, 10000 - index, 10000) for index in range(500)]
suite.add("14_extreme", "combined_maxima",
          document([(extreme, [(1, 1000), (1, 500), (500, 1000), (2, 999)])]))
suite.add("15_envelope", "no_final_newline",
          "1\n3 3\n0 0 5 5\n5 5 0 0\n0 5 5 0\n1 2\n1 3\n2 3", raw=True)
suite.add("15_envelope", "trailing_spaces",
          "1 \n2 1 \n0 0 5 5 \n5 5 0 0 \n1 2 \n")
suite.add("15_envelope", "tabs_crlf",
          "1\r\n2\t1\r\n0\t0\t5\t5\r\n5\t5\t0\t0\r\n1\t2\r\n")
zigzag = [(index, index % 3, index + 1, (index + 1) % 3) for index in range(1000)]
suite.add("16_recursion", "deep_chain",
          document([(zigzag, [(1, 1000), (1, 2), (999, 1000)])]))
suite.skip("17_memory", "the solution stores one thousand segments, far below the memory limit")
suite.skip("18_precision", "all geometry uses exact integer arithmetic, so there is no rounding")
suite.skip("19_collision", "no hashing is used; connectivity is a plain union-find forest")
suite.add_many("20_heuristic_trap", [
    document([([(0, 0, 5, 5), (5, 5, 10, 0), (10, 0, 15, 5)], [(1, 3), (1, 2), (2, 3)])]),
    document([([(0, 0, 2, 2), (0, 2, 1, 3)], [(1, 2)])]),
    document([([(0, 0, 10, 0), (5, 0, 5, 10)], [(1, 2)])]),
    document([([(0, 0, 4, 0), (4, 0, 4, 4), (0, 4, 4, 4), (0, 0, 0, 4)], [(1, 3), (1, 4), (2, 4)])]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
