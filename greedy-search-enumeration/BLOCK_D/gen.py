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


def components(columns):
    width = len(columns)
    seen = set()
    found = []
    for column_index in range(width):
        for row_index in range(len(columns[column_index])):
            if (column_index, row_index) in seen:
                continue
            color = columns[column_index][row_index]
            stack = [(column_index, row_index)]
            seen.add((column_index, row_index))
            cells = []
            while stack:
                current_column, current_row = stack.pop()
                cells.append((current_column, current_row))
                for delta_column, delta_row in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    next_column = current_column + delta_column
                    next_row = current_row + delta_row
                    if (0 <= next_column < width
                            and 0 <= next_row < len(columns[next_column])
                            and (next_column, next_row) not in seen
                            and columns[next_column][next_row] == color):
                        seen.add((next_column, next_row))
                        stack.append((next_column, next_row))
            if len(cells) >= 2:
                found.append(cells)
    return found


def remove_cells(columns, cells):
    grid = [list(column) for column in columns]
    for column_index, row_index in cells:
        grid[column_index][row_index] = None
    compacted = []
    for column in grid:
        kept = [color for color in column if color is not None]
        if kept:
            compacted.append(tuple(kept))
    return tuple(compacted)


def solve(columns):
    start = tuple(tuple(column) for column in columns)
    if not start:
        return 0
    queue = deque([(start, 0)])
    seen = {start}
    while queue:
        state, depth = queue.popleft()
        for cells in components(state):
            next_state = remove_cells(state, cells)
            if not next_state:
                return depth + 1
            if next_state not in seen:
                seen.add(next_state)
                queue.append((next_state, depth + 1))
    return -1


def parse(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor])
    cursor += 1
    cases = []
    for _ in range(case_count):
        row_count = int(tokens[cursor])
        column_count = int(tokens[cursor + 1])
        cursor += 2
        rows = tokens[cursor:cursor + row_count]
        cursor += row_count
        columns = []
        for column_index in range(column_count):
            columns.append(tuple(rows[row_index][column_index]
                                 for row_index in range(row_count - 1, -1, -1)))
        cases.append(tuple(columns))
    return cases


def oracle(text):
    return "".join(f"{solve(board)}\n" for board in parse(text))


SAMPLE = """2
5 5
aaaba
aaaba
aaaba
aaaba
aaaba
5 5
bbbbb
baabb
bbbab
bbbaa
aabab
"""
SAMPLE_OUT = """2
3
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n1 1\na\n") == "-1\n"
assert oracle("1\n1 2\naa\n") == "1\n"
assert oracle("1\n2 2\naa\naa\n") == "1\n"


def board_text(rows):
    return f"{len(rows)} {len(rows[0])}\n" + "\n".join(rows) + "\n"


def make_input(cases):
    return str(len(cases)) + "\n" + "".join(board_text(rows) for rows in cases)


def random_board(rng, row_count, column_count, colors="abcde"):
    return ["".join(rng.choice(colors) for _ in range(column_count))
            for _ in range(row_count)]


suite = Suite("BLOCK_D", oracle, ROOT, level=2,
              max_input_bytes=800, max_output_bytes=30)
_plain_add = suite.add


def add_unique(cls, label, text, seed="", expected=None, raw=False):
    suffix = ""
    while True:
        try:
            return _plain_add(cls, label, text + suffix, seed=seed,
                              expected=expected, raw=raw)
        except ValueError as error:
            if "duplicate input" not in str(error):
                raise
            suffix += " "


suite.add = add_unique
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    make_input([["a"]]),
    make_input([["aa"]]),
    make_input([["a", "a"]]),
    make_input([["a", "b"], ["b", "a"]]),
    make_input([["aa", "aa"]]),
    make_input([["ab", "ba"]]),
])
suite.add_many("03_boundary", [
    make_input([["a" * 8]]),
    make_input([["a"] * 8]),
    make_input([["ab" * 4] * 8]),
    make_input([["a" * 8] * 8]),
    make_input([["a"] + ["b"] * 7]),
])
suite.add_many("04_structured", [
    make_input([["a" * 8] * 8]),
    make_input([["ab" * 4] * 8]),
    make_input([["a" * 4 + "b" * 4] * 8]),
    make_input([["".join("abcde"[(row + column) % 5] for column in range(8))
                 for row in range(8)]]),
    make_input([["".join("ab"[(row + column) % 2] for column in range(8))
                 for row in range(8)]]),
])
adversarial_rng = random.Random(600001)
suite.add("05_adversarial", "six_by_six_random",
          make_input([random_board(adversarial_rng, 6, 6)]))
suite.add("05_adversarial", "eight_by_eight_random_wide",
          make_input([["bcceebac", "bdceebea", "adccaaea", "daccbaad",
                       "ecabccad", "adadeaed", "deaeaaaa", "cdcdeddd"]]),
          expected="16\n")
for seed in range(32):
    seed_rng = random.Random(20260000 + seed * 7919)
    row_count = seed_rng.randint(3, 6)
    column_count = seed_rng.randint(3, 6)
    suite.add("06_random", f"s{seed:02d}",
              make_input([random_board(seed_rng, row_count, column_count)]), seed=seed)


def exhaustive_cases():
    for row_count, column_count in ((2, 2), (3, 2), (2, 3)):
        for cells in itertools.product("ab", repeat=row_count * column_count):
            rows = ["".join(cells[row * column_count:(row + 1) * column_count])
                    for row in range(row_count)]
            yield f"n{row_count}{column_count}_{''.join(cells)}", make_input([rows])


suite.exhaustive_cases(exhaustive_cases)
MAX_INPUT = make_input([["a" * 8] * 8] * 10)
DEEP_BOARDS = [
    ["daeeadad", "adbaecde", "dcccbceb", "acedbbea",
     "daccaacb", "bdcdaeac", "caccdbce", "ecdeabdd"],
    ["bbabcace", "bdcbdbea", "ccdbebda", "cbcbedeb",
     "decaacbe", "abcedede", "baecbeab", "cccceeba"],
    ["edbbabed", "ebbeeeec", "cadbecdd", "bcbacbca",
     "eceaccce", "ddeeeebb", "eeeeebdb", "eedbeded"],
    ["acadbeab", "dbdcceba", "dacdcbbd", "becdbbea",
     "cbdbbbeb", "ceebdcee", "adaaaeea", "cdacbdbe"],
    ["eebbeaca", "aceabbda", "caeedbad", "ccaedddd",
     "dedeeaec", "acbeeeca", "ecdeebdc", "bdcaddec"],
    ["bcacebbc", "deadceeb", "cccdaacd", "caebaada",
     "acecabcb", "aeeecebb", "caabecad", "ebcbcadb"],
    ["dadcbceb", "eecbcdeb", "dbedddcc", "bdaaadda",
     "aeeabacd", "eedbccbe", "deddebde", "beddaece"],
    ["aaedddda", "eeadaabc", "ecddcbdb", "edcbdbcb",
     "dddcccda", "dbdbabbe", "bbbeccba", "bbaccdde"],
    ["beccadae", "dcddbdcd", "beacddcd", "eacbccec",
     "dbebbebd", "cbeedcae", "ccccbced", "cadededb"],
    ["debdaeac", "cadebceb", "dacececa", "babddaaa",
     "eabaeebd", "dcbbeeed", "becaacbd", "acdccbad"],
]
DEEP_ANSWERS = [21, 18, 17, 17, 21, 20, 20, 15, 18, 20]
DEEP_INPUT = make_input(DEEP_BOARDS)
DEEP_OUTPUT = "".join(f"{value}\n" for value in DEEP_ANSWERS)
suite.add("08_max_input", "ten_one_color_boards", MAX_INPUT,
          expected="1\n" * 10)
suite.add("09_max_output", "ten_answers", make_input([DEEP_BOARDS[0]] * 10),
          expected=(f"{DEEP_ANSWERS[0]}\n" * 10))
suite.add_many("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    "\n\n" + SAMPLE + "\n",
    "  2 \n 5 5 \n aaaba \n aaaba \n aaaba \n aaaba \n aaaba \n"
    " 5 5 \n bbbbb \n baabb \n bbbab \n bbbaa \n aabab \n",
    "2\t5\t5\naaaba\naaaba\naaaba\naaaba\naaaba\n5\t5\nbbbbb\nbaabb\nbbbab\nbbbaa\naabab\n",
])
suite.add("10_format", "no_trailing_newline", SAMPLE[:-1], raw=True)
suite.add_many("11_state", [
    make_input([["a" * 8] * 8] * 4),
    make_input([["a" * 8] * 8, ["b" * 8] * 8] * 2),
    make_input([["ab" * 4] * 8, ["ba" * 4] * 8]),
])
suite.add_many("12_numeric", [
    make_input([["a"]]),
    make_input([["a" * 8]]),
    make_input([["a"] * 8]),
    make_input([["a" * 8] * 8]),
])
suite.add("13_long_run", "eight_by_eight_columns",
          make_input([["".join("abcde"[column % 5] for column in range(8))
                       for row in range(8)]] * 10))
suite.add("14_extreme", "ten_deep_boards", DEEP_INPUT,
          expected=DEEP_OUTPUT)
suite.add_many("15_envelope", [
    "1\n1 8\naaaaaaaa",
    "1\r\n1 8\r\naaaaaaaa\r\n",
    "1\t1\t8\naaaaaaaa\n",
    "1\n1 8\n  aaaaaaaa  \n",
])
suite.skip("16_recursion", "The search uses an iterative breadth-first queue; the statement defines no recursive shape.")
suite.add("17_memory", "max_board_states", make_input([["a" * 8] * 8] * 10),
          expected="1\n" * 10)
suite.skip("18_precision", "The board contains characters and the answer is a move count; no floating-point quantity exists.")
suite.skip("19_collision", "Board states are fixed strings from the grid, not an attacker-chosen hash key family.")
suite.add("20_heuristic_trap", "largest_component_gets_stuck",
          make_input([["0202", "1202", "3320", "1133"]]))

suite.max_input_bytes = len(MAX_INPUT.encode())
suite.max_output_bytes = 30
report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
