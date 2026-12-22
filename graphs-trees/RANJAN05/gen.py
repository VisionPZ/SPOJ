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

CODE = "RANJAN05"
MAX_VILLAGES = 50000
MAX_INPUT_BYTES = 300000
MAX_OUTPUT_BYTES = 300000
SAMPLE = "3 2 3\n2 2\n"


def oracle(text):
    tokens = text.split()
    village_count = int(tokens[0])
    old_capital = int(tokens[1])
    new_capital = int(tokens[2])
    old_parent = [0] * (village_count + 1)
    cursor = 3
    for village in range(1, village_count + 1):
        if village == old_capital:
            continue
        old_parent[village] = int(tokens[cursor])
        cursor += 1
    new_parent = old_parent[:]
    chain = []
    node = new_capital
    while node != old_capital:
        chain.append(node)
        node = old_parent[node]
        if node == 0:
            raise ValueError("malformed tree input")
    chain.append(old_capital)
    for step in range(1, len(chain)):
        new_parent[chain[step]] = chain[step - 1]
    new_parent[new_capital] = 0
    answer = " ".join(str(new_parent[village])
                      for village in range(1, village_count + 1)
                      if village != new_capital)
    return answer + "\n"


def rooted_parents(village_count, root, edges):
    adjacency = [[] for _ in range(village_count + 1)]
    for first, second in edges:
        adjacency[first].append(second)
        adjacency[second].append(first)
    parent = [0] * (village_count + 1)
    stack = [root]
    parent[root] = -1
    while stack:
        village = stack.pop()
        for neighbor in adjacency[village]:
            if neighbor != parent[village]:
                parent[neighbor] = village
                stack.append(neighbor)
    parent[root] = 0
    return parent


def encode_parent(village_count, old_capital, new_capital, parent):
    body = " ".join(str(parent[village])
                    for village in range(1, village_count + 1)
                    if village != old_capital)
    return f"{village_count} {old_capital} {new_capital}\n{body}\n"


def encode(village_count, old_capital, new_capital, edges):
    return encode_parent(village_count, old_capital, new_capital,
                         rooted_parents(village_count, old_capital, edges))


def chain_edges(village_count):
    return [(village, village + 1) for village in range(1, village_count)]


def star_edges(village_count, center):
    return [(center, village) for village in range(1, village_count + 1)
            if village != center]


def tree_from_prufer(sequence, village_count):
    degree = [1] * (village_count + 1)
    for village in sequence:
        degree[village] += 1
    edges = []
    for village in sequence:
        leaf = min(candidate for candidate in range(1, village_count + 1)
                   if degree[candidate] == 1)
        edges.append((leaf, village))
        degree[leaf] -= 1
        degree[village] -= 1
    remaining = [candidate for candidate in range(1, village_count + 1)
                 if degree[candidate] == 1]
    edges.append((remaining[0], remaining[1]))
    return edges


def all_trees(village_count):
    if village_count == 2:
        yield [(1, 2)]
        return
    for sequence in itertools.product(range(1, village_count + 1),
                                      repeat=village_count - 2):
        yield tree_from_prufer(sequence, village_count)


def exhaustive_inputs():
    counter = 0
    for village_count in range(2, 5):
        for edges in all_trees(village_count):
            for new_capital in range(2, village_count + 1):
                counter += 1
                yield (f"c{counter:03d}",
                       encode(village_count, 1, new_capital, edges))


def random_tree_edges(rng, village_count):
    return [(rng.randint(1, village - 1), village)
            for village in range(2, village_count + 1)]


def random_block(rng, per_seed):
    village_count = rng.randint(5, per_seed)
    edges = random_tree_edges(rng, village_count)
    old_capital = rng.randint(1, village_count)
    new_capital = rng.randint(1, village_count - 1)
    if new_capital >= old_capital:
        new_capital += 1
    return encode(village_count, old_capital, new_capital, edges)


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=MAX_INPUT_BYTES,
                  max_output_bytes=MAX_OUTPUT_BYTES)

    assert oracle(SAMPLE) == "2 3\n"
    assert oracle("6 2 4\n6 1 2 4 2\n") == "6 4 1 4 2\n"
    assert oracle("2 1 2\n1\n") == "2\n"
    assert oracle("4 3 1\n3 3 1\n") == "3 1 1\n"

    suite.sample(SAMPLE)

    suite.add("02_tiny", "two_villages", "2 2 1\n2\n")

    suite.add("03_boundary", "small_root_middle",
              encode(3, 2, 1, chain_edges(3)))
    suite.add("03_boundary", "max_indices",
              encode(MAX_VILLAGES, MAX_VILLAGES, MAX_VILLAGES - 1,
                     chain_edges(MAX_VILLAGES)))
    suite.add("03_boundary", "one_below_max",
              encode(MAX_VILLAGES - 1, 1, MAX_VILLAGES - 1,
                     chain_edges(MAX_VILLAGES - 1)))
    suite.add("03_boundary", "max_degree_root",
              encode(MAX_VILLAGES, MAX_VILLAGES, 1, star_edges(MAX_VILLAGES, 1)))

    suite.add("04_structured", "chain_forward", encode(10, 1, 10, chain_edges(10)))
    suite.add("04_structured", "chain_reverse", encode(10, 10, 1, chain_edges(10)))
    suite.add("04_structured", "star_center_first", encode(10, 1, 10, star_edges(10, 1)))
    suite.add("04_structured", "star_center_last", encode(10, 10, 1, star_edges(10, 10)))
    suite.add("04_structured", "balanced_binary",
              encode(15, 1, 15, [(village // 2, village) for village in range(2, 16)]))
    double_star_edges = ([(3, village) for village in range(1, 7) if village != 3]
                         + [(9, village) for village in range(7, 13) if village != 9]
                         + [(3, 9)])
    suite.add("04_structured", "double_star", encode(12, 3, 9, double_star_edges))

    suite.add("05_adversarial", "long_chain", encode(30000, 1, 30000, chain_edges(30000)))
    suite.add("05_adversarial", "wide_star", encode(30000, 1, 30000, star_edges(30000, 1)))
    suite.add("05_adversarial", "broom",
              encode(30000, 15000, 1, chain_edges(15000)
                     + [(15000, village) for village in range(15001, 30001)]))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    suite.add("08_max_input", "chain_from_first",
              encode(MAX_VILLAGES, 1, 2, chain_edges(MAX_VILLAGES)))
    suite.add("09_max_output", "chain_from_last",
              encode(MAX_VILLAGES, 1, MAX_VILLAGES, chain_edges(MAX_VILLAGES)))

    base = "5 1 3\n1 2 3 4\n"
    suite.add("10_format", "extra_spaces", "  5   1  3  \n 1  2   3  4 \n")
    suite.add("10_format", "tabs", base.replace(" ", "\t"))
    suite.add("10_format", "carriage_returns", base.replace("\n", "\r\n"))
    suite.add("10_format", "blank_lines", "\n5 1 3\n\n1 2 3 4\n\n")
    suite.add("10_format", "mixed_separators", "5\t 1\n3\r\n1\t2 3\n4")

    suite.add("11_state", "repeated_blocks",
              encode(64, 1, 64, [(village // 2, village) for village in range(2, 65)]))
    suite.add("11_state", "periodic_comb",
              encode(60, 1, 30, [(1, village) for village in range(2, 32)]
                     + [(village - 30, village) for village in range(32, 61)]))
    suite.add("11_state", "identical_stars",
              encode(50, 1, 50, [(1, 25), (25, 50)]
                     + [(25, village) for village in range(2, 25)]
                     + [(50, village) for village in range(26, 50)]))

    suite.add("12_numeric", "max_index_star",
              encode(MAX_VILLAGES, 1, 2, star_edges(MAX_VILLAGES, MAX_VILLAGES)))
    suite.add("12_numeric", "max_index_chain",
              encode(MAX_VILLAGES, 2, 3, chain_edges(MAX_VILLAGES)))

    suite.add("13_long_run", "chain_middle_root",
              encode(MAX_VILLAGES, 25000, 1, chain_edges(MAX_VILLAGES)))

    suite.add("14_extreme", "star_last_root",
              encode(MAX_VILLAGES, 1, MAX_VILLAGES, star_edges(MAX_VILLAGES, MAX_VILLAGES)))

    suite.add("15_envelope", "no_trailing_newline", "5 1 3\n1 2 3 4", raw=True)
    suite.add("15_envelope", "leading_zeros", "00005 0001 0003\n01 02 03 04\n", raw=True)
    suite.add("15_envelope", "crlf_tabs", "5\t1\t3\r\n1\t2\t3\t4\r\n", raw=True)
    suite.add("15_envelope", "trailing_spaces", "5 1 3 \n1 2 3 4 \n", raw=True)
    suite.add("15_envelope", "blank_only_separators", "5\n1\n3\n\n1\n2\n3\n4\n", raw=True)

    suite.add("16_recursion", "deep_chain_from_last",
              encode(MAX_VILLAGES, MAX_VILLAGES, 1, chain_edges(MAX_VILLAGES)))

    suite.add("17_memory", "star_first_root",
              encode(MAX_VILLAGES, 1, MAX_VILLAGES, star_edges(MAX_VILLAGES, 1)))

    suite.add("20_heuristic_trap", "naive_parent_swap",
              encode(12, 1, 12, chain_edges(12)))

    suite.skip("18_precision",
               "all values are integer village indices; the statement has no floating point")
    suite.skip("19_collision",
               "the solution stores a tree in indexed sequences and uses no hash container")

    report = suite.write()
    print(f"generated {report['case_count']} cases with "
          f"{report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
