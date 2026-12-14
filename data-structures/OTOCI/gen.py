#!/usr/bin/env python3
import itertools
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite, normalized

SAMPLE = (
    "5\n"
    "4 2 4 5 6\n"
    "10\n"
    "excursion 1 1\n"
    "excursion 1 2\n"
    "bridge 1 2\n"
    "excursion 1 2\n"
    "bridge 3 4\n"
    "bridge 3 5\n"
    "excursion 4 5\n"
    "bridge 1 3\n"
    "excursion 2 4\n"
    "excursion 2 5\n"
)

SAMPLE_2 = (
    "6\n"
    "1 2 3 4 5 6\n"
    "10\n"
    "bridge 1 2\n"
    "bridge 2 3\n"
    "bridge 4 5\n"
    "excursion 1 3\n"
    "excursion 1 5\n"
    "bridge 3 4\n"
    "excursion 1 5\n"
    "penguins 3 10\n"
    "excursion 1 3\n"
    "bridge 1 5\n"
)


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    position = 0
    n = int(tokens[position])
    position += 1
    values = [0] + [int(tokens[position + index]) for index in range(n)]
    position += n
    q = int(tokens[position])
    position += 1
    commands = []
    adjacency = [[] for _ in range(n + 1)]
    union = list(range(n + 1))

    def find(x):
        while union[x] != x:
            union[x] = union[union[x]]
            x = union[x]
        return x

    for _ in range(q):
        operation = tokens[position]
        position += 1
        a = int(tokens[position])
        b = int(tokens[position + 1])
        position += 2
        commands.append((operation, a, b))
        if operation == "bridge":
            root_a = find(a)
            root_b = find(b)
            if root_a != root_b:
                union[root_a] = root_b
                adjacency[a].append(b)
                adjacency[b].append(a)

    parent = [0] * (n + 1)
    depth = [0] * (n + 1)
    prefix = [0] * (n + 1)
    tin = [0] * (n + 1)
    tout = [0] * (n + 1)
    seen = [False] * (n + 1)
    timer = 0
    for root in range(1, n + 1):
        if seen[root]:
            continue
        seen[root] = True
        prefix[root] = values[root]
        tin[root] = timer
        timer += 1
        stack = [(root, 0)]
        while stack:
            node, index = stack[-1]
            if index < len(adjacency[node]):
                neighbour = adjacency[node][index]
                stack[-1] = (node, index + 1)
                if not seen[neighbour]:
                    seen[neighbour] = True
                    parent[neighbour] = node
                    depth[neighbour] = depth[node] + 1
                    prefix[neighbour] = prefix[node] + values[neighbour]
                    tin[neighbour] = timer
                    timer += 1
                    stack.append((neighbour, 0))
            else:
                tout[node] = timer - 1
                stack.pop()

    levels = max(1, n.bit_length())
    jump = [parent[:]]
    for _ in range(1, levels):
        previous = jump[-1]
        jump.append([previous[previous[v]] for v in range(n + 1)])

    def lca(a, b):
        if depth[a] < depth[b]:
            a, b = b, a
        difference = depth[a] - depth[b]
        bit = 0
        while difference:
            if difference & 1:
                a = jump[bit][a]
            difference >>= 1
            bit += 1
        if a == b:
            return a
        for level in range(levels - 1, -1, -1):
            if jump[level][a] != jump[level][b]:
                a = jump[level][a]
                b = jump[level][b]
        return parent[a]

    fenwick = [0] * (n + 2)

    def bit_add(index, delta):
        index += 1
        while index <= n:
            fenwick[index] += delta
            index += index & -index

    def bit_sum(index):
        index += 1
        total = 0
        while index > 0:
            total += fenwick[index]
            index -= index & -index
        return total

    def range_add(left, right, delta):
        bit_add(left, delta)
        if right + 1 < n:
            bit_add(right + 1, -delta)

    union = list(range(n + 1))
    current = values[:]
    lines = []
    for operation, a, b in commands:
        if operation == "bridge":
            if find(a) == find(b):
                lines.append("no")
            else:
                union[find(a)] = find(b)
                lines.append("yes")
        elif operation == "penguins":
            delta = b - current[a]
            if delta:
                range_add(tin[a], tout[a], delta)
                current[a] = b
        else:
            if find(a) != find(b):
                lines.append("impossible")
            else:
                ancestor = lca(a, b)
                total = (prefix[a] + bit_sum(tin[a]) + prefix[b] + bit_sum(tin[b])
                         - 2 * (prefix[ancestor] + bit_sum(tin[ancestor]))
                         + current[ancestor])
                lines.append(str(total))
    return "\n".join(lines) + "\n" if lines else ""


def brute(text):
    tokens = text.split()
    if not tokens:
        return ""
    position = 0
    n = int(tokens[position])
    position += 1
    values = [0] + [int(tokens[position + index]) for index in range(n)]
    position += n
    adjacency = [[] for _ in range(n + 1)]
    q = int(tokens[position])
    position += 1
    lines = []
    for _ in range(q):
        operation = tokens[position]
        position += 1
        a = int(tokens[position])
        b = int(tokens[position + 1])
        position += 2
        if operation == "bridge":
            if path(adjacency, values, a, b) is None:
                adjacency[a].append(b)
                adjacency[b].append(a)
                lines.append("yes")
            else:
                lines.append("no")
        elif operation == "penguins":
            values[a] = b
        else:
            total = path(adjacency, values, a, b)
            lines.append("impossible" if total is None else str(total))
    return "\n".join(lines) + "\n" if lines else ""


def path(adjacency, values, start, goal):
    previous = {start: 0}
    pending = deque([start])
    while pending:
        node = pending.popleft()
        if node == goal:
            break
        for neighbour in adjacency[node]:
            if neighbour not in previous:
                previous[neighbour] = node
                pending.append(neighbour)
    if goal not in previous:
        return None
    total = 0
    node = goal
    while node:
        total += values[node]
        node = previous[node]
    return total


def document(n, values, lines):
    return (f"{n}\n" + " ".join(map(str, values))
            + f"\n{len(lines)}\n" + "".join(line + "\n" for line in lines))


def random_document(rng, n, q, max_value=1000):
    values = [rng.randint(0, max_value) for _ in range(n)]
    lines = []
    for _ in range(q):
        roll = rng.random()
        if roll < 0.40 and n > 1:
            a = rng.randint(1, n)
            b = rng.randint(1, n)
            while b == a:
                b = rng.randint(1, n)
            lines.append(f"bridge {a} {b}")
        elif roll < 0.55:
            lines.append(f"penguins {rng.randint(1, n)} {rng.randint(0, max_value)}")
        else:
            lines.append(f"excursion {rng.randint(1, n)} {rng.randint(1, n)}")
    return document(n, values, lines)


def heavy_document(rng, n=30000, q=300000):
    values = [rng.randint(0, 1000) for _ in range(n)]
    lines = []
    group = 3000
    groups = [list(range(start, min(start + group, n + 1)))
              for start in range(1, n + 1, group)]
    for part in groups:
        for index in range(len(part) - 1):
            lines.append(f"bridge {part[index]} {part[index + 1]}")
    for index in range(1, len(groups)):
        lines.append(f"bridge {groups[index - 1][-1]} {groups[index][0]}")
    while len(lines) < q:
        roll = rng.random()
        if roll < 0.50:
            lines.append(f"excursion {rng.randint(1, n)} {rng.randint(1, n)}")
        elif roll < 0.80:
            lines.append(f"penguins {rng.randint(1, n)} {rng.randint(0, 1000)}")
        else:
            a = rng.randint(1, n)
            b = rng.randint(1, n)
            while b == a:
                b = rng.randint(1, n)
            lines.append(f"bridge {a} {b}")
    return document(n, values, lines[:q])


assert oracle(SAMPLE) == (
    "4\nimpossible\nyes\n6\nyes\nyes\n15\nyes\n15\n16\n"
)
assert oracle(SAMPLE_2) == (
    "yes\nyes\nyes\n6\nimpossible\nyes\n15\n13\nno\n"
)
assert brute(SAMPLE) == oracle(SAMPLE)
assert brute(SAMPLE_2) == oracle(SAMPLE_2)

for trial in range(300):
    checker = random.Random(9100 + trial)
    text = random_document(checker, checker.randint(1, 10), checker.randint(1, 60))
    assert oracle(text) == brute(text), text

generator = random.Random(20261214)

MAX_INPUT = heavy_document(generator, 30000, 300000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT = document(30000, [generator.randint(0, 1000) for _ in range(30000)],
                      [f"excursion {1 + index % 30000} {1 + (index * 7919 + 1) % 30000}"
                       for index in range(300000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

MAX_SUM = document(30000, [1000] * 30000,
                   [f"bridge {i} {i + 1}" for i in range(1, 30000)]
                   + ["excursion 1 30000", "excursion 30000 1", "penguins 1 0",
                      "excursion 1 30000", "penguins 15000 1000", "excursion 30000 15000"])
MAX_SUM_EXPECTED = oracle(MAX_SUM)

PRECISION = document(30000, [1000] * 16777 + [216] + [0] * (30000 - 16778),
                     [f"bridge {i} {i + 1}" for i in range(1, 30000)]
                     + ["excursion 1 16778", "excursion 16778 1", "penguins 16778 1000",
                        "excursion 1 16778"])
PRECISION_EXPECTED = oracle(PRECISION)
assert "16777216" in PRECISION_EXPECTED

planned = []


def plan(cls, label, text, raw=False):
    planned.append((cls, label, text, raw))


plan("01_sample", "sample", SAMPLE)
plan("01_sample", "sample2", SAMPLE_2)

plan("02_tiny", "one_vertex", document(1, [7], ["excursion 1 1"]))
plan("02_tiny", "one_vertex_update", document(1, [0], ["penguins 1 5", "excursion 1 1"]))
plan("02_tiny", "two_disconnected", document(2, [3, 4], ["excursion 1 2", "excursion 2 1"]))
plan("02_tiny", "two_bridged", document(2, [3, 4], ["bridge 1 2", "excursion 1 2"]))
plan("02_tiny", "two_reversed", document(2, [3, 4], ["bridge 2 1", "bridge 1 2", "excursion 2 1"]))
plan("02_tiny", "two_zero_values",
     document(2, [0, 0], ["bridge 2 1", "excursion 1 2", "penguins 1 9", "excursion 1 2"]))

plan("03_boundary", "max_n_isolated", document(30000, [1000] * 30000, ["excursion 1 30000"]))
plan("03_boundary", "max_n_bridge", document(30000, [0] * 30000,
                                             ["bridge 1 30000", "excursion 30000 1"]))
plan("03_boundary", "max_n_rejected_bridge",
     document(30000, [1000] * 30000,
              ["bridge 30000 1", "bridge 1 30000", "excursion 1 30000",
               "penguins 30000 0", "excursion 1 30000"]))
plan("03_boundary", "max_value_single", document(1, [1000], ["excursion 1 1"]))
plan("03_boundary", "two_max_values",
     document(2, [1000, 1000], ["bridge 2 1", "excursion 1 2", "penguins 2 0",
                                "excursion 1 2"]))

chain = [f"bridge {i} {i + 1}" for i in range(1, 1000)]
star = [f"bridge {i} 1" for i in range(2, 1001)]
reverse_chain = [f"bridge {i + 1} {i}" for i in range(999, 0, -1)]
zigzag = []
for index in range(1, 1000):
    zigzag.append(f"bridge {index} {index + 1}" if index % 2 else
                  f"bridge {index + 1} {index}")
values_1000 = [index % 1001 for index in range(1, 1001)]
plan("04_structured", "chain",
     document(1000, values_1000, chain + ["excursion 1 1000", "excursion 500 999",
                                          "penguins 500 77", "excursion 1 1000",
                                          "excursion 1000 1"]))
plan("04_structured", "star",
     document(1000, [1000] * 1000, star + ["excursion 2 1000", "excursion 500 501",
                                           "penguins 1 0", "excursion 2 3"]))
plan("04_structured", "reverse_chain",
     document(1000, values_1000, reverse_chain + ["excursion 1 1000", "excursion 1 2"]))
plan("04_structured", "all_equal",
     document(1000, [7] * 1000, ["excursion 1 1", "excursion 1000 1000",
                                "excursion 500 500"]))
plan("04_structured", "alternating",
     document(1000, [index % 2 * 1000 for index in range(1, 1001)],
              chain + ["excursion 1 1000", "excursion 2 999"]))
plan("04_structured", "zigzag",
     document(1000, values_1000, zigzag + ["excursion 1 1000", "excursion 250 750"]))

deep_values = [index % 1001 for index in range(1, 30001)]
deep_chain = [f"bridge {i} {i + 1}" for i in range(1, 30000)]
plan("05_adversarial", "deep_chain_endpoints",
     document(30000, deep_values,
              deep_chain + [f"excursion {1 if index % 2 else 30000} "
                             f"{30000 if index % 2 else 1}" for index in range(2000)]))
plan("05_adversarial", "deep_chain_random",
     document(30000, deep_values,
              deep_chain + [f"excursion {generator.randint(1, 30000)} "
                             f"{generator.randint(1, 30000)}" for _ in range(2000)]))
plan("05_adversarial", "star_leaf_pairs",
     document(30000, deep_values,
              [f"bridge {i} 1" for i in range(2, 30001)]
              + [f"excursion {generator.randint(2, 30000)} "
                 f"{generator.randint(2, 30000)}" for _ in range(2000)]))
plan("05_adversarial", "rejected_bridges",
     document(30000, deep_values,
              deep_chain + [f"bridge {generator.randint(1, 30000)} "
                             f"{generator.randint(1, 30000)}" for _ in range(2000)]))
plan("05_adversarial", "endpoint_updates",
     document(30000, deep_values,
              deep_chain + [line for index in range(300)
                            for line in (f"penguins {1 + index % 2 * 29999} {index % 1001}",
                                         f"excursion {1 + index % 2 * 29999} "
                                         f"{30000 - index % 2 * 29999}")]))

exhaustive_n2 = ["bridge 1 2", "bridge 2 1", "excursion 1 2",
                 "excursion 1 1", "penguins 1 5", "penguins 2 9"]
exhaustive_n3 = ["bridge 1 2", "bridge 2 3", "excursion 1 3",
                 "penguins 3 4", "excursion 3 1"]
for n, values, alphabet in ((2, [3, 5], exhaustive_n2), (3, [1, 4, 9], exhaustive_n3)):
    for length in (1, 2):
        for indexes in itertools.product(range(len(alphabet)), repeat=length):
            text = document(n, values, [alphabet[index] for index in indexes])
            plan("07_exhaustive", f"n{n}_l{length}_" + "".join(map(str, indexes)), text)

plan("08_max_input", "heavy_mix", MAX_INPUT)
plan("09_max_output", "all_impossible", MAX_OUTPUT)

plan("10_format", "spaces",
     " 5 \n 4  2  4  5  6 \n 10 \n excursion  1  1 \n excursion 1 2 \n bridge 1 2 \n"
     " excursion 1 2 \n bridge 3 4 \n bridge 3 5 \n excursion 4 5 \n bridge 1 3 \n"
     " excursion 2 4 \n excursion 2 5 \n")
plan("10_format", "tabs", SAMPLE.replace(" ", "\t"))
plan("10_format", "crlf", SAMPLE.replace("\n", "\r\n"))
plan("10_format", "blank_lines", SAMPLE.replace("\n", "\n\n"))
plan("10_format", "trailing_spaces",
     "".join(line + "   \n" for line in SAMPLE.splitlines()))

plan("11_state", "repeat_block",
     document(3, [1, 2, 3],
              ["bridge 1 2", "bridge 2 3", "excursion 1 3", "penguins 2 50",
               "excursion 1 3", "bridge 1 3", "excursion 3 1"] * 2))
plan("11_state", "merge_components",
     document(4, [5, 6, 7, 8],
              ["bridge 1 4", "bridge 2 4", "excursion 1 2", "penguins 4 0",
               "excursion 1 2", "bridge 3 1", "excursion 3 2", "excursion 2 3",
               "penguins 3 100", "excursion 2 3"]))
plan("11_state", "same_vertex",
     document(5, [1, 2, 3, 4, 5],
              ["excursion 1 1", "penguins 1 10", "excursion 1 1", "bridge 1 2",
               "excursion 2 2", "excursion 1 2", "penguins 2 20", "excursion 1 2"]))

plan("12_numeric", "max_path_sum", MAX_SUM)
plan("12_numeric", "all_zero",
     document(30000, [0] * 30000, deep_chain + ["excursion 1 30000", "excursion 30000 1"]))
plan("12_numeric", "max_update",
     document(2, [0, 0], ["penguins 1 1000", "penguins 2 1000", "bridge 1 2",
                          "excursion 1 2", "penguins 1 0", "excursion 1 2"]))

long_block = ["bridge 1 2", "penguins 1 7", "excursion 1 2", "bridge 2 1",
              "excursion 2 1", "penguins 2 3"]
plan("13_long_run", "repeated_block",
     document(2, [0, 0], (long_block * 40000) + ["excursion 1 2"]))

plan("14_extreme", "second_heavy_mix", heavy_document(generator, 30000, 300000))

plan("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
plan("15_envelope", "tabs_raw", "3\n1\t2\t3\n5\nbridge\t1\t3\nbridge\t2\t3\nexcursion\t1\t2\n"
                               "penguins\t1\t9\nexcursion\t1\t2\n")
plan("15_envelope", "crlf_raw", "3\r\n1 2 3\r\n5\r\nbridge 1 3\r\nbridge 2 3\r\nexcursion 1 2\r\n"
                               "penguins 3 4\r\nexcursion 2 3\r\n")
plan("15_envelope", "leading_and_trailing_spaces",
     "  5  \n  4 2 4 5 6  \n  10  \n excursion 1 1  \n excursion 1 2 \n bridge 1 2 \n"
     " excursion 1 2 \n bridge 3 4 \n bridge 3 5 \n excursion 4 5 \n bridge 1 3 \n"
     " excursion 2 4 \n excursion 2 5 \n", raw=True)

plan("16_recursion", "deepest_chain",
     document(30000, deep_values, deep_chain + ["excursion 1 30000"]))
plan("17_memory", "full_star",
     document(30000, deep_values,
              [f"bridge {i} 1" for i in range(2, 30001)] + ["excursion 2 30000"]))
plan("18_precision", "power_of_two_sum", PRECISION)
plan("18_precision", "long_arithmetic_chain",
     document(30000, [1000 if index % 333 == 0 else 0 for index in range(30000)],
              deep_chain + [f"excursion {1 + index * 331 % 30000} "
                             f"{1 + index * 977 % 30000}" for index in range(500)]))

skips = {
    "19_collision": "the link-cut tree indexes plain arrays and never hashes a key",
    "20_heuristic_trap": "the path sum comes from the splay aggregate, so no greedy choice is made",
}

prepared = []
max_input = 0
max_output = 0
for cls, label, text, raw in planned:
    body = text if raw else normalized(text)
    expected = oracle(body)
    if not raw:
        expected = normalized(expected)
    max_input = max(max_input, len(body.encode("utf-8")))
    max_output = max(max_output, len(expected.encode("utf-8")))
    prepared.append((cls, label, body, raw, expected))

assert max_output == len(MAX_OUTPUT_EXPECTED.encode("utf-8"))
assert max_input > 5000000 and max_output > 3000000

suite = Suite("OTOCI", oracle, ROOT, level=2,
              max_input_bytes=max_input, max_output_bytes=max_output)
for cls, label, body, raw, expected in prepared:
    suite.add(cls, label, body, expected=expected, raw=raw)

suite.random_cases(lambda rng, count: random_document(
    rng, rng.randint(2, 400), rng.randint(1, 600)), seeds=32, per_seed=20)

for cls, reason in skips.items():
    suite.skip(cls, reason)

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
