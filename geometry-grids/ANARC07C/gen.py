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
    "4\n"
    "9 5 1 2\n"
    "13 7 11 3\n"
    "14 6 10 4\n"
    "15 16 12 8\n"
    "3\n"
    "1 2 3\n"
    "5 6 7\n"
    "8 9 4\n"
    "0\n"
)
SAMPLE_EXPECTED = "1. YES\n2. NO\n"


def ring_positions(n, ring):
    side = n - 2 * ring
    if side == 1:
        return [(ring, ring)]
    edge = side - 1
    positions = []
    for step in range(4 * edge):
        if step < edge:
            positions.append((ring, ring + step))
        elif step < 2 * edge:
            positions.append((ring + step - edge, ring + edge))
        elif step < 3 * edge:
            positions.append((ring + edge, ring + edge - (step - 2 * edge)))
        else:
            positions.append((ring + edge - (step - 3 * edge), ring))
    return positions


def can_sort(n, grid):
    for ring in range((n + 1) // 2):
        positions = ring_positions(n, ring)
        length = len(positions)
        observed = [grid[row * n + column] for row, column in positions]
        target = [row * n + column + 1 for row, column in positions]
        try:
            offset = target.index(observed[0])
        except ValueError:
            return False
        for step in range(length):
            if observed[step] != target[(offset + step) % length]:
                return False
    return True


def oracle(text):
    tokens = text.split()
    position = 0
    number = 0
    lines = []
    while position < len(tokens):
        n = int(tokens[position])
        position += 1
        if n == 0:
            break
        number += 1
        grid = [int(tokens[position + offset]) for offset in range(n * n)]
        position += n * n
        lines.append(f"{number}. {'YES' if can_sort(n, grid) else 'NO'}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == SAMPLE_EXPECTED


def brute_can_sort(n, grid):
    rings = [ring_positions(n, ring) for ring in range((n + 1) // 2)]
    target = tuple(range(1, n * n + 1))
    for shifts in itertools.product(*[range(len(positions)) for positions in rings]):
        candidate = list(grid)
        for positions, shift in zip(rings, shifts):
            length = len(positions)
            for step, (row, column) in enumerate(positions):
                source_row, source_column = positions[(step + shift) % length]
                candidate[row * n + column] = grid[source_row * n + source_column]
        if tuple(candidate) == target:
            return True
    return False


def sorted_grid(n):
    return [index + 1 for index in range(n * n)]


def rotated_grid(n, shifts):
    grid = [0] * (n * n)
    for ring in range((n + 1) // 2):
        positions = ring_positions(n, ring)
        length = len(positions)
        shift = shifts[ring] % length
        for step, (row, column) in enumerate(positions):
            source_row, source_column = positions[(step + shift) % length]
            grid[row * n + column] = source_row * n + source_column + 1
    return grid


for trial in range(120):
    generator = random.Random(5300 + trial)
    n = generator.randint(1, 5)
    mode = generator.randint(0, 2)
    if mode == 0:
        grid = [generator.randint(1, n * n) for _ in range(n * n)]
    elif mode == 1:
        grid = sorted_grid(n)
        generator.shuffle(grid)
    else:
        grid = rotated_grid(n, [generator.randrange(100) for _ in range((n + 1) // 2)])
        first = generator.randrange(n * n)
        second = generator.randrange(n * n)
        grid[first], grid[second] = grid[second], grid[first]
    assert can_sort(n, grid) == brute_can_sort(n, grid), (n, grid)


def document(grids):
    parts = []
    for n, grid in grids:
        parts.append(f"{n}\n")
        for row in range(n):
            parts.append(" ".join(str(grid[row * n + column]) for column in range(n)))
            parts.append("\n")
    parts.append("0\n")
    return "".join(parts)


generator = random.Random(20261210)
MAX_INPUT = document([(1000, [1000000] * (1000 * 1000))])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
LONG_INPUT = document([(1000, sorted_grid(1000))])
LONG_INPUT_EXPECTED = oracle(LONG_INPUT)
EXTREME_SHIFTS = [generator.randrange(1, 4000) for _ in range(500)]
EXTREME_INPUT = document([(1000, rotated_grid(1000, EXTREME_SHIFTS))])
EXTREME_INPUT_EXPECTED = oracle(EXTREME_INPUT)
OUTPUT_CASES = []
for index in range(3000):
    if index % 2 == 0:
        OUTPUT_CASES.append((3, rotated_grid(3, [index % 8, 0])))
    else:
        OUTPUT_CASES.append((3, [((index + position) % 9) + 1 for position in range(9)]))
MAX_OUTPUT = document(OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ANARC07C", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, [1])]),
    document([(1, [2])]),
    document([(2, [1, 2, 3, 4])]),
    document([(2, [1, 2, 4, 3])]),
])
suite.add_many("03_boundary", [
    document([(1, [1000000])]),
    document([(2, [1, 2, 3, 1000000])]),
    document([(2, [1000000, 2, 3, 4])]),
    document([(3, [1, 2, 3, 4, 5, 6, 7, 8, 1000000])]),
])
suite.add_many("04_structured", [
    document([(4, sorted_grid(4))]),
    document([(4, rotated_grid(4, [5, 3]))]),
    document([(5, rotated_grid(5, [0, 0, 0]))]),
    document([(6, list(range(36, 0, -1)))]),
])
BROKEN = rotated_grid(5, [2, 1, 0])
BROKEN[1 * 5 + 1], BROKEN[1 * 5 + 2] = BROKEN[1 * 5 + 2], BROKEN[1 * 5 + 1]
suite.add_many("05_adversarial", [
    document([(5, BROKEN)]),
    document([(4, [5] * 16)]),
    document([(4, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16, 15])]),
    document([(7, [(row + column) % 7 + 1 for row in range(7) for column in range(7)])]),
])


def random_document(rng, count):
    grids = []
    for _ in range(count):
        n = rng.randint(1, 25)
        rings = (n + 1) // 2
        mode = rng.randint(0, 3)
        if mode == 0:
            grid = [rng.randint(1, n * n) for _ in range(n * n)]
        elif mode == 1:
            grid = [rng.randint(1, 1000000) for _ in range(n * n)]
        elif mode == 2:
            grid = rotated_grid(n, [rng.randrange(100) for _ in range(rings)])
        else:
            grid = rotated_grid(n, [rng.randrange(100) for _ in range(rings)])
            grid[rng.randrange(n * n)] = rng.randint(1, 1000000)
        grids.append((n, grid))
    return document(grids)


suite.random_cases(random_document, seeds=32, per_seed=8)


def exhaustive_blocks():
    yield "n1", document([(1, [value]) for value in range(1, 5)])
    permutations = [list(order) for order in itertools.permutations(range(1, 5))]
    for start in range(0, len(permutations), 8):
        yield f"n2_{start:02d}", document(
            [(2, grid) for grid in permutations[start:start + 8]])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_max_values", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "three_thousand_cases", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 1  2 \n 3  4 \n 0 \n",
    "2\r\n1 2\r\n3 4\r\n0\r\n",
    "2\n1\t2\n3\t4\n0\n",
])
suite.add_many("11_state", [
    document([(2, [1, 2, 3, 4]), (2, [1, 2, 3, 4])]),
    document([(2, [1, 2, 3, 4]), (2, [1, 2, 4, 3])]),
])
suite.add_many("12_numeric", [
    document([(3, [1000000] * 9)]),
    document([(2, [1000000, 1, 2, 3])]),
])
suite.add("13_long_run", "sorted_thousand", LONG_INPUT, expected=LONG_INPUT_EXPECTED)
suite.add("14_extreme", "rotated_thousand", EXTREME_INPUT, expected=EXTREME_INPUT_EXPECTED)
suite.add("15_envelope", "no_final_newline", "1\n1", raw=True)
suite.add_many("15_envelope", [
    "1\t1\n0\n",
    "2\n1 2 \n3 4 \n0\n",
])
suite.skip("16_recursion", "ring traversal is an iterative loop over the perimeter")
suite.skip("17_memory", "the grid is a flat vector of at most one million ints")
suite.skip("18_precision", "positions and values are exact integers with no floating point")
suite.skip("19_collision", "no hashing is used anywhere, only direct index comparisons")
TRAP = rotated_grid(4, [1, 2])
TRAP[1 * 4 + 1], TRAP[1 * 4 + 2] = TRAP[1 * 4 + 2], TRAP[1 * 4 + 1]
suite.add("20_heuristic_trap", "right_values_wrong_order", document([(4, TRAP)]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
