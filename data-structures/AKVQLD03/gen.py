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

SAMPLE = ("10 10\n"
          "find 1 5\n"
          "add 5 8\n"
          "add 6 2\n"
          "find 4 5\n"
          "find 4 6\n"
          "add 2 4\n"
          "find 2 6\n"
          "add 6 7\n"
          "find 1 6\n"
          "find 7 10\n")


def parse(text):
    tokens = text.split()
    count = int(tokens[0])
    query_count = int(tokens[1])
    position = 2
    queries = []
    for _ in range(query_count):
        kind = tokens[position]
        first = int(tokens[position + 1])
        second = int(tokens[position + 2])
        position += 3
        queries.append((kind, first, second))
    return count, queries


def fenwick(text):
    count, queries = parse(text)
    tree = [0] * (count + 1)
    answers = []
    for kind, first, second in queries:
        if kind == "add":
            index = first
            while index <= count:
                tree[index] += second
                index += index & -index
        else:
            low, high = (first, second) if first <= second else (second, first)
            total = 0
            index = high
            while index > 0:
                total += tree[index]
                index -= index & -index
            index = low - 1
            while index > 0:
                total -= tree[index]
                index -= index & -index
            answers.append(str(total))
    return "".join(answer + "\n" for answer in answers)


def naive(text):
    count, queries = parse(text)
    offices = [0] * (count + 1)
    answers = []
    for kind, first, second in queries:
        if kind == "add":
            offices[first] += second
        else:
            low, high = (first, second) if first <= second else (second, first)
            answers.append(str(sum(offices[low:high + 1])))
    return "".join(answer + "\n" for answer in answers)


def oracle(text):
    return fenwick(text)


assert oracle(SAMPLE) == "0\n8\n10\n14\n21\n0\n"

for trial in range(120):
    generator = random.Random(9100 + trial)
    count = generator.randint(2, 9)
    lines = []
    for _ in range(generator.randint(1, 12)):
        if generator.random() < 0.5:
            lines.append(f"add {generator.randint(1, count)} {generator.randint(1, 20)}")
        else:
            left = generator.randint(1, count - 1)
            right = generator.randint(left + 1, count)
            lines.append(f"find {left} {right}")
    text = f"{count} {len(lines)}\n" + "\n".join(lines) + "\n"
    assert oracle(text) == naive(text), text


def document(count, queries):
    pieces = [f"{count} {len(queries)}"]
    pieces.extend(f"{kind} {first} {second}" for kind, first, second in queries)
    return "\n".join(pieces) + "\n"


def random_query(generator, count):
    if generator.random() < 0.5:
        return ("add", generator.randint(1, count), generator.randint(1, 10000))
    left = generator.randint(1, count - 1)
    right = generator.randint(left + 1, count)
    return ("find", left, right)


MAX_INPUT = document(1000000, [("find", 999999, 1000000)] * 100000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(1000000, [("add", 1000000, 10000)] * 10000
                     + [("find", 1, 1000000)] * 90000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("AKVQLD03", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(2, [("find", 1, 2)]),
    document(2, [("add", 1, 1), ("find", 1, 2)]),
    document(3, [("add", 2, 5), ("find", 1, 3), ("find", 2, 3)]),
    document(3, [("add", 3, 7), ("add", 3, 2), ("find", 1, 3)]),
])
suite.add_many("03_boundary", [
    document(1000000, [("add", 1, 10000), ("add", 1000000, 10000),
                       ("find", 1, 1000000)]),
    document(1000000, [("find", 1, 1000000), ("add", 1000000, 1),
                       ("find", 999999, 1000000)]),
    document(2, [("find", 1, 2), ("add", 2, 10000), ("find", 1, 2)]),
    document(1000000, [("add", 500000, 10000), ("add", 500000, 10000),
                       ("find", 1, 500000), ("find", 500001, 1000000)]),
])
suite.add_many("04_structured", [
    document(1000, [("add", index + 1, index % 7 + 1) for index in range(1000)]
             + [("find", 1, 1000)]),
    document(1000, [("add", 1000 - index, index % 7 + 1) for index in range(1000)]
             + [("find", 1, 1000)]),
    document(1000, [("add", 500, 3)] * 1000 + [("find", 1, 1000)]),
    document(1000, [("find", 1, 1000)] * 500 + [("add", 1, 5)]
             + [("find", 1, 1000)] * 500),
    document(1000, [("add", index % 2 + 1, 1) if index % 2 == 0
                    else ("find", 1, index % 999 + 2) for index in range(1000)]),
])
suite.add_many("05_adversarial", [
    document(1000000, [("add", 1, 1)] * 100000),
    document(1000000, [("add", 1, 10000), ("find", 1, 1000000)] * 50000),
    document(1000000, [("find", 1, 1000000)] * 100000),
    document(1000000, [("add", 1000000, 1)] * 50000
             + [("find", 1, 1000000)] * 50000),
])


def random_document(generator, count):
    size = generator.randint(2, 2000)
    queries = [random_query(generator, size)
               for _ in range(generator.randint(1, count))]
    return document(size, queries)


suite.random_cases(random_document, seeds=32, per_seed=40)


def exhaustive_blocks():
    operations = [
        ("add", 1, 1),
        ("add", 2, 2),
        ("find", 1, 2),
        ("find", 1, 3),
        ("find", 2, 3),
    ]
    index = 0
    for first in operations:
        for second in operations:
            yield f"g{index:03d}", document(3, [first, second])
            index += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_full_range_finds", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_wide_finds", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 10  4 \n find  1  5 \n add 3 7 \n find 1  3 \n find 2 10 \n",
    "10 4\r\nfind 1 5\r\nadd 3 7\r\nfind 1 3\r\nfind 2 10\r\n",
    "10\t2\nadd\t3\t5\nfind\t1\t10\n",
])
suite.add_many("11_state", [
    document(5, [("add", 5, 3), ("find", 1, 5), ("add", 5, 3), ("find", 1, 5)]),
    document(5, [("add", 1, 7), ("find", 1, 5), ("add", 5, 7), ("find", 1, 5)]),
    document(5, [("find", 1, 5)] * 3 + [("add", 2, 2)] + [("find", 1, 5)] * 3),
])
suite.add("12_numeric", "sum_near_billion",
          document(1000000, [("add", 1, 10000)] * 99999 + [("find", 1, 1000000)]))
suite.add("13_long_run", "alternating_maximum",
          document(1000000, [("add", 1000000, 10000), ("find", 1, 1000000)] * 50000))
suite.add("14_extreme", "combined_maxima",
          document(1000000, [("add", 1, 10000), ("find", 1, 1000000),
                             ("add", 1000000, 10000), ("find", 1, 1000000)] * 25000))
suite.add("15_envelope", "no_final_newline", "10 2\nadd 3 5\nfind 1 3", raw=True)
suite.add("15_envelope", "tabs", "10\t2\nadd\t3\t5\nfind\t1\t3\n")
suite.add("15_envelope", "leading_zeros", "00010 2\nadd 003 0005\nfind 001 010\n")
suite.skip("16_recursion", "the Fenwick loops are iterative, with no recursion anywhere")
suite.skip("17_memory", "one flat array of a million 64-bit entries is the whole state")
suite.skip("18_precision", "all values are exact integers below two billion, summed in 64 bits")
suite.skip("19_collision", "positions index the tree directly and nothing is hashed")
suite.skip("20_heuristic_trap", "prefix sums are exact, with no greedy or heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
