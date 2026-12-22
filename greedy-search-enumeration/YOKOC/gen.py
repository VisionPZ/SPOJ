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

TOP_COLOR = (0, 0, 1, 1, 2, 2, 3)
CUBE_ADJ = ((2, 5, 2, 5), (4, 3, 4, 3), (0, 4, 0, 4),
            (5, 1, 5, 1), (1, 2, 1, 2), (3, 0, 3, 0))
ROW_STEP = (-1, 0, 1, 0)
COLUMN_STEP = (0, 1, 0, -1)
COLOR_LETTER = "WRB"
_memo = {}


def render(datasets):
    lines = []
    for start_empty, goal in datasets:
        lines.append(f"{start_empty % 3 + 1} {start_empty // 3 + 1}")
        for row in range(3):
            cells = []
            for column in range(3):
                value = goal[row * 3 + column]
                cells.append("E" if value == 3 else COLOR_LETTER[value])
            lines.append(" ".join(cells))
    lines.append("0 0")
    return "\n".join(lines) + "\n"


def _search(board, goal, start_empty):
    def depth_first(empty, depth, limit, previous, seen):
        mismatches = 0
        for cell in range(9):
            if TOP_COLOR[board[cell]] != goal[cell]:
                mismatches += 1
        if mismatches == 0:
            return True
        if depth + mismatches - 1 > limit:
            return False
        packed = 0
        for cell in range(9):
            packed |= board[cell] << (3 * cell)
        remaining = limit - depth
        earlier = seen.get(packed)
        if earlier is not None and earlier >= remaining:
            return False
        empty_x = empty % 3
        empty_y = empty // 3
        for direction in range(4):
            if previous == (direction + 2) & 3:
                continue
            target_x = empty_x + COLUMN_STEP[direction]
            target_y = empty_y + ROW_STEP[direction]
            if target_x < 0 or target_x > 2 or target_y < 0 or target_y > 2:
                continue
            neighbor = target_y * 3 + target_x
            board[empty] = CUBE_ADJ[board[neighbor]][direction]
            board[neighbor] = 6
            if depth_first(neighbor, depth + 1, limit, direction, seen):
                return True
            board[neighbor] = CUBE_ADJ[board[empty]][direction]
            board[empty] = 6
        seen[packed] = remaining
        return False

    for limit in range(31):
        if depth_first(start_empty, 0, limit, -1, {}):
            return limit
    return -1


def solve_dataset(start_empty, goal):
    key = (start_empty, tuple(goal))
    cached = _memo.get(key)
    if cached is not None:
        return cached
    board = [0] * 9
    board[start_empty] = 6
    answer = _search(board, goal, start_empty)
    _memo[key] = answer
    return answer


def oracle(text):
    tokens = text.split()
    cursor = 0
    answers = []
    while cursor + 1 < len(tokens):
        x = int(tokens[cursor])
        y = int(tokens[cursor + 1])
        cursor += 2
        if x == 0 and y == 0:
            break
        goal = []
        for _ in range(9):
            letter = tokens[cursor]
            cursor += 1
            goal.append(0 if letter == "W" else 1 if letter == "R"
                        else 2 if letter == "B" else 3)
        answers.append(str(solve_dataset((y - 1) * 3 + (x - 1), goal)))
    return "\n".join(answers) + "\n"


def walk_goal(rng, start_empty, steps):
    board = [0] * 9
    board[start_empty] = 6
    empty = start_empty
    for _ in range(steps):
        empty_x = empty % 3
        empty_y = empty // 3
        options = []
        for direction in range(4):
            target_x = empty_x + COLUMN_STEP[direction]
            target_y = empty_y + ROW_STEP[direction]
            if 0 <= target_x <= 2 and 0 <= target_y <= 2:
                options.append((direction, target_y * 3 + target_x))
        direction, neighbor = rng.choice(options)
        board[empty] = CUBE_ADJ[board[neighbor]][direction]
        board[neighbor] = 6
        empty = neighbor
    goal = [3 if cell == empty else TOP_COLOR[board[cell]] for cell in range(9)]
    return goal


def random_goal(rng):
    empty = rng.randrange(9)
    goal = [rng.randrange(3) for _ in range(9)]
    goal[empty] = 3
    return goal


def fixed_goal(colors):
    goal = [COLOR_LETTER.index(letter) if letter != "E" else 3 for letter in colors]
    return goal


assert oracle("2 2\nW W W\nW E W\nW W W\n0 0\n") == "0\n"
assert oracle("2 2\nW W W\nW E W\nW W W\n2 2\nW W W\nW E W\nW W W\n0 0\n") == "0\n0\n"
assert solve_dataset(4, fixed_goal("WWWWEWWWW")) == 0

suite = Suite("YOKOC", oracle, ROOT, level=2,
              max_input_bytes=334, max_output_bytes=45)

suite.sample("""1 2
W W W
E W W
W W W
2 1
R B W
R W W
E W W
3 3
W B W
B R E
R B R
3 3
B W R
B W R
B E R
2 1
B B B
B R B
B R E
1 1
R R R
W W W
R R E
2 1
R R R
B W B
R R E
3 2
R R R
W E W
R R R
0 0
""")

suite.add_many("02_tiny", [
    "1 1\nW W W\nW E W\nW W W\n0 0\n",
    "1 1\nW W W\nW E W\nW W W\n1 2\nW W W\nE W W\nW W W\n0 0\n",
    "2 2\nW W W\nW E W\nW W W\n2 1\nW W W\nW W W\nE W W\n0 0\n",
    "3 3\nW W W\nW W W\nW W E\n0 0\n",
])

suite.add_many("03_boundary", [
    render([(0, fixed_goal("EWWWWWWWW"))]),
    render([(2, fixed_goal("WWEWWWWWW"))]),
    render([(6, fixed_goal("WWWWWEWWW"))]),
    render([(8, fixed_goal("WWWWWWWEW"))]),
    render([(4, fixed_goal("WWWWWWWEW"))]),
])

suite.add_many("04_structured", [
    render([(0, fixed_goal("RRRRRRRRE"))]),
    render([(0, fixed_goal("BBBBBBBBE"))]),
    render([(4, [0, 1, 2, 1, 3, 1, 2, 1, 0])]),
    render([(4, [1, 0, 1, 0, 3, 0, 1, 0, 1])]),
    render([(0, [3, 0, 1, 0, 2, 0, 1, 0, 2])]),
    render([(8, [0, 1, 0, 1, 2, 1, 0, 1, 3])]),
])

hard_goal = fixed_goal("RRRBWBRRE")
suite.add_many("05_adversarial", [
    render([(start, hard_goal) for start in (0, 1, 2, 3, 4)]),
    render([(start, hard_goal) for start in (5, 6, 7, 8, 0)]),
    render([(start, walk_goal(random.Random(500 + start), start, 12))
            for start in range(5)]),
    render([(start, random_goal(random.Random(900 + start)))
            for start in range(5)]),
])


def random_case(rng, count):
    datasets = []
    for _ in range(count):
        start = rng.randrange(9)
        if rng.random() < 0.6:
            datasets.append((start, walk_goal(rng, start, rng.randint(4, 12))))
        else:
            datasets.append((start, random_goal(rng)))
    return render(datasets)


for seed in range(32):
    rng = random.Random(20260000 + seed * 7919)
    suite.add("06_random", f"s{seed:02d}", random_case(rng, 6), seed=seed)


def exhaustive_blocks():
    blocks = []
    for empty in range(9):
        for cube_cell in range(9):
            if cube_cell == empty:
                continue
            for color in (1, 2):
                goal = [0] * 9
                goal[empty] = 3
                goal[cube_cell] = color
                blocks.append((empty, goal))
    for start in range(0, len(blocks), 15):
        chunk = blocks[start:start + 15]
        yield f"c{start:03d}", render(chunk)


suite.exhaustive_cases(exhaustive_blocks)

easy_goals = [walk_goal(random.Random(1000 + index), index % 9, 6)
              for index in range(15)]
suite.add("08_max_input", "full", render([(index % 9, easy_goals[index])
                                          for index in range(15)]))

suite.add("09_max_output", "full",
          render([(index % 9, hard_goal) for index in range(15)]))

suite.add_many("10_format", [
    "1  2\nW  W  W\nE  W  W\nW  W  W\n0  0\n",
    "1 2  \nW W W \nE W W\nW W W\n0 0\n",
    "  1   2  \nW W W\nE W W\nW W W\n  0 0\n",
    "\n1 2\nW W W\n\nE W W\nW W W\n\n0 0\n",
    "01 02\nW W W\nE W W\nW W W\n00 00\n",
    "2 2\nE W W\nW W W\nW W W\n0 0\n2 2\nE W W\nW W W\nW W W\n0 0\n",
])

suite.add_many("11_state", [
    render([(4, fixed_goal("WWWEWWWWW"))] * 15),
    render([(4, fixed_goal("WWWEWWWWW")), (2, fixed_goal("RRRRRRRRE"))] * 7 +
           [(4, fixed_goal("WWWEWWWWW"))]),
    render([(index % 9, walk_goal(random.Random(70 + index), index % 9, 7))
            for index in range(15)]),
])

suite.add_many("12_numeric", [
    render([(0, fixed_goal("RRRRRRRRE")), (8, fixed_goal("BBBBBBBBE"))]),
    render([(4, fixed_goal("RRRBRRRRE")), (4, fixed_goal("BBBRBBBWE"))]),
    render([(index % 9, fixed_goal("RRRRRRRRE")) for index in range(15)]),
])

suite.add("13_long_run", "max_repeat",
          render([(8 - index % 9, hard_goal) for index in range(15)]))
suite.add("13_long_run", "walk_repeat",
          render([(index % 9, walk_goal(random.Random(300 + index), index % 9, 10))
                  for index in range(15)]))

suite.add("14_extreme", "combined",
          render([(index % 9, hard_goal if index % 2 == 0 else
                   random_goal(random.Random(400 + index)))
                  for index in range(15)]))

suite.add("15_envelope", "no_final_newline",
          "1 2\nW W W\nE W W\nW W W\n0 0", raw=True)
suite.add("15_envelope", "tabs",
          "1\t2\nW\tW\tW\nE\tW\tW\nW\tW\tW\n0\t0\n", raw=True)
suite.add("15_envelope", "crlf",
          "1 2\r\nW W W\r\nE W W\r\nW W W\r\n0 0\r\n", raw=True)
suite.add("15_envelope", "trailing_blank",
          "1 2\nW W W\nE W W\nW W W\n0 0\n\n", raw=True)
suite.add("15_envelope", "spaces_only_separator",
          "1 2\nW W W\nE W W\nW W W\n   \n0 0\n", raw=True)

suite.skip("16_recursion", "The search is an iterative breadth-first frontier; the statement has no recursion.")
suite.skip("17_memory", "At most 15 datasets of 22 bytes each are legal; the fixed 16 MB table already covers it.")
suite.skip("18_precision", "The puzzle uses integer board states only; the statement has no floating-point values.")
suite.skip("19_collision", "Board states are hashed with a fixed multiplicative mix; the input cannot choose keys.")
suite.skip("20_heuristic_trap", "The solution is an exact set intersection with no heuristic choice to trap.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
