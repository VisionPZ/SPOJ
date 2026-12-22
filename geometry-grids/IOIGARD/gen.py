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

CODE = "IOIGARD"
SAMPLE = "6 5\n7 3\n3 4\n3 3\n6 1\n1 1\n5 5\n5 5\n3 1\n"
INFINITE_PERIMETER = 1 << 29
BRUTE_AREA_LIMIT = 36


def parse(text):
    tokens = text.split()
    length = int(tokens[0])
    width = int(tokens[1])
    rose_count = int(tokens[2])
    target = int(tokens[3])
    counts = [[0] * width for _ in range(length)]
    position = 4
    for _ in range(rose_count):
        column = int(tokens[position]) - 1
        row = int(tokens[position + 1]) - 1
        position += 2
        counts[column][row] += 1
    return length, width, counts, target


def brute_solve(length, width, counts, target):
    prefix = [[0] * (width + 1) for _ in range(length + 1)]
    for x in range(length):
        for y in range(width):
            prefix[x + 1][y + 1] = (counts[x][y] + prefix[x][y + 1]
                                   + prefix[x + 1][y] - prefix[x][y])
    rectangles = []
    for x1 in range(length):
        for x2 in range(x1, length):
            for y1 in range(width):
                for y2 in range(y1, width):
                    roses = (prefix[x2 + 1][y2 + 1] - prefix[x1][y2 + 1]
                             - prefix[x2 + 1][y1] + prefix[x1][y1])
                    if roses == target:
                        rectangles.append((x1, x2, y1, y2,
                                           2 * (x2 - x1 + 1) + 2 * (y2 - y1 + 1)))
    best = INFINITE_PERIMETER
    for first in range(len(rectangles)):
        x1, x2, y1, y2, perimeter = rectangles[first]
        for second in range(first + 1, len(rectangles)):
            a1, a2, b1, b2, other = rectangles[second]
            if x2 < a1 or a2 < x1 or y2 < b1 or b2 < y1:
                if perimeter + other < best:
                    best = perimeter + other
    return best


def shortest_span(row_counts, target):
    latest_index = {0: -1}
    prefix = 0
    best = INFINITE_PERIMETER
    for index, value in enumerate(row_counts):
        prefix += value
        needed = prefix - target
        if needed in latest_index:
            span = index - latest_index[needed]
            if span < best:
                best = span
        latest_index[prefix] = index
    return best


def collect_best(cell_counts, side_a, side_b, target):
    right_best = [INFINITE_PERIMETER] * side_a
    left_best = [INFINITE_PERIMETER] * side_a
    for right in range(side_a):
        row_counts = [0] * side_b
        for left in range(right, -1, -1):
            base = left * side_b
            for line in range(side_b):
                row_counts[line] += cell_counts[base + line]
            span = shortest_span(row_counts, target)
            if span < INFINITE_PERIMETER:
                perimeter = 2 * (right - left + 1) + 2 * span
                if perimeter < right_best[right]:
                    right_best[right] = perimeter
                if perimeter < left_best[left]:
                    left_best[left] = perimeter
    prefix = [INFINITE_PERIMETER] * side_a
    running = INFINITE_PERIMETER
    for index in range(side_a):
        if right_best[index] < running:
            running = right_best[index]
        prefix[index] = running
    suffix = [INFINITE_PERIMETER] * side_a
    running = INFINITE_PERIMETER
    for index in range(side_a - 1, -1, -1):
        if left_best[index] < running:
            running = left_best[index]
        suffix[index] = running
    return prefix, suffix


def fast_solve(length, width, counts, target):
    flat = [counts[x][y] for x in range(length) for y in range(width)]
    transposed = [counts[x][y] for y in range(width) for x in range(length)]
    best = INFINITE_PERIMETER
    if length > 1:
        prefix, suffix = collect_best(flat, length, width, target)
        for split in range(length - 1):
            if prefix[split] < INFINITE_PERIMETER and suffix[split + 1] < INFINITE_PERIMETER:
                best = min(best, prefix[split] + suffix[split + 1])
    if width > 1:
        prefix, suffix = collect_best(transposed, width, length, target)
        for split in range(width - 1):
            if prefix[split] < INFINITE_PERIMETER and suffix[split + 1] < INFINITE_PERIMETER:
                best = min(best, prefix[split] + suffix[split + 1])
    return best


def oracle(text):
    length, width, counts, target = parse(text)
    if length * width <= BRUTE_AREA_LIMIT:
        best = brute_solve(length, width, counts, target)
    else:
        best = fast_solve(length, width, counts, target)
    if best >= INFINITE_PERIMETER:
        return "NO\n"
    return f"{best}\n"


def render(length, width, target, positions):
    lines = [f"{length} {width}", f"{len(positions)} {target}"]
    for column, row in positions:
        lines.append(f"{column} {row}")
    return "\n".join(lines) + "\n"


def random_block(rng, per_seed):
    length = rng.randint(2, 6)
    width = rng.randint(2, 6)
    rose_total = per_seed
    target = rng.randint(1, rose_total // 2)
    positions = [(rng.randint(1, length), rng.randint(1, width))
                 for _ in range(rose_total)]
    return render(length, width, target, positions)


def exhaustive_inputs():
    items = []
    for counts in itertools.product(range(3), repeat=4):
        rose_total = sum(counts)
        if rose_total < 2 or rose_total > 4:
            continue
        positions = []
        for cell, amount in enumerate(counts):
            column = cell % 2 + 1
            row = cell // 2 + 1
            positions.extend([(column, row)] * amount)
        for target in range(1, rose_total // 2 + 1):
            label = "g" + "".join(str(value) for value in counts) + f"_k{target}"
            items.append((label, render(2, 2, target, positions)))
    return items


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=40000, max_output_bytes=5)

    assert oracle(SAMPLE) == "22\n"
    check_rng = random.Random(12345)
    for _ in range(80):
        length = check_rng.randint(1, 6)
        width = check_rng.randint(1, 6)
        rose_total = check_rng.randint(2, 10)
        target = check_rng.randint(1, rose_total // 2)
        counts = [[0] * width for _ in range(length)]
        for _ in range(rose_total):
            counts[check_rng.randint(0, length - 1)][check_rng.randint(0, width - 1)] += 1
        assert brute_solve(length, width, counts, target) == fast_solve(length, width, counts, target)
    for _ in range(6):
        length = 7
        width = 7
        rose_total = check_rng.randint(2, 12)
        target = check_rng.randint(1, rose_total // 2)
        counts = [[0] * width for _ in range(length)]
        for _ in range(rose_total):
            counts[check_rng.randint(0, length - 1)][check_rng.randint(0, width - 1)] += 1
        assert brute_solve(length, width, counts, target) == fast_solve(length, width, counts, target)

    suite.sample(SAMPLE)

    suite.add("02_tiny", "two_roses_one_square", render(1, 1, 1, [(1, 1), (1, 1)]))
    suite.add("02_tiny", "two_adjacent", render(2, 1, 1, [(1, 1), (2, 1)]))
    suite.add("02_tiny", "single_column_gap", render(1, 3, 1, [(1, 1), (1, 3)]))
    suite.add("02_tiny", "three_roses", render(3, 3, 1, [(1, 1), (3, 3), (2, 2)]))

    suite.add("03_boundary", "max_side_min_roses", render(250, 250, 1, [(1, 1), (250, 250)]))
    suite.add("03_boundary", "one_by_max", render(1, 250, 1, [(1, 1), (1, 250)]))
    suite.add("03_boundary", "max_by_one", render(250, 1, 1, [(1, 1), (250, 1)]))
    suite.add("03_boundary", "max_k", render(10, 10, 5, [(1, 1)] * 5 + [(10, 10)] * 5))

    suite.add("04_structured", "row_of_roses", render(1, 6, 3, [(1, row) for row in range(1, 7)]))
    suite.add("04_structured", "all_equal", render(5, 5, 3, [(3, 3)] * 6))
    suite.add("04_structured", "sorted_diagonal", render(5, 5, 2, [(1, 1), (2, 2), (3, 3), (4, 4)]))
    suite.add("04_structured", "alternating", render(4, 4, 4,
                                                    [(column, row) for column in range(1, 5)
                                                     for row in range(1, 5) if (column + row) % 2 == 0]))

    suite.add("05_adversarial", "overlapping_columns",
              render(250, 250, 2, [(10, 1), (11, 1), (10, 250), (11, 250)]))
    suite.add("05_adversarial", "thin_strip",
              render(250, 2, 2, [(column, row) for column in range(1, 251) for row in (1, 2)
                                if column % 50 == 0]))
    suite.add("05_adversarial", "four_corner_pairs",
              render(250, 250, 1, [(1, 1), (250, 250), (1, 250), (250, 1)]))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    max_rng = random.Random(802005)
    max_positions = [(max_rng.randint(100, 250), max_rng.randint(100, 250)) for _ in range(5000)]
    suite.add("08_max_input", "full_garden", render(250, 250, 2500, max_positions))

    suite.add("09_max_output", "four_corners",
              render(250, 250, 2, [(1, 1), (1, 250), (250, 1), (250, 250)]))

    suite.add("10_format", "extra_spaces",
              " 6 5 \n 7 3 \n 3 4 \n 3 3 \n 6 1 \n 1 1 \n 5 5 \n 5 5 \n 3 1 \n")
    suite.add("10_format", "tabs",
              "6\t5\n7\t3\n3\t4\n3\t3\n6\t1\n1\t1\n5\t5\n5\t5\n3\t1\n")
    suite.add("10_format", "carriage_returns",
              "6\r\n5\r\n7\r\n3\r\n3\r\n4\r\n3\r\n3\r\n6\r\n1\r\n1\r\n1\r\n5\r\n5\r\n5\r\n5\r\n3\r\n1\r\n")
    suite.add("10_format", "leading_zeros",
              "006 005\n007 003\n003 004\n003 003\n006 001\n001 001\n005 005\n005 005\n003 001\n")
    suite.add("10_format", "trailing_spaces",
              "6 5  \n7 3  \n3 4  \n3 3  \n6 1  \n1 1  \n5 5  \n5 5  \n3 1  \n")

    suite.add("11_state", "repeated_cell", render(5, 5, 20, [(3, 3)] * 40))
    suite.add("11_state", "two_cells_repeated",
              render(5, 5, 20, [(2, 2), (4, 4)] * 20))
    suite.add("11_state", "mixed_blocks",
              render(6, 6, 8, [(1, 1)] * 8 + [(3, 3)] * 8 + [(6, 6)] * 8))

    suite.add("12_numeric", "almost_corners",
              render(250, 250, 2, [(1, 1), (1, 249), (250, 1), (250, 249)]))
    suite.add("12_numeric", "all_in_one_cell_max", render(250, 250, 2500, [(125, 125)] * 5000))
    suite.add("12_numeric", "two_full_clusters",
              render(250, 250, 2500, [(1, 1)] * 2500 + [(250, 250)] * 2500))

    suite.add("13_long_run", "column_of_max_garden",
              render(250, 250, 2500, [(125, row) for row in range(1, 251) for _ in range(20)]))

    extreme_rng = random.Random(142005)
    extreme_positions = [(extreme_rng.randint(1, 50), extreme_rng.randint(1, 50))
                         for _ in range(5000)]
    suite.add("14_extreme", "combined_maxima", render(250, 250, 2500, extreme_positions))

    suite.add("15_envelope", "no_trailing_newline",
              "2 2\n4 2\n1 1\n1 1\n2 2\n2 2", raw=True)
    suite.add("15_envelope", "leading_zeros",
              "002 002\n004 002\n001 001\n001 001\n002 002\n002 002\n")
    suite.add("15_envelope", "tabs_and_spaces",
              "3\t3  6\t3\n\t\t1 1\n1\t1\n3\t3\n3\t1\n3\t3\n1\t3\n")
    suite.add("15_envelope", "carriage_returns",
              "3\r\n3\r\n6\r\n3\r\n1\r\n1\r\n1\r\n1\r\n3\r\n3\r\n3\r\n3\r\n1\r\n3\r\n1\r\n3\r\n")
    suite.add("15_envelope", "trailing_spaces",
              "3 3  \n6 3  \n1 1  \n1 1  \n3 3  \n3 3  \n1 3  \n1 3  \n")
    suite.add("15_envelope", "blank_only_separators",
              "\n\n3 3\n\n6 3\n\n1 1\n\n1 1\n\n3 3\n\n3 3\n\n1 3\n\n1 3\n\n")

    suite.add("17_memory", "many_distinct_cells",
              render(250, 250, 1, [(column, row) for column in range(1, 51)
                                   for row in range(1, 101)]))

    suite.skip("16_recursion",
               "the solution scans columns and rows with flat loops; there is no recursive call")
    suite.skip("18_precision",
               "all arithmetic is integer rose counts and perimeters; there is no floating point")
    suite.skip("19_collision",
               "rose counts live in a dense grid array and prefix lists; no hash container is used")
    suite.skip("20_heuristic_trap",
               "the solution enumerates every separating line and every band exactly; no greedy choice exists")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
