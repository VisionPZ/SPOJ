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

SAMPLE = (
    "2\n"
    "4 4\n"
    "answer 1 4\n"
    "modification 1 2\n"
    "modification 2 3\n"
    "answer 2 2\n"
    "8 6\n"
    "modification 2 4\n"
    "modification 4 8\n"
    "modification 4 5\n"
    "answer 8 8\n"
    "modification 5 7\n"
    "answer 4 8\n"
)

SAMPLE_EXPECTED = (
    "Scenario #1:\n0\nOK\nOK\n2\n"
    "Scenario #2:\nOK\nOK\nOK\n1\nOK\n11\n"
)


def parse(text):
    tokens = text.split()
    position = 0
    test_count = int(tokens[position])
    position += 1
    cases = []
    for _ in range(test_count):
        n = int(tokens[position])
        q = int(tokens[position + 1])
        position += 2
        queries = []
        for _ in range(q):
            kind = tokens[position]
            left = int(tokens[position + 1])
            right = int(tokens[position + 2])
            position += 3
            queries.append((kind, left, right))
        cases.append((n, queries))
    return cases


def fast_case(n, queries):
    tree_a = [0] * (n + 1)
    tree_b = [0] * (n + 1)
    output = []
    for kind, left, right in queries:
        if left > right:
            left, right = right, left
        if kind[0] == "m":
            index = left
            while index <= n:
                tree_a[index] += 1
                tree_b[index] += left - 1
                index += index & -index
            index = right + 1
            while index <= n:
                tree_a[index] -= 1
                tree_b[index] -= right
                index += index & -index
            output.append("OK")
        else:
            first = 0
            second = 0
            index = right
            while index > 0:
                first += tree_a[index]
                second += tree_b[index]
                index -= index & -index
            total = first * right - second
            first = 0
            second = 0
            index = left - 1
            while index > 0:
                first += tree_a[index]
                second += tree_b[index]
                index -= index & -index
            output.append(str(total - (first * (left - 1) - second)))
    return output


def slow_case(n, queries):
    values = [0] * (n + 1)
    output = []
    for kind, left, right in queries:
        if left > right:
            left, right = right, left
        if kind[0] == "m":
            for index in range(left, right + 1):
                values[index] += 1
            output.append("OK")
        else:
            output.append(str(sum(values[left:right + 1])))
    return output


def oracle(text):
    lines = []
    for number, (n, queries) in enumerate(parse(text), 1):
        lines.append(f"Scenario #{number}:")
        lines.extend(fast_case(n, queries))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == SAMPLE_EXPECTED

for trial in range(150):
    generator = random.Random(9100 + trial)
    n = generator.randint(1, 15)
    queries = []
    for _ in range(generator.randint(1, 20)):
        left = generator.randint(1, n)
        right = generator.randint(1, n)
        kind = "modification" if generator.random() < 0.5 else "answer"
        queries.append((kind, left, right))
    assert fast_case(n, queries) == slow_case(n, queries), (n, queries)


def document(cases):
    text = f"{len(cases)}\n"
    for n, queries in cases:
        text += f"{n} {len(queries)}\n"
        for kind, left, right in queries:
            text += f"{kind} {left} {right}\n"
    return text


def mixed_case(generator, n, q):
    queries = []
    for index in range(q):
        left = generator.randint(1, n)
        right = generator.randint(1, n)
        kind = "modification" if index % 2 == 0 else "answer"
        queries.append((kind, left, right))
    return n, queries


def grow_case(n, q):
    queries = [("modification", 1, n) for _ in range(q // 2)]
    queries += [("answer", 1, n) for _ in range(q // 2)]
    return n, queries


generator = random.Random(20261214)
MAX_INPUT = document([mixed_case(generator, 100000, 100000) for _ in range(3)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([grow_case(100000, 100000) for _ in range(2)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CDC12_H", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, [("answer", 1, 1)])]),
    document([(1, [("modification", 1, 1), ("answer", 1, 1)])]),
    document([(2, [("modification", 2, 1)])]),
    document([(3, [("answer", 1, 1), ("modification", 3, 3),
                   ("answer", 3, 3), ("answer", 1, 3)])]),
])
suite.add_many("03_boundary", [
    document([(100000, [("modification", 1, 100000), ("answer", 1, 1),
                        ("answer", 100000, 100000), ("answer", 1, 100000),
                        ("modification", 100000, 100000),
                        ("answer", 100000, 100000)])]),
    document([(1, [("modification", 1, 1)] * 100 + [("answer", 1, 1)])]),
    document([(100000, [("answer", 99999, 100000),
                        ("modification", 99999, 100000),
                        ("answer", 99999, 100000),
                        ("answer", 1, 100000)])]),
])
suite.add_many("04_structured", [
    document([(1000, [("modification", index + 1, 1000 - index) for index in range(500)]
               + [("answer", index + 1, 1000 - index) for index in range(500)])]),
    document([(1000, [item for _ in range(500) for item in
                      (("modification", 1, 1000), ("answer", 1, 1000))])]),
    document([(1000, [("modification", (index % 1000) + 1, (index % 1000) + 1)
                      for index in range(1000)] + [("answer", 1, 1000)])]),
])
suite.add_many("05_adversarial", [
    document([(100000, [("modification", 1, 100000)] * 50000
               + [("answer", 50000, 50001)] * 50000)]),
    document([(100000, [("modification", 100000, 100000)] * 50000
               + [("answer", 1, 100000)] * 50000)]),
    document([(100000, [("modification", index + 1, 100000 - index)
                        for index in range(50000)]
               + [("answer", 1, 100000) for _ in range(50000)])]),
])


def random_document(generator, count):
    cases = []
    for _ in range(generator.randint(1, 4)):
        n = generator.randint(1, 40)
        queries = []
        for _ in range(generator.randint(1, count)):
            left = generator.randint(1, n)
            right = generator.randint(1, n)
            kind = "modification" if generator.random() < 0.45 else "answer"
            queries.append((kind, left, right))
        cases.append((n, queries))
    return document(cases)


suite.random_cases(random_document, seeds=32, per_seed=30)


def exhaustive_blocks():
    cases = []
    for n in (1, 2, 3):
        for kind in ("modification", "answer"):
            for left in range(1, n + 1):
                for right in range(left, n + 1):
                    cases.append((n, [(kind, left, right)]))
    for start in range(0, len(cases), 6):
        yield f"g{start:03d}", document(cases[start:start + 6])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "three_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "long_sums", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2  3 \n modification  1 2 \n answer 1 2 \n answer 2 2 \n",
    "1\r\n2 3\r\nmodification 1 2\r\nanswer 1 2\r\nanswer 2 2\r\n",
    "\n\n2\n1 1\nanswer 1 1\n\n2 2\nmodification 1 2\nanswer 2 2\n\n",
])
suite.add_many("11_state", [
    document([(5, [("modification", 1, 2), ("answer", 1, 2)]),
              (5, [("modification", 1, 2), ("answer", 1, 2)])]),
    document([(100000, [("modification", 1, 100000), ("answer", 1, 100000)]),
              (5, [("answer", 1, 5), ("answer", 5, 5)])]),
])
suite.add_many("12_numeric", [
    document([(100000, [("modification", 1, 100000)] * 99999
               + [("answer", 1, 100000)])]),
    document([(100000, [("modification", 99999, 100000)] * 99999
               + [("answer", 99999, 100000)])]),
])
suite.add("13_long_run", "many_queries",
          document([(100000, [("modification", 1, 1)] * 50000
                     + [("answer", 1, 100000)] * 50000)]))
suite.add("14_extreme", "hundred_max_cases",
          document([(100000, [("modification", 1, 100000) if index % 2 == 0
                              else ("answer", 1, 100000) for index in range(1000)])
                    for _ in range(100)]))
suite.add("15_envelope", "no_final_newline",
          "1\n2 1\nmodification 1 2\nanswer 1 2", raw=True)
suite.add("15_envelope", "tabs", "1\n2\t2\nmodification\t1\t2\nanswer\t2\t2\n")
suite.add("15_envelope", "crlf",
          "1\r\n2 2\r\nmodification 1 2\r\nanswer 1 2\r\n")
suite.add("15_envelope", "trailing_spaces",
          "1  \n2 2  \nmodification 1 2  \nanswer 2 2  \n")
suite.add("15_envelope", "leading_zeros",
          "01\n0002 2\nmodification 0001 0002\nanswer 0002 0002\n")
suite.skip("16_recursion", "no recursion: every Fenwick walk is an iterative loop")
suite.add("17_memory", "hundred_max_arrays",
          document([(100000, [("answer", 1, 100000)]) for _ in range(100)]))
suite.add_many("18_precision", [
    document([(100000, [("modification", 1, 100000)] * 50000
               + [("modification", 50000, 50001)] * 49999
               + [("answer", 1, 100000)])]),
    document([(100000, [("modification", 50000, 50000)] * 50000
               + [("answer", index, index) for index in range(1, 501)])]),
])
suite.skip("19_collision", "no hashing or keyed containers are used in the solution")
suite.add("20_heuristic_trap", "interleaved_answers",
          document([(6, [("answer", 1, 6), ("modification", 2, 5),
                         ("answer", 1, 6), ("answer", 2, 5),
                         ("modification", 1, 3), ("answer", 3, 3),
                         ("answer", 4, 6), ("modification", 5, 6),
                         ("answer", 1, 6)])]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
