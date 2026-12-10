#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while not (REPO / "skills/spoj/tools/spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills/spoj/tools"))
from spoj_hardcases import Suite

ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz+/"
MAX_SOURCES = 500000


def encode64(value):
    if value == 0:
        return "0"
    digits = []
    while value > 0:
        digits.append(ALPHABET[value % 64])
        value //= 64
    return "".join(reversed(digits))


def decode64(token):
    value = 0
    for character in token:
        value = value * 64 + ALPHABET.index(character)
    return value


def parse(text):
    tokens = text.split()
    cursor = 0
    cases = []
    while cursor < len(tokens):
        source_count = decode64(tokens[cursor])
        confluence_count = decode64(tokens[cursor + 1])
        cursor += 2
        records = []
        for _ in range(source_count + confluence_count):
            records.append((decode64(tokens[cursor]), decode64(tokens[cursor + 1])))
            cursor += 2
        cases.append((source_count, confluence_count, records))
    return cases


def ranks_for_case(source_count, confluence_count, records):
    total_nodes = source_count + confluence_count
    parent = []
    length = []
    for downstream, distance in records:
        parent.append(downstream - 1)
        length.append(distance)

    def parent_node(node):
        label = parent[node]
        if label == -1:
            return -1
        return source_count + label

    children = [[] for _ in range(total_nodes)]
    for node in range(total_nodes):
        downstream = parent_node(node)
        if downstream != -1:
            children[downstream].append(node)
    order = []
    stack = [node for node in range(total_nodes) if parent_node(node) == -1]
    while stack:
        node = stack.pop()
        order.append(node)
        stack.extend(children[node])
    reverse_order = order[::-1]
    flow = [0] * total_nodes
    distance_to_sea = [0] * total_nodes
    for node in order:
        downstream = parent_node(node)
        distance_to_sea[node] = length[node] + (0 if downstream == -1 else distance_to_sea[downstream])
    for node in reverse_order:
        if node >= source_count:
            flow[node] = min(flow[child] + length[child] for child in children[node])
    ranks = [0] * source_count
    for threshold in sorted(set(distance_to_sea[node] for node in range(source_count))):
        is_short = [False] * total_nodes
        long_count = 0
        for node in reverse_order:
            if node < source_count:
                is_short[node] = length[node] <= threshold
                if not is_short[node]:
                    long_count += 1
            else:
                if all(is_short[child] for child in children[node]):
                    if flow[node] + length[node] <= threshold:
                        is_short[node] = True
                    else:
                        is_short[node] = False
                        long_count += 1
                else:
                    is_short[node] = False
        for node in range(source_count):
            if distance_to_sea[node] == threshold:
                ranks[node] = long_count + 1
    return ranks


def oracle(text):
    answers = []
    for source_count, confluence_count, records in parse(text):
        answers.extend(str(value) for value in ranks_for_case(source_count, confluence_count, records))
    return "\n".join(answers) + "\n"


SAMPLE = """6 2
0 81
2 AZ
2 Ay
1 5F
1 4n
0 Bz
0 5X
0 11
6 3
1 GN
2 fQ
1 CW
3 B6
0 h/
3 CJ
2 1a
0 Qa
0 U
"""
SAMPLE_OUT = """5
2
1
3
4
1
1
1
3
6
1
4
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("2 0\n0 10\n0 20\n") == "2\n1\n"
assert oracle("1 0\n0 10\n") == "1\n"
assert encode64(0) == "0" and encode64(63) == "/" and decode64("Az") == 701
assert len(SAMPLE_OUT.splitlines()) == 12


def case_text(source_count, confluence_count, records):
    lines = [f"{encode64(source_count)} {encode64(confluence_count)}"]
    lines.extend(f"{encode64(downstream)} {encode64(distance)}"
                 for downstream, distance in records)
    return "\n".join(lines) + "\n"


def star_case(source_count):
    records = [(0, index + 1) for index in range(source_count)]
    return case_text(source_count, 0, records)


def star_answers(source_count):
    return "".join(f"{source_count - index}\n" for index in range(source_count))


def caterpillar_case(source_count, base):
    confluence_count = source_count - 1
    records = []
    for index in range(source_count):
        if index < 2:
            records.append((1, base + 1))
        else:
            records.append((index, base + index))
    for index in range(1, confluence_count + 1):
        downstream = 0 if index == confluence_count else index + 1
        records.append((downstream, 1))
    return case_text(source_count, confluence_count, records)


def perfect_tree(source_count):
    confluence_count = source_count - 1
    total_nodes = source_count + confluence_count
    parent = [-1] * total_nodes
    nodes = list(range(source_count))
    next_node = source_count
    while len(nodes) > 1:
        new_level = []
        position = 0
        while position + 1 < len(nodes):
            parent[nodes[position]] = next_node
            parent[nodes[position + 1]] = next_node
            new_level.append(next_node)
            next_node += 1
            position += 2
        if position < len(nodes):
            new_level.append(nodes[position])
        nodes = new_level
    records = []
    for node in range(total_nodes):
        downstream = parent[node]
        records.append((0 if downstream == -1 else downstream - source_count + 1, 1))
    return case_text(source_count, confluence_count, records)


def random_full_tree(rng, source_count):
    confluence_count = source_count - 1
    total_nodes = source_count + confluence_count
    parent = [-1] * total_nodes
    nodes = list(range(source_count))
    next_node = source_count
    while len(nodes) > 1:
        rng.shuffle(nodes)
        new_level = []
        position = 0
        while position + 1 < len(nodes):
            parent[nodes[position]] = next_node
            parent[nodes[position + 1]] = next_node
            new_level.append(next_node)
            next_node += 1
            position += 2
        if position < len(nodes):
            new_level.append(nodes[position])
        nodes = new_level
    records = []
    for node in range(total_nodes):
        downstream = parent[node]
        records.append((0 if downstream == -1 else downstream - source_count + 1,
                        rng.randint(1, 1000000000)))
    return case_text(source_count, confluence_count, records)


def exhaustive_cases():
    cases = []
    for source_count in (1, 2, 3):
        confluence_count = source_count - 1
        total_nodes = source_count + confluence_count
        for length_bits in range(1 << total_nodes):
            records = []
            for node in range(source_count):
                distance = 1 + ((length_bits >> node) & 1)
                if source_count == 1:
                    downstream = 0
                elif source_count == 2:
                    downstream = 1
                else:
                    downstream = 1 if node < 2 else 2
                records.append((downstream, distance))
            for index in range(confluence_count):
                node = source_count + index
                distance = 1 + ((length_bits >> node) & 1)
                downstream = 0 if index == confluence_count - 1 else index + 2
                records.append((downstream, distance))
            label = f"n{source_count}_b{length_bits:02d}"
            cases.append((label, case_text(source_count, confluence_count, records)))
    return cases


def build():
    suite = Suite("FN16RIVER", oracle, ROOT, level=2,
                  max_input_bytes=8800000, max_output_bytes=3500000)
    suite.sample(SAMPLE)

    suite.add("02_tiny", "one_source", "1 0\n0 1\n1 0\n0 2\n")
    suite.add("02_tiny", "two_seas", star_case(2))
    suite.add("02_tiny", "zero_length_none", "1 0\n0 1\n\n")

    suite.add("03_boundary", "max_source_length", case_text(
        2, 0, [(0, 1000000000), (0, 1)]))
    suite.add("03_boundary", "max_depth", caterpillar_case(2000, 20))

    suite.add("04_structured", "equal_star", case_text(
        5, 0, [(0, 7)] * 5))
    suite.add("04_structured", "increasing_star", star_case(6))
    suite.add("04_structured", "perfect_tree", perfect_tree(16))
    suite.add("04_structured", "two_equal_branches", case_text(
        4, 3, [(1, 1), (1, 1), (2, 1), (2, 1), (3, 1), (3, 1), (0, 1)]))

    suite.add("05_adversarial", "deep_caterpillar", caterpillar_case(1000, 1000000000))

    suite.random_cases(lambda rng, count: random_full_tree(rng, rng.randint(2, 30)),
                       seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_cases)

    suite.add("08_max_input", "max_caterpillar", caterpillar_case(MAX_SOURCES, 20000000),
              expected="1\n" * MAX_SOURCES)
    suite.add("09_max_output", "max_star", star_case(MAX_SOURCES),
              expected=star_answers(MAX_SOURCES))

    suite.add("10_format", "crlf_tabs", "2 0\r\n\r\n0\t10\r\n0 20\r\n")
    suite.add("10_format", "blank_separators", "\n\n1 0\n\n0 5\n\n")

    suite.add("11_state", "repeated_case", star_case(7) + star_case(7))
    suite.add("11_state", "mixed_case", star_case(3) + caterpillar_case(4, 10) + star_case(3),
              expected="3\n2\n1\n" + "1\n" * 4 + "3\n2\n1\n")

    suite.add("12_numeric", "max_lengths", case_text(
        3, 2, [(1, 1000000000), (1, 1000000000), (2, 1000000000),
               (0, 1000000000), (1, 1000000000)]))
    suite.add("12_numeric", "max_chain", caterpillar_case(300, 900000000))

    suite.add("13_long_run", "long_caterpillar", caterpillar_case(200000, 40000000),
              expected="1\n" * 200000)
    suite.add("14_extreme", "combined_maxima",
              caterpillar_case(MAX_SOURCES, 30000000) + star_case(MAX_SOURCES),
              expected="1\n" * MAX_SOURCES + star_answers(MAX_SOURCES))

    suite.add("15_envelope", "no_trailing_newline", "2 0\n0 10\n0 20", raw=True)
    suite.add("15_envelope", "tabs_crlf", "\t1\t0\r\n\r\n0\t9\r\n")

    suite.add("16_recursion", "deep_recursion_chain", caterpillar_case(200000, 60000000),
              expected="1\n" * 200000)
    suite.add("17_memory", "maximum_tree", perfect_tree(262144),
              expected="1\n" * 262144)
    suite.skip("18_precision", "section lengths and ranks are integers, so the statement has no floating-point value")
    suite.skip("19_collision", "the statement uses arrays indexed by node number and never hashes a key")
    suite.skip("20_heuristic_trap", "the ranking rule is exact and the sweep examines every confluence state")

    report = suite.write()
    print(f"FN16RIVER suite cases={report['case_count']} classes={len(report['classes'])}")


if __name__ == "__main__":
    build()
