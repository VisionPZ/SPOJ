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

WELLINGTON = 13
SAMPLE = "17\n0\n"


def elimination_order(regions, step):
    alive = list(range(1, regions + 1))
    position = 0
    order = []
    while alive:
        position %= len(alive)
        order.append(alive.pop(position))
        if alive:
            position = (position + step - 1) % len(alive)
    return order


def smallest_step(regions):
    step = 1
    while elimination_order(regions, step)[-1] != WELLINGTON:
        step += 1
    return step


def recurrence_hits(regions, step):
    survivor = 0
    for size in range(2, regions):
        survivor = (survivor + step) % size
    return survivor == WELLINGTON - 2


for regions in range(WELLINGTON, 100):
    found = smallest_step(regions)
    assert recurrence_hits(regions, found), regions
    assert not any(recurrence_hits(regions, step) for step in range(1, found)), regions


def oracle(text):
    tokens = text.split()
    lines = []
    position = 0
    while position < len(tokens):
        regions = int(tokens[position])
        position += 1
        if regions == 0:
            break
        lines.append(str(smallest_step(regions)))
    return "\n".join(lines) + "\n" if lines else ""


assert oracle(SAMPLE) == "7\n"


def document(values):
    return "".join(f"{value}\n" for value in values) + "0\n"


ALL_REGIONS = list(range(WELLINGTON, 100))
answers = {regions: smallest_step(regions) for regions in ALL_REGIONS}
HARDEST = max(ALL_REGIONS, key=lambda regions: answers[regions])

shuffled = random.Random(20261214)
SHUFFLED_REGIONS = ALL_REGIONS * 40
shuffled.shuffle(SHUFFLED_REGIONS)

MAX_INPUT = document(ALL_REGIONS * 40)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
LONG_RUN = document([99] * 3000)
LONG_RUN_EXPECTED = oracle(LONG_RUN)
MAX_OUTPUT = document([HARDEST] * 4000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
EXTREME = document(SHUFFLED_REGIONS)
EXTREME_EXPECTED = oracle(EXTREME)

suite = Suite("POCRI", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "13\n14\n0\n",
    f"{WELLINGTON}\n15\n0\n",
])
suite.add_many("03_boundary", [
    "99\n98\n0\n",
    "13\n99\n0\n",
])
suite.add_many("04_structured", [
    document(ALL_REGIONS),
    document(list(reversed(ALL_REGIONS))),
    document([17] * 50),
])
suite.add_many("05_adversarial", [
    document([HARDEST]),
    document([HARDEST] * 25),
    document([WELLINGTON, HARDEST, 99]),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(WELLINGTON, 99) for _ in range(rng.randint(1, 20))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for regions in ALL_REGIONS:
        yield f"n{regions:02d}", document([regions, regions])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_regions_repeated", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hardest_repeated", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 17 \n 0 \n",
    "17\r\n0\r\n",
    "\n\n13\n\n17\n\n0\n\n",
    "13 17 99 0\n",
])
suite.add_many("11_state", [
    document([17, 17, 17]),
    document([99, 13, 99, 13]),
])
suite.add_many("12_numeric", [
    document([99] * 100),
    document([WELLINGTON] * 100),
])
suite.add("13_long_run", "max_regions_many_times", LONG_RUN, expected=LONG_RUN_EXPECTED)
suite.add("14_extreme", "shuffled_all_regions", EXTREME, expected=EXTREME_EXPECTED)
suite.add("15_envelope", "no_final_terminator_line", "17", raw=True)
suite.add("15_envelope", "tabs", "13\t17\t0\n")
suite.add("15_envelope", "leading_zero", "017\n0\n")
suite.skip("16_recursion", "the search and the survivor scan are both iterative loops")
suite.skip("17_memory", "the only state is a 100-entry answer table and one counter")
suite.skip("18_precision", "all arithmetic is exact integer modular counting")
suite.skip("19_collision", "no hashing, map or keyed lookup is used anywhere")
suite.skip("20_heuristic_trap", "the smallest step is found by exhaustive search, no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
