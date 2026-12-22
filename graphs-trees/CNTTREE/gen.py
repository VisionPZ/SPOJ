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

CODE = "CNTTREE"
SAMPLE = "2\n3 1\n0 1\n1 2\n\n6 3\n0 1\n1 2\n2 3\n2 4\n3 5\n\n"
MAX_CASES = 100
MAX_NODES = 60


def combine(left, right, cap):
    size = min(max(len(left), len(right)), cap)
    result = [0] * size
    prefix_right = 0
    prefix_left = 0
    for index in range(size):
        if index < len(right):
            prefix_right += right[index]
        left_value = left[index] if index < len(left) else 0
        right_value = right[index] if index < len(right) else 0
        result[index] = left_value * prefix_right + right_value * prefix_left
        prefix_left += left_value
    return result


def shift(poly):
    return [0] + poly


def with_nothing(poly):
    option = list(poly)
    if not option:
        option = [1]
    else:
        option[0] += 1
    return option


def branch_messages(node_count, adjacency, cap):
    root = 0
    parent = [-2] * node_count
    parent[root] = -1
    order = [root]
    for node in order:
        for neighbor in adjacency[node]:
            if parent[neighbor] == -2:
                parent[neighbor] = node
                order.append(neighbor)
    down = [None] * node_count
    for node in reversed(order):
        product = [1]
        for neighbor in adjacency[node]:
            if parent[neighbor] == node:
                product = combine(product, with_nothing(shift(down[neighbor])), cap)
        down[node] = product
    up = [None] * node_count
    for node in order:
        incoming = []
        for neighbor in adjacency[node]:
            if parent[neighbor] == node:
                incoming.append((neighbor, down[neighbor], True))
            else:
                incoming.append((neighbor, up[node], False))
        degree = len(incoming)
        prefix = [[1] for _ in range(degree + 1)]
        suffix = [[1] for _ in range(degree + 1)]
        for index in range(degree):
            prefix[index + 1] = combine(
                prefix[index], with_nothing(shift(incoming[index][1])), cap)
        for index in range(degree - 1, -1, -1):
            suffix[index] = combine(
                suffix[index + 1], with_nothing(shift(incoming[index][1])), cap)
        for index, (neighbor, message, is_child) in enumerate(incoming):
            if is_child:
                up[neighbor] = combine(prefix[index], suffix[index + 1], cap)
    return parent, down, up


def count_subtrees(node_count, limit, edges):
    adjacency = [[] for _ in range(node_count)]
    for edge_a, edge_b in edges:
        adjacency[edge_a].append(edge_b)
        adjacency[edge_b].append(edge_a)
    radius = limit // 2
    cap = radius + 1
    parent, down, up = branch_messages(node_count, adjacency, cap)

    def value(poly, height):
        return poly[height] if 0 <= height < len(poly) else 0

    even = [0] * (radius + 1)
    for center in range(node_count):
        branches = []
        for neighbor in adjacency[center]:
            if parent[neighbor] == center:
                branches.append(down[neighbor])
            else:
                branches.append(up[center])
        degree = len(branches)
        sums = [0] * degree
        for r in range(1, radius + 1):
            for index in range(degree):
                sums[index] += value(branches[index], r - 1)
            base = [1 + sums[index] - value(branches[index], r - 1)
                    for index in range(degree)]
            prefix = [1] * (degree + 1)
            suffix = [1] * (degree + 1)
            for index in range(degree):
                prefix[index + 1] = prefix[index] * base[index]
            for index in range(degree - 1, -1, -1):
                suffix[index] = suffix[index + 1] * base[index]
            total = 1
            for sum_value in sums:
                total *= 1 + sum_value
            one_top = 0
            for index in range(degree):
                one_top += (value(branches[index], r - 1)
                            * prefix[index] * suffix[index + 1])
            even[r] += total - prefix[degree] - one_top

    odd = [0] * (radius + 1)
    for node in range(1, node_count):
        for r in range(radius + 1):
            odd[r] += value(down[node], r) * value(up[node], r)

    if limit % 2 == 0:
        return node_count + sum(even[1:]) + sum(odd[:radius])
    return node_count + sum(even[1:]) + sum(odd)


def brute_count(node_count, limit, edges):
    adjacency = [[] for _ in range(node_count)]
    for edge_a, edge_b in edges:
        adjacency[edge_a].append(edge_b)
        adjacency[edge_b].append(edge_a)
    total = 0
    for mask in range(1, 1 << node_count):
        start = (mask & -mask).bit_length() - 1
        seen = 1 << start
        queue = [start]
        for node in queue:
            for neighbor in adjacency[node]:
                if (mask >> neighbor) & 1 and not (seen >> neighbor) & 1:
                    seen |= 1 << neighbor
                    queue.append(neighbor)
        if seen != mask:
            continue

        def farthest(source):
            distance = {source: 0}
            walk = [source]
            for node in walk:
                for neighbor in adjacency[node]:
                    if (mask >> neighbor) & 1 and neighbor not in distance:
                        distance[neighbor] = distance[node] + 1
                        walk.append(neighbor)
            far = max(distance, key=lambda node: distance[node])
            return far, distance[far]

        first, _ = farthest(start)
        _, diameter = farthest(first)
        if diameter <= limit:
            total += 1
    return total


def oracle(text):
    tokens = text.split()
    position = 0
    test_count = int(tokens[position])
    position += 1
    answers = []
    for _ in range(test_count):
        node_count = int(tokens[position])
        limit = int(tokens[position + 1])
        position += 2
        edges = []
        for _ in range(node_count - 1):
            edges.append((int(tokens[position]), int(tokens[position + 1])))
            position += 2
        answers.append(str(count_subtrees(node_count, limit, edges)))
    return "\n".join(answers) + "\n"


def pack(cases, blank=True, trailing=True):
    lines = [str(len(cases))]
    for node_count, limit, edges in cases:
        lines.append(f"{node_count} {limit}")
        for edge_a, edge_b in edges:
            lines.append(f"{edge_a} {edge_b}")
        if blank:
            lines.append("")
    text = "\n".join(lines)
    if not blank and trailing:
        text += "\n"
    return text


def path(node_count):
    return [(node, node + 1) for node in range(node_count - 1)]


def star(node_count, center=0):
    return [(center, node) for node in range(node_count) if node != center]


def broom(node_count, stem_length):
    edges = [(node, node + 1) for node in range(stem_length)]
    for node in range(stem_length + 1, node_count):
        edges.append((stem_length, node))
    return edges


def double_star(node_count):
    left_leaves = (node_count - 2) // 2
    edges = [(0, 1)]
    for node in range(2, 2 + left_leaves):
        edges.append((0, node))
    for node in range(2 + left_leaves, node_count):
        edges.append((1, node))
    return edges


def binary_tree(node_count):
    return [((node - 1) // 2, node) for node in range(1, node_count)]


def caterpillar(node_count):
    spine = node_count // 2
    edges = [(node, node + 1) for node in range(spine)]
    for node in range(spine + 1, node_count):
        edges.append((spine, node))
    return edges


def random_recursive(rng, node_count):
    return [(rng.randrange(node), node) for node in range(1, node_count)]


def decode_prufer(sequence, node_count):
    degree = [1] * node_count
    for value in sequence:
        degree[value] += 1
    edges = []
    for value in sequence:
        leaf = next(node for node in range(node_count) if degree[node] == 1)
        edges.append((leaf, value))
        degree[leaf] -= 1
        degree[value] -= 1
    remaining = [node for node in range(node_count) if degree[node] == 1]
    edges.append((remaining[0], remaining[1]))
    return edges


def random_prufer(rng, node_count):
    sequence = [rng.randrange(node_count) for _ in range(node_count - 2)]
    return decode_prufer(sequence, node_count)


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=1, max_output_bytes=1)

    assert oracle(SAMPLE) == "5\n23\n"
    random_source = random.Random(7)
    for _ in range(40):
        node_count = random_source.randint(2, 9)
        limit = random_source.randint(1, node_count - 1)
        edges = random_recursive(random_source, node_count)
        assert count_subtrees(node_count, limit, edges) == brute_count(node_count, limit, edges)
    assert count_subtrees(60, 59, star(60)) == 2 ** 59 + 59
    assert count_subtrees(4, 1, path(4)) == 7
    assert count_subtrees(4, 3, path(4)) == 10

    suite.sample(SAMPLE)

    suite.add("02_tiny", "single_edge", pack([(2, 1, [(0, 1)])]))
    suite.add("02_tiny", "three_path", pack([(3, 1, path(3))]))
    suite.add("02_tiny", "star_three", pack([(4, 1, star(4))]))
    suite.add("02_tiny", "four_path", pack([(4, 2, path(4))]))
    suite.add("02_tiny", "two_repeated", pack([(2, 1, [(1, 0)]), (2, 1, [(0, 1)])]))

    suite.add("03_boundary", "min_nodes", pack([(2, 1, [(0, 1)])] * 2))
    suite.add("03_boundary", "chain_k_one", pack([(60, 1, path(60))]))
    suite.add("03_boundary", "chain_k_max", pack([(60, 59, path(60))]))
    suite.add("03_boundary", "star_k_one", pack([(60, 1, star(60))]))
    suite.add("03_boundary", "star_k_max", pack([(60, 59, star(60))]))
    suite.add("03_boundary", "endpoint_edges", pack([(60, 30, [(59, 58)] + path(59))]))

    suite.add("04_structured", "chain_ascending", pack([(60, 58, path(60))]))
    suite.add("04_structured", "chain_descending",
              pack([(60, 58, [(b, a) for a, b in path(60)])]))
    suite.add("04_structured", "star_center_zero", pack([(60, 2, star(60, 0))]))
    suite.add("04_structured", "star_center_last", pack([(60, 2, star(60, 59))]))
    suite.add("04_structured", "binary_heap", pack([(60, 12, binary_tree(60))]))
    suite.add("04_structured", "caterpillar", pack([(60, 15, caterpillar(60))]))

    suite.add("05_adversarial", "star_wide", pack([(60, 30, star(60))]))
    suite.add("05_adversarial", "chain_deep", pack([(60, 30, path(60))]))
    suite.add("05_adversarial", "broom", pack([(60, 20, broom(60, 30))]))
    suite.add("05_adversarial", "double_star", pack([(60, 3, double_star(60))]))
    suite.add("05_adversarial", "binary_wide", pack([(60, 8, binary_tree(60))]))
    suite.add("05_adversarial", "star_limit_between", pack([(60, 2, star(60, 17))]))

    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        items = []
        for _ in range(200):
            node_count = rng.randint(2, MAX_NODES)
            limit = rng.randint(1, node_count - 1)
            if rng.random() < 0.5:
                edges = random_recursive(rng, node_count)
            else:
                edges = random_prufer(rng, node_count)
            items.append((node_count, limit, edges))
        suite.add("06_random", f"s{seed:02d}_a", pack(items[:100]), seed=seed)
        suite.add("06_random", f"s{seed:02d}_b", pack(items[100:]), seed=seed)

    exhaustive = []
    for node_count in range(2, 6):
        sequences = itertools.product(range(node_count), repeat=node_count - 2)
        for tree_index, sequence in enumerate(sequences):
            edges = decode_prufer(list(sequence), node_count)
            if node_count <= 4:
                limits = range(1, node_count)
            else:
                limits = [1 + tree_index % (node_count - 1)]
            for limit in limits:
                exhaustive.append((node_count, limit, edges))
    for chunk_index in range(0, len(exhaustive), MAX_CASES):
        chunk = exhaustive[chunk_index:chunk_index + MAX_CASES]
        suite.add("07_exhaustive", f"part{chunk_index // MAX_CASES:02d}", pack(chunk))

    rng = random.Random(99)
    max_input_cases = []
    for index in range(MAX_CASES):
        if index % 3 == 0:
            edges = path(MAX_NODES)
        elif index % 3 == 1:
            edges = star(MAX_NODES)
        else:
            edges = random_recursive(rng, MAX_NODES)
        limit = MAX_NODES - 1 if index % 2 == 0 else 1 + index % (MAX_NODES - 1)
        max_input_cases.append((MAX_NODES, limit, edges))
    max_input_text = pack(max_input_cases)
    suite.add("08_max_input", "hundred_full_cases", max_input_text)

    max_output_text = pack([(MAX_NODES, MAX_NODES - 1, star(MAX_NODES))] * MAX_CASES)
    max_output_bytes = len(oracle(max_output_text).encode("utf-8"))
    suite.add("09_max_output", "hundred_star_answers", max_output_text)

    suite.add("10_format", "blank_lines",
              "\n1\n\n6 3\n\n0 1\n1 2\n2 3\n2 4\n3 5\n\n\n")
    suite.add("10_format", "carriage_returns",
              pack([(6, 2, path(6))]).replace("\n", "\r\n"))
    suite.add("10_format", "tabs",
              pack([(6, 3, [(0, 1), (1, 2), (2, 3), (2, 4), (3, 5)])]).replace(" ", "\t"))
    suite.add("10_format", "extra_spaces",
              "  1 \n 5  2 \n 0  1 \n 1  2 \n 2  3 \n 3  4 \n")
    suite.add("10_format", "double_blank_between",
              pack([(5, 2, path(5)), (5, 3, star(5))]).replace("\n\n", "\n\n\n"))

    block_a = pack([(5, 2, path(5))])
    block_b = pack([(5, 3, star(5))])
    suite.add("11_state", "same_twice", pack([(5, 2, path(5)), (5, 2, path(5))]))
    suite.add("11_state", "mixed_blocks", block_a + block_b + block_a + block_b)
    suite.add("11_state", "repeat_many", pack([(4, 1, star(4))] * 10))

    suite.add("12_numeric", "star_max_answer", pack([(60, 59, star(60, 30))]))
    suite.add("12_numeric", "star_k_two", pack([(60, 2, star(60, 5))]))
    suite.add("12_numeric", "path_max_limit",
              pack([(60, 59, [(b, a) for a, b in path(60)])]))
    suite.add("12_numeric", "path_k_one",
              pack([(60, 1, [(b, a) for a, b in path(60)])]))
    suite.add("12_numeric", "double_star_max", pack([(60, 59, double_star(60))]))
    suite.add("12_numeric", "star_k_one", pack([(60, 1, star(60, 7))]))

    rng = random.Random(4242)
    long_run_cases = []
    for _ in range(MAX_CASES):
        node_count = MAX_NODES
        limit = rng.randint(1, node_count - 1)
        long_run_cases.append((node_count, limit, random_recursive(rng, node_count)))
    suite.add("13_long_run", "hundred_random_full", pack(long_run_cases))

    extreme_cases = []
    for index in range(MAX_CASES):
        if index % 2 == 0:
            extreme_cases.append((MAX_NODES, MAX_NODES - 1, star(MAX_NODES)))
        else:
            extreme_cases.append((MAX_NODES, MAX_NODES - 1, path(MAX_NODES)))
    suite.add("14_extreme", "combined_maxima", pack(extreme_cases))

    suite.add("15_envelope", "no_trailing_newline", "1\n2 1\n0 1", raw=True)
    suite.add("15_envelope", "leading_zeros",
              "1\n006 003\n00 01\n01 02\n02 03\n002 004\n03 005\n")
    suite.add("15_envelope", "crlf_tabs",
              "1\r\n6\t3\r\n0\t1\r\n1\t2\r\n2\t3\r\n2\t4\r\n3\t5\r\n")
    suite.add("15_envelope", "blank_only_separators",
              "\n\n\n1\n\n2 1\n\n0 1\n\n\n")
    suite.add("15_envelope", "trailing_spaces",
              "1  \n6 3  \n0 1  \n1 2  \n2 3  \n2 4  \n3 5  \n")
    suite.add("15_envelope", "huge_token",
              "1\n2 1\n0 " + "0" * 500 + "1\n")

    suite.add("16_recursion", "deepest_chain", pack([(60, 29, path(60))]))
    suite.add("16_recursion", "deep_chain_branch",
              pack([(60, 45, broom(60, 55))]))

    rng = random.Random(31337)
    memory_cases = []
    for _ in range(MAX_CASES):
        memory_cases.append((MAX_NODES, MAX_NODES - 1, binary_tree(MAX_NODES)))
    suite.add("17_memory", "hundred_full_tables", pack(memory_cases))

    suite.skip("18_precision",
               "all inputs and answers are integers, so the statement has no floating point precision case")
    suite.skip("19_collision",
               "the counting DP stores arrays indexed by node and height, with no hash container to collide")
    suite.skip("20_heuristic_trap",
               "the DP counts every connected subtree exactly, so there is no greedy choice to trap")

    suite.max_input_bytes = len(max_input_text.encode("utf-8"))
    suite.max_output_bytes = max_output_bytes
    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
