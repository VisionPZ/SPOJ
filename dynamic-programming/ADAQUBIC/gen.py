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

COORDINATES = [(x, y, z) for x in range(3) for y in range(3) for z in range(3)]
INDEX = {point: number for number, point in enumerate(COORDINATES)}
RAW_LINES = set()
for axis in range(3):
    for first in range(3):
        for second in range(3):
            points = []
            for step in range(3):
                point = [0, 0, 0]
                point[axis] = step
                others = [value for value in range(3) if value != axis]
                point[others[0]] = first
                point[others[1]] = second
                points.append(tuple(point))
            RAW_LINES.add(tuple(sorted(points)))
for fixed_axis in range(3):
    others = [value for value in range(3) if value != fixed_axis]
    for level in range(3):
        forward = []
        backward = []
        for step in range(3):
            forward_point = [0, 0, 0]
            forward_point[fixed_axis] = level
            forward_point[others[0]] = step
            forward_point[others[1]] = step
            forward.append(tuple(forward_point))
            backward_point = [0, 0, 0]
            backward_point[fixed_axis] = level
            backward_point[others[0]] = step
            backward_point[others[1]] = 2 - step
            backward.append(tuple(backward_point))
        RAW_LINES.add(tuple(sorted(forward)))
        RAW_LINES.add(tuple(sorted(backward)))
RAW_LINES.add(tuple(sorted([(0, 0, 0), (1, 1, 1), (2, 2, 2)])))
RAW_LINES.add(tuple(sorted([(0, 0, 2), (1, 1, 1), (2, 2, 0)])))
RAW_LINES.add(tuple(sorted([(0, 2, 0), (1, 1, 1), (2, 0, 2)])))
RAW_LINES.add(tuple(sorted([(2, 0, 0), (1, 1, 1), (0, 2, 2)])))
LINE_INDICES = tuple(sorted(tuple(INDEX[point] for point in line) for line in RAW_LINES))
LINES_THROUGH = [[line for line in LINE_INDICES if index in line] for index in range(27)]


def has_line(state, mark, index=None):
    lines = LINES_THROUGH[index] if index is not None else LINE_INDICES
    return any(all(state[position] == mark for position in line) for line in lines)


def winning_cells(state, mark):
    cells = set()
    for line in LINE_INDICES:
        values = [state[position] for position in line]
        if values.count(mark) == 2 and values.count('.') == 1:
            for position in line:
                if state[position] == '.':
                    cells.add(position)
    return cells


@lru_cache(maxsize=None)
def solve_state(state, circle_turn, alpha, beta):
    if all(mark != '.' for mark in state):
        return 0
    mark = 'o' if circle_turn else 'x'
    rival = 'x' if circle_turn else 'o'
    wins = winning_cells(state, mark)
    if wins:
        return 1
    threats = winning_cells(state, rival)
    if len(threats) >= 2:
        return -1
    if threats:
        moves = list(threats)
    else:
        empty = [position for position, value in enumerate(state) if value == '.']
        ranked = []
        for position in empty:
            support = 0
            for line in LINES_THROUGH[position]:
                support += sum(state[cell] == mark for cell in line)
            ranked.append((support, position))
        ranked.sort(reverse=True)
        moves = [position for _, position in ranked]
    best = -2
    for position in moves:
        placed = list(state)
        placed[position] = mark
        score = -solve_state(tuple(placed), not circle_turn, -beta, -alpha)
        if score > best:
            best = score
        if best > alpha:
            alpha = best
        if alpha >= beta:
            break
    return best


def winner_of_board(board):
    cross_count = sum(value == 'x' for value in board.values())
    circle_count = sum(value == 'o' for value in board.values())
    cross_to_move = cross_count == circle_count
    start = tuple(board[point] for point in COORDINATES)
    result = solve_state(start, not cross_to_move, -1, 1)
    if result == 0:
        return "Ada"
    if result == 1:
        return "Vinit" if not cross_to_move else "Ada"
    return "Ada" if not cross_to_move else "Vinit"


def oracle(text):
    marks = [char for char in text if char == 'x' or char == 'o' or char == '.']
    board_count = len(marks) // 27
    boards = []
    for board_number in range(board_count):
        start = board_number * 27
        state = marks[start:start + 27]
        boards.append({point: state[number] for number, point in enumerate(COORDINATES)})
    return "\n".join(winner_of_board(board) for board in boards) + "\n"


def board_from_rows(rows):
    board = {}
    for layer in range(3):
        for row in range(3):
            for column in range(3):
                board[(layer, row, column)] = rows[layer * 3 + row][column]
    return board


def rows_from_board(board):
    rows = []
    for layer in range(3):
        for row in range(3):
            rows.append("".join(board[(layer, row, column)] for column in range(3)))
    return rows


SAMPLE_ROWS = [
    ["..o", "o.x", "xox", "x.x", "...", "x.o", "...", "o.o", ".x."],
    [".x.", "...", "..o", "o.x", "x..", "..o", "..x", "...", "..."],
    ["o..", "...", "o.x", ".x.", "...", ".x.", "o.o", ".xx", "oox"],
    ["..x", "..x", ".o.", "..x", "..x", "xo.", "o..", "..o", "..."],
    ["...", "..x", "..x", ".o.", "..x", "o..", "...", "...", "x.o"],
    ["...", "..x", "..o", "...", "...", "xo.", "ox.", "...", ".ox"],
    ["o..", "x..", "...", "oxx", "..o", ".ox", "..o", ".x.", ".x."],
]
SAMPLE = str(len(SAMPLE_ROWS)) + "\n\n" + "\n\n".join("\n".join(rows) for rows in SAMPLE_ROWS) + "\n"
SAMPLE_OUT = "Vinit\nVinit\nAda\nVinit\nAda\nVinit\nVinit\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert winner_of_board(board_from_rows(["xox", "x.o", "oox", "o.o", "x.x", "xxo", "x.o", "oxo", "ox."])) == "Ada"
assert len(LINE_INDICES) == 49
assert winner_of_board(board_from_rows(["..."] * 9)) is not None

MIRRORS = []
for axis_swap in ((0, 1, 2), (1, 0, 2), (2, 1, 0), (0, 2, 1)):
    for flip in (False, True):
        mapping = []
        for layer in range(3):
            for row in range(3):
                for column in range(3):
                    point = (layer, row, column)
                    turned = (point[axis_swap[0]], point[axis_swap[1]], point[axis_swap[2]])
                    if flip:
                        turned = (2 - turned[0], turned[1], 2 - turned[2])
                    mapping.append(INDEX[turned])
        MIRRORS.append(tuple(mapping))


def transform_rows(rows, mapping):
    flat = []
    for layer in range(3):
        for row in range(3):
            for column in range(3):
                flat.append(rows[layer * 3 + row][column])
    state = [flat[mapping[number]] for number in range(27)]
    output = []
    for layer in range(3):
        for row in range(3):
            output.append("".join(state[(layer * 3 + row) * 3 + column] for column in range(3)))
    return output


def add_named(cls, items):
    for label, text in items:
        suite.add(cls, label, text)


def render(boards):
    blocks = ["\n".join(rows_from_board(board)) for board in boards]
    return str(len(boards)) + "\n\n" + "\n\n".join(blocks) + "\n"


def random_state(rng, target, stop_when_stuck=True):
    state = ['.'] * 27
    mark = 'x'
    moves = 0
    while moves < target:
        empty = [number for number, value in enumerate(state) if value == '.']
        if not empty:
            break
        rng.shuffle(empty)
        placed = False
        for number in empty:
            state[number] = mark
            if not has_line(state, mark, number):
                placed = True
                break
            state[number] = '.'
        if not placed:
            break
        moves += 1
        mark = 'o' if mark == 'x' else 'x'
    return state


def board_of_state(state):
    return {point: state[number] for number, point in enumerate(COORDINATES)}


def make_board(rng, minimum, maximum=None):
    maximum = maximum if maximum is not None else minimum
    for _ in range(4000):
        target = rng.randint(minimum, maximum)
        state = random_state(rng, target)
        if state.count('x') + state.count('o') >= minimum:
            return board_of_state(state)
    raise RuntimeError("could not build a line-free board")


def random_block(rng, count):
    boards = []
    while len(boards) < count:
        boards.append(make_board(rng, 15, 25))
    return render(boards)


def exhaustive_blocks():
    boards = [board_of_state(['.'] * 27)]
    for first in range(27):
        state = ['.'] * 27
        state[first] = 'x'
        boards.append(board_of_state(state))
    for first in range(27):
        for second in range(27):
            if second == first:
                continue
            state = ['.'] * 27
            state[first] = 'x'
            state[second] = 'o'
            boards.append(board_of_state(state))
    for start in range(0, len(boards), 365):
        chunk = boards[start:start + 365]
        yield f"c{start:04d}", render(chunk)


def winning_board(rng, wanted, minimum=18):
    for _ in range(20000):
        board = make_board(rng, minimum, 25)
        if winner_of_board(board) == wanted:
            return board
    raise RuntimeError(f"could not build a {wanted} board")


suite = Suite("ADAQUBIC", oracle, ROOT, level=2,
              max_input_bytes=37000, max_output_bytes=6000,
              max_total_bytes=96 * 1024 * 1024)
suite.sample(SAMPLE)

tiny_boards = [
    board_from_rows(["...", "...", "...", "...", "...", "...", "...", "...", "..."]),
    board_from_rows(["x..", "...", "...", "...", "...", "...", "...", "...", "..."]),
    board_from_rows(["o..", "...", "...", ".x.", "...", "...", "...", "...", "..."]),
    board_from_rows(["x.o", "...", "...", "...", "x..", "...", "...", "...", "..."]),
    board_from_rows(["xox", "o.o", "x..", "...", "...", "...", "...", "...", "..."]),
]
add_named("02_tiny", [(f"b{index:02d}", render([board]))
                           for index, board in enumerate(tiny_boards)])

near_full = [make_board(random.Random(7100 + index), 24, 25) for index in range(4)]
add_named("03_boundary", [(f"b{index:02d}", render([board]))
                               for index, board in enumerate(near_full)])
suite.add("03_boundary", "single", render([make_board(random.Random(7199), 1, 1)]))
suite.add("03_boundary", "next_to_full", render([make_board(random.Random(7198), 25, 25)]))

structured = []
for mirror_index, mapping in enumerate(MIRRORS[:4]):
    source = SAMPLE_ROWS[1 + mirror_index]
    structured.append(render([board_from_rows(transform_rows(source, mapping))]))
structured.append(render([board_from_rows(transform_rows(SAMPLE_ROWS[5], MIRRORS[4]))]))
structured.append(render([board_from_rows(transform_rows(SAMPLE_ROWS[6], MIRRORS[5]))]))
add_named("04_structured", [(f"s{index:02d}", text) for index, text in enumerate(structured)])

adversarial = []
for index in range(4):
    stuck = random_state(random.Random(7200 + index), 27)
    adversarial.append(render([board_of_state(stuck)]))
adversarial.append(render([winning_board(random.Random(7299), "Vinit", 23)]))
add_named("05_adversarial", [(f"a{index:02d}", text) for index, text in enumerate(adversarial)])

suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)

max_input_boards = [make_board(random.Random(7300 + index), 16, 24) for index in range(1000)]
suite.add("08_max_input", "thousand", render(max_input_boards))

vinit_boards = [winning_board(random.Random(7400 + index), "Vinit", 19) for index in range(1000)]
suite.add("09_max_output", "thousand", render(vinit_boards))

format_cases = [
    ("no_trailing_newline", SAMPLE.rstrip("\n"), True),
    ("leading_zeros", "0007\n\n" + SAMPLE.split("\n", 2)[2].rstrip("\n") + "\n", True),
    ("tabs", "2\n\n" + "\t".join(["..o", "o.x", "xox", "x.x", "...", "x.o", "...", "o.o", ".x."]) + "\n\n\t" + "\t".join([".x.", "...", "..o", "o.x", "x..", "..o", "..x", "...", "..."]) + "\n", True),
    ("crlf", SAMPLE.replace("\n", "\r\n"), True),
    ("spare_spaces", "   2   \n\n" + "  ".join(["..o", "o.x", "xox", "x.x", "...", "x.o", "...", "o.o", ".x."]) + "\n\n" + "  ".join([".x.", "...", "..o", "o.x", "x..", "..o", "..x", "...", "..."]) + "\n", True),
    ("blank_runs", "\n\n3\n\n\n" + "\n\n".join(["\n".join(SAMPLE_ROWS[0]), "\n".join(SAMPLE_ROWS[1]), "\n".join(SAMPLE_ROWS[2])]) + "\n\n\n", True),
]
for label, text, raw in format_cases:
    suite.add("10_format", label, text, raw=raw)

repeat_boards = [board_from_rows(SAMPLE_ROWS[0])] * 200
suite.add("11_state", "repeat_same", render(repeat_boards))
suite.add("11_state", "mixed", render([board_from_rows(SAMPLE_ROWS[index % 7]) for index in range(300)]))

add_named("12_numeric", [
    ("max_marks", render([make_board(random.Random(7500), 25, 25)])),
    ("min_marks", render([board_from_rows(["x..", "...", "..o", "...", "...", "...", "...", "...", "..."])])),
])

suite.add("13_long_run", "thousand", render(
    [make_board(random.Random(7600 + index), 20, 25) for index in range(1000)]))
suite.add("14_extreme", "near_full_thousand", render(
    [make_board(random.Random(7700 + index), 23, 25) for index in range(1000)]))

suite.add("15_envelope", "no_final_newline", render([board_from_rows(SAMPLE_ROWS[3])]).rstrip("\n"), raw=True)
suite.add("15_envelope", "single_line_boards", "2\n\n" + "".join(SAMPLE_ROWS[0]) + "\n" + "".join(SAMPLE_ROWS[1]) + "\n", raw=True)
suite.add("15_envelope", "cr_only", render([board_from_rows(SAMPLE_ROWS[4])]).replace("\n", "\r"), raw=True)

suite.add("16_recursion", "deep_search", render(
    [make_board(random.Random(7800 + index), 17, 22) for index in range(300)]))
suite.add("17_memory", "table_pressure", render(
    [make_board(random.Random(7900 + index), 18, 24) for index in range(1000)]))
suite.skip("18_precision", "The game board holds only three character marks and every answer is a player name; the statement has no numeric or floating-point value.")
suite.add("19_collision", "hash_pressure", render(
    [make_board(random.Random(8000 + index), 18, 23) for index in range(1000)]))
suite.add("20_heuristic_trap", "double_threat", render([
    board_from_rows(["x.x", "o.o", "...", "...", "...", "...", "...", "...", "..."]),
    board_from_rows(["xx.", "oo.", "x..", "...", "...", "...", "...", "...", "..."]),
    board_from_rows(["x.o", "x..", ".o.", ".x.", "...", "...", "...", "...", "..."]),
]))

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
