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

CODE = "ADV04F1"
BOARD_CELLS = 70
CHIP_COUNT = 4
START_STATE = (0, 1, 2, 3)
UNREACHED = 10 ** 9
SAMPLE = "2\n1 2 3 4\n1 3 4 6\n"
FAR_STATES = [
    (6, 7, 62, 63), (6, 7, 63, 64), (6, 7, 64, 65), (6, 7, 65, 66),
    (6, 7, 66, 67), (6, 7, 67, 69), (7, 8, 62, 63), (7, 8, 67, 69),
    (8, 9, 65, 67), (1, 3, 67, 68),
]

neighbor_cache = {}
answer_cache = {}
start_distance = {START_STATE: 0}
start_frontier = [START_STATE]
start_depth = 0


def neighbors(state):
    cached = neighbor_cache.get(state)
    if cached is not None:
        return cached
    result = []
    for chip_index in range(CHIP_COUNT):
        own_cell = state[chip_index]
        for step in (-1, 1):
            moved_cell = own_cell + step
            if 0 <= moved_cell < BOARD_CELLS and moved_cell not in state:
                shifted = list(state)
                shifted[chip_index] = moved_cell
                result.append(tuple(sorted(shifted)))
        for mirror_index in range(CHIP_COUNT):
            if mirror_index == chip_index:
                continue
            mirrored_cell = 2 * state[mirror_index] - own_cell
            if 0 <= mirrored_cell < BOARD_CELLS and mirrored_cell not in state:
                shifted = list(state)
                shifted[chip_index] = mirrored_cell
                result.append(tuple(sorted(shifted)))
    neighbor_cache[state] = result
    return result


def solve_state(target):
    global start_frontier, start_depth
    if target in start_distance:
        return start_distance[target]
    cached_answer = answer_cache.get(target)
    if cached_answer is not None:
        return cached_answer
    target_distance = {target: 0}
    target_frontier = [target]
    target_depth = 0
    best = UNREACHED
    while target_frontier:
        if start_depth + target_depth >= best:
            break
        if len(start_frontier) <= len(target_frontier):
            next_frontier = []
            for state in start_frontier:
                known = start_distance[state]
                for reached in neighbors(state):
                    if reached in target_distance:
                        candidate = known + 1 + target_distance[reached]
                        if candidate < best:
                            best = candidate
                    if reached not in start_distance:
                        start_distance[reached] = known + 1
                        next_frontier.append(reached)
            start_frontier = next_frontier
            start_depth += 1
        else:
            next_frontier = []
            for state in target_frontier:
                known = target_distance[state]
                for reached in neighbors(state):
                    if reached in start_distance:
                        candidate = known + 1 + start_distance[reached]
                        if candidate < best:
                            best = candidate
                    if reached not in target_distance:
                        target_distance[reached] = known + 1
                        next_frontier.append(reached)
            target_frontier = next_frontier
            target_depth += 1
    final_answer = best if best < UNREACHED else -1
    answer_cache[target] = final_answer
    return final_answer


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    cursor = 1
    answers = []
    for _ in range(case_count):
        cells = sorted(int(tokens[cursor + offset]) - 1 for offset in range(CHIP_COUNT))
        cursor += CHIP_COUNT
        answers.append(str(solve_state(tuple(cells))))
    return "\n".join(answers) + "\n"


def block(queries):
    assert all(0 <= cells[0] < cells[1] < cells[2] < cells[3] < BOARD_CELLS
               for cells in queries)
    lines = [str(len(queries))]
    for cells in queries:
        lines.append(" ".join(str(cell + 1) for cell in cells))
    return "\n".join(lines) + "\n"


def random_block(rng, count):
    mode = rng.randrange(3)
    queries = []
    for _ in range(count):
        if mode == 0:
            cells = rng.sample(range(BOARD_CELLS), CHIP_COUNT)
        elif mode == 1:
            cells = rng.sample(range(8), CHIP_COUNT)
        else:
            lowest = rng.randint(0, BOARD_CELLS - 5)
            cells = rng.sample(range(lowest, lowest + 5), CHIP_COUNT)
        queries.append(tuple(sorted(cells)))
    return block(queries)


def exhaustive_blocks():
    combinations = [tuple(cell + 1 for cell in combo)
                    for combo in itertools.combinations(range(8), CHIP_COUNT)]
    for start in range(0, len(combinations), 14):
        yield f"e{start:03d}", block(combinations[start:start + 14])


assert oracle(SAMPLE) == "0\n1\n"
assert oracle("5\n1 6 7 8\n26 45 46 69\n4 6 7 8\n1 2 3 69\n1 6 54 70\n") == "4\n10\n4\n12\n9\n"
assert all(solve_state(state) == 18 for state in FAR_STATES)

suite = Suite(CODE, oracle, ROOT, level=2,
              max_input_bytes=120000, max_output_bytes=30000)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    block([(0, 1, 2, 3)]),
    block([(0, 1, 2, 4)]),
    block([(66, 67, 68, 69)]),
    block([(65, 66, 67, 69)]),
])

suite.add_many("03_boundary", [
    block([(0, 1, 2, 3), (66, 67, 68, 69)]),
    block([(0, 1, 2, 69), (0, 67, 68, 69)]),
    block([(0, 1, 68, 69), (0, 1, 2, 68)]),
    block([(1, 2, 3, 69), (0, 1, 2, 3), (66, 67, 68, 69)]),
])

suite.add_many("04_structured", [
    block([(index, index + 1, index + 2, index + 3) for index in range(67)]),
    block([(index, index + 10, index + 20, index + 30) for index in range(0, 40, 2)]),
    block([(5, 6, 7, 8)] * 64),
    block([(0, 1, 2, 3)] * 3 + [(66, 67, 68, 69)] * 3),
    block([(0, 23, 46, 69), (1, 24, 47, 69)]),
])

suite.add_many("05_adversarial", [
    block(FAR_STATES),
    block(FAR_STATES * 100),
    block([(0, 1, 2, 3), (66, 67, 68, 69)] * 500),
    block([(0, 1, 68, 69)] * 1000),
])

suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)

wide_rng = random.Random(20261222)
wide_queries = [tuple(sorted(wide_rng.sample(range(10, BOARD_CELLS), CHIP_COUNT)))
                for _ in range(10000)]
suite.add("08_max_input", "wide", block(wide_queries))
suite.add("09_max_output", "far_repeat", block([FAR_STATES[0]] * 10000))

suite.add_many("10_format", [
    "1\n\n1 2 3 4\n",
    "2\n1 2 3 4\n\n67 68 69 70\n",
    "1\n  1   2   3   4  \n",
    "3\n1 2 3 4\n1 2 3 4\n1 2 3 4\n",
    "1\r\n1 2 3 4\r\n",
])

suite.add_many("11_state", [
    block([(0, 1, 2, 3)] * 5000),
    block([(0, 1, 2, 3), (66, 67, 68, 69)] * 2500),
    block([(index % 60, index % 60 + 3, index % 60 + 6, index % 60 + 9)
           for index in range(5000)]),
])

suite.add_many("12_numeric", [
    block([(66, 67, 68, 69)] * 1000),
    block([(0, 1, 2, 69)] * 1000),
    block(FAR_STATES[:5] * 100),
])

suite.add("13_long_run", "far_cycle",
          block([FAR_STATES[index % len(FAR_STATES)] for index in range(10000)]))
suite.add("14_extreme", "combined",
          block([(66, 67, 68, 69) if index % 2 == 0 else FAR_STATES[index % len(FAR_STATES)]
                 for index in range(10000)]))

suite.add("15_envelope", "no_final_newline", "1\n1 2 3 4", raw=True)
suite.add("15_envelope", "tabs", "1\n1\t2\t3\t4\n", raw=True)
suite.add("15_envelope", "leading_zeros", "1\n0001 0002 0003 0004\n", raw=True)
suite.add("15_envelope", "crlf", "2\r\n1 2 3 4\r\n67 68 69 70\r\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "1\n1 2 3 4   \n", raw=True)
suite.add("15_envelope", "blank_separators", "1\n\n\n1 2 3 4\n", raw=True)

memory_rng = random.Random(777)
memory_queries = [tuple(sorted(memory_rng.sample(range(BOARD_CELLS), CHIP_COUNT)))
                  for _ in range(10000)]
suite.add("17_memory", "max_block", block(memory_queries))

suite.skip("16_recursion",
           "The search is an iterative queue walk over board states; the statement allows no recursive structure.")
suite.skip("18_precision",
           "Every value is an integer cell number and every answer is an integer move count; the statement has no floating-point arithmetic.")
suite.skip("19_collision",
           "The solution indexes a direct 70^4 array by the sorted cell tuple, so there is no hash container whose keys could collide.")
suite.skip("20_heuristic_trap",
           "Breadth-first search over every reachable state is exact; the algorithm makes no greedy or approximate choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
