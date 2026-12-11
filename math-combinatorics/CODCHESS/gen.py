#!/usr/bin/env python3
import random
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "2\n2\n1\n"


def winner(n):
    return "0" if n % 2 == 1 else "1"


def brute(n):
    squares = [(i, j) for i in range(n) for j in range(n)]
    attacks = {square: set() for square in squares}
    for a in squares:
        for b in squares:
            if (abs(a[0] - b[0]), abs(a[1] - b[1])) in ((1, 2), (2, 1)):
                attacks[a].add(b)

    @lru_cache(maxsize=None)
    def first_player_wins(state):
        occupied = set(state)
        blocked = set(occupied)
        for square in occupied:
            blocked |= attacks[square]
        for square in squares:
            if square not in blocked:
                if not first_player_wins(frozenset(occupied | {square})):
                    return True
        return False

    return "0" if first_player_wins(frozenset()) else "1"


for size in range(1, 5):
    assert winner(size) == brute(size), size


def oracle(text):
    tokens = text.split()
    lines = [winner(int(token)) for token in tokens[1:1 + int(tokens[0])]]
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1\n0\n"


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


MAX_INPUT = document([100000] * 10000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([99999] * 10000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CODCHESS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([1, 2]),
    document([3, 3]),
])
suite.add_many("03_boundary", [
    document([1, 100000]),
    document([100000]),
    document([99999]),
    document([2, 3]),
])
suite.add_many("04_structured", [
    document(list(range(1, 21))),
    document(list(range(20, 0, -1))),
    document([1, 1, 2, 2, 3, 3]),
])
suite.add_many("05_adversarial", [
    document([5, 5, 5]),
    document([4, 4, 4]),
    document([99999, 100000]),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 100000) for _ in range(count)]), seeds=32, per_seed=10)


def exhaustive_blocks():
    for start in range(1, 65, 16):
        yield f"g{start:03d}", document(list(range(start, min(start + 16, 65))))


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_boards", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "max_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 2 \n 1 \n",
    "2\r\n2\r\n1\r\n",
    "\n2\n\n2\n\n1\n\n",
])
suite.add_many("11_state", [
    document([2, 1, 2, 1]),
    document([3, 3, 4, 4]),
])
suite.add("12_numeric", "largest_board", document([100000, 99999]))
suite.add("13_long_run", "repeat_one_board", document([7] * 10000))
suite.add("14_extreme", "combined_maxima", document([100000] * 5000 + [1] * 5000))
suite.add("15_envelope", "no_final_newline", "2\n2\n1", raw=True)
suite.add("15_envelope", "tabs", "2\n2\t\n1\t\n")
suite.skip("16_recursion", "the answer is a parity test, with no search or recursion")
suite.skip("17_memory", "no board is stored; only the number itself is read")
suite.skip("18_precision", "the only arithmetic is one remainder modulo two")
suite.skip("19_collision", "no hashing or keyed container is used")
suite.add("20_heuristic_trap", "centre_is_not_isolated", document([5]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
