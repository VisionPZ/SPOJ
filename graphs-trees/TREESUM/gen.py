#!/usr/bin/env python3
import heapq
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

CODE = "TREESUM"
MOD = 1000000007
SAMPLE = "2\n3 2\n0 1\n1 2\n\n3 3\n0 1\n0 2\n"
MAX_NODES = 20000
MAX_CASES = 10
BRUTE_LIMIT = 300


def parse(text):
    tokens = text.split()
    cursor = 0
    case_total = int(tokens[cursor]); cursor += 1
    cases = []
    for _ in range(case_total):
        node_count = int(tokens[cursor]); power = int(tokens[cursor + 1]); cursor += 2
        edges = []
        for _ in range(node_count - 1):
            first = int(tokens[cursor]); second = int(tokens[cursor + 1]); cursor += 2
            edges.append((first, second))
        cases.append((node_count, power, edges))
    return cases


def brute_case(node_count, power, edges):
    adjacency = [[] for _ in range(node_count)]
    for first, second in edges:
        adjacency[first].append(second)
        adjacency[second].append(first)
    answers = []
    for root in range(node_count):
        level = [-1] * node_count
        level[root] = 1
        queue = [root]
        head = 0
        while head < len(queue):
            current = queue[head]; head += 1
            for neighbor in adjacency[current]:
                if level[neighbor] == -1:
                    level[neighbor] = level[current] + 1
                    queue.append(neighbor)
        total = 0
        for value in level:
            total = (total + pow(value, power, MOD)) % MOD
        answers.append(total)
    return answers


def shift_upward(row, comb, width):
    shifted = [0] * width
    for term in range(width):
        acc = 0
        for source in range(term + 1):
            acc += comb[term][source] * row[source]
        shifted[term] = acc % MOD
    return shifted


def reroot_case(node_count, power, edges):
    adjacency = [[] for _ in range(node_count)]
    for first, second in edges:
        adjacency[first].append(second)
        adjacency[second].append(first)
    width = power + 1
    comb = [[0] * width for _ in range(width)]
    for row in range(width):
        comb[row][0] = 1
        for column in range(1, row + 1):
            comb[row][column] = (comb[row - 1][column - 1] + comb[row - 1][column]) % MOD
    parent = [-2] * node_count
    parent[0] = -1
    order = [0]
    for current in order:
        for neighbor in adjacency[current]:
            if parent[neighbor] == -2:
                parent[neighbor] = current
                order.append(neighbor)
    down = [[0] * width for _ in range(node_count)]
    for current in reversed(order):
        current_row = down[current]
        current_row[0] = 1
        for child in adjacency[current]:
            if parent[child] != current:
                continue
            shifted = shift_upward(down[child], comb, width)
            for term in range(width):
                current_row[term] = (current_row[term] + shifted[term]) % MOD
    full = [[0] * width for _ in range(node_count)]
    full[0] = down[0][:]
    for current in order:
        current_row = full[current]
        for child in adjacency[current]:
            if parent[child] != current:
                continue
            inside = shift_upward(down[child], comb, width)
            outside = [(current_row[term] - inside[term]) % MOD for term in range(width)]
            shifted_outside = shift_upward(outside, comb, width)
            child_row = full[child]
            for term in range(width):
                child_row[term] = (down[child][term] + shifted_outside[term]) % MOD
    answers = []
    for root in range(node_count):
        root_row = full[root]
        total = 0
        for term in range(width):
            total = (total + comb[power][term] * root_row[term]) % MOD
        answers.append(total)
    return answers


def oracle(text):
    lines = []
    for node_count, power, edges in parse(text):
        if node_count <= BRUTE_LIMIT:
            answers = brute_case(node_count, power, edges)
        else:
            answers = reroot_case(node_count, power, edges)
        for answer in answers:
            lines.append(str(answer))
        lines.append("")
    return "\n".join(lines) + "\n"


def render(entries, blank=True):
    lines = [str(len(entries))]
    for node_count, power, edges in entries:
        lines.append(f"{node_count} {power}")
        for first, second in edges:
            lines.append(f"{first} {second}")
        if blank:
            lines.append("")
    return "\n".join(lines) + "\n"


def path_tree(node_count):
    return [(index, index + 1) for index in range(node_count - 1)]


def star_tree(node_count, center=0):
    return [(center, node) for node in range(node_count) if node != center]


def broom_tree(node_count, handle):
    edges = [(index, index + 1) for index in range(handle - 1)]
    edges += [(handle - 1, node) for node in range(handle, node_count)]
    return edges


def binary_tree(node_count):
    return [((node - 1) // 2, node) for node in range(1, node_count)]


def caterpillar_tree(node_count):
    spine = max(2, node_count // 2)
    edges = [(index, index + 1) for index in range(spine - 1)]
    for node in range(spine, node_count):
        edges.append(((node - spine) % spine, node))
    return edges


def random_tree(rng, node_count):
    return [(node, rng.randrange(node)) for node in range(1, node_count)]


def all_labeled_trees(node_count):
    if node_count == 1:
        yield []
        return
    if node_count == 2:
        yield [(0, 1)]
        return
    for sequence in itertools.product(range(node_count), repeat=node_count - 2):
        degree = [1] * node_count
        for value in sequence:
            degree[value] += 1
        leaves = [node for node in range(node_count) if degree[node] == 1]
        heapq.heapify(leaves)
        edges = []
        for value in sequence:
            leaf = heapq.heappop(leaves)
            edges.append((leaf, value))
            degree[leaf] -= 1
            degree[value] -= 1
            if degree[value] == 1:
                heapq.heappush(leaves, value)
        remaining = [node for node in range(node_count) if degree[node] == 1]
        edges.append((remaining[0], remaining[1]))
        yield edges


def exhaustive_entries():
    entries = []
    for node_count in range(1, 6):
        for edges in all_labeled_trees(node_count):
            for power in (1, 2):
                entries.append((node_count, power, edges))
    return entries


def exhaustive_blocks():
    entries = exhaustive_entries()
    for start in range(0, len(entries), 25):
        yield f"trees_{start:03d}", render(entries[start:start + 25], blank=False)


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=2000000, max_output_bytes=2000000)

    assert oracle(SAMPLE) == "14\n9\n14\n\n17\n36\n36\n\n"
    assert brute_case(3, 2, path_tree(3)) == [14, 9, 14]
    checker = random.Random(1234567)
    for _ in range(300):
        node_count = checker.randint(1, 9)
        power = checker.randint(1, 6)
        edges = random_tree(checker, node_count)
        assert brute_case(node_count, power, edges) == reroot_case(node_count, power, edges), (node_count, power, edges)

    suite.sample(SAMPLE)

    suite.add_many("02_tiny", [
        render([(1, 1, [])]),
        render([(1, 200, [])]),
        render([(2, 1, [(0, 1)])]),
        render([(2, 200, [(0, 1)])]),
        render([(3, 1, path_tree(3))]),
    ])

    suite.add_many("03_boundary", [
        render([(1, 2, [])]),
        render([(MAX_NODES, 1, star_tree(MAX_NODES))]),
        render([(2, 199, [(1, 0)])]),
        render([(3, 200, [(0, 2), (2, 1)])]),
        render([(1, 199, [])]),
    ])

    suite.add_many("04_structured", [
        render([(120, 5, path_tree(120))]),
        render([(120, 5, star_tree(120, 0))]),
        render([(120, 5, star_tree(120, 119))]),
        render([(127, 5, binary_tree(127))]),
        render([(120, 6, caterpillar_tree(120))]),
        render([(120, 4, path_tree(120)[::-1])]),
    ])

    suite.add_many("05_adversarial", [
        render([(5000, 3, path_tree(5000))]),
        render([(5000, 3, star_tree(5000))]),
        render([(5000, 3, broom_tree(5000, 2500))]),
        render([(4095, 3, binary_tree(4095))]),
        render([(5000, 2, star_tree(5000, 2500))]),
    ])

    def random_block(rng, per_seed):
        entries = []
        for _ in range(per_seed):
            node_count = rng.randint(1, 12)
            power = rng.randint(1, 8)
            entries.append((node_count, power, random_tree(rng, node_count)))
        return render(entries, blank=rng.random() < 0.5)

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_blocks)

    rng = random.Random(424242)
    suite.add("08_max_input", "ten_trees",
              render([(MAX_NODES, 1, random_tree(rng, MAX_NODES)) for _ in range(MAX_CASES)]))

    suite.add("09_max_output", "ten_paths",
              render([(MAX_NODES, 2, path_tree(MAX_NODES)) for _ in range(MAX_CASES)]))

    suite.add_many("10_format", [
        " 2 \n 3 2 \n 0 1 \n 1 2 \n\n 1 5 \n",
        "2\n3 2\n0 1\n1 2\n\n3 3\n0 1\n0 2\n\n\n\n",
        "1\n3 2\n0 1\n1 2\n".replace("\n", "\t") + "\n",
        "2\r\n1 2\r\n\r\n2 2\r\n0 1\r\n",
        "2\n1 1\n\n1 1\n",
    ])

    block_a = (50, 4, path_tree(50))
    block_b = (50, 4, star_tree(50))
    suite.add_many("11_state", [
        render([block_a, block_a]),
        render([block_a, block_b, block_a, block_b]),
        render([block_a] * 10),
    ])

    rng = random.Random(987654321)
    suite.add_many("12_numeric", [
        render([(200, 200, path_tree(200))]),
        render([(1000, 50, random_tree(rng, 1000))]),
        render([(300, 120, star_tree(300))]),
        render([(2, 198, [(1, 0)])]),
        render([(MAX_NODES, 1, path_tree(MAX_NODES)[::-1])]),
    ])

    suite.add("13_long_run", "ten_stars",
              render([(MAX_NODES, 1, star_tree(MAX_NODES, center))
                      for center in range(MAX_CASES)]))

    suite.add("14_extreme", "ten_brooms",
              render([(MAX_NODES, 2, broom_tree(MAX_NODES, 10000 + index))
                      for index in range(MAX_CASES)]))

    suite.add("15_envelope", "no_trailing_newline", "1\n3 2\n0 1\n1 2", raw=True)
    suite.add("15_envelope", "tabs", "1\n3\t2\n0\t1\n1\t2\n")
    suite.add("15_envelope", "leading_zeros", "1\n0003 0002\n0000 0001\n0001 0002\n")
    suite.add("15_envelope", "crlf", "1\r\n3 2\r\n0 1\r\n1 2\r\n")
    suite.add("15_envelope", "trailing_spaces", "1 \n3 2 \n0 1 \n1 2 \n")
    suite.add("15_envelope", "blank_separators", "\n\n1\n\n3 2\n\n0 1\n\n1 2\n\n")
    suite.add("15_envelope", "long_zero_token", "1\n" + "0" * 30 + "3 2\n0 1\n1 2\n")

    suite.add("16_recursion", "deep_chain",
              render([(MAX_NODES, 1, path_tree(MAX_NODES))]))

    rng = random.Random(31415)
    suite.add("17_memory", "wide_moments",
              render([(MAX_NODES, 20, random_tree(rng, MAX_NODES))]))

    suite.skip("18_precision",
               "The statement asks for integer sums modulo 1000000007; there is no floating point.")
    suite.skip("19_collision",
               "The solution indexes flat arrays by node and term; it uses no hash container.")
    suite.skip("20_heuristic_trap",
               "The rerooting computes every root exactly; there is no greedy or approximate choice.")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
