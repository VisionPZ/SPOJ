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

SAMPLE = "4 0 0 0 0\n8 2 0 0 0 4 0 0 0\n"


def solve(n, fixed):
    placed = [0] * n
    columns = 0
    up = 0
    down = 0
    full = (1 << n) - 1
    count = 0
    for row in range(n):
        column = fixed[row]
        if column:
            bit = 1 << (column - 1)
            placed[row] = column
            columns |= bit
            up |= bit << row
            down |= bit << (n - 1 - row)
            count += 1

    def search(done):
        nonlocal columns, up, down
        if done == n:
            return True
        pick = -1
        options = 0
        fewest = n + 1
        for row in range(n):
            if placed[row]:
                continue
            mask = ~(columns | (up >> row) | (down >> (n - 1 - row))) & full
            available = mask.bit_count()
            if available < fewest:
                fewest = available
                pick = row
                options = mask
                if available == 0:
                    break
        if fewest == 0:
            return False
        while options:
            bit = options & -options
            options ^= bit
            columns |= bit
            up |= bit << pick
            down |= bit << (n - 1 - pick)
            placed[pick] = bit.bit_length()
            if search(done + 1):
                return True
            columns ^= bit
            up ^= bit << pick
            down ^= bit << (n - 1 - pick)
            placed[pick] = 0
        return False

    assert search(count), (n, fixed)
    return placed


def valid(n, fixed, solution):
    if len(solution) != n:
        return False
    for row in range(n):
        if not 1 <= solution[row] <= n:
            return False
        if fixed[row] and solution[row] != fixed[row]:
            return False
    for first in range(n):
        for second in range(first + 1, n):
            if solution[first] == solution[second]:
                return False
            if abs(solution[first] - solution[second]) == second - first:
                return False
    return True


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position < len(tokens):
        n = int(tokens[position])
        position += 1
        fixed = [int(value) for value in tokens[position:position + n]]
        position += n
        solution = solve(n, fixed)
        assert valid(n, fixed, solution), (n, fixed, solution)
        lines.append(" ".join(map(str, solution)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "2 4 1 3\n2 6 1 7 4 8 3 5\n"


def document(cases):
    return "".join(f"{n} " + " ".join(map(str, fixed)) + "\n" for n, fixed in cases)


BASE = {}


def base_solution(n):
    if n not in BASE:
        BASE[n] = solve(n, [0] * n)
    return BASE[n]


def seeded(n, rows=None, rng=None, count=0):
    solution = base_solution(n)
    fixed = [0] * n
    chosen = rows if rows is not None else rng.sample(range(n), min(count, n))
    for row in chosen:
        fixed[row] = solution[row]
    return (n, fixed)


generator = random.Random(20261214)
MAX_BOARDS = [seeded(50, rng=generator, count=25) for _ in range(120)]
MAX_INPUT = document(MAX_BOARDS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_BOARDS = [seeded(50, rng=generator, count=25) for _ in range(120)]
MAX_OUTPUT = document(MAX_OUTPUT_BOARDS)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("NQUEEN", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

tiny_rng = random.Random(20260001)
suite.add_many("02_tiny", [
    document([(1, [0])]),
    document([(4, [0, 0, 0, 0])]),
    document([(5, [0] * 5)]),
    document([seeded(10, rng=tiny_rng, count=9)]),
])

boundary_rng = random.Random(20260002)
suite.add_many("03_boundary", [
    document([(50, [0] * 50)]),
    document([seeded(50, rng=boundary_rng, count=49)]),
    document([(49, [0] * 49)]),
    document([seeded(50, rng=boundary_rng, count=1)]),
])

suite.add_many("04_structured", [
    document([seeded(50, range(0, 50, 2))]),
    document([seeded(50, range(50))]),
    document([seeded(50, range(25))]),
    document([seeded(50, range(25, 50))]),
    document([(49, [0] * 49), seeded(49, range(0, 49, 3))]),
])

suite.add_many("05_adversarial", [
    document([seeded(50, range(40))]),
    document([seeded(50, range(1, 50, 2))]),
    document([(6, [0] * 6)]),
    document([(8, [0] * 8)]),
    document([seeded(50, [0, 1, 2, 47, 48, 49])]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        n = rng.randint(1, 50)
        if n in (2, 3):
            n = rng.choice([1, 4])
        cases.append(seeded(n, rng=rng, count=rng.randint(0, n)))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=4)


def exhaustive_blocks():
    for n in (5, 6):
        solution = base_solution(n)
        cases = []
        for mask in range(1 << n):
            fixed = [solution[row] if mask >> row & 1 else 0 for row in range(n)]
            cases.append((n, fixed))
        for start in range(0, len(cases), 16):
            yield f"n{n}m{start:03d}", document(cases[start:start + 16])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_boards", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "max_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "\n\n4 0 0 0 0\n\n8 2 0 0 0 4 0 0 0\n",
    "4    0  0 0   0\n",
    "8\t2\t0\t0\t0\t4\t0\t0\t0\r\n",
    "04 00 00 00 00\n",
    "8 2 0\n0 0 4\n0 0 0\n",
])

state_first = seeded(8, [0, 2])
state_second = seeded(8, [1, 3])
suite.add_many("11_state", [
    document([state_first, state_second, state_first]),
    document([state_second, state_first, state_second]),
])

numeric_rng = random.Random(20260012)
suite.add_many("12_numeric", [
    document([(1, [0]), (1, [0])]),
    document([seeded(50, rng=numeric_rng, count=48)]),
    document([(49, [0] * 49), (50, [0] * 50)]),
])

suite.add("13_long_run", "twenty_max_boards", document([(50, [0] * 50)] * 20))

extreme_rng = random.Random(20261215)
suite.add("14_extreme", "thirty_dense_boards",
          document([seeded(50, rng=extreme_rng, count=25) for _ in range(30)]))

suite.add("15_envelope", "no_final_newline", "4 0 0 0 0", raw=True)
suite.add("15_envelope", "tabs_and_crlf", "\t8 2\t0\t0\t0\t4\t0\t0\t0\r\n")
suite.add("15_envelope", "trailing_spaces", "4 0 0 0 0 \n")
suite.add("15_envelope", "eof_after_two", "1 0\n1 0", raw=True)

suite.add("16_recursion", "depth_fifty_thrice", document([(50, [0] * 50)] * 3))
suite.skip("17_memory", "the solver keeps one 50-entry array and three bitmasks, so memory use is constant")
suite.skip("18_precision", "all arithmetic is integer bitmask shifting, with no division or rounding")
suite.skip("19_collision", "the search never hashes or compares keys, it only tests bitmasks")

trap_rng = random.Random(20260020)
suite.add_many("20_heuristic_trap", [
    document([(6, [0] * 6), (6, [0] * 6)]),
    document([seeded(12, rng=trap_rng, count=1)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
