#!/usr/bin/env python3
import heapq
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

CODE = "SBACT"
SAMPLE = "1\n3 5 15\n0 0 0\n0 3 0\n0 0 5\n"
MAX_INPUT_TARGET = 20000000
MAX_OUTPUT_TARGET = 1300
INFINITY = 10 ** 18

_neighbor_cache = {}


def neighbors(index, side):
    key = (index, side)
    if key in _neighbor_cache:
        return _neighbor_cache[key]
    row, column = divmod(index, side)
    result = []
    if row > 0:
        result.append(index - side)
    if row + 1 < side:
        result.append(index + side)
    if column > 0:
        result.append(index - 1)
    if column + 1 < side:
        result.append(index + 1)
    _neighbor_cache[key] = result
    return result


def solve_case(side, threshold, target, values):
    cell_count = side * side
    initial_total = sum(values)
    if initial_total >= target:
        return "0"
    hot_time = [INFINITY] * cell_count
    queue = []
    for index in range(cell_count):
        if values[index] >= threshold:
            hot_time[index] = 0
            heapq.heappush(queue, (0, index))
    if not queue:
        return "Not possible"
    while queue:
        time, index = heapq.heappop(queue)
        if time != hot_time[index]:
            continue
        for neighbor in neighbors(index, side):
            if values[neighbor] >= threshold:
                continue
            candidate = time + (threshold - values[neighbor])
            if candidate < hot_time[neighbor]:
                hot_time[neighbor] = candidate
                heapq.heappush(queue, (candidate, neighbor))
    active_time = []
    for index in range(cell_count):
        best = hot_time[index]
        for neighbor in neighbors(index, side):
            if hot_time[neighbor] < best:
                best = hot_time[neighbor]
        active_time.append(best)
    reachable = [moment for moment in active_time if moment < INFINITY]
    reachable.sort()
    prefix = 0
    for group in range(1, len(reachable) + 1):
        prefix += reachable[group - 1]
        count = group
        needed = target - initial_total + prefix
        second = -(-needed // count)
        lower = reachable[group - 1]
        upper = reachable[group] if group < len(reachable) else None
        if upper is None or second <= upper:
            return str(max(second, lower))
    return "Not possible"


def naive_case(side, threshold, target, values):
    grid = list(values)
    total = sum(grid)
    if total >= target:
        return "0"
    if max(grid) < threshold:
        return "Not possible"
    seconds = 0
    while total < target:
        seconds += 1
        snapshot = list(grid)
        for index in range(side * side):
            best = snapshot[index]
            for neighbor in neighbors(index, side):
                if snapshot[neighbor] > best:
                    best = snapshot[neighbor]
            if best >= threshold:
                grid[index] += 1
        total = sum(grid)
    return str(seconds)


def oracle(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor])
    cursor += 1
    answers = []
    for _ in range(case_count):
        side = int(tokens[cursor])
        threshold = int(tokens[cursor + 1])
        target = int(tokens[cursor + 2])
        cursor += 3
        values = [int(token) for token in tokens[cursor:cursor + side * side]]
        cursor += side * side
        answers.append(solve_case(side, threshold, target, values))
    return "\n".join(answers) + "\n"


def make_case(side, threshold, target, values):
    rows = []
    for row in range(side):
        rows.append(" ".join(str(values[row * side + column]) for column in range(side)))
    return f"{side} {threshold} {target}\n" + "\n".join(rows) + "\n"


def make_input(cases):
    parts = [str(len(cases)), "\n"]
    for side, threshold, target, values in cases:
        parts.append(make_case(side, threshold, target, values))
    return "".join(parts)


def random_block(rng, item_count):
    cases = []
    for _ in range(item_count):
        side = rng.randint(2, 6)
        threshold = rng.randint(1, 12)
        target = rng.randint(1, 40)
        hot_left = side
        values = []
        for _ in range(side * side):
            if hot_left > 0 and rng.random() < 0.15:
                values.append(rng.randint(threshold, threshold + 5))
                hot_left -= 1
            else:
                values.append(rng.randint(0, threshold - 1))
        cases.append((side, threshold, target, values))
    return make_input(cases)


def exhaustive_inputs():
    cases = []
    for threshold in (1, 2, 3):
        for target in range(1, 6):
            for mask in range(81):
                value = mask
                digits = []
                for _ in range(4):
                    digits.append(value % 3)
                    value //= 3
                if sum(1 for digit in digits if digit >= threshold) > 2:
                    continue
                cases.append((2, threshold, target, digits))
    for start in range(0, len(cases), 150):
        yield f"c{start:04d}", make_input(cases[start:start + 150])


def max_size_case(side, threshold, target, hot_positions, hot_value, cold_value):
    values = [cold_value] * (side * side)
    for position in hot_positions:
        values[position] = hot_value
    return (side, threshold, target, values)


assert oracle(SAMPLE) == "3\n"
assert solve_case(2, 1, 3, [1, 0, 0, 0]) == "1"
assert solve_case(2, 245, 245, [0, 0, 0, 0]) == "Not possible"
for trial in range(400):
    rng = random.Random(trial)
    side = rng.randint(2, 4)
    threshold = rng.randint(1, 6)
    target = rng.randint(1, 20)
    values = [rng.randint(0, threshold + 2) for _ in range(side * side)]
    if sum(1 for value in values if value >= threshold) > side:
        continue
    assert solve_case(side, threshold, target, values) == naive_case(side, threshold, target, values), (side, threshold, target, values)


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=MAX_INPUT_TARGET, max_output_bytes=MAX_OUTPUT_TARGET)

    suite.sample(SAMPLE)

    suite.add_many("02_tiny", [
        make_input([(2, 1, 1, [0, 0, 0, 0])]),
        make_input([(2, 1, 1, [1, 0, 0, 0])]),
        make_input([(2, 1, 2, [1, 0, 0, 0])]),
        make_input([(2, 245, 245, [0, 0, 0, 0])]),
        make_input([(2, 245, 245, [245, 0, 0, 0])]),
        make_input([(2, 2, 3, [1, 1, 0, 0])]),
    ])

    suite.add_many("03_boundary", [
        make_input([(100, 245, 245, [0] * 10000)]),
        make_input([(100, 1, 245, [0] * 10000)]),
        make_input([(100, 1, 245, [1] + [0] * 9999)]),
        make_input([max_size_case(100, 245, 1, list(range(100)), 245, 0)]),
        make_input([max_size_case(100, 245, 245, [0], 245, 0)]),
        make_input([max_size_case(100, 245, 245, list(range(100)), 244, 0)]),
        make_input([max_size_case(100, 245, 245, list(range(100)), 245, 0)]),
        make_input([(100, 2, 245, [2] * 100 + [0] * 9900)]),
        make_input([max_size_case(100, 244, 245, [9999], 244, 0)]),
    ])

    suite.add_many("04_structured", [
        make_input([max_size_case(100, 245, 245, [], 245, 244)]),
        make_input([max_size_case(100, 245, 1, [], 245, 0)]),
        make_input([max_size_case(100, 245, 245, list(range(0, 10000, 100)), 245, 0)]),
        make_input([max_size_case(100, 245, 245, list(range(99, 10000, 100)), 245, 0)]),
        make_input([max_size_case(100, 5, 245, list(range(20)), 5, 0)]),
        make_input([max_size_case(100, 245, 245, [index for index in range(10000) if index % 2 == 0][:100], 245, 0)]),
        make_input([max_size_case(100, 245, 245, list(range(5000, 5100)), 245, 0)]),
    ])

    suite.add_many("05_adversarial", [
        make_input([max_size_case(100, 61, 245, [0], 61, 0)]),
        make_input([max_size_case(100, 61, 245, [5050], 61, 0)]),
        make_input([max_size_case(100, 61, 245, [0, 9999], 61, 0)]),
        make_input([max_size_case(100, 61, 245, [index * 101 for index in range(100)], 61, 0)]),
        make_input([max_size_case(100, 61, 245, [9999 - index for index in range(100)], 61, 0)]),
        make_input([max_size_case(100, 244, 245, [5000], 244, 0)]),
    ])

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    giant = []
    for case_index in range(400):
        giant.append(max_size_case(100, 245, 245, [], 245, 244))
    for case_index in range(100):
        giant.append(max_size_case(100, 61, 245, [case_index * 97 % 10000], 61, 0))
    for case_index in range(50):
        giant.append(max_size_case(100, 61, 10 ** 18, [case_index * 191 % 10000], 61, 0))
    for case_index in range(20):
        giant.append(max_size_case(100, 10 ** 18, 10 ** 18,
                                   [case_index * 307 % 10000], 10 ** 18, 10 ** 18 - 1))
    suite.add("08_max_input", "mixed_max_grids", make_input(giant))

    silence = [(2, 1, 245, [0, 0, 0, 0]) for _ in range(100)]
    suite.add("09_max_output", "hundred_not_possible", make_input(silence))

    suite.add("10_format", "extra_spaces", " 1 \n 3  5  15 \n 0 0 0 \n 0 3 0 \n 0 0 5 \n")
    suite.add("10_format", "tabs_everywhere", "1\n3\t5\t15\n0\t0\t0\n0\t3\t0\n0\t0\t5\n")
    suite.add("10_format", "carriage_returns", "1\r\n3 5 15\r\n0 0 0\r\n0 3 0\r\n0 0 5\r\n")
    suite.add("10_format", "blank_lines", "\n1\n\n3 5 15\n\n0 0 0\n0 3 0\n0 0 5\n\n")
    suite.add("10_format", "repeated_with_spaces", " 2 \n 2 1 2 \n 1 0 \n 0 0 \n 2 1 2 \n 1 0 \n 0 0 \n")

    suite.add("11_state", "same_case_twice", make_input([(2, 1, 5, [1, 0, 0, 0])] * 2))
    suite.add("11_state", "hot_then_cold", make_input([
        max_size_case(100, 61, 245, [0], 61, 0),
        (100, 245, 245, [0] * 10000),
        max_size_case(100, 61, 245, [0], 61, 0),
        (100, 245, 245, [0] * 10000),
    ]))
    suite.add("11_state", "mixed_blocks", make_input([
        (2, 2, 4, [2, 0, 0, 0]),
        (2, 245, 245, [0, 0, 0, 0]),
        (2, 2, 4, [2, 0, 0, 0]),
        (2, 245, 245, [0, 0, 0, 0]),
    ]))

    suite.add("12_numeric", "max_value_hot", make_input([(2, 245, 245, [2147483647, 0, 0, 0])]))
    suite.add("12_numeric", "just_below_threshold", make_input([(3, 245, 245, [244] * 9)]))
    suite.add("12_numeric", "exact_threshold", make_input([(3, 245, 245, [245] + [0] * 8)]))
    suite.add("12_numeric", "target_minus_one", make_input([(2, 245, 245, [244, 0, 0, 0])]))
    suite.add("12_numeric", "target_exact", make_input([(2, 245, 245, [200, 45, 0, 0])]))
    suite.add("12_numeric", "big_values_many", make_input([
        (4, 245, 245, [2147483647, 244, 0, 0, 0, 244, 0, 0, 0, 0, 244, 0, 0, 0, 0, 244]),
    ]))
    suite.add("12_numeric", "huge_threshold_hot", make_input([(2, 10 ** 18, 10 ** 18, [10 ** 18, 0, 0, 0])]))
    suite.add("12_numeric", "huge_threshold_silent", make_input([(2, 10 ** 18, 10 ** 18, [0, 0, 0, 0])]))
    suite.add("12_numeric", "huge_threshold_just_below", make_input([(3, 10 ** 18, 10 ** 18, [10 ** 18 - 1] * 9)]))
    suite.add("12_numeric", "huge_target", make_input([(2, 245, 10 ** 18, [244, 0, 0, 0])]))
    suite.add("12_numeric", "huge_target_max_grid", make_input([(100, 245, 10 ** 18, [245] + [0] * 9999)]))
    suite.add("12_numeric", "huge_target_spread", make_input([(100, 61, 10 ** 18, [61] + [0] * 9999)]))

    long_run = []
    for _ in range(100):
        long_run.append(max_size_case(100, 61, 245, [0], 61, 0))
    suite.add("13_long_run", "hundred_corner_spreads", make_input(long_run))
    huge_run = []
    for _ in range(100):
        huge_run.append(max_size_case(100, 61, 10 ** 18, [0], 61, 0))
    suite.add("13_long_run", "hundred_corner_spreads_huge_target", make_input(huge_run))

    extreme = []
    for case_index in range(100):
        hot_positions = [(case_index * 97) % 10000, (case_index * 97 + 5000) % 10000]
        extreme.append(max_size_case(100, 61, 245, hot_positions, 61, 0))
    suite.add("14_extreme", "combined_maxima", make_input(extreme))
    extreme_huge = []
    for case_index in range(100):
        hot_positions = [(case_index * 89) % 10000]
        extreme_huge.append(max_size_case(100, 61, 10 ** 18, hot_positions, 61, 0))
    suite.add("14_extreme", "combined_maxima_huge_target", make_input(extreme_huge))

    suite.add("15_envelope", "no_trailing_newline", "1\n3 5 15\n0 0 0\n0 3 0\n0 0 5", raw=True)
    suite.add("15_envelope", "leading_zeros", "1\n003 005 015\n000 000 000\n000 003 000\n000 000 005\n")
    suite.add("15_envelope", "tabs", "1\n2\t1\t3\n1\t0\n0\t0\n")
    suite.add("15_envelope", "crlf", "1\r\n2 1 3\r\n1 0\r\n0 0\r\n")
    suite.add("15_envelope", "trailing_spaces", "1   \n3 5 15   \n0 0 0   \n0 3 0   \n0 0 5   \n")
    suite.add("15_envelope", "huge_token", "1\n2 245 244\n2147483647 0\n0 0\n")

    memory = []
    for case_index in range(100):
        hot_positions = [case_index * 100 % 10000] + [((case_index * 37 + step * 53) % 10000) for step in range(99)]
        memory.append(max_size_case(100, 245, 245, hot_positions, 245, 0))
    suite.add("17_memory", "max_grid_repeated", make_input(memory))

    suite.skip("16_recursion",
               "the solution scans the grid with flat index loops; the statement has no recursive structure")
    suite.skip("18_precision",
               "bacteria populations are whole numbers; the statement has no floating-point values")
    suite.skip("19_collision",
               "the solution stores cells in position-indexed arrays; no hash container is involved")
    suite.skip("20_heuristic_trap",
               "the growth rule is simulated exactly second by second; there is no greedy or approximate choice")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
