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

SAMPLE = "2\n1\n5\n"
LIMIT = 10 ** 15

sequence = []
frontier = ["5", "6"]
while len(sequence) < 2000:
    frontier.sort(key=lambda text: (len(text), text))
    sequence.extend(frontier)
    frontier = [text + digit for text in frontier for digit in "56"]
sequence = sequence[:2000]


def oracle(text):
    lines = []
    for token in text.split()[1:]:
        rank = int(token)
        lines.append(sequence[rank - 1] if rank <= len(sequence) else by_formula(rank))
    return "\n".join(lines) + "\n"


def by_formula(rank):
    length = 1
    block = 2
    while rank > block:
        rank -= block
        block <<= 1
        length += 1
    index = rank - 1
    return ''.join('6' if (index >> (bit - 1)) & 1 else '5' for bit in range(length, 0, -1))


assert oracle(SAMPLE) == "5\n65\n"
for value in range(1, 2001):
    assert by_formula(value) == sequence[value - 1], value


def document(ranks):
    return f"{len(ranks)}\n" + "".join(f"{rank}\n" for rank in ranks)


generator = random.Random(20261210)
MAX_RANKS = [generator.randint(1, LIMIT) for _ in range(2000)]
MAX_INPUT = document(MAX_RANKS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([LIMIT] * 2000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("TSHOW1", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
    document([4]),
])
suite.add_many("03_boundary", [
    document([7]),
    document([LIMIT]),
    document([LIMIT - 1]),
])
suite.add_many("04_structured", [
    document([2 ** power for power in range(1, 50)]),
    document([2 ** power - 1 for power in range(2, 50)]),
    document([2 ** power + 1 for power in range(2, 50)]),
])
suite.add_many("05_adversarial", [
    document([10 ** power for power in range(1, 16)]),
    document([LIMIT] * 20),
])

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, LIMIT) for _ in range(5)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for start in range(1, 201, 20):
        yield f"g{start:03d}", document(list(range(start, start + 20)))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_thousand_ranks", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "maximum_repeated", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 5 \n",
    "1\r\n5\r\n",
])
suite.add("12_numeric", "largest_rank", document([LIMIT, LIMIT - 1, 1]))
suite.add("13_long_run", "many_ranks", document(MAX_RANKS[:1000]))
suite.add("14_extreme", "combined_maxima", document([LIMIT] * 1000))
suite.add("15_envelope", "no_final_newline", "1\n5", raw=True)
suite.add("15_envelope", "tabs", "1\t5\n")
suite.skip("11_state", "each rank is an independent conversion")
suite.skip("16_recursion", "the block walk is a loop")
suite.skip("17_memory", "two 64-bit scalars are the whole state")
suite.skip("18_precision", "ranks below 10^15 are exact in 64-bit integers")
suite.skip("19_collision", "no hashing is used anywhere in this conversion")
suite.skip("20_heuristic_trap", "the block decomposition is exact, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
