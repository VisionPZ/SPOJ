#!/usr/bin/env python3
import random
import sys
from itertools import permutations
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "MKLAR10"
SAMPLE = """4 3
2 3
1 3
2 1
1000000000 0
3 6
3 2
2 1
1 2
1 3
2 3
3 1
0 0
"""
BRUTE_LIMIT = 7
MAX_KID = 10 ** 9


def parse_cases(text):
    tokens = text.split()
    cases = []
    position = 0
    while position + 1 < len(tokens):
        kid_count = int(tokens[position])
        wish_count = int(tokens[position + 1])
        position += 2
        if kid_count == 0:
            break
        wishes = []
        for _ in range(wish_count):
            wishes.append((int(tokens[position]), int(tokens[position + 1])))
            position += 2
        cases.append((kid_count, wishes))
    return cases


def brute(kid_count, wishes):
    required = set()
    for first, second in wishes:
        required.add((min(first, second), max(first, second)))
    for arrangement in permutations(range(2, kid_count + 1)):
        order = (1,) + arrangement
        adjacent = set()
        for index in range(kid_count):
            first = order[index]
            second = order[(index + 1) % kid_count]
            adjacent.add((min(first, second), max(first, second)))
        if required <= adjacent:
            return "Y"
    return "N"


def counting(kid_count, wishes):
    adjacency = {}
    edge_set = set()
    for first, second in wishes:
        low, high = (first, second) if first < second else (second, first)
        if low == high:
            return "N"
        edge_set.add((low, high))
        adjacency.setdefault(low, set())
        adjacency.setdefault(high, set())
    for low, high in edge_set:
        adjacency[low].add(high)
        adjacency[high].add(low)
    for kid in adjacency:
        if len(adjacency[kid]) > 2:
            return "N"
    involved = len(adjacency)
    edge_count = len(edge_set)
    seen = set()
    components = 0
    for start in adjacency:
        if start in seen:
            continue
        components += 1
        stack = [start]
        seen.add(start)
        while stack:
            current = stack.pop()
            for neighbor in adjacency[current]:
                if neighbor not in seen:
                    seen.add(neighbor)
                    stack.append(neighbor)
    path_components = involved - edge_count
    cycle_components = components - path_components
    if cycle_components == 0:
        return "Y"
    if path_components > 0:
        return "N"
    if components == 1 and involved == kid_count:
        return "Y"
    return "N"


def answer(kid_count, wishes):
    if kid_count <= BRUTE_LIMIT:
        return brute(kid_count, wishes)
    return counting(kid_count, wishes)


def oracle(text):
    answers = [answer(kid_count, wishes) for kid_count, wishes in parse_cases(text)]
    return "\n".join(answers) + ("\n" if answers else "")


def render(cases, terminator=True):
    lines = []
    for kid_count, wishes in cases:
        lines.append(f"{kid_count} {len(wishes)}")
        for first, second in wishes:
            lines.append(f"{first} {second}")
    if terminator:
        lines.append("0 0")
    return "\n".join(lines) + "\n"


def chain(start, vertex_count):
    return [(start + index, start + index + 1) for index in range(vertex_count - 1)]


def cycle_edges(vertices):
    return [(vertices[index], vertices[(index + 1) % len(vertices)])
            for index in range(len(vertices))]


def unique_vertices(rng, kid_count, count):
    count = min(count, kid_count)
    if kid_count <= 100000:
        return rng.sample(range(1, kid_count + 1), count)
    chosen = set()
    while len(chosen) < count:
        chosen.add(rng.randint(1, kid_count))
    return list(chosen)


def random_block(rng, per_seed):
    kid_count = rng.choice([3, 4, 5, 6, 8, 12, 25, 80, 500, 5000, 100000, MAX_KID])
    edges = []
    degree = {}

    def add_edge(first, second):
        edges.append((first, second))
        degree[first] = degree.get(first, 0) + 1
        degree[second] = degree.get(second, 0) + 1

    def free_vertex():
        for _ in range(40):
            kid = rng.randint(1, kid_count)
            if degree.get(kid, 0) < 2:
                return kid
        return None

    mode = rng.choice(["forest", "cycle", "mixed", "duplicates", "chain"])
    if mode == "cycle":
        length = rng.randint(3, min(kid_count, 60))
        vertices = unique_vertices(rng, kid_count, length)
        for index in range(length):
            add_edge(vertices[index], vertices[(index + 1) % length])
    elif mode == "mixed":
        length = rng.randint(3, min(kid_count, 30))
        vertices = unique_vertices(rng, kid_count, length)
        for index in range(length):
            add_edge(vertices[index], vertices[(index + 1) % length])
        for _ in range(rng.randint(1, 20)):
            first = free_vertex()
            second = free_vertex()
            if first is not None and second is not None and first != second:
                add_edge(first, second)
    elif mode == "duplicates":
        pair = unique_vertices(rng, kid_count, 2)
        for _ in range(rng.randint(2, 8)):
            if rng.random() < 0.5:
                add_edge(pair[0], pair[1])
            else:
                add_edge(pair[1], pair[0])
    elif mode == "chain":
        length = rng.randint(2, min(kid_count, per_seed + 1))
        vertices = unique_vertices(rng, kid_count, length)
        for index in range(length - 1):
            add_edge(vertices[index], vertices[index + 1])
    else:
        while len(edges) < per_seed:
            first = free_vertex()
            second = free_vertex()
            if first is None or second is None:
                break
            if first != second:
                add_edge(first, second)
    while len(edges) < per_seed and edges:
        first, second = edges[rng.randrange(len(edges))]
        if rng.random() < 0.5:
            first, second = second, first
        edges.append((first, second))
    if not edges:
        edges.append((1, 2))
    return render([(kid_count, edges)])


def exhaustive_inputs():
    cases = []
    for kid_count in (3, 4, 5):
        pairs = [(first, second) for first in range(1, kid_count + 1)
                 for second in range(first + 1, kid_count + 1)]
        for mask in range(1 << len(pairs)):
            wishes = [pairs[index] for index in range(len(pairs)) if (mask >> index) & 1]
            cases.append((kid_count, wishes))
    return [("all_simple_graphs_up_to_five", render(cases))]


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=2000000, max_output_bytes=2000)

    assert oracle(SAMPLE) == "N\nY\nY\n"
    assert brute(3, [(1, 2), (2, 3), (1, 3)]) == "Y"
    assert counting(4, [(1, 2), (2, 3), (1, 3)]) == "N"
    for kid_count in (3, 4, 5):
        pairs = [(first, second) for first in range(1, kid_count + 1)
                 for second in range(first + 1, kid_count + 1)]
        for mask in range(1 << len(pairs)):
            wishes = [pairs[index] for index in range(len(pairs)) if (mask >> index) & 1]
            assert brute(kid_count, wishes) == counting(kid_count, wishes), (kid_count, wishes)

    suite.sample(SAMPLE)

    suite.add("02_tiny", "no_wishes", render([(3, [])]))
    suite.add("02_tiny", "one_edge", render([(3, [(1, 2)])]))
    suite.add("02_tiny", "two_edge_path", render([(3, [(1, 2), (2, 3)])]))
    suite.add("02_tiny", "triangle", render([(3, [(1, 2), (2, 3), (1, 3)])]))
    suite.add("02_tiny", "four_kids_no_wishes", render([(4, [])]))

    suite.add("03_boundary", "max_kid_no_wishes", render([(MAX_KID, [])]))
    suite.add("03_boundary", "min_and_max_kid", render([(MAX_KID, [(1, MAX_KID)])]))
    suite.add("03_boundary", "max_kid_pair", render([(MAX_KID, [(MAX_KID - 1, MAX_KID)])]))
    suite.add("03_boundary", "min_kid_path", render([(3, [(1, 3), (3, 2)])]))
    suite.add("03_boundary", "four_cycle", render([(4, [(1, 2), (2, 3), (3, 4), (4, 1)])]))
    suite.add("03_boundary", "small_triangle_huge_k",
              render([(MAX_KID, [(1, 2), (2, 3), (3, 1)])]))
    suite.add("03_boundary", "five_cycle", render([(5, [(1, 2), (2, 3), (3, 4), (4, 5), (5, 1)])]))

    suite.add("04_structured", "sorted_path", render([(10, chain(1, 6))]))
    suite.add("04_structured", "reversed_path", render([(10, chain(1, 6)[::-1])]))
    suite.add("04_structured", "cycle_fits", render([(6, cycle_edges(list(range(1, 7))))]))
    suite.add("04_structured", "cycle_too_small", render([(7, cycle_edges(list(range(1, 7))))]))
    suite.add("04_structured", "two_components", render([(10, [(1, 2), (3, 4)])]))
    suite.add("04_structured", "repeated_edge", render([(5, [(2, 4)] * 10)]))
    suite.add("04_structured", "two_cycles_apart",
              render([(8, [(1, 2), (2, 3), (3, 4), (4, 1), (5, 6), (6, 7), (7, 8), (8, 5)])]))
    suite.add("04_structured", "short_path_big_k", render([(6, [(1, 2), (1, 3)])]))

    rng = random.Random(99)
    shuffled_chain = chain(1, 100001)
    rng.shuffle(shuffled_chain)
    suite.add("05_adversarial", "shuffled_chain", render([(100001, shuffled_chain)]))
    suite.add("05_adversarial", "big_cycle", render([(100000, cycle_edges(list(range(1, 100001))))]))
    suite.add("05_adversarial", "two_long_chains",
              render([(200000, chain(1, 50001) + chain(100001, 50001))]))
    suite.add("05_adversarial", "path_spanning_k", render([(7, chain(1, 7))]))
    suite.add("05_adversarial", "many_small_components",
              render([(10000, [(2 * index - 1, 2 * index) for index in range(1, 1001)])]))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    suite.add("08_max_input", "max_chain",
              render([(MAX_KID, chain(MAX_KID - 100000, 100001))]))

    suite.add("09_max_output", "thousand_answers", render([(4, [])] * 1000))

    suite.add("10_format", "spare_spaces", "4  3\n2   3\n1 3\n2    1\n0 0\n", raw=True)
    suite.add("10_format", "tabs", "4\t3\n2\t3\n1\t3\n2\t1\n0\t0\n", raw=True)
    suite.add("10_format", "carriage_returns", "4 3\r\n2 3\r\n1 3\r\n2 1\r\n0 0\r\n", raw=True)
    suite.add("10_format", "blank_lines", "\n4 3\n\n2 3\n1 3\n2 1\n\n0 0\n\n", raw=True)
    suite.add("10_format", "trailing_spaces", "4 3   \n2 3 \n1 3\n2 1\n0 0  \n", raw=True)

    suite.add("11_state", "same_case_thrice",
              render([(3, [(1, 2)])] * 3))
    suite.add("11_state", "alternating_answers",
              render([(3, [(1, 2)]), (4, [(1, 2), (2, 3), (1, 3)]),
                      (3, [(1, 2)]), (4, [(1, 2), (2, 3), (1, 3)])]))
    suite.add("11_state", "block_repeated",
              render([(100, chain(1, 50))] * 4))

    suite.add("12_numeric", "max_pair", render([(MAX_KID, [(MAX_KID, MAX_KID - 1)])]))
    suite.add("12_numeric", "shared_endpoint", render([(MAX_KID, [(1, MAX_KID), (1, MAX_KID - 1)])]))
    suite.add("12_numeric", "reversed_max_pair", render([(MAX_KID, [(MAX_KID, 1)])]))
    suite.add("12_numeric", "huge_triangle",
              render([(MAX_KID, [(MAX_KID, MAX_KID - 1), (MAX_KID - 1, MAX_KID - 2),
                                 (MAX_KID - 2, MAX_KID)])]))

    suite.add("13_long_run", "max_chain_repeated",
              render([(MAX_KID, chain(MAX_KID - 100000, 100001))] * 5))

    suite.add("14_extreme", "combined_maxima",
              render([(MAX_KID, chain(500000000, 100001)),
                      (MAX_KID, cycle_edges(list(range(900000000, 900100000))))]))

    suite.add("15_envelope", "no_trailing_newline", "4 0\n0 0", raw=True)
    suite.add("15_envelope", "leading_zeros", "0004 0\n0 0\n", raw=True)
    suite.add("15_envelope", "tabs_only", "4\t0\n0\t0\n", raw=True)
    suite.add("15_envelope", "crlf_only", "4 0\r\n0 0\r\n", raw=True)
    suite.add("15_envelope", "trailing_spaces", "4 0   \n0 0   \n", raw=True)
    suite.add("15_envelope", "blank_only_separators", "\n\n4 0\n\n0 0\n\n", raw=True)
    suite.add("15_envelope", "huge_leading_zero_token",
              "0" * 400 + "4 1\n" + "0" * 400 + "2 " + "0" * 400 + "3\n0 0\n", raw=True)

    suite.add("16_recursion", "deep_chain", render([(100001, chain(1, 100001))]))

    suite.add("17_memory", "many_disjoint_edges",
              render([(100001, [(2 * index - 1, 2 * index) for index in range(1, 50001)])]))

    suite.skip("18_precision",
               "the statement has only integer kid identifiers and no arithmetic result, so there is no rounding or floating point")
    suite.skip("19_collision",
               "the solution stores kid identifiers in sorted arrays and never uses a hash container, so hash collisions cannot occur")
    suite.skip("20_heuristic_trap",
               "the decision is an exact component classification with no greedy or approximate choice to trap")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
