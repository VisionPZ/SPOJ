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

SAMPLE = "3\na1 h8\na1 c2\nh8 c3\n"
MOVES = ((1, 2), (2, 1), (2, -1), (1, -2), (-1, -2), (-2, -1), (-2, 1), (-1, 2))


def square(text):
    return (ord(text[0]) - ord('a'), int(text[1]) - 1)


def floyd_table():
    infinite = 10 ** 6
    table = [[infinite] * 64 for _ in range(64)]
    for index in range(64):
        table[index][index] = 0
    for x in range(8):
        for y in range(8):
            source = x + 8 * y
            for dx, dy in MOVES:
                nx, ny = x + dx, y + dy
                if 0 <= nx < 8 and 0 <= ny < 8:
                    table[source][nx + 8 * ny] = 1
    for middle in range(64):
        row = table[middle]
        for first in range(64):
            through = table[first][middle]
            if through == infinite:
                continue
            target_row = table[first]
            for second in range(64):
                candidate = through + row[second]
                if candidate < target_row[second]:
                    target_row[second] = candidate
    return table


TABLE = floyd_table()


def oracle(text):
    tokens = text.split()
    lines = []
    for index in range(1, 2 * int(tokens[0]) + 1, 2):
        start = square(tokens[index])
        goal = square(tokens[index + 1])
        lines.append(str(TABLE[start[0] + 8 * start[1]][goal[0] + 8 * goal[1]]))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "6\n1\n4\n"


def document(pairs):
    return f"{len(pairs)}\n" + "".join(f"{first} {second}\n" for first, second in pairs)


ALL_SQUARES = [f"{chr(ord('a') + x)}{y + 1}" for x in range(8) for y in range(8)]

generator = random.Random(20261210)
MAX_PAIRS = [(generator.choice(ALL_SQUARES), generator.choice(ALL_SQUARES))
             for _ in range(4096)]
MAX_INPUT = document(MAX_PAIRS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([("a1", "h8")] * 4096)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("NAKANJ", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([("a1", "a1")]),
    document([("a1", "b3")]),
    document([("a1", "c2")]),
    document([("h8", "h8")]),
])
suite.add_many("03_boundary", [
    document([("a1", "h8")]),
    document([("h8", "a1")]),
    document([("a1", "h1")]),
    document([("a8", "h1")]),
])
suite.add_many("04_structured", [
    document([("h8", square_name) for square_name in ALL_SQUARES[:32]]),
    document([(square_name, "d4") for square_name in ALL_SQUARES]),
])
suite.add_many("05_adversarial", [
    document([("a1", "h8"), ("h8", "a1")] * 10),
    document([("a1", "b2"), ("b2", "a1")] * 10),
])

suite.random_cases(lambda rng, count: document(
    [(rng.choice(ALL_SQUARES), rng.choice(ALL_SQUARES)) for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [(first, second) for first in ALL_SQUARES for second in ALL_SQUARES]
    for start in range(0, len(pairs), 64):
        yield f"g{start:04d}", document(pairs[start:start + 64])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_four_thousand", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hardest_pair", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n a1  h8 \n",
    "1\r\na1 h8\r\n",
    "1\nh8 h1",
])
suite.add_many("11_state", [
    document([("a1", "h8")] * 3),
    document([("a1", "h8"), ("h8", "a1"), ("a1", "h8")]),
])
suite.add("12_numeric", "corner_pairs", document([("a1", "h8"), ("a8", "h1"), ("h1", "a8")]))
suite.add("13_long_run", "many_queries", document(MAX_PAIRS[:2000]))
suite.add("14_extreme", "combined_maxima", document([("a1", "h8"), ("h8", "a1")] * 2048))
suite.add("15_envelope", "no_final_newline", "1\na1 h8", raw=True)
suite.add("15_envelope", "tabs", "1\na1\th8\n")
suite.skip("16_recursion", "the breadth-first search uses an explicit queue")
suite.skip("17_memory", "a 64-entry distance array")
suite.skip("18_precision", "the answer is an exact move count")
suite.skip("19_collision", "squares are indexed directly by file and rank")
suite.skip("20_heuristic_trap", "breadth-first search is exact, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
