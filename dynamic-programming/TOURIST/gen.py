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

SAMPLE = ("2\n9 7\n*........\n.....**#.\n..**...#*\n..####*#.\n.*.#*.*#.\n...#**...\n*........\n"
          "5 5\n.*.*.\n*###.\n*.*.*\n.###*\n.*.*.\n")

SOLVED = {}


def solve_grid(width, height, rows):
    key = (width, height, tuple(rows))
    if key in SOLVED:
        return SOLVED[key]
    current = [[-1] * height for _ in range(height)]
    current[0][0] = 1 if rows[0][0] == '*' else 0
    for step in range(1, height + width - 1):
        following = [[-1] * height for _ in range(height)]
        lowest = max(0, step - width + 1)
        highest = min(height - 1, step)
        for first in range(lowest, highest + 1):
            first_column = step - first
            if rows[first][first_column] == '#':
                continue
            first_gain = 1 if rows[first][first_column] == '*' else 0
            current_row = current[first]
            previous_row = current[first - 1] if first > 0 else None
            target_row = following[first]
            for second in range(lowest, highest + 1):
                if rows[second][step - second] == '#':
                    continue
                best = current_row[second]
                if second > 0 and current_row[second - 1] > best:
                    best = current_row[second - 1]
                if previous_row is not None:
                    if previous_row[second] > best:
                        best = previous_row[second]
                    if second > 0 and previous_row[second - 1] > best:
                        best = previous_row[second - 1]
                if best < 0:
                    continue
                gain = first_gain
                if second != first and rows[second][step - second] == '*':
                    gain += 1
                target_row[second] = best + gain
        current = following
    SOLVED[key] = current[height - 1][height - 1]
    return SOLVED[key]


def oracle(text):
    tokens = text.split()
    position = 1
    answers = []
    for _ in range(int(tokens[0])):
        width = int(tokens[position])
        height = int(tokens[position + 1])
        position += 2
        rows = tokens[position:position + height]
        position += height
        answers.append(str(solve_grid(width, height, rows)))
    return "\n".join(answers) + "\n"


assert oracle(SAMPLE) == "7\n8\n"


def document(cases):
    text = f"{len(cases)}\n"
    for width, height, rows in cases:
        text += f"{width} {height}\n"
        for line in rows:
            text += line + "\n"
    return text


def has_path(width, height, rows):
    reachable = [[False] * width for _ in range(height)]
    for row in range(height):
        for column in range(width):
            if rows[row][column] == '#':
                continue
            if row == 0 and column == 0:
                reachable[row][column] = True
            else:
                up = row > 0 and reachable[row - 1][column]
                left = column > 0 and reachable[row][column - 1]
                reachable[row][column] = up or left
    return reachable[height - 1][width - 1]


PATHS = {}


def all_paths(width, height):
    key = (width, height)
    if key not in PATHS:
        def walk(row, column):
            if row == height - 1 and column == width - 1:
                return [((row, column),)]
            result = []
            if row + 1 < height:
                result.extend(((row, column),) + tail for tail in walk(row + 1, column))
            if column + 1 < width:
                result.extend(((row, column),) + tail for tail in walk(row, column + 1))
            return result
        PATHS[key] = walk(0, 0)
    return PATHS[key]


def brute(width, height, rows):
    paths = [path for path in all_paths(width, height)
             if all(rows[row][column] != '#' for row, column in path)]
    best = 0
    for first in paths:
        first_stars = {cell for cell in first if rows[cell[0]][cell[1]] == '*'}
        for second in paths:
            stars = first_stars | {cell for cell in second if rows[cell[0]][cell[1]] == '*'}
            if len(stars) > best:
                best = len(stars)
    return best


def greedy(width, height, rows):
    paths = [path for path in all_paths(width, height)
             if all(rows[row][column] != '#' for row, column in path)]
    scored = [(sum(1 for row, column in path if rows[row][column] == '*'), path) for path in paths]
    first_score, first_path = max(scored)
    taken = set(first_path)
    second_score = max(sum(1 for row, column in path
                          if rows[row][column] == '*' and (row, column) not in taken)
                       for path in paths)
    return first_score + second_score


def make_grid(generator, width, height, block_chance, star_chance):
    cells = [[None] * width for _ in range(height)]
    row = 0
    column = 0
    cells[0][0] = '.'
    while row != height - 1 or column != width - 1:
        if row == height - 1:
            column += 1
        elif column == width - 1:
            row += 1
        elif generator.random() < 0.5:
            row += 1
        else:
            column += 1
        cells[row][column] = '.'
    for row in range(height):
        for column in range(width):
            if cells[row][column] is not None:
                if generator.random() < star_chance:
                    cells[row][column] = '*'
                continue
            roll = generator.random()
            if roll < block_chance:
                cells[row][column] = '#'
            elif roll < block_chance + star_chance:
                cells[row][column] = '*'
            else:
                cells[row][column] = '.'
    for row, column in ((0, 0), (height - 1, width - 1)):
        if cells[row][column] == '#':
            cells[row][column] = '.'
    return [''.join(line) for line in cells]


for trial in range(150):
    generator = random.Random(7300 + trial)
    width = generator.randint(2, 5)
    height = generator.randint(2, 5)
    rows = make_grid(generator, width, height, generator.uniform(0.1, 0.45), 0.4)
    assert solve_grid(width, height, rows) == brute(width, height, rows), (width, height, rows)


def find_traps():
    traps = []
    for trial in range(600):
        generator = random.Random(5100 + trial)
        width = generator.randint(3, 5)
        height = generator.randint(3, 5)
        rows = make_grid(generator, width, height, generator.uniform(0.05, 0.3), 0.5)
        if greedy(width, height, rows) < brute(width, height, rows):
            traps.append((width, height, rows))
        if len(traps) == 4:
            break
    return traps


def random_case(generator):
    large = generator.random() < 0.1
    width = generator.randint(20, 40) if large else generator.randint(2, 10)
    height = generator.randint(20, 40) if generator.random() < 0.1 else generator.randint(2, 10)
    return (width, height, make_grid(generator, width, height,
                                    generator.uniform(0.0, 0.4), generator.uniform(0.2, 0.7)))


generator = random.Random(20261213)
MAX_CASES = [(100, 100, make_grid(generator, 100, 100, 0.25, 0.5)) for _ in range(20)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(100, 100, ['*' * 100] * 100)] * 20)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("TOURIST", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(2, 2, ['..', '..'])]),
    document([(2, 2, ['*.', '..'])]),
    document([(2, 2, ['..', '.*'])]),
    document([(2, 2, ['**', '**'])]),
    document([(2, 3, ['..', '..', '..'])]),
    document([(3, 2, ['...', '...'])]),
    document([(2, 2, ['*.', '*.'])]),
])
suite.add_many("03_boundary", [
    document([(2, 100, ['.' * 2] * 100)]),
    document([(100, 2, ['.' * 100] * 2)]),
    document([(100, 100, ['*' + '.' * 99] + ['.' * 100] * 99)]),
    document([(2, 2, ['*.', '.*'])]),
    document([(2, 4, ['*.', '..', '..', '.*'])]),
])
suite.add_many("04_structured", [
    document([(100, 100, ['.' * 100] * 100)]),
    document([(50, 50, ['*' * 50] * 50)]),
    document([(30, 30, [('*.' * 15) if row % 2 == 0 else ('.*' * 15) for row in range(30)])]),
    document([(40, 20, ['*.' * 20] * 20)]),
    document([(20, 40, ['*.' * 10] * 40)]),
    document([(12, 12, [''.join('*' if (row + column) % 3 == 0 else '.'
                               for column in range(12)) for row in range(12)])]),
    document([(10, 6, ['.' * 10, '*' * 10, '.' * 10, '*' * 10, '.' * 10, '*' * 10])]),
])
suite.add_many("05_adversarial", [
    document([(100, 2, ['*' * 100, '.' * 100])]),
    document([(2, 100, ['*.'] + ['..'] * 99)]),
    document([(3, 3, ['*..', '.*.', '..*'])]),
    document([(5, 5, ['*....', '.##..', '..#..', '..##*', '....*'])]),
    document([(7, 7, ['.*.....', '.#.#.#.', '.#.#.#.', '.#.#.#.', '.#.#.#.', '.#.#.#.', '.....*.'])]),
])
suite.add_many("10_format", [
    "\n\n" + SAMPLE.replace("\n", "\n\n"),
    SAMPLE.replace("\n", "\r\n"),
    SAMPLE.replace("9 7", "9\t7").replace("5 5", "5\t5"),
    SAMPLE.replace("2\n", "02\n", 1).replace("9 7", " 9  7 "),
    SAMPLE + "  \n",
])
suite.add_many("11_state", [
    document([(3, 3, ['*..', '...', '..*']), (3, 3, ['*..', '...', '..*'])]),
    document([(3, 3, ['*..', '...', '..*']), (4, 3, ['*...', '....', '...*'])]),
    document([(4, 3, ['*...', '....', '...*']), (3, 3, ['*..', '...', '..*']),
              (3, 3, ['*..', '...', '..*'])]),
])
suite.add_many("12_numeric", [
    document([(100, 100, ['*' * 100] * 100)]),
    document([(100, 100, ['*' * 99 + '.'] * 100)]),
    document([(100, 100, ['.' + '*' * 99] * 100)]),
])
suite.add("13_long_run", "twenty_max_cases", document([(100, 100, ['.' * 100] * 100)] * 20))
EXTREME_CASES = [(100, 100, make_grid(random.Random(31000 + index), 100, 100,
                                     (index % 5) * 0.08, (index % 7) * 0.1))
                 for index in range(20)]
suite.add("14_extreme", "combined_maxima", document(EXTREME_CASES))
suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "crlf_no_final_newline", SAMPLE.replace("\n", "\r\n").rstrip("\r\n"), raw=True)
suite.add("15_envelope", "blank_lines", "\n\n" + SAMPLE + "\n\n")


def corridor(width, height, interesting):
    cells = [['#'] * width for _ in range(height)]
    row = 0
    column = 0
    cells[0][0] = '.'
    while row != height - 1 or column != width - 1:
        if row == height - 1:
            column += 1
        elif column == width - 1:
            row += 1
        elif (row + column) % 4 < 2:
            column += 1
        else:
            row += 1
        cells[row][column] = '*'
    if not interesting:
        for row in range(height):
            for column in range(width):
                if cells[row][column] == '*':
                    cells[row][column] = '.'
    return [''.join(line) for line in cells]


suite.add("16_recursion", "single_corridor", document([(100, 100, corridor(100, 100, True))]))
for width, height, rows in find_traps():
    suite.add("20_heuristic_trap", f"greedy_fails_{width}x{height}", document([(width, height, rows)]))
suite.random_cases(lambda rng, count: document([random_case(rng) for _ in range(count)]),
                   seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for width, height in ((2, 2), (2, 3)):
        for cells in itertools.product(".*#", repeat=width * height):
            rows = ["".join(cells[row * width:(row + 1) * width]) for row in range(height)]
            if rows[0][0] == '#' or rows[height - 1][width - 1] == '#':
                continue
            if not has_path(width, height, rows):
                continue
            cases.append((width, height, rows))
    for start in range(0, len(cases), 20):
        yield f"g{start:03d}", document(cases[start:start + 20])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "twenty_all_star_cases", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.skip("17_memory", "the whole state is a 100 by 100 grid and two integer layers, far under 1536 MB")
suite.skip("18_precision", "every value is an exact integer count with no rounding or floating point")
suite.skip("19_collision", "the state is a dense integer table addressed by row indices, with no hashing")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
