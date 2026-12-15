#!/usr/bin/env python3
import bisect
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

SAMPLE = ("10 6\n"
          "2 6 7 1 8 1 2 3 2 6\n"
          "2 4 2\n"
          "2 6 3\n"
          "1 4 1\n"
          "1 4 2\n"
          "3 4 2\n"
          "3 3 2\n")


def document(values, queries):
    lines = [f"{len(values)} {len(queries)}", " ".join(map(str, values))]
    lines += [f"{k} {i} {l}" for k, i, l in queries]
    return "\n".join(lines) + "\n"


def parse(text):
    tokens = text.split()
    position = 0
    element_count = int(tokens[position])
    position += 1
    query_count = int(tokens[position])
    position += 1
    values = [int(tokens[position + offset]) for offset in range(element_count)]
    position += element_count
    queries = []
    for _ in range(query_count):
        queries.append((int(tokens[position]), int(tokens[position + 1]),
                        int(tokens[position + 2])))
        position += 3
    return values, queries


def oracle(text):
    values, queries = parse(text)
    occurrences = {}
    for index, value in enumerate(values):
        occurrences.setdefault(value, []).append(index)
    answers = [-1] * len(queries)
    order = sorted(range(len(queries)), key=lambda q: queries[q][1])
    sorted_prefix = []
    inserted = 0
    for q in order:
        k, i, l = queries[q]
        while inserted <= i:
            bisect.insort(sorted_prefix, values[inserted])
            inserted += 1
        chosen = sorted_prefix[k - 1]
        slot = occurrences[chosen]
        if l <= len(slot):
            answers[q] = slot[l - 1]
    return "\n".join(map(str, answers)) + "\n"


def brute(text):
    values, queries = parse(text)
    lines = []
    for k, i, l in queries:
        chosen = sorted(values[:i + 1])[k - 1]
        found = -1
        seen = 0
        for index, value in enumerate(values):
            if value == chosen:
                seen += 1
                if seen == l:
                    found = index
                    break
        lines.append(str(found))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "6\n-1\n3\n5\n9\n9\n"
assert brute(SAMPLE) == oracle(SAMPLE)

for trial in range(200):
    generator = random.Random(4100 + trial)
    count = generator.randint(2, 6)
    values = [generator.randint(-3, 3) for _ in range(count)]
    queries = []
    for _ in range(generator.randint(1, 5)):
        i = generator.randint(1, count - 1)
        queries.append((generator.randint(1, i), i,
                        generator.randint(1, count)))
    text = document(values, queries)
    assert oracle(text) == brute(text), text


def random_queries(generator, element_count, query_count):
    queries = []
    for _ in range(query_count):
        i = generator.randint(1, element_count - 1)
        queries.append((generator.randint(1, i), i,
                        generator.randint(1, element_count)))
    return queries


generator = random.Random(20261215)
MAX_VALUES = [generator.randint(-1000000000, 1000000000) for _ in range(100000)]
MAX_QUERIES = random_queries(generator, 100000, 100000)
MAX_INPUT = document(MAX_VALUES, MAX_QUERIES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([123456789] * 100000,
                      [(1, 99999, 10001 + (q % 90000)) for q in range(100000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_OUTPUT_EXPECTED.splitlines()) == 100000

suite = Suite("ILKQUERY", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))


def add_labeled(cls, items):
    converted = [item if isinstance(item, str) else (item[0], item[1], "")
                 for item in items]
    suite.add_many(cls, converted)

suite.sample(SAMPLE)
add_labeled("02_tiny", [
    "2 1\n1 1\n1 1 1\n",
    "2 2\n-5 5\n1 1 1\n1 1 2\n",
    "2 2\n0 0\n1 1 2\n1 1 1\n",
    "3 1\n7 -7 7\n2 2 2\n",
    "2 1\n1000000000 -1000000000\n1 1 1\n",
])
add_labeled("03_boundary", [
    ("extreme_pair", "2 2\n-1000000000 1000000000\n1 1 1\n1 1 2\n"),
    ("all_max_value", document([1000000000] * 100000,
                               [(i, i, 100000) for i in range(1, 101)])),
    ("zero_pair", "2 1\n0 0\n1 1 2\n"),
])
add_labeled("04_structured", [
    ("ascending", document(list(range(2000)), random_queries(generator, 2000, 50))),
    ("descending", document(list(range(1999, -1, -1)),
                            random_queries(generator, 2000, 50))),
    ("all_equal", document([7] * 2000, random_queries(generator, 2000, 50))),
    ("alternating", document([(-1) ** index for index in range(2000)],
                             random_queries(generator, 2000, 50))),
    ("clustered", document([index // 100 for index in range(2000)],
                           random_queries(generator, 2000, 50))),
    ("duplicates", document([index % 7 for index in range(2000)],
                            random_queries(generator, 2000, 50))),
])
add_labeled("05_adversarial", [
    ("full_prefix_descent", document(
        [index % 2 for index in range(5000)],
        [(5000 - 1 if q % 2 == 0 else 1, 4999, 5000) for q in range(5000)])),
    ("two_values_max_rank", document(
        [0] * 2500 + [1] * 2500,
        [(i, i, 2500) for i in range(1, 5000)])),
])

def random_block(rng, count):
    element_count = rng.randint(2, 40)
    span = 3 if rng.randint(0, 1) == 0 else 1000000000
    values = [rng.randint(-span, span) for _ in range(element_count)]
    return document(values, random_queries(rng, element_count, rng.randint(1, 20)))


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    for first in (-1, 0, 1):
        for second in (-1, 0, 1):
            values = [first, second]
            queries = [(1, 1, 1), (1, 1, 2)]
            yield f"pair_{first + 1}_{second + 1}", document(values, queries)
    for mask in range(8):
        values = [(mask >> bit) & 1 for bit in range(3)]
        queries = [(1, 1, 1), (1, 1, 2), (1, 1, 3),
                   (1, 2, 1), (2, 2, 1), (1, 2, 2), (2, 2, 2),
                   (1, 2, 3), (2, 2, 3)]
        yield f"triple_{mask}", document(values, queries)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "random_full", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "six_byte_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
add_labeled("10_format", [
    "  3   3 \n 5   -5   0 \n 1  1  1 \n 2  2  2 \n 1  2  1 \n",
    "3 3\r\n5 -5 0\r\n1 1 1\r\n2 2 2\r\n1 2 1\r\n",
    "3\t3\n5\t-5\t0\n1\t1\t1\n2\t2\t2\n1\t2\t1\n",
])
add_labeled("11_state", [
    ("order_a", "4 2\n1 2 1 2\n1 2 1\n2 3 2\n"),
    ("order_b", "4 2\n1 2 1 2\n2 3 2\n1 2 1\n"),
    ("repeat_block", "3 5\n0 0 0\n1 2 1\n1 2 2\n1 2 1\n1 2 3\n1 2 2\n"),
])
add_labeled("12_numeric", [
    ("all_min_value", document([-1000000000] * 100000,
                               [(i % 99999 + 1, i % 99999 + 1, 100000)
                                for i in range(1000)])),
    ("alternating_extremes", document(
        [1000000000 if index % 2 == 0 else -1000000000 for index in range(10000)],
        random_queries(generator, 10000, 1000))),
    ("missing_occurrence", document([5] * 1000 + [6],
                                    [(1, 999, 1000), (1, 1000, 1), (1000, 1000, 2)])),
])
LONG_VALUES = [generator.randint(-1000, 1000) for _ in range(100000)]
LONG_QUERIES = []
for q in range(100000):
    i = q % 99999 + 1
    LONG_QUERIES.append((i, i, 100000))
suite.add("13_long_run", "sweep_every_prefix", document(LONG_VALUES, LONG_QUERIES))
EXTREME_VALUES = [999999999] * 99999 + [-1000000000]
EXTREME_QUERIES = [(1, 99999, 1)] * 100000
suite.add("14_extreme", "combined_maxima", document(EXTREME_VALUES, EXTREME_QUERIES))
suite.add("15_envelope", "no_final_newline", "2 1\n-0 5\n1 1 1", raw=True)
suite.add("15_envelope", "tabs_everywhere", "2\t1\n1\t2\n1 1 2\n", raw=True)
add_labeled("15_envelope", [
    ("crlf_leading_zeros", "3 2\r\n-1 000 1\r\n1 1 1\r\n2 2 3\r\n"),
    ("blank_separators", "2 1\n\n\n1 2\n\n1 1 1\n"),
    ("trailing_spaces", "2 1\n5 5   \n1 1 1   \n"),
])
suite.skip("16_recursion", "the sweep is iterative: a Fenwick tree over value ranks")
suite.skip("17_memory", "the largest allocation is O(N+Q) integers, already in the max-input case")
suite.skip("18_precision", "all arithmetic is exact integer counting; no floating point exists")
suite.skip("19_collision", "no hash container is used; ranks come from a sorted unique array")
suite.skip("20_heuristic_trap", "the k-th order statistic is exact by Fenwick descent, no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
