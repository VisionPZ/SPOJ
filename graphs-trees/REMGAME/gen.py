#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while not (REPO / "skills/spoj/tools/spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills/spoj/tools"))
from spoj_hardcases import Suite

DIRECTIONS = ((1, 0), (0, 1))


def all_moves(stones):
    found = set()
    for delta_row, delta_col in DIRECTIONS:
        for start_row in range(5):
            for start_col in range(5):
                position = start_row * 5 + start_col
                if not stones >> position & 1:
                    continue
                removed = 0
                row, col = start_row, start_col
                while 0 <= row < 5 and 0 <= col < 5:
                    position = row * 5 + col
                    if not stones >> position & 1:
                        break
                    removed |= 1 << position
                    found.add(stones ^ removed)
                    row += delta_row
                    col += delta_col
    return found


BOARD_CACHE = {}


def oracle_board(stones):
    cached = BOARD_CACHE.get(stones)
    if cached is not None:
        return cached
    if stones == 0:
        BOARD_CACHE[stones] = "losing"
        return "losing"
    winning = set()
    submask = stones
    subsets = []
    while True:
        subsets.append(submask)
        if submask == 0:
            break
        submask = (submask - 1) & stones
    for mask in sorted(subsets, key=int.bit_count):
        if mask == 0:
            continue
        for next_mask in all_moves(mask):
            if next_mask and next_mask not in winning:
                winning.add(mask)
                break
    answer = "winning" if stones in winning else "losing"
    BOARD_CACHE[stones] = answer
    return answer


def oracle(text):
    tokens = [int(token) for token in text.split()]
    cursor = 0
    case_count = tokens[cursor]
    cursor += 1
    answers = []
    for _ in range(case_count):
        stones = 0
        for cell in range(25):
            if tokens[cursor + cell]:
                stones |= 1 << cell
        cursor += 25
        answers.append(oracle_board(stones))
    return "\n".join(answers) + "\n"


def board_text(boards):
    lines = [str(len(boards))]
    for cells in boards:
        for row in range(5):
            lines.append(" ".join(str(value) for value in cells[row * 5:(row + 1) * 5]))
    return "\n".join(lines) + "\n"


def mask_to_cells(stones):
    return [1 if stones >> position & 1 else 0 for position in range(25)]


def board_from_positions(positions):
    cells = [0] * 25
    for position in positions:
        cells[position] = 1
    return cells


def random_board(rng, piece_count):
    return board_from_positions(rng.sample(range(25), piece_count))


SAMPLE = ("1 \n"
          "1 0 0 0 0 \n"
          "1 1 0 0 0 \n"
          "1 1 1 0 0 \n"
          "1 1 1 1 0 \n"
          "1 1 1 1 1\n")
SAMPLE_OUT = "winning\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle_board(0) == "losing"
assert oracle_board(1) == "losing"
assert oracle_board(3) == "winning"
assert oracle_board(1 | (1 << 6)) == "winning"


def find_cheap_dense(seed, piece_count):
    rng = random.Random(seed)
    return mask_to_cells(sum(1 << position for position in rng.sample(range(25), piece_count)))


def build_winning_boards(rng, piece_count, count):
    boards = []
    seen = set()
    while len(boards) < count:
        positions = tuple(sorted(rng.sample(range(25), piece_count)))
        if positions in seen:
            continue
        seen.add(positions)
        stones = sum(1 << position for position in positions)
        if oracle_board(stones) == "winning":
            boards.append(board_from_positions(positions))
    return boards


def build_random_case(rng):
    boards = [random_board(rng, rng.randint(1, 12)) for _ in range(20)]
    return board_text(boards)


def build_exhaustive():
    positions = [0, 1, 2, 5, 6, 7]
    cases = []
    for mask in range(1 << 6):
        cells = [0] * 25
        for index, position in enumerate(positions):
            if mask >> index & 1:
                cells[position] = 1
        cases.append((f"e{mask:02d}", board_text([cells])))
    return cases


def build():
    suite = Suite("REMGAME", oracle, ROOT, level=2,
                  max_input_bytes=50000, max_output_bytes=8000)
    suite.sample(SAMPLE)

    suite.add("02_tiny", "empty_and_single", board_text([
        [0] * 25, board_from_positions([12]), board_from_positions([0])]))
    suite.add("02_tiny", "one_piece_each_corner", board_text([
        board_from_positions([0]), board_from_positions([4]),
        board_from_positions([20]), board_from_positions([24])]))

    suite.add("03_boundary", "full_rows_and_columns", board_text([
        board_from_positions([0, 1, 2, 3, 4]),
        board_from_positions([0, 5, 10, 15, 20]),
        board_from_positions([20, 21, 22, 23, 24]),
        board_from_positions([4, 9, 14, 19, 24])]))
    suite.add("03_boundary", "top_and_bottom", board_text([
        board_from_positions([0, 1, 2, 3, 4, 20, 21, 22, 23, 24])]))

    suite.add("04_structured", "checkerboard", board_text([
        board_from_positions([position for position in range(25) if (position // 5 + position % 5) % 2 == 0])]))
    suite.add("04_structured", "two_rows", board_text([
        board_from_positions(list(range(0, 5)) + list(range(5, 10)))]))
    suite.add("04_structured", "diagonal", board_text([
        board_from_positions([0, 6, 12, 18, 24])]))
    suite.add("04_structured", "l_shape", board_text([
        board_from_positions([0, 5, 10, 15, 20, 21, 22, 23, 24])]))

    suite.add("05_adversarial", "dense_nineteen", board_text([find_cheap_dense(7, 19)]))

    suite.random_cases(lambda rng, count: build_random_case(rng), seeds=32, per_seed=200)

    suite.exhaustive_cases(build_exhaustive)

    rng = random.Random(20261204)
    suite.add("08_max_input", "thousand_sparse", board_text(
        [random_board(rng, 8) for _ in range(1000)]))
    suite.add("09_max_output", "thousand_wins", board_text(
        build_winning_boards(rng, 8, 1000)))

    suite.add("10_format", "crlf_tabs", "1\r\n\r\n1\t0\t0\t0\t0\r\n"
              "1 1 0 0 0\r\n1 1 1 0 0\r\n1 1 1 1 0\r\n1 1 1 1 1\r\n")
    suite.add("10_format", "blank_separators", "\n\n2\n\n0 0 0 0 0\n0 0 0 0 0\n"
              "0 0 0 0 0\n0 0 0 0 0\n0 0 0 0 0\n\n"
              "1 0 0 0 0\n0 0 0 0 0\n0 0 0 0 0\n0 0 0 0 0\n0 0 0 0 0\n")

    suite.add("11_state", "repeated_board", board_text([
        board_from_positions([0, 1, 5, 6])] * 6))
    suite.add("11_state", "mixed_boards", board_text([
        board_from_positions([0, 1, 5, 6]),
        board_from_positions([12]),
        board_from_positions([0, 1, 5, 6]),
        board_from_positions([20, 21]),
        board_from_positions([0, 1, 5, 6])]))

    suite.add("12_numeric", "last_cell", board_text([
        board_from_positions([24]), board_from_positions([20, 24])]))
    suite.add("12_numeric", "full_middle_row", board_text([
        board_from_positions([10, 11, 12, 13, 14])]))

    suite.add("13_long_run", "thousand_medium", board_text(
        [random_board(rng, 10) for _ in range(1000)]))
    suite.add("14_extreme", "combined_maxima", board_text(
        [random_board(rng, 8) for _ in range(1000)] + [find_cheap_dense(40, 19)]))

    suite.add("15_envelope", "no_trailing_newline", "1\n1 0 0 0 0\n0 1 0 0 0\n"
              "0 0 0 0 0\n0 0 0 0 0\n0 0 0 0 0", raw=True)
    suite.add("15_envelope", "tabs_crlf", "\t1\r\n\r\n1\t1\t0\t0\t0\r\n"
              "0 0 0 0 0\r\n0 0 0 0 0\r\n0 0 0 0 0\r\n0 0 0 0 0\r\n")

    suite.skip("16_recursion", "the board holds only 25 cells, so the minimax recursion depth is at most 25")
    suite.add("17_memory", "outcome_table_touch", board_text([find_cheap_dense(24, 19)]))
    suite.skip("18_precision", "the board cells and the answers are discrete marks with no floating-point value")
    suite.skip("19_collision", "the solution indexes a bitmask array and uses no hash container or keyed lookup")
    suite.skip("20_heuristic_trap", "the demanded result is an exact minimax value, so no greedy choice exists")

    report = suite.write()
    print(f"REMGAME suite cases={report['case_count']} classes={len(report['classes'])}")


if __name__ == "__main__":
    build()
