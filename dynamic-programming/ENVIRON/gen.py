#!/usr/bin/env python3
import itertools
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

CODE = "ENVIRON"
MAX_LOCATIONS = 500
WATER = 1
DRY = 0
SAMPLE = "4\n1 0 0 1\n\n8\n1 1 1 1 0 0 0 0\n\n0\n"


def format_hundredths(value):
    cents = int(value * 100.0 + 0.5)
    return "%d.%02d" % (cents // 100, cents % 100)


def solve_case(colors):
    n = len(colors)
    if n == 0:
        return 0.0
    inv = 2.0 * math.pi / n
    m = 2 * n
    dbl = [colors[i % n] for i in range(m)]
    cost = [[None] * m for _ in range(m)]
    for length in range(2, n + 1, 2):
        for left in range(0, m - length + 1):
            right = left + length - 1
            best = {}
            for partner in range(left + 1, right + 1, 2):
                if dbl[left] == dbl[partner]:
                    continue
                inner = cost[left + 1][partner - 1] if partner > left + 1 else {0: 0.0}
                rest = cost[partner + 1][right] if partner < right else {0: 0.0}
                span = partner - left
                w = span * inv + 2.0
                for h1, c1 in inner.items():
                    ph = h1 + 1
                    base = c1 + span + w * ph
                    for h2, c2 in rest.items():
                        H = ph if ph > h2 else h2
                        c = base + c2
                        if H not in best or c < best[H] - 1e-12:
                            best[H] = c
            items = sorted(best.items())
            out = {}
            bc = 1e18
            for H, c in items:
                if c < bc - 1e-12:
                    out[H] = c
                    bc = c
            cost[left][right] = out
    ans = 1e18
    for s in range(n):
        v = min(cost[s][s + n - 1].values())
        if v < ans:
            ans = v
    return ans


def oracle(text):
    tokens = text.split()
    pos = 0
    lines = []
    while pos < len(tokens):
        n = int(tokens[pos])
        pos += 1
        if n == 0:
            break
        colors = [int(tokens[pos + t]) for t in range(n)]
        pos += n
        lines.append(format_hundredths(solve_case(colors)))
    if not lines:
        return ""
    return "\n".join(lines) + "\n"


def render(sequences, separator="\n"):
    blocks = []
    for colors in sequences:
        assert 0 < len(colors) <= MAX_LOCATIONS and len(colors) % 2 == 0
        assert sum(colors) * 2 == len(colors)
        blocks.append("%d\n%s\n" % (len(colors), " ".join(str(v) for v in colors)))
    return separator.join(blocks) + "0\n"


def nested(count):
    return [WATER] * (count // 2) + [DRY] * (count // 2)


def reversed_nested(count):
    return [DRY] * (count // 2) + [WATER] * (count // 2)


def alternating(count):
    return [WATER if index % 2 == 0 else DRY for index in range(count)]


def clustered(count):
    quarter = count // 4
    return ([WATER] * quarter + [DRY] * quarter) * 2


def shuffled(rng, count):
    colors = [WATER] * (count // 2) + [DRY] * (count // 2)
    rng.shuffle(colors)
    return colors


assert oracle("4\n1 0 0 1\n0\n") == "9.14\n"
assert oracle("8\n1 1 1 1 0 0 0 0\n0\n") == "31.00\n"
assert oracle("2\n1 0\n2\n0 1\n0\n") == "6.14\n6.14\n"
assert oracle("0\n") == ""

suite = Suite(CODE, oracle, ROOT, level=2,
              max_input_bytes=12000, max_output_bytes=1024)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "0\n",
    "2\n1 0\n0\n",
    "2\n0 1\n0\n",
    "4\n1 1 0 0\n0\n",
    "4\n1 0 1 0\n0\n",
    "6\n1 1 1 0 0 0\n0\n",
    "2\n1 0\n2\n0 1\n0\n",
])
suite.add_many("03_boundary", [
    render([[WATER, DRY, DRY, WATER]]),
    render([[DRY, WATER, WATER, DRY]]),
    render([nested(MAX_LOCATIONS)]),
    render([alternating(MAX_LOCATIONS - 2)]),
])
rng = random.Random(20261222)
suite.add_many("04_structured", [
    render([reversed_nested(MAX_LOCATIONS)]),
    render([clustered(MAX_LOCATIONS)]),
    render([shuffled(rng, 200)]),
    render([[WATER, WATER, DRY, WATER, DRY, DRY] * 16]),
    render([[WATER, DRY, DRY, WATER] * 25]),
])
suite.add_many("05_adversarial", [
    render([alternating(MAX_LOCATIONS)]),
    render([shuffled(rng, MAX_LOCATIONS)]),
    render([[WATER, DRY, DRY, WATER]] * 62 + [nested(4)]),
    render([[WATER] * 5 + [DRY] * 5]),
])
suite.random_cases(
    lambda rng, count: render([shuffled(rng, 2 * rng.randint(1, 8)) for _ in range(count)]),
    seeds=32, per_seed=200)


def exhaustive_blocks():
    index = 0
    for ones in itertools.combinations(range(8), 4):
        colors = [DRY] * 8
        for position in ones:
            colors[position] = WATER
        yield "c%03d" % index, render([colors])
        index += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full", render([
    nested(MAX_LOCATIONS),
    shuffled(rng, MAX_LOCATIONS),
    clustered(MAX_LOCATIONS),
    alternating(MAX_LOCATIONS),
    [WATER, WATER, DRY, WATER, DRY, DRY] * 83 + [WATER, DRY],
    shuffled(rng, MAX_LOCATIONS),
    nested(MAX_LOCATIONS - 2),
    [WATER, DRY, DRY, WATER] * 124 + nested(4),
    shuffled(rng, MAX_LOCATIONS),
    clustered(MAX_LOCATIONS - 2),
    [WATER, WATER, DRY, DRY] * 125,
    shuffled(rng, MAX_LOCATIONS),
]))
output_run = []
for case_index in range(200):
    size = 2 * (1 + (case_index * 7 + case_index // 3) % 10)
    output_run.append(shuffled(rng, size))
suite.add("09_max_output", "many", render(output_run))
suite.add_many("10_format", [
    "4\n1 0 0 1\n\n4\n0 0 1 1\n\n0\n",
    "4\n1  0   0 1\n0\n",
    "4 \n1 0 0 1 \n0 \n",
    "4\n1 0 0 1\n4\n1 0 0 1\n0\n",
])
suite.add_many("11_state", [
    render([nested(40)] * 20),
    render([nested(40), alternating(40), clustered(40)] * 6),
    render([shuffled(rng, 30) for _ in range(20)]),
])
suite.add_many("12_numeric", [
    render([[WATER] * 249 + [DRY] * 249 + [WATER, DRY]]),
    render([nested(MAX_LOCATIONS - 6)]),
    render([nested(MAX_LOCATIONS - 4)]),
])
suite.add("13_long_run", "slowest", render([
    alternating(MAX_LOCATIONS),
    alternating(MAX_LOCATIONS),
    shuffled(rng, MAX_LOCATIONS),
    shuffled(rng, MAX_LOCATIONS),
    clustered(MAX_LOCATIONS),
    clustered(MAX_LOCATIONS),
]))
suite.add("14_extreme", "combined", render([
    nested(MAX_LOCATIONS),
    alternating(MAX_LOCATIONS),
    shuffled(rng, MAX_LOCATIONS),
    clustered(MAX_LOCATIONS),
    [WATER, DRY, DRY, WATER] * 124 + nested(4),
    shuffled(rng, MAX_LOCATIONS),
]))
suite.add("15_envelope", "no_newline", "4\n1 0 0 1\n0", raw=True)
suite.add("15_envelope", "tabs", "4\n1\t0\t0\t1\n0\n", raw=True)
suite.add("15_envelope", "leading_zeros", "04\n01 00 00 01\n0\n", raw=True)
suite.add("15_envelope", "crlf", "4\r\n1 0 0 1\r\n0\r\n", raw=True)
suite.add("15_envelope", "one_per_line",
          "500\n" + "\n".join(str(v) for v in shuffled(rng, MAX_LOCATIONS)) + "\n0\n", raw=True)
suite.add("17_memory", "doubled_tables", render([shuffled(rng, MAX_LOCATIONS)]))
suite.add_many("18_precision", [
    render([[WATER, DRY, WATER, DRY, DRY, WATER]]),
    render([nested(20)]),
    render([[WATER, WATER, WATER, DRY, DRY, DRY, WATER, DRY, DRY, WATER]]),
    render([alternating(30)]),
])
suite.add_many("20_heuristic_trap", [
    render([[DRY, WATER, DRY, DRY, DRY, DRY, WATER, WATER, WATER, WATER]]),
    render([[WATER, WATER, WATER, WATER, DRY, WATER, DRY, DRY, DRY, DRY, WATER, DRY]]),
])
suite.skip("16_recursion",
           "The iterative interval DP keeps no call stack; nesting is data, not recursion.")
suite.skip("19_collision",
           "No hash container is used; the DP indexes flat arrays by position, so there are no keys to collide.")

report = suite.write()
print("%d cases across %d classes" % (
    report["case_count"], len(set(case["class"] for case in report["cases"]))))
