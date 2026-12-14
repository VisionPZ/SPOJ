#!/usr/bin/env python3
import itertools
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

SAMPLE = (
    "3\n"
    "0 0 0 0 0 0 0 0 1 1 1 1 1 1 1 1\n"
    "0 1 0 0 0 0 0 0 1 0 1 1 1 1 1 1\n"
    "0 0 0 0 0 0 1 0 1 0 1 1 1 1 1 1\n"
)
SAMPLE_OUTPUT = "Case #1: 0\nCase #2: 1\nCase #3: more\n"

VERTICES = 16
DIMENSION = 4
TARGET = sum(1 << vertex for vertex in range(8, 16))
MAX_CASES = 13000


def neighbours(vertex):
    return [vertex ^ (1 << bit) for bit in range(DIMENSION)]


def full_distances():
    dist = {TARGET: 0}
    frontier = [TARGET]
    while frontier:
        following = []
        for state in frontier:
            for vertex in range(VERTICES):
                for other in neighbours(vertex):
                    if other < vertex:
                        continue
                    if ((state >> vertex) & 1) == ((state >> other) & 1):
                        continue
                    nxt = state ^ (1 << vertex) ^ (1 << other)
                    if nxt not in dist:
                        dist[nxt] = dist[state] + 1
                        following.append(nxt)
        frontier = following
    return dist


DIST = full_distances()
assert len(DIST) == 12870


def pattern(bits):
    return sum(1 << bit for bit in bits)


def values(mask):
    return [1 if mask >> vertex & 1 else 0 for vertex in range(VERTICES)]


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for case_index in range(1, case_count + 1):
        state = 0
        for vertex in range(VERTICES):
            value = int(tokens[position])
            position += 1
            if value:
                state |= 1 << vertex
        steps = DIST.get(state, -1)
        if 0 <= steps <= 3:
            lines.append(f"Case #{case_index}: {steps}")
        else:
            lines.append(f"Case #{case_index}: more")
    return "\n".join(lines) + ("\n" if lines else "")


assert oracle(SAMPLE) == SAMPLE_OUTPUT


def matching_distance(state):
    tokens = [v for v in range(VERTICES) if state >> v & 1]
    goals = list(range(8, 16))
    if len(tokens) != len(goals):
        return -1
    best = 99
    for assignment in itertools.permutations(goals):
        total = sum(bin(a ^ b).count("1") for a, b in zip(tokens, assignment))
        best = min(best, total)
    return best


def greedy_distance(state):
    tokens = [v for v in range(VERTICES) if state >> v & 1]
    goals = list(range(8, 16))
    total = 0
    while tokens:
        best = None
        for token in tokens:
            for goal in goals:
                d = bin(token ^ goal).count("1")
                if best is None or d < best[0]:
                    best = (d, token, goal)
        total += best[0]
        tokens.remove(best[1])
        goals.remove(best[2])
    return total


eight_bit_masks = sorted(DIST)
generator = random.Random(5151)
for state in generator.sample(eight_bit_masks, 6):
    assert matching_distance(state) == DIST[state], state

greedy_trap = None
for state in eight_bit_masks:
    if DIST[state] <= 3 and greedy_distance(state) > DIST[state]:
        greedy_trap = state
        break


def document(masks):
    text = f"{len(masks)}\n"
    for mask in masks:
        text += " ".join(str(v) for v in values(mask)) + "\n"
    return text


by_distance = {}
for mask in eight_bit_masks:
    by_distance.setdefault(DIST[mask], []).append(mask)

MAX_DOCUMENT_CASES = [
    by_distance[3][index % len(by_distance[3])] if index % 5 == 0 else
    eight_bit_masks[(index * 7919) % len(eight_bit_masks)]
    for index in range(MAX_CASES)
]
MAX_INPUT = document(MAX_DOCUMENT_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([pattern(range(8))] * MAX_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ALICECUB", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([TARGET]),
    document([TARGET ^ (1 << 0) ^ (1 << 8)]),
    document([0]),
])
suite.add_many("03_boundary", [
    document([by_distance[3][0]]),
    document([by_distance[4][0]]),
    document([by_distance[3][-1], by_distance[4][-1]]),
    document([by_distance[1][0], by_distance[2][0], by_distance[3][1]]),
])
structured = [
    pattern(range(8)),
    pattern(range(8, 16)),
    pattern(range(0, 16, 2)),
    pattern(range(1, 16, 2)),
    pattern([0, 1, 4, 5, 8, 9, 12, 13]),
    pattern([0, 3, 5, 6, 9, 10, 12, 15]),
    pattern([0, 15, 1, 14, 2, 13, 3, 12]),
]
suite.add_many("04_structured", [
    document([structured[index], structured[(index + 1) % len(structured)]])
    for index in range(len(structured))
] + [document(structured)])
max_distance = max(DIST.values())
farthest = next(mask for mask, d in DIST.items() if d == max_distance)
suite.add_many("05_adversarial", [
    document([farthest]),
    document([farthest, TARGET]),
    document([by_distance[4][0], by_distance[4][1], by_distance[3][0]]),
    document([pattern(range(8)), pattern(range(8, 16)), pattern(range(1, 16, 2))]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        chosen = rng.sample(range(VERTICES), 8)
        cases.append(pattern(chosen))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=40)


def exhaustive_blocks():
    for index in range(0, len(eight_bit_masks), 990):
        yield f"g{index:05d}", document(eight_bit_masks[index:index + 990])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thirteen_thousand", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_more", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 0 0 0 0 0 0 0 0 1 1 1 1 1 1 1 1 \n 0 1 0 0 0 0 0 0 1 0 1 1 1 1 1 1 \n 0 0 0 0 0 0 1 0 1 0 1 1 1 1 1 1 \n",
    "3\r\n0 0 0 0 0 0 0 0 1 1 1 1 1 1 1 1\r\n0 1 0 0 0 0 0 0 1 0 1 1 1 1 1 1\r\n0 0 0 0 0 0 1 0 1 0 1 1 1 1 1 1\r\n",
    "3\n\n0 0 0 0 0 0 0 0 1 1 1 1 1 1 1 1\n\n0 1 0 0 0 0 0 0 1 0 1 1 1 1 1 1\n\n0 0 0 0 0 0 1 0 1 0 1 1 1 1 1 1\n",
    "3\t0\t0\t0\t0\t0\t0\t0\t0\t1\t1\t1\t1\t1\t1\t1\t1\t0\t1\t0\t0\t0\t0\t0\t0\t1\t0\t1\t1\t1\t1\t1\t1\t1\t0\t0\t0\t0\t0\t0\t1\t0\t1\t0\t1\t1\t1\t1\t1\t1\n",
    "3\n0 0 0 0 0 0 0 0 1 1 1 1 1 1 1 1\n01 0 0 0 0 0 0 0 1 0 1 1 1 1 1 1\n0 0 0 0 0 0 1 0 1 0 1 1 1 1 1 1\n",
])
first_state = by_distance[2][0]
second_state = by_distance[3][0]
suite.add_many("11_state", [
    document([first_state, second_state]),
    document([second_state, first_state]),
    document([first_state, first_state]),
    document([TARGET, second_state, TARGET, first_state]),
])
suite.add_many("12_numeric", [
    document([(1 << VERTICES) - 1]),
    document([0, TARGET]),
    document([(1 << VERTICES) - 1, 0, (1 << VERTICES) - 1, 0]),
    document([TARGET] * MAX_CASES),
])
suite.add("13_long_run", "repeated", document([by_distance[3][0]] * MAX_CASES))
mixed = [by_distance[0][0], by_distance[1][0], by_distance[2][0],
         by_distance[3][0], by_distance[4][0], pattern(range(0, 16, 2)),
         pattern(range(1, 16, 2))]
suite.add("14_extreme", "combined",
          document([mixed[index % len(mixed)] for index in range(MAX_CASES)]))
suite.add("15_envelope", "no_final_newline",
          "1\n0 1 0 0 0 0 0 0 1 0 1 1 1 1 1 1", raw=True)
suite.add_many("15_envelope", [
    "1\n0 1 0 0 0 0 0 0 1 0 1 1 1 1 1 1 \n",
    "1\n0 1 0 0 0 0 0 0 1 0 1 1 1 1 1 1\t\n",
    "1\r\n0 1 0 0 0 0 0 0 1 0 1 1 1 1 1 1\r\n",
])
suite.skip("16_recursion", "the breadth-first search uses an explicit queue, so no recursion")
suite.skip("17_memory", "the tables are two fixed 65536-entry arrays whatever the input")
suite.skip("18_precision", "all values are exact integer bit masks, with no rounding anywhere")
suite.skip("19_collision", "states are indexed by exact 16-bit masks, never by a hash")
mismatch_trap = TARGET ^ (1 << 8) ^ (1 << 3)
assert DIST[mismatch_trap] == 3
trap_documents = [document([mismatch_trap])]
if greedy_trap is not None:
    trap_documents.append(document([greedy_trap]))
suite.add_many("20_heuristic_trap", trap_documents)

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
