#!/usr/bin/env python3
import heapq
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

SAMPLE = "2 5 5 2\n4 7 3 2\n1 2 3 4\n"

MOVES = [(2, 1), (2, -1), (-2, 1), (-2, -1), (1, 2), (1, -2), (-1, 2), (-1, -2)]


def dijkstra(start):
    dist = {start: 0}
    pending = [(0, start)]
    while pending:
        cost, (x, y) = heapq.heappop(pending)
        if cost != dist[(x, y)]:
            continue
        for dx, dy in MOVES:
            nx, ny = x + dx, y + dy
            if 0 <= nx < 8 and 0 <= ny < 8:
                following = cost + x * nx + y * ny
                if following < dist.get((nx, ny), 10**9):
                    dist[(nx, ny)] = following
                    heapq.heappush(pending, (following, (nx, ny)))
    return dist


def oracle(text):
    tokens = text.split()
    lines = []
    for index in range(0, len(tokens), 4):
        a, b, c, d = (int(token) for token in tokens[index:index + 4])
        lines.append(str(dijkstra((a, b)).get((c, d), -1)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "42\n78\n18\n"

MAX_LINES = 150
MAX_INPUT = "".join("7 7 7 7\n" for _ in range(MAX_LINES))
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = "".join("6 6 7 7\n" for _ in range(MAX_LINES))
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CCHESS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "0 0 0 0\n",
    "0 0 1 2\n",
    "7 7 7 7\n",
    "3 3 4 5\n",
])
suite.add_many("03_boundary", [
    "0 0 7 7\n",
    "7 7 0 0\n",
    "0 7 7 0\n",
    "7 0 0 7\n",
])
suite.add_many("04_structured", [
    "0 0 0 1\n0 0 0 2\n0 0 0 3\n",
    "7 7 7 6\n7 7 7 5\n7 7 7 4\n",
    "1 2 1 2\n3 3 3 3\n5 0 5 0\n",
])
suite.add_many("05_adversarial", [
    "0 0 7 7\n0 0 6 6\n0 0 5 5\n",
    "7 0 0 7\n7 0 0 6\n7 0 0 5\n",
    "0 7 7 0\n0 7 7 1\n0 7 7 2\n",
])
suite.random_cases(lambda rng, count: "".join(
    f"{rng.randint(0, 7)} {rng.randint(0, 7)} {rng.randint(0, 7)} {rng.randint(0, 7)}\n"
    for _ in range(count)), seeds=32, per_seed=20)


def exhaustive_blocks():
    lines = [f"{x} {y} 4 4" for x in range(8) for y in range(8)]
    for index in range(0, len(lines), 10):
        yield f"g{index:03d}", "\n".join(lines[index:index + 10]) + "\n"


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "max_cost", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 2 3 4 \n 5 6 7 0 \n",
    "1\t2\t3\t4\n5\t6\t7\t0\n",
])
suite.add_many("11_state", [
    "2 5 5 2\n2 5 5 2\n",
    "2 5 5 2\n5 2 2 5\n2 5 5 2\n",
])
suite.add("12_numeric", "corner_extremes", "0 0 7 7\n7 7 0 0\n0 7 7 0\n7 0 0 7\n")
suite.add("13_long_run", "repeat_one_case",
         "".join("1 1 6 6\n" for _ in range(MAX_LINES)))
suite.add("14_extreme", "combined_maxima",
         "".join("6 6 7 7\n0 0 7 7\n" for _ in range(MAX_LINES // 2)))
suite.add("15_envelope", "no_final_newline", "4 7 3 2\n1 2 3 4", raw=True)
suite.add("15_envelope", "crlf", "0 0 1 2\r\n3 4 5 6\r\n")
suite.skip("16_recursion", "the search is a flat 64-node Dijkstra with no recursion")
suite.skip("17_memory", "the whole state is one 64-entry distance array")
suite.skip("18_precision", "costs are small integers summed exactly, never rounded")
suite.skip("19_collision", "no hashing or keyed container is used in the search")
suite.add("20_heuristic_trap", "fewest_moves_is_not_cheapest", "0 0 4 3\n")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
