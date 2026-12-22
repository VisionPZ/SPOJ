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

CODE = "DINOSM"
MAX_SIDE = 1000000
MAX_DINOS = 300
TARGET_INPUT_BYTES = 500000
TARGET_OUTPUT_BYTES = 2000
INTEGER_KIND = 0
ROOT_KIND = 1
SAMPLE = (
    "1 2 2\n"
    "1 1\n"
    "3 5 4\n"
    "1 3\n"
    "4 1\n"
    "1 2\n"
    "2 5 4\n"
    "1 3\n"
    "4 1\n"
    "-1 -1 -1\n"
)


def format_value(kind, amount):
    if kind == INTEGER_KIND:
        thousandths = amount * 1000
    else:
        thousandths = (math.isqrt(1000000 * amount) + 1) // 2
    return f"{thousandths // 1000}.{thousandths % 1000:03d}"


def bottleneck(n, w, h, points):
    left, top, bottom, right = n, n + 1, n + 2, n + 3
    edges = []
    for i in range(n):
        xi, yi = points[i]
        for j in range(i + 1, n):
            xj, yj = points[j]
            key = (xi - xj) ** 2 + (yi - yj) ** 2
            edges.append((math.sqrt(key) / 2.0, ROOT_KIND, key, i, j))
    for i in range(n):
        x, y = points[i]
        edges.append((float(x), INTEGER_KIND, x, i, left))
        edges.append((float(w - x), INTEGER_KIND, w - x, i, right))
        edges.append((float(y), INTEGER_KIND, y, i, bottom))
        edges.append((float(h - y), INTEGER_KIND, h - y, i, top))
    edges.sort(key=lambda edge: edge[0])
    parent = list(range(n + 4))
    has_a = [False] * (n + 4)
    has_b = [False] * (n + 4)
    has_a[left] = True
    has_a[top] = True
    has_b[bottom] = True
    has_b[right] = True

    def find(node):
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    for _, kind, amount, u, v in edges:
        ru = find(u)
        rv = find(v)
        if ru == rv:
            continue
        if (has_a[ru] and has_b[rv]) or (has_b[ru] and has_a[rv]):
            return kind, amount
        parent[rv] = ru
        has_a[ru] = has_a[ru] or has_a[rv]
        has_b[ru] = has_b[ru] or has_b[rv]
    raise AssertionError("no separating chain")


def oracle(text):
    tokens = text.split()
    cursor = 0
    lines = []
    while cursor + 2 < len(tokens):
        n = int(tokens[cursor])
        w = int(tokens[cursor + 1])
        h = int(tokens[cursor + 2])
        cursor += 3
        if n < 0:
            break
        points = []
        for _ in range(n):
            points.append((int(tokens[cursor]), int(tokens[cursor + 1])))
            cursor += 2
        kind, amount = bottleneck(n, w, h, points)
        lines.append(format_value(kind, amount))
    return "\n".join(lines) + ("\n" if lines else "")


def render(cases):
    parts = []
    for n, w, h, points in cases:
        parts.append(f"{n} {w} {h}\n")
        for x, y in points:
            parts.append(f"{x} {y}\n")
    parts.append("-1 -1 -1\n")
    return "".join(parts)


def single_dino_value(w, h, x, y):
    distances_a = (x, h - y)
    distances_b = (w - x, y)
    return min(max(da, db) for da in distances_a for db in distances_b)


def random_block(rng, per_seed):
    cases = []
    for _ in range(per_seed):
        if rng.random() < 0.5:
            w = rng.randint(2, MAX_SIDE)
            h = rng.randint(2, MAX_SIDE)
        else:
            w = rng.randint(2, 40)
            h = rng.randint(2, 40)
        available = (w - 1) * (h - 1)
        n = min(rng.randint(1, 12), available)
        chosen = set()
        while len(chosen) < n:
            chosen.add((rng.randint(1, w - 1), rng.randint(1, h - 1)))
        cases.append((n, w, h, sorted(chosen)))
    return render(cases)


def exhaustive_inputs():
    cases = []
    for w in range(2, 5):
        for h in range(2, 5):
            cells = [(x, y) for x in range(1, w) for y in range(1, h)]
            for cell in cells:
                cases.append((1, w, h, [cell]))
            for i in range(len(cells)):
                for j in range(i + 1, len(cells)):
                    cases.append((2, w, h, [cells[i], cells[j]]))
    chunk = 40
    for start in range(0, len(cases), chunk):
        yield f"c{start:03d}", render(cases[start:start + chunk])


def random_big(rng, count):
    cases = []
    for _ in range(count):
        chosen = set()
        while len(chosen) < MAX_DINOS:
            chosen.add((rng.randint(1, MAX_SIDE - 1), rng.randint(1, MAX_SIDE - 1)))
        cases.append((MAX_DINOS, MAX_SIDE, MAX_SIDE, list(chosen)))
    return render(cases)


def grid_points():
    points = []
    for i in range(MAX_DINOS):
        points.append(((i % 20) * 49999 + 1, (i // 20) * 66666 + 1))
    return points


def boundary_points():
    points = []
    for x in (1, 2, 3, MAX_SIDE - 3, MAX_SIDE - 2, MAX_SIDE - 1):
        for y in (1, 2, 3, MAX_SIDE - 3, MAX_SIDE - 2, MAX_SIDE - 1):
            points.append((x, y))
    for i in range(MAX_DINOS - len(points)):
        points.append((4 + i, 500000))
    return points


def numeric_points():
    points = []
    for x in (1, 2, 3, MAX_SIDE - 3, MAX_SIDE - 2, MAX_SIDE - 1):
        for y in (1, 2, 3, MAX_SIDE - 3, MAX_SIDE - 2, MAX_SIDE - 1):
            points.append((x, y))
    for i in range(MAX_DINOS - len(points)):
        points.append((499999, 4 + i))
    return points


def extreme_points():
    points = []
    for x in (1, 2, MAX_SIDE // 2, MAX_SIDE - 2, MAX_SIDE - 1):
        for y in (1, 2, MAX_SIDE // 2, MAX_SIDE - 2, MAX_SIDE - 1):
            points.append((x, y))
    index = 3
    while len(points) < MAX_DINOS:
        points.append((index, (index * 7919) % (MAX_SIDE - 1) + 1))
        index += 1
    return points[:MAX_DINOS]


def output_block():
    cases = []
    for index in range(350):
        x = index % (MAX_SIDE - 1) + 1
        y = (index * 7919) % (MAX_SIDE - 1) + 1
        cases.append((1, MAX_SIDE, MAX_SIDE, [(x, y)]))
    return render(cases)


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=TARGET_INPUT_BYTES,
                  max_output_bytes=TARGET_OUTPUT_BYTES)

    assert oracle(SAMPLE) == "1.000\n1.581\n1.803\n"
    assert format_value(INTEGER_KIND, 1) == "1.000"
    assert format_value(ROOT_KIND, 10) == "1.581"
    assert format_value(ROOT_KIND, 13) == "1.803"
    rng_check = random.Random(7)
    for _ in range(50):
        w = rng_check.randint(2, 1000)
        h = rng_check.randint(2, 1000)
        x = rng_check.randint(1, w - 1)
        y = rng_check.randint(1, h - 1)
        assert bottleneck(1, w, h, [(x, y)]) == (INTEGER_KIND, single_dino_value(w, h, x, y))

    suite.sample(SAMPLE)

    suite.add_many("02_tiny", [
        render([(1, 2, 2, [(1, 1)])]),
        render([(1, 2, MAX_SIDE, [(1, 1)])]),
        render([(1, MAX_SIDE, 2, [(1, 1)])]),
        render([(1, MAX_SIDE, MAX_SIDE, [(MAX_SIDE // 2, MAX_SIDE // 2)])]),
        render([(2, 3, 2, [(1, 1), (2, 1)])]),
    ])

    suite.add_many("03_boundary", [
        render([(1, 2, MAX_SIDE, [(1, MAX_SIDE - 1)])]),
        render([(1, MAX_SIDE, 2, [(MAX_SIDE - 1, 1)])]),
        render([(1, MAX_SIDE, MAX_SIDE, [(MAX_SIDE - 1, MAX_SIDE - 1)])]),
        render([(1, MAX_SIDE, MAX_SIDE, [(1, MAX_SIDE - 1)])]),
        render([(1, MAX_SIDE, MAX_SIDE, [(MAX_SIDE - 1, 1)])]),
        render([(MAX_DINOS, MAX_SIDE, MAX_SIDE, boundary_points())]),
    ])

    suite.add_many("04_structured", [
        render([(64, 1000, 1000, [(i + 1, i + 1) for i in range(64)])]),
        render([(64, 1000, 1000, [(64 - i, 64 - i) for i in range(64)])]),
        render([(289, 1000, 1000, [((i % 17) * 50 + 1, (i // 17) * 50 + 1)
                                   for i in range(289)])]),
        render([(100, 1000, 1000, [(1, i + 1) for i in range(100)])]),
        render([(200, 1000, 1000, [(i + 1, 1 if i % 2 == 0 else 999)
                                   for i in range(200)])]),
        render([(10, 500, 500, [(i * 10 + 1, i * 10 + 1) for i in range(10)])] * 3),
    ])

    suite.add_many("05_adversarial", [
        render([(MAX_DINOS, 301, 1000, [(x, 500) for x in range(1, 301)])]),
        render([(MAX_DINOS, 1000, 301, [(500, y) for y in range(1, 301)])]),
        render([(MAX_DINOS, 1000, 1000, [(i + 1, i + 1) for i in range(MAX_DINOS)])]),
        render([(MAX_DINOS, MAX_SIDE, MAX_SIDE,
                 [(500000 + (i % 20), 500000 + (i // 20)) for i in range(MAX_DINOS)])]),
    ])

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    big_eight = random_big(random.Random(101), 110)
    assert len(big_eight.encode("utf-8")) >= TARGET_INPUT_BYTES * 9 // 10
    suite.add("08_max_input", "full", big_eight)

    big_output = output_block()
    assert len(oracle(big_output).encode("utf-8")) >= TARGET_OUTPUT_BYTES * 9 // 10
    suite.add("09_max_output", "full", big_output)

    format_case = (2, 5, 4, [(1, 3), (4, 1)])
    format_text = render([format_case])
    suite.add_many("10_format", [
        " 2  5  4 \n 1  3 \n 4  1 \n -1  -1  -1 \n",
        format_text.replace(" ", "\t"),
        "\n" + format_text.replace("\n", "\n\n"),
        format_text.replace("\n", " \n"),
        format_text.replace("\n", "\r\n"),
        render([format_case, format_case]),
    ])

    state_a = (3, 50, 40, [(10, 10), (20, 20), (30, 30)])
    state_b = (1, 50, 40, [(25, 15)])
    suite.add_many("11_state", [
        render([state_a, state_a, state_a]),
        render([state_a, state_b, state_a, state_b]),
        render([state_b] * 20),
    ])

    suite.add_many("12_numeric", [
        render([(1, MAX_SIDE, MAX_SIDE, [(1, 1)])]),
        render([(1, MAX_SIDE, MAX_SIDE, [(MAX_SIDE - 2, MAX_SIDE - 2)])]),
        render([(4, 10, 10, [(1, 1), (2, 1), (1, 2), (2, 2)])]),
        render([(MAX_DINOS, MAX_SIDE, MAX_SIDE, numeric_points())]),
    ])

    suite.add("13_long_run", "grid_repeated",
              render([(MAX_DINOS, MAX_SIDE, MAX_SIDE, grid_points())] * 110))

    suite.add("14_extreme", "combined_maxima",
              render([(MAX_DINOS, MAX_SIDE, MAX_SIDE, extreme_points())] * 100))

    envelope_case = (3, 7, 6, [(2, 2), (5, 4), (3, 5)])
    envelope_text = render([envelope_case])
    suite.add("15_envelope", "no_trailing_newline",
              envelope_text.rstrip("\n"), raw=True)
    suite.add("15_envelope", "leading_zeros",
              "0003 0000007 0000006\n0002 0002\n0005 0004\n0003 0005\n-0001 -0001 -0001\n",
              raw=True)
    suite.add("15_envelope", "tabs", envelope_text.replace(" ", "\t"), raw=True)
    suite.add("15_envelope", "crlf", envelope_text.replace("\n", "\r\n"), raw=True)
    suite.add("15_envelope", "trailing_spaces",
              envelope_text.replace("\n", " \n"), raw=True)
    suite.add("15_envelope", "blank_separators",
              "\n\n" + envelope_text.replace("\n", "\n\n\n"), raw=True)
    suite.add("15_envelope", "huge_token",
              "3 7 6\n" + "0" * 80 + "2 " + "0" * 80 + "2\n"
              + "0" * 80 + "5 " + "0" * 80 + "4\n"
              + "0" * 80 + "3 " + "0" * 80 + "5\n-1 -1 -1\n",
              raw=True)

    suite.add("17_memory", "many_max_cases", random_big(random.Random(77), 100))

    suite.add_many("18_precision", [
        render([(2, MAX_SIDE, MAX_SIDE, [(1, 1), (MAX_SIDE - 1, MAX_SIDE - 1)])]),
        render([(2, MAX_SIDE, MAX_SIDE, [(1, 1), (2, 1)])]),
        render([(3, MAX_SIDE, MAX_SIDE, [(1, 1), (2, 1), (1, 2)])]),
        render([(6, MAX_SIDE, MAX_SIDE, [(1, 1), (2, 1), (1, 2), (4, 1), (1, 4), (2, 2)])]),
    ])

    suite.skip("16_recursion",
               "the path search is an iterative loop over at most 304 nodes; the statement defines no recursive structure")
    suite.skip("19_collision",
               "the solution indexes flat arrays by node position and hashes nothing; the statement offers no keys to collide")
    suite.skip("20_heuristic_trap",
               "the minimax path is exact over every dinosaur and wall pair, so the statement defines no greedy choice to trap")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
