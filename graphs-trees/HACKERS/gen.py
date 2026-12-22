#!/usr/bin/env python3
import heapq
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "HACKERS"
MAX_VALUE = 10 ** 9
SAMPLE = """5 6 4
1 2 4
1 3 5
2 4 3
2 5 1
3 4 2
4 5 2
3 2
2 4
1 5
3 1
2 1 1
1 2 1
2 1
2 1 3
1 2 1000000000
2 1
2 1
1 2
-1 -1 -1
"""


def prim_tree(computer_count, links):
    adjacency = [[] for _ in range(computer_count + 1)]
    for first, second, access in links:
        adjacency[first].append((access, second))
        adjacency[second].append((access, first))
    tree = [[] for _ in range(computer_count + 1)]
    visited = [False] * (computer_count + 1)
    visited[1] = True
    heap = []
    for access, node in adjacency[1]:
        heapq.heappush(heap, (access, node, 1))
    joined = 1
    while heap and joined < computer_count:
        access, node, origin = heapq.heappop(heap)
        if visited[node]:
            continue
        visited[node] = True
        joined += 1
        tree[node].append((origin, access))
        tree[origin].append((node, access))
        for next_access, next_node in adjacency[node]:
            if not visited[next_node]:
                heapq.heappush(heap, (next_access, next_node, node))
    return tree


def solve_case(computer_count, links, queries):
    tree = prim_tree(computer_count, links)
    by_source = defaultdict(list)
    for query_index, (source, target) in enumerate(queries):
        by_source[source].append((query_index, target))
    answers = [0] * len(queries)
    best = [0] * (computer_count + 1)
    for source, waiting in by_source.items():
        stack = [(source, 0, 0)]
        while stack:
            node, origin, running = stack.pop()
            best[node] = running
            for neighbor, access in tree[node]:
                if neighbor != origin:
                    stack.append((neighbor, node, running if running > access else access))
        for query_index, target in waiting:
            answers[query_index] = best[target]
    return answers


def connected(adjacency, source, target, threshold):
    seen = [False] * len(adjacency)
    seen[source] = True
    stack = [source]
    while stack:
        node = stack.pop()
        if node == target:
            return True
        for neighbor, access in adjacency[node]:
            if access <= threshold and not seen[neighbor]:
                seen[neighbor] = True
                stack.append(neighbor)
    return seen[target]


def brute_case(computer_count, links, queries):
    adjacency = [[] for _ in range(computer_count + 1)]
    for first, second, access in links:
        adjacency[first].append((second, access))
        adjacency[second].append((first, access))
    weights = sorted({access for _, _, access in links})
    answers = []
    for source, target in queries:
        if source == target:
            answers.append(0)
            continue
        for weight in weights:
            if connected(adjacency, source, target, weight):
                answers.append(weight)
                break
    return answers


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position + 2 < len(tokens):
        computer_count = int(tokens[position])
        link_count = int(tokens[position + 1])
        hacker_count = int(tokens[position + 2])
        position += 3
        if computer_count == -1:
            break
        links = []
        for _ in range(link_count):
            first = int(tokens[position])
            second = int(tokens[position + 1])
            access = int(tokens[position + 2])
            position += 3
            links.append((first, second, access))
        queries = []
        for _ in range(hacker_count):
            source = int(tokens[position])
            target = int(tokens[position + 1])
            position += 2
            queries.append((source, target))
        lines.append(" ".join(str(value) for value in solve_case(computer_count, links, queries)))
    return "\n".join(lines) + "\n"


def case_text(computer_count, links, queries):
    parts = [f"{computer_count} {len(links)} {len(queries)}"]
    for first, second, access in links:
        parts.append(f"{first} {second} {access}")
    for source, target in queries:
        parts.append(f"{source} {target}")
    return "\n".join(parts) + "\n"


def file_text(cases):
    return "".join(cases) + "-1 -1 -1\n"


def random_tree(rng, computer_count):
    edges = {}
    for node in range(2, computer_count + 1):
        other = rng.randint(1, node - 1)
        key = (min(node, other), max(node, other))
        edges[key] = rng.randint(1, MAX_VALUE)
    return edges


def random_connected(rng, computer_count, extra, weight_cap=MAX_VALUE):
    edges = random_tree(rng, computer_count)
    max_edges = computer_count * (computer_count - 1) // 2
    target = min(max_edges, computer_count - 1 + extra)
    attempts = 0
    while len(edges) < target and attempts < target * 20:
        first = rng.randint(1, computer_count)
        second = rng.randint(1, computer_count)
        attempts += 1
        if first == second:
            continue
        key = (min(first, second), max(first, second))
        if key in edges:
            continue
        edges[key] = rng.randint(1, weight_cap)
    return [(first, second, access) for (first, second), access in edges.items()]


def random_queries(rng, computer_count, count):
    queries = []
    for _ in range(count):
        source = rng.randint(1, computer_count)
        target = rng.randint(1, computer_count)
        if source == target:
            target = target % computer_count + 1
        queries.append((source, target))
    return queries


def chain(computer_count, low, high, step):
    links = []
    for node in range(1, computer_count):
        access = low + (node * step) % (high - low + 1)
        links.append((node, node + 1, access))
    return links


def star(computer_count, low, high):
    links = []
    for node in range(2, computer_count + 1):
        links.append((1, node, low + (node * 7919) % (high - low + 1)))
    return links


def random_block(rng, per_seed):
    computer_count = rng.randint(2, 60)
    max_edges = computer_count * (computer_count - 1) // 2
    extra = rng.randint(0, min(160, max_edges - (computer_count - 1)))
    links = random_connected(rng, computer_count, extra, rng.choice([5, 1000, MAX_VALUE]))
    queries = random_queries(rng, computer_count, per_seed)
    return file_text([case_text(computer_count, links, queries)])


def exhaustive_three():
    pairs = [(1, 2), (1, 3), (2, 3)]
    cases = []
    for weight_a in (1, 2, 3):
        for weight_b in (1, 2, 3):
            for weight_c in (1, 2, 3):
                links = [(1, 2, weight_a), (1, 3, weight_b), (2, 3, weight_c)]
                queries = [(source, target) for source in (1, 2, 3) for target in (1, 2, 3)
                           if source != target]
                cases.append(case_text(3, links, queries))
    return [("triangle_weights", file_text(cases))]


def exhaustive_four():
    edges = [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)]
    queries = [(source, target) for source in (1, 2, 3, 4) for target in (1, 2, 3, 4)
               if source != target]
    cases = []
    for mask in range(1, 1 << len(edges)):
        chosen = [edges[index] for index in range(len(edges)) if (mask >> index) & 1]
        adjacency = [[] for _ in range(5)]
        for first, second in chosen:
            adjacency[first].append(second)
            adjacency[second].append(first)
        seen = {1}
        stack = [1]
        while stack:
            node = stack.pop()
            for neighbor in adjacency[node]:
                if neighbor not in seen:
                    seen.add(neighbor)
                    stack.append(neighbor)
        if len(seen) != 4:
            continue
        links = [(first, second, 1 + (index % 3)) for index, (first, second) in enumerate(chosen)]
        cases.append(case_text(4, links, queries))
    return [("all_connected_four", file_text(cases))]


def main():
    assert oracle(SAMPLE) == "2 2 4 4\n1\n1000000000 1000000000 1000000000\n"
    checker = random.Random(1234)
    for _ in range(400):
        computer_count = checker.randint(2, 6)
        max_edges = computer_count * (computer_count - 1) // 2
        extra = checker.randint(0, max_edges - (computer_count - 1))
        links = random_connected(checker, computer_count, extra, 6)
        queries = random_queries(checker, computer_count, 4)
        assert solve_case(computer_count, links, queries) == brute_case(computer_count, links, queries)

    big_links = random_connected(random.Random(77), 3000, 100000 - 2999)
    big_queries = random_queries(random.Random(78), 3000, 100000)
    big_case = case_text(3000, big_links, big_queries)
    big_input = file_text([big_case])
    big_output = oracle(big_input)

    max_input_target = len(big_input.encode("utf-8"))
    max_output_target = len(big_output.encode("utf-8"))

    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=max_input_target, max_output_bytes=max_output_target)

    suite.sample(SAMPLE)

    suite.add("02_tiny", "minimal", file_text([case_text(2, [(1, 2, 1)], [(1, 2)])]))
    suite.add("02_tiny", "two_nodes_both_ways",
              file_text([case_text(2, [(1, 2, 5)], [(2, 1), (1, 2)])]))
    suite.add("02_tiny", "three_nodes_path",
              file_text([case_text(3, [(1, 2, 7), (2, 3, 2)], [(1, 3), (3, 1), (1, 2)])]))
    suite.add("02_tiny", "unit_single_edge",
              file_text([case_text(2, [(1, 2, MAX_VALUE)], [(1, 2)])]))

    suite.add("03_boundary", "min_weight",
              file_text([case_text(2, [(1, 2, 1)], [(2, 1), (1, 2)])]))
    suite.add("03_boundary", "max_weight",
              file_text([case_text(2, [(1, 2, MAX_VALUE)], [(2, 1)])]))
    suite.add("03_boundary", "max_computers_chain",
              file_text([case_text(3000, chain(3000, 1, 1, 0), [(1, 3000), (2999, 3000), (1, 2)])]))
    suite.add("03_boundary", "two_nodes_max_weight_duplicate_query",
              file_text([case_text(2, [(1, 2, MAX_VALUE)], [(2, 1)] * 50)]))

    suite.add("04_structured", "increasing_chain",
              file_text([case_text(500, chain(500, 1, 500, 1), [(1, 500), (250, 500), (1, 250)])]))
    suite.add("04_structured", "decreasing_chain",
              file_text([case_text(500, [(node, node + 1, 500 - node) for node in range(1, 500)],
                                   [(1, 500), (400, 500)])]))
    suite.add("04_structured", "all_equal_star",
              file_text([case_text(400, star(400, 9, 9), [(2, 3), (2, 400), (399, 400)])]))
    suite.add("04_structured", "sorted_queries",
              file_text([case_text(300, chain(300, 3, 3, 0),
                                   [(index, index + 1) for index in range(1, 300)])]))
    suite.add("04_structured", "duplicate_shapes",
              file_text([case_text(150, star(150, 1, 5), [(2, 150), (2, 150), (3, 4)])] * 2))

    suite.add("05_adversarial", "long_chain",
              file_text([case_text(3000, chain(3000, 1, 1000, 1), [(1, 3000), (1500, 3000)])]))
    suite.add("05_adversarial", "wide_star",
              file_text([case_text(3000, star(3000, 1, MAX_VALUE), [(2, 3000), (2, 2999)])]))
    dense = random_connected(random.Random(5), 3000, 100000 - 2999)
    suite.add("05_adversarial", "dense_graph",
              file_text([case_text(3000, dense, [(1, 3000), (2, 2999), (1, 2)])]))
    suite.add("05_adversarial", "bottleneck_at_end",
              file_text([case_text(2000, [(node, node + 1, 1) for node in range(1, 1999)] +
                                   [(1999, 2000, MAX_VALUE)], [(1, 2000), (2, 2000)])]))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_three)
    suite.exhaustive_cases(exhaustive_four)

    suite.add("08_max_input", "full_graph", big_input, expected=big_output)

    second_big = case_text(3000, big_links[::-1], big_queries[::-1])
    suite.add("09_max_output", "two_full_cases",
              file_text([big_case, second_big]))

    suite.add("10_format", "extra_spaces",
              file_text(["  2   1   2  \n 1  2  5 \n 1  2 \n 2 1 \n"]))
    suite.add("10_format", "tabs",
              file_text(["2\t1\t1\n1\t2\t9\n1\t2\n"]))
    suite.add("10_format", "carriage_returns",
              "2 1 1\r\n1 2 4\r\n1 2\r\n-1 -1 -1\r\n")
    suite.add("10_format", "blank_lines",
              "\n2 1 1\n\n1 2 6\n\n1 2\n\n-1 -1 -1\n")

    repeated = case_text(30, chain(30, 2, 2, 0), [(1, 30), (10, 20)])
    suite.add("11_state", "same_case_twice", file_text([repeated, repeated]))
    suite.add("11_state", "mixed_blocks",
              file_text([repeated, case_text(30, star(30, 1, 4), [(2, 30)]), repeated]))
    suite.add("11_state", "many_repeats", file_text([repeated] * 8))

    suite.add("12_numeric", "max_weight_chain",
              file_text([case_text(1000, [(node, node + 1, MAX_VALUE) for node in range(1, 1000)],
                                   [(1, 1000), (500, 999)])]))
    suite.add("12_numeric", "weight_boundaries",
              file_text([case_text(4, [(1, 2, 1), (2, 3, MAX_VALUE), (3, 4, MAX_VALUE - 1)],
                                   [(1, 4), (1, 2), (2, 4)])]))
    suite.add("12_numeric", "one_and_max_mixed",
              file_text([case_text(6, [(1, 2, 1), (2, 3, MAX_VALUE), (3, 4, 1),
                                       (4, 5, MAX_VALUE), (5, 6, 1)], [(1, 6), (2, 5), (3, 4)])]))

    long_cases = [case_text(800, chain(800, 1, 800, 3), [(1, 800), (400, 800), (1, 400)])
                  for _ in range(10)]
    suite.add("13_long_run", "ten_medium", file_text(long_cases))

    extreme_links = random_connected(random.Random(9), 3000, 100000 - 2999, MAX_VALUE)
    extreme_queries = random_queries(random.Random(10), 3000, 100000)
    suite.add("14_extreme", "combined_maxima",
              file_text([case_text(3000, extreme_links, extreme_queries)]))

    suite.add("15_envelope", "no_trailing_newline", "2 1 1\n1 2 3\n1 2\n-1 -1 -1", raw=True)
    suite.add("15_envelope", "leading_zeros",
              file_text(["0002 0001 0001\n0001 0002 0007\n0001 0002\n"]))
    suite.add("15_envelope", "trailing_spaces",
              file_text(["2 1 1   \n1 2 8   \n1 2   \n"]))
    suite.add("15_envelope", "blank_only_separators",
              "2 1 1\n\n1 2 2\n\n1 2\n\n-1 -1 -1\n\n")

    suite.add("16_recursion", "deep_chain_queries_from_root",
              file_text([case_text(3000, chain(3000, 1, 3000, 2),
                                   [(1, node) for node in range(2, 3001)])]))
    memory_links = random_connected(random.Random(11), 3000, 100000 - 2999)
    suite.add("17_memory", "max_adjacency",
              file_text([case_text(3000, memory_links,
                                   [(1, node) for node in range(2, 3001)])]))

    trap_links = [(1, 3, 10), (1, 2, 1), (2, 3, 1)]
    suite.add("20_heuristic_trap", "shortest_hop_is_not_minimax",
              file_text([case_text(3, trap_links, [(1, 3), (3, 1)])]))

    suite.skip("18_precision",
               "all access values and answers are integers; the statement has no floating point")
    suite.skip("19_collision",
               "the solution scans integer arrays and uses no hash container, so keys cannot collide")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
