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

SAMPLE = "5 3\n8\nS 2\nA 2 3\nE 2 3\nS 2\nA 4 5\nA 3 5\nE 3 5\nS 3\n"


def document(user_count, max_community, queries):
    text = f"{user_count} {max_community}\n{len(queries)}\n"
    for query in queries:
        text += " ".join(map(str, query)) + "\n"
    return text


def oracle(text):
    tokens = text.split()
    user_count, max_community, query_count = (
        int(tokens[0]), int(tokens[1]), int(tokens[2]))
    parent = list(range(user_count + 1))
    size = [1] * (user_count + 1)

    def find(node):
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    out = []
    position = 3
    for _ in range(query_count):
        kind = tokens[position]
        position += 1
        if kind == "A":
            first, second = int(tokens[position]), int(tokens[position + 1])
            position += 2
            first_root, second_root = find(first), find(second)
            if first_root != second_root and size[first_root] + size[second_root] <= max_community:
                if size[first_root] < size[second_root]:
                    first_root, second_root = second_root, first_root
                parent[second_root] = first_root
                size[first_root] += size[second_root]
        elif kind == "E":
            first, second = int(tokens[position]), int(tokens[position + 1])
            position += 2
            out.append("Yes" if find(first) == find(second) else "No")
        else:
            user = int(tokens[position])
            position += 1
            out.append(str(size[find(user)]))
    return "\n".join(out) + ("\n" if out else "")


def brute(text):
    tokens = text.split()
    user_count, max_community, query_count = (
        int(tokens[0]), int(tokens[1]), int(tokens[2]))
    label = list(range(user_count + 1))
    members = {user: {user} for user in range(1, user_count + 1)}
    out = []
    position = 3
    for _ in range(query_count):
        kind = tokens[position]
        position += 1
        if kind == "A":
            first, second = int(tokens[position]), int(tokens[position + 1])
            position += 2
            if label[first] == label[second]:
                continue
            keep, drop = label[first], label[second]
            if len(members[keep]) + len(members[drop]) > max_community:
                continue
            if len(members[keep]) < len(members[drop]):
                keep, drop = drop, keep
            moving = members.pop(drop)
            for member in moving:
                label[member] = keep
            members[keep] |= moving
        elif kind == "E":
            first, second = int(tokens[position]), int(tokens[position + 1])
            position += 2
            out.append("Yes" if label[first] == label[second] else "No")
        else:
            user = int(tokens[position])
            position += 1
            out.append(str(len(members[label[user]])))
    return "\n".join(out) + ("\n" if out else "")


for trial in range(300):
    generator = random.Random(4200 + trial)
    user_count = generator.randint(1, 6)
    max_community = generator.randint(1, 6)
    queries = []
    for _ in range(generator.randint(1, 12)):
        kind = generator.choice("AES")
        if kind == "S":
            queries.append(("S", generator.randint(1, user_count)))
        else:
            queries.append((kind, generator.randint(1, user_count),
                            generator.randint(1, user_count)))
    trial_text = document(user_count, max_community, queries)
    assert oracle(trial_text) == brute(trial_text), trial_text


assert oracle(SAMPLE) == "1\nYes\n2\nNo\n2\n"

MAX_INPUT = document(100000, 100000, [("E", 100000, 100000)] * 200000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(100000, 100000,
                      [("A", index, index + 1) for index in range(1, 10000)]
                      + [("S", 1)] * 190001)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_INPUT.encode("ascii")) == 3200021
assert len(MAX_INPUT_EXPECTED.encode("ascii")) == 800000
assert len(MAX_OUTPUT_EXPECTED.encode("ascii")) == 1140006

suite = Suite("SOCNETC", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(1, 1, [("S", 1)]),
    document(1, 1, [("E", 1, 1)]),
    document(1, 1, [("A", 1, 1)]),
    document(2, 1, [("A", 1, 2), ("E", 1, 2), ("S", 1)]),
    document(2, 2, [("A", 1, 2), ("E", 1, 2), ("S", 2)]),
    document(1, 100000, [("A", 1, 1), ("S", 1)]),
])
suite.add_many("03_boundary", [
    document(1, 1, [("S", 1), ("E", 1, 1), ("A", 1, 1)]),
    document(100000, 1, [("A", 1, 100000), ("E", 1, 100000), ("S", 1)]),
    document(100000, 100000, [("A", 1, 100000), ("S", 1)]),
    document(4, 4, [("A", 1, 2), ("A", 3, 4), ("A", 2, 3), ("S", 1)]),
    document(5, 4, [("A", 1, 2), ("A", 3, 4), ("A", 2, 3), ("A", 4, 5),
                    ("E", 1, 5), ("S", 5)]),
])
suite.add_many("04_structured", [
    document(1000, 1000, [("A", index, index + 1) for index in range(1, 1000)]
             + [("S", 1), ("E", 1, 1000)]),
    document(1000, 1000, [("A", index + 1, index) for index in range(1, 1000)]
             + [("S", 1000), ("E", 1000, 1)]),
    document(1000, 1000, [("A", index, index + 1) if index % 2
                          else ("E", index, index + 1) for index in range(1, 1000)]),
    document(1000, 1000, [("A", 1, 2)] * 100 + [("E", 1, 2), ("S", 2)]),
])
suite.add_many("05_adversarial", [
    document(2, 2, [("A", 1, 2)] * 100000),
    document(3, 2, [("A", 1, 2), ("A", 2, 3)] * 50000),
    document(100000, 100000, [("A", 1, index) for index in range(2, 100001)]),
    document(5, 5, [("A", 1, 2), ("A", 2, 1), ("E", 1, 2), ("A", 1, 2), ("S", 2)]),
    document(4, 4, [("A", 1, 2), ("A", 3, 4), ("A", 2, 3), ("A", 4, 1), ("S", 1)]),
])


def random_block(rng, count):
    user_count = rng.randint(1, 60)
    max_community = rng.randint(1, user_count)
    queries = []
    for _ in range(count):
        kind = rng.choice("AAAES")
        if kind == "S":
            queries.append(("S", rng.randint(1, user_count)))
        else:
            queries.append((kind, rng.randint(1, user_count), rng.randint(1, user_count)))
    return document(user_count, max_community, queries)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    operations = [("A", 1, 2), ("A", 2, 3), ("A", 1, 3), ("E", 1, 2),
                  ("E", 2, 3), ("S", 1), ("S", 2), ("S", 3)]
    blocks = []
    for max_community in (2, 3, 4):
        for operation in operations:
            blocks.append(document(3, max_community, [operation]))
    for first in (("A", 1, 2), ("A", 2, 3)):
        for second in operations:
            blocks.append(document(3, 3, [first, second]))
    for index, block in enumerate(blocks):
        yield f"g{index:03d}", block


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "every_query_widest", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "largest_sizes", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3   2 \n 2 \n A 1 2 \n S 1 \n",
    "3 2\r\n2\r\nA 1 2\r\nS 1\r\n",
    "3\t2\n2\nA\t1\t2\nS\t1\n",
    "3 2\n\n2\n\nA 1 2\n\nS 1\n",
    "003 002\n2\nA 001 002\nS 01\n",
])
suite.add("10_format", "no_final_newline", "3 2\n2\nA 1 2\nS 1", raw=True)
suite.add_many("11_state", [
    document(5, 3, [("A", 2, 3), ("A", 2, 3), ("E", 2, 3), ("S", 2),
                    ("A", 3, 2), ("S", 3), ("E", 2, 3)]),
    document(5, 3, [("E", 2, 3), ("S", 3), ("A", 3, 2), ("S", 2),
                    ("E", 2, 3), ("A", 2, 3), ("A", 2, 3)]),
    document(4, 4, [("A", 1, 2), ("A", 3, 4), ("A", 2, 3), ("S", 1),
                    ("A", 4, 1), ("E", 1, 4)]),
    document(4, 3, [("A", 1, 2), ("A", 3, 4), ("A", 2, 3), ("S", 1), ("S", 3)]),
])
suite.add_many("12_numeric", [
    document(100000, 100000, [("A", 1, 100000), ("S", 1), ("E", 1, 100000),
                              ("S", 100000)]),
    document(100000, 99999, [("A", index, index + 1) for index in range(1, 100000)]
             + [("S", 1), ("E", 1, 100000)]),
    document(2, 100000, [("A", 1, 2), ("S", 1), ("S", 2)]),
])
suite.add_many("13_long_run", [
    document(100000, 100000, [("E", 1, 1)] * 200000),
    document(100000, 100000, [("E", 1, 100000)] * 200000),
])
suite.add("14_extreme", "full_merge_then_size",
          document(100000, 100000,
                   [("A", index, index + 1) for index in range(1, 100000)]
                   + [("S", 1)] * 100001))
suite.add_many("15_envelope", [
    "4 3\r\n3\r\nA 1 2\r\nE 1 2\r\nS 2\r\n",
    "4\t3\n3\nA\t1\t2\nA\t3\t4\nS\t1\n",
    "4 3 \n3 \nA 2 3 \nE 2 3 \nS 3 \n",
    "0004 0003\n0003\nA 0002 0003\nE 0001 0004\nS 0003\n",
])
suite.add("15_envelope", "no_trailing_newline", "4 3\n3\nA 1 2\nE 1 2\nS 1", raw=True)
suite.add("16_recursion", "chain_then_query",
          document(100000, 100000,
                   [("A", index, index + 1) for index in range(1, 100000)]
                   + [("E", 1, 100000), ("S", 100000)]))
suite.add("17_memory", "all_size_queries",
          document(100000, 100000, [("S", 1)] * 200000))
suite.skip("18_precision", "community sizes are integers at most 100000, so no rounding boundary exists")
suite.skip("19_collision", "disjoint-set indexing uses no hashing, so key collisions cannot occur")
suite.add_many("20_heuristic_trap", [
    document(4, 3, [("A", 1, 2), ("A", 2, 3), ("A", 3, 4), ("E", 1, 4), ("S", 4)]),
    document(6, 6, [("A", 1, 2), ("A", 3, 4), ("A", 1, 3), ("A", 5, 6),
                    ("A", 1, 5), ("S", 1), ("E", 1, 6)]),
    document(6, 5, [("A", 1, 2), ("A", 2, 3), ("A", 3, 4), ("A", 4, 5),
                    ("A", 5, 6)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
