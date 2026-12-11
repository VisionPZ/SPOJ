#!/usr/bin/env python3
import itertools
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "BBNBBNBBBB NNNNNBBNNB\nBNBNB NBNBN\nBNBN NBNB\nB B\n* *\n"


def runs(initial, objective):
    count = 0
    inside = False
    for a, b in zip(initial, objective):
        differs = a != b
        if differs and not inside:
            count += 1
        inside = differs
    return count


def bfs(initial, objective):
    start = sum(1 << index for index, (a, b) in enumerate(zip(initial, objective)) if a == 'N')
    goal = sum(1 << index for index, (a, b) in enumerate(zip(initial, objective)) if b == 'N')
    length = len(initial)
    seen = {start}
    pending = deque([(start, 0)])
    while pending:
        state, moves = pending.popleft()
        if state == goal:
            return moves
        for left in range(length):
            for right in range(left, length):
                mask = ((1 << (right - left + 1)) - 1) << left
                following = state ^ mask
                if following not in seen:
                    seen.add(following)
                    pending.append((following, moves + 1))
    return -1


def oracle(text):
    lines = []
    for line in text.splitlines():
        if not line.strip():
            continue
        initial, objective = line.split()
        if initial == '*':
            break
        lines.append(str(runs(initial, objective)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "3\n1\n1\n0\n"

for length in range(1, 8):
    for initial in itertools.product("BN", repeat=length):
        for objective in itertools.product("BN", repeat=length):
            first, second = ''.join(initial), ''.join(objective)
            assert runs(first, second) == bfs(first, second), (first, second)


def document(pairs):
    return "".join(f"{a} {b}\n" for a, b in pairs) + "* *\n"


generator = random.Random(20261210)
MAX_PAIRS = []
for _ in range(2000):
    length = generator.randint(1, 500)
    MAX_PAIRS.append((''.join(generator.choice("BN") for _ in range(length)),
                      ''.join(generator.choice("BN") for _ in range(length))))
MAX_INPUT = document(MAX_PAIRS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
alternating = ''.join("BN"[index % 2] for index in range(500))
MAX_OUTPUT = document([(alternating, "B" * 500)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("BANDW", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "B B\n",
    "B N\n",
    "BN NB\n",
    "BNN NBN\n",
])
suite.add_many("03_boundary", [
    document([("B" * 500, "N" * 500)]),
    document([("B" * 500, "B" * 500)]),
    document([("BN" * 250, "NB" * 250)]),
])
suite.add_many("04_structured", [
    document([("BBNN" * 100, "NNBB" * 100)]),
    document([("B" * 500, ("BN" * 250))]),
    document([("".join("BN"[index % 3 == 0] for index in range(500)),
               "".join("BN"[index % 3 == 1] for index in range(500)))]),
])
suite.add_many("05_adversarial", [
    document([("NB" * 250, "BN" * 249 + "B")]),
    document([("B" * 250 + "N" * 250, "N" * 250 + "B" * 250)]),
])

suite.random_cases(lambda rng, count: document([
    (''.join(rng.choice("BN") for _ in range(20)),
     ''.join(rng.choice("BN") for _ in range(20))) for _ in range(3)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [(a, b) for a in ("B", "N", "BB", "BN", "NB", "NN")
             for b in ("B", "N", "BB", "BN", "NB", "NN") if len(a) == len(b)]
    for index in range(0, len(pairs), 6):
        yield f"g{index:03d}", document(pairs[index:index + 6])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_thousand_pairs", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "crossed_alternating", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " BN  NB \n * * \n",
    "BN NB\r\n* *\r\n",
])
suite.add_many("11_state", [
    "BN NB\nBN NB\n",
    "BN NB\nNB BN\n",
])
suite.add("12_numeric", "maximum_length", document([("B" * 500, "N" * 499 + "B")]))
suite.add("13_long_run", "many_pairs", document(MAX_PAIRS[:1000]))
suite.add("14_extreme", "combined_maxima", document([("BN" * 250, "NB" * 250)] * 100))
suite.add("15_envelope", "no_final_newline", "BN NB\n* *", raw=True)
suite.add("15_envelope", "tabs", "BN\tNB\n* *\n")
suite.skip("16_recursion", "a single scan with no recursion")
suite.skip("17_memory", "two line buffers are the whole state")
suite.skip("18_precision", "the run count is an exact integer")
suite.skip("19_collision", "positions are compared directly")
suite.skip("20_heuristic_trap", "the run count is the proven minimum")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
