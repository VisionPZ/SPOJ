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

CODE = "CHEFJUL"
SAMPLE = "1\n4\n0111\n1011\n1101\n1110\n2\n1 2\n3 4\n"
MAX_INPUT_BYTES = 4800
MAX_OUTPUT_BYTES = 210


def determinant_bareiss(matrix):
    size = len(matrix)
    if size == 0:
        return 1
    work = [row[:] for row in matrix]
    sign = 1
    previous = 1
    for pivot_index in range(size - 1):
        if work[pivot_index][pivot_index] == 0:
            swap_row = -1
            for row_index in range(pivot_index + 1, size):
                if work[row_index][pivot_index] != 0:
                    swap_row = row_index
                    break
            if swap_row == -1:
                return 0
            work[pivot_index], work[swap_row] = work[swap_row], work[pivot_index]
            sign = -sign
        pivot = work[pivot_index][pivot_index]
        for row_index in range(pivot_index + 1, size):
            for col_index in range(pivot_index + 1, size):
                work[row_index][col_index] = (
                    work[row_index][col_index] * pivot
                    - work[row_index][pivot_index] * work[pivot_index][col_index]
                ) // previous
        previous = pivot
    return sign * work[size - 1][size - 1]


def spanning_tree_count(node_count, edges):
    if node_count == 1:
        return 1
    laplacian = [[0] * node_count for _ in range(node_count)]
    for first, second in edges:
        if first == second:
            continue
        laplacian[first][first] += 1
        laplacian[second][second] += 1
        laplacian[first][second] -= 1
        laplacian[second][first] -= 1
    minor = [row[:-1] for row in laplacian[:-1]]
    return determinant_bareiss(minor)


def inclusion_exclusion(node_count, edges, favorites):
    edge_keys = [tuple(sorted(edge)) for edge in edges]
    favorite_keys = [tuple(sorted(edge)) for edge in favorites]
    total = 0
    for mask in range(1 << len(favorite_keys)):
        removed = {favorite_keys[index] for index in range(len(favorite_keys))
                   if (mask >> index) & 1}
        kept = [edges[index] for index in range(len(edges))
                if edge_keys[index] not in removed]
        count = spanning_tree_count(node_count, kept)
        if bin(mask).count("1") % 2 == 0:
            total += count
        else:
            total -= count
    return total


def parse(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor])
    cursor += 1
    cases = []
    for _ in range(case_count):
        node_count = int(tokens[cursor])
        cursor += 1
        rows = tokens[cursor:cursor + node_count]
        cursor += node_count
        favorite_count = int(tokens[cursor])
        cursor += 1
        favorites = []
        for _ in range(favorite_count):
            first = int(tokens[cursor]) - 1
            second = int(tokens[cursor + 1]) - 1
            cursor += 2
            favorites.append((first, second))
        cases.append((node_count, rows, favorites))
    return cases


def oracle(text):
    answers = []
    for node_count, rows, favorites in parse(text):
        edges = [(first, second)
                 for first in range(node_count)
                 for second in range(first + 1, node_count)
                 if rows[first][second] == '1' or rows[second][first] == '1']
        answers.append(str(inclusion_exclusion(node_count, edges, favorites)))
    return "\n".join(answers) + "\n"


def complete_edges(node_count):
    return [(first, second) for first in range(node_count) for second in range(first + 1, node_count)]


def path_edges(node_count):
    return [(index, index + 1) for index in range(node_count - 1)]


def star_edges(node_count):
    return [(0, index) for index in range(1, node_count)]


def cycle_edges(node_count):
    return path_edges(node_count) + [(node_count - 1, 0)]


def matrix_rows(node_count, edges):
    grid = [['0'] * node_count for _ in range(node_count)]
    for first, second in edges:
        grid[first][second] = '1'
        grid[second][first] = '1'
    return ["".join(row) for row in grid]


def case_text(node_count, edges, favorites):
    parts = [str(node_count)]
    parts += matrix_rows(node_count, edges)
    parts.append(str(len(favorites)))
    parts += [f"{first + 1} {second + 1}" for first, second in favorites]
    return "\n".join(parts) + "\n"


def block(cases):
    return str(len(cases)) + "\n" + "".join(cases)


def pick_forest(rng, node_count, edges, count):
    parent = list(range(node_count))

    def find(node):
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    shuffled = edges[:]
    rng.shuffle(shuffled)
    chosen = []
    for first, second in shuffled:
        root_first = find(first)
        root_second = find(second)
        if root_first != root_second:
            parent[root_first] = root_second
            chosen.append((first, second))
            if len(chosen) == count:
                break
    return chosen


def random_block(rng, per_seed):
    cases = []
    case_count = rng.randint(1, 5)
    for _ in range(case_count):
        node_count = rng.randint(2, 30)
        density = rng.choice([0.2, 0.5, 0.8, 0.95])
        all_pairs = complete_edges(node_count)
        edges = [pair for pair in all_pairs if rng.random() < density]
        if not edges:
            edges = [all_pairs[rng.randrange(len(all_pairs))]]
        favorite_limit = min(6, node_count - 1, len(edges))
        favorite_count = rng.randint(1, favorite_limit)
        for _ in range(per_seed):
            rng.random()
        forest = pick_forest(rng, node_count, edges, favorite_count)
        cases.append(case_text(node_count, edges, forest))
    return block(cases)


def exhaustive_inputs():
    items = []
    node_count = 3
    all_pairs = complete_edges(node_count)
    for mask in range(1, 1 << len(all_pairs)):
        edges = [all_pairs[bit] for bit in range(len(all_pairs)) if (mask >> bit) & 1]
        for favorite in edges:
            items.append((f"c{len(items):03d}", block([case_text(node_count, edges, [favorite])])))
    return items


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)

    assert oracle(SAMPLE) == "4\n"
    assert oracle("1\n2\n01\n10\n1\n1 2\n") == "1\n"
    assert oracle("1\n4\n0111\n1011\n1101\n1110\n3\n1 2\n2 3\n3 1\n") == "0\n"
    assert oracle("1\n3\n010\n101\n010\n2\n1 2\n2 3\n") == "1\n"
    brute_nodes = 4
    for trial in range(60):
        rng = random.Random(trial)
        all_pairs = complete_edges(brute_nodes)
        edges = [pair for pair in all_pairs if rng.random() < 0.5]
        if not edges:
            continue
        favorites = pick_forest(rng, brute_nodes, edges, rng.randint(1, min(3, len(edges))))
        enumerated = 0
        for combination in __import__("itertools").combinations(range(len(edges)), brute_nodes - 1):
            chosen = [edges[index] for index in combination]
            parent = list(range(brute_nodes))

            def find(node):
                while parent[node] != node:
                    node = parent[node]
                return node

            ok = True
            for first, second in chosen:
                root_first = find(first)
                root_second = find(second)
                if root_first == root_second:
                    ok = False
                    break
                parent[root_first] = root_second
            if not ok or len({find(node) for node in range(brute_nodes)}) != 1:
                continue
            if set(favorites).issubset({tuple(sorted(edge)) for edge in chosen}):
                enumerated += 1
        assert inclusion_exclusion(brute_nodes, edges, favorites) == enumerated

    suite.sample(SAMPLE)

    suite.add("02_tiny", "two_islands", block([case_text(2, [(0, 1)], [(0, 1)])]))
    suite.add("02_tiny", "triangle_one", block([case_text(4, cycle_edges(4), [(0, 1)])]))
    suite.add("02_tiny", "path_whole_tree", block([case_text(3, path_edges(3), path_edges(3))]))
    suite.add("02_tiny", "isolated_pair", block([case_text(2, [(0, 1)], [(0, 1)]),
                                                 case_text(5, path_edges(5), [(1, 2)])]))

    suite.add("03_boundary", "max_n_p1", block([case_text(30, complete_edges(30), [(0, 1)])]))
    suite.add("03_boundary", "max_n_p6", block([case_text(30, complete_edges(30),
                                                         [(0, 1), (2, 3), (4, 5), (6, 7), (8, 9), (10, 11)])]))
    suite.add("03_boundary", "small_n_p1", block([case_text(4, star_edges(4), [(0, 1)])]))
    suite.add("03_boundary", "max_p_on_path", block([case_text(30, path_edges(30),
                                                               [(0, 1), (2, 3), (4, 5), (6, 7), (8, 9), (10, 11)])]))

    suite.add("04_structured", "path_graph", block([case_text(10, path_edges(10), [(0, 1), (2, 3)])]))
    suite.add("04_structured", "star_graph", block([case_text(10, star_edges(10), [(0, 1), (0, 2), (0, 3)])]))
    suite.add("04_structured", "cycle_graph", block([case_text(10, cycle_edges(10), [(0, 1), (2, 3)])]))
    suite.add("04_structured", "complete_graph", block([case_text(10, complete_edges(10), [(0, 1), (2, 3)])]))
    suite.add("04_structured", "empty_graph", block([case_text(5, [], []),
                                                     case_text(6, [(0, 1), (1, 2)], [(0, 1)])]))

    suite.add("05_adversarial", "complete_thirty", block([case_text(30, complete_edges(30),
                                                                   [(1, 2), (3, 4), (5, 6), (7, 8), (9, 10), (11, 12)])]))
    suite.add("05_adversarial", "favorite_cycle", block([case_text(4, complete_edges(4), [(0, 1), (1, 2), (2, 0)])]))
    suite.add("05_adversarial", "disconnected", block([case_text(6, [(0, 1), (1, 2), (3, 4)], [(0, 1)])]))
    suite.add("05_adversarial", "favorite_bridges_all_cut", block([case_text(5, path_edges(5), path_edges(5))]))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    dense_favorites = [(0, 1), (2, 3), (4, 5), (6, 7), (8, 9), (10, 11)]
    suite.add("08_max_input", "five_dense_cases",
              block([case_text(30, complete_edges(30),
                               [(12, 13), (14, 15), (16, 17), (18, 19), (20, 21), (22, 23)])] * 5))

    large_favorites = [(0, 2), (3, 5), (7, 9), (11, 13), (15, 17)]
    suite.add("09_max_output", "five_large_answers",
              block([case_text(30, complete_edges(30), [favorite])
                     for favorite in large_favorites]))

    suite.add("10_format", "extra_spaces",
              " 1 \n 3 \n 011 \n 101 \n 110 \n 2 \n 1 2 \n 2 3 \n")
    suite.add("10_format", "tabs",
              "1\n3\n011\n101\n110\n2\n1\t2\n2\t3\n")
    suite.add("10_format", "carriage_returns",
              "1\r\n3\r\n011\r\n101\r\n110\r\n1\r\n1 2\r\n")
    suite.add("10_format", "blank_lines",
              "\n1\n\n3\n011\n\n101\n110\n\n1\n\n1 2\n\n")

    repeated = case_text(8, complete_edges(8), [(0, 1), (2, 3)])
    suite.add("11_state", "same_five_times", block([repeated] * 5))
    suite.add("11_state", "mixed_blocks",
              block([case_text(8, complete_edges(8), [(0, 1)]),
                     case_text(9, path_edges(9), [(0, 1)]),
                     case_text(8, complete_edges(8), [(0, 1)]),
                     case_text(9, path_edges(9), [(0, 1)])]))
    suite.add("11_state", "alternating", block([case_text(6, cycle_edges(6), [(0, 1)]),
                                               case_text(7, star_edges(7), [(0, 1)]),
                                               case_text(6, cycle_edges(6), [(0, 1)])]))

    suite.add("12_numeric", "max_determinant", block([case_text(30, complete_edges(30), [(12, 13)])]))
    suite.add("12_numeric", "saturated_laplacian", block([case_text(30, complete_edges(30),
                                                                    [(20, 21), (22, 23), (24, 25), (26, 27), (28, 29), (0, 29)])]))
    suite.add("12_numeric", "all_ones_matrix", block([case_text(30, complete_edges(30),
                                                                [(0, 2), (1, 4), (3, 6), (5, 8), (7, 10), (9, 12)])]))

    suite.add("13_long_run", "five_dense_runs",
              block([case_text(30, complete_edges(30),
                               [(0, 3), (1, 5), (2, 7), (4, 9), (6, 11), (8, 13)])] * 5))

    suite.add("14_extreme", "combined_maxima",
              block([case_text(30, complete_edges(30),
                               [(0, 3), (1, 4), (2, 5), (6, 9), (7, 10), (8, 11)])] * 5))

    suite.add("15_envelope", "no_trailing_newline",
              block([case_text(3, complete_edges(3), [(0, 1)])]).rstrip("\n"), raw=True)
    suite.add("15_envelope", "leading_zeros",
              "1\n003\n011\n101\n110\n01\n01 02\n", raw=True)
    suite.add("15_envelope", "crlf_everywhere",
              "1\r\n3\r\n011\r\n101\r\n110\r\n1\r\n1 3\r\n", raw=True)
    suite.add("15_envelope", "trailing_spaces",
              "1\n3\n011   \n101   \n110   \n1\n1 2   \n", raw=True)
    suite.add("15_envelope", "blank_only_separators",
              "\n\n1\n\n3\n\n011\n101\n110\n\n1\n\n1 2\n\n", raw=True)

    suite.add("17_memory", "largest_tables",
              block([case_text(30, complete_edges(30), [(0, 6), (1, 7), (2, 8), (3, 9)])] * 5))

    suite.skip("16_recursion",
               "the solution iterates union-find and a matrix determinant; the statement has no recursive structure")
    suite.skip("18_precision",
               "the answer is an exact integer count and the program uses no floating point")
    suite.skip("19_collision",
               "the program stores components in plain arrays and never uses a hash container")
    suite.skip("20_heuristic_trap",
               "the count is exact by the matrix-tree theorem; there is no greedy or approximate choice")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
