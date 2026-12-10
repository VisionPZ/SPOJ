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

INFINITY = 10 ** 15


def general_case(node_count, path_budget, edges):
    distance = [[INFINITY] * node_count for _ in range(node_count)]
    for index in range(node_count):
        distance[index][index] = 0
    for first, second, weight in edges:
        first -= 1
        second -= 1
        distance[first][second] = weight
        distance[second][first] = weight
    for middle in range(node_count):
        for first in range(node_count):
            base = distance[first][middle]
            if base >= INFINITY:
                continue
            for second in range(node_count):
                candidate = base + distance[middle][second]
                if candidate < distance[first][second]:
                    distance[first][second] = candidate
    best = INFINITY
    for first in range(node_count):
        for second in range(node_count):
            if distance[first][second] > path_budget:
                continue
            on_path = [index for index in range(node_count)
                       if distance[first][index] + distance[index][second] == distance[first][second]]
            worst = 0
            for node in range(node_count):
                nearest = min(distance[node][index] for index in on_path)
                if nearest > worst:
                    worst = nearest
            if worst < best:
                best = worst
    return best


def oracle(text):
    tokens = [int(value) for value in text.split()]
    position = 0
    case_count = tokens[position]
    position += 1
    answers = []
    for _ in range(case_count):
        node_count = tokens[position]
        path_budget = tokens[position + 1]
        position += 2
        edges = []
        for _ in range(node_count - 1):
            edges.append((tokens[position], tokens[position + 1], tokens[position + 2]))
            position += 3
        answers.append(str(general_case(node_count, path_budget, edges)))
    return "\n".join(answers) + "\n"


SAMPLE_IN = """2
5 2
1 2 5
2 3 2
2 4 4
2 5 3
8 6
1 3 2
2 3 2
3 4 6
4 5 3
4 6 4
4 7 2
7 8 3
"""
SAMPLE_OUT = "5\n5\n"
assert oracle(SAMPLE_IN) == SAMPLE_OUT
assert oracle("1\n1 0\n") == "0\n"
assert oracle("1\n2 100\n1 2 7\n") == "0\n"
assert oracle("1\n5 30\n1 2 50\n2 4 40\n2 3 40\n2 5 30\n") == "50\n"


def chain_answer(node_count, path_budget, weights):
    position = [0]
    for weight in weights:
        position.append(position[-1] + weight)
    total = position[-1]
    best = INFINITY
    right = 0
    for left in range(node_count):
        if right < left:
            right = left
        while right + 1 < node_count and position[right + 1] - position[left] <= path_budget:
            right += 1
        worst = max(position[left] - position[0], total - position[right])
        if worst < best:
            best = worst
    return best


def chain_case(node_count, path_budget, weights):
    edges = [(index + 1, index + 2, weights[index]) for index in range(node_count - 1)]
    return node_count, path_budget, edges


def star_answer(node_count, path_budget, edge_weight):
    if node_count <= 1:
        return 0
    if node_count == 2:
        return 0 if path_budget >= edge_weight else edge_weight
    return edge_weight


def random_tree(rng, node_count, max_weight):
    edges = []
    for node in range(2, node_count + 1):
        parent = rng.randint(1, node - 1)
        edges.append((parent, node, rng.randint(1, max_weight)))
    return edges


def case_text(cases):
    lines = [str(len(cases))]
    for node_count, path_budget, edges in cases:
        lines.append(f"{node_count} {path_budget}")
        for first, second, weight in edges:
            lines.append(f"{first} {second} {weight}")
    return "\n".join(lines) + "\n"


def main():
    cases = []

    def add(cls, label, text, expected=None, seed="", raw=False):
        cases.append((cls, label, text, expected, seed, raw))

    add("01_sample", "sample", SAMPLE_IN, SAMPLE_OUT, raw=True)
    add("02_tiny", "single", case_text([(1, 0, [])]))
    add("02_tiny", "two_zero", case_text([(2, 0, [(1, 2, 7)])]))
    add("02_tiny", "two_enough", case_text([(2, 7, [(1, 2, 7)])]))
    add("02_tiny", "three_chain", case_text([(3, 0, [(1, 2, 2), (2, 3, 3)])]))
    add("02_tiny", "three_budget", case_text([(3, 2, [(1, 2, 2), (2, 3, 3)])]))

    big_chain = chain_case(100000, 0, [1] * 99999)
    add("03_boundary", "max_chain_zero", case_text([big_chain]),
        expected=str(chain_answer(100000, 0, [1] * 99999)) + "\n")
    add("03_boundary", "max_chain_full", case_text([chain_case(100000, 99999, [1] * 99999)]),
        expected="0\n")
    add("03_boundary", "max_star", case_text([(100000, 0, [(1, node, 1000) for node in range(2, 100001)])]),
        expected="1000\n")
    add("03_boundary", "max_weight", case_text([(2, 0, [(1, 2, 1000)])]))
    add("03_boundary", "max_budget", case_text([(3, 100000000, [(1, 2, 1000), (2, 3, 1000)])]))

    add("04_structured", "path", case_text([(20, 10, random_tree(random.Random(1), 20, 9))]))
    add("04_structured", "star", case_text([(20, 10, [(1, node, node) for node in range(2, 21)])]))
    add("04_structured", "balanced", case_text([(15, 5, [(max(1, node // 2), node, node % 7 + 1) for node in range(2, 16)])]))
    add("04_structured", "all_equal", case_text([(12, 6, [(index, index + 1, 5) for index in range(1, 12)])]))
    add("04_structured", "alternating", case_text([(12, 5, [(index, index + 1, 1 if index % 2 else 9) for index in range(1, 12)])]))

    add("05_adversarial", "long_chain", case_text([chain_case(100000, 33333, [3] * 99999)]),
        expected=str(chain_answer(100000, 33333, [3] * 99999)) + "\n")
    add("05_adversarial", "wide_star", case_text([(100000, 999, [(1, node, 1000) for node in range(2, 100001)])]),
        expected="1000\n")
    add("05_adversarial", "caterpillar", case_text([(100, 7, [(index, index + 1, 2) for index in range(1, 60)] +
                                                          [(index, 60 + index, 3) for index in range(1, 41)])]))
    add("05_adversarial", "binary", case_text([(63, 9, [(max(1, node // 2), node, 5) for node in range(2, 64)])]))

    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        block = []
        for _ in range(200):
            node_count = rng.randint(1, 12)
            edges = random_tree(rng, node_count, 20) if node_count > 1 else []
            total = sum(edge[2] for edge in edges)
            block.append((node_count, rng.randint(0, total + 10), edges))
        add("06_random", f"s{seed:02d}", case_text(block), seed=seed)

    exhaustive = []
    for tree_index in range(3):
        if tree_index == 0:
            edges = [(1, 2, 1), (2, 3, 1)]
        elif tree_index == 1:
            edges = [(1, 2, 1), (1, 3, 1)]
        else:
            edges = [(1, 2, 1), (1, 3, 1), (1, 4, 1)]
        for mask in range(1 << len(edges)):
            weighted = [(first, second, 1 + ((mask >> index) & 1)) for index, (first, second, _) in enumerate(edges)]
            total = sum(edge[2] for edge in weighted)
            for budget in range(total + 1):
                exhaustive.append((max(max(a, b) for a, b, _ in weighted), budget, weighted))
    add("07_exhaustive", "small_trees", case_text(exhaustive))

    chain_08 = []
    for index in range(10):
        weights = [1 + (position * 37 + index) % 5 for position in range(99999)]
        budget = (index * 137911) % 400000
        chain_08.append(chain_case(100000, budget, weights))
    add("08_max_input", "ten_chains", case_text(chain_08),
        expected="\n".join(str(chain_answer(n, s, [w for _, _, w in edges])) for n, s, edges in chain_08) + "\n")

    add("09_max_output", "many_singletons", case_text([(1, 0, [])] * 100000), expected="0\n" * 100000)

    add("10_format", "blank_lines", "\n2\n5 2\n1 2 5\n2 3 2\n2 4 4\n2 5 3\n\n8 6\n1 3 2\n2 3 2\n3 4 6\n4 5 3\n4 6 4\n4 7 2\n7 8 3\n", raw=True)
    add("10_format", "spaces", "2\n 5  2\n 1 2 5\n 2 3 2\n 2 4 4\n 2 5 3\n 8 6\n 1 3 2\n 2 3 2\n 3 4 6\n 4 5 3\n 4 6 4\n 4 7 2\n 7 8 3\n", raw=True)
    add("10_format", "crlf", "2\r\n5 2\r\n1 2 5\r\n2 3 2\r\n2 4 4\r\n2 5 3\r\n8 6\r\n1 3 2\r\n2 3 2\r\n3 4 6\r\n4 5 3\r\n4 6 4\r\n4 7 2\r\n7 8 3\r\n", raw=True)
    add("11_state", "repeat", case_text([(5, 2, [(1, 2, 5), (2, 3, 2), (2, 4, 4), (2, 5, 3)])] * 20))
    add("11_state", "mixed", case_text([(4, 0, [(1, 2, 1), (2, 3, 1), (3, 4, 1)]),
                                        (4, 3, [(1, 2, 1), (2, 3, 1), (3, 4, 1)])] * 10))
    add("12_numeric", "max_weight_chain", case_text([chain_case(1000, 0, [1000] * 999)]),
        expected=str(chain_answer(1000, 0, [1000] * 999)) + "\n")
    add("12_numeric", "max_budget_chain", case_text([chain_case(1000, 100000000, [1000] * 999)]),
        expected="0\n")
    add("13_long_run", "five_chains", case_text(chain_08[:5]),
        expected="\n".join(str(chain_answer(n, s, [w for _, _, w in edges])) for n, s, edges in chain_08[:5]) + "\n")
    extreme_chain = chain_case(100000, 0, [1000] * 99999)
    add("14_extreme", "combined", case_text([extreme_chain]),
        expected=str(chain_answer(100000, 0, [1000] * 99999)) + "\n")
    add("15_envelope", "no_newline", "1\n2 0\n1 2 7", raw=True)
    add("15_envelope", "tabs", "1\n2\t0\n1\t2\t7\n", raw=True)
    add("15_envelope", "leading_zeros", "1\n02 00\n01 02 07\n", raw=True)
    add("15_envelope", "crlf", "1\r\n2 0\r\n1 2 7\r\n", raw=True)
    add("16_recursion", "deep_chain", case_text([chain_case(100000, 50000, [1] * 99999)]),
        expected=str(chain_answer(100000, 50000, [1] * 99999)) + "\n")
    add("17_memory", "max_adjacency", case_text([(100000, 1, [(1, node, 1) for node in range(2, 100001)])]),
        expected="1\n")
    add("20_heuristic_trap", "greedy_fails", case_text([(6, 4, [(1, 2, 5), (2, 3, 1), (2, 4, 1), (4, 5, 1), (4, 6, 1)])]))

    expected_outputs = []
    for cls, label, text, expected, seed, raw in cases:
        if expected is None:
            expected = oracle(text)
        expected_outputs.append(expected)
    max_input = max(len(text.encode("utf-8")) for (cls, _, text, _, _, _), value in zip(cases, expected_outputs) if cls == "08_max_input")
    max_output = max(len(value.encode("utf-8")) for (cls, _, _, _, _, _), value in zip(cases, expected_outputs) if cls == "09_max_output")

    suite = Suite("MINDIST", oracle, ROOT, level=2,
                  max_input_bytes=max_input, max_output_bytes=max_output)
    for (cls, label, text, expected, seed, raw), computed in zip(cases, expected_outputs):
        suite.add(cls, label, text, seed=seed,
                  expected=expected if expected is not None else computed, raw=raw)
    suite.skip("18_precision", "All edge weights and answers are integers; the statement has no floating point.")
    suite.skip("19_collision", "The solution uses arrays and a binary search, not a hash container.")

    report = suite.write()
    print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")


if __name__ == "__main__":
    main()
