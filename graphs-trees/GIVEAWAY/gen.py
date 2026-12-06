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

import numpy as np

MAX_N = 500000
MAX_Q = 100000
MAX_VALUE = 1000000000

SAMPLE = """5
1 2 3 4 5
3
0 1 5 10
1 2 20
0 1 3 10
"""


def render(values, queries):
    lines = [str(len(values)), " ".join(str(value) for value in values), str(len(queries))]
    lines.extend(" ".join(str(token) for token in query) for query in queries)
    return "\n".join(lines) + "\n"


def oracle(text):
    tokens = text.split()
    element_count = int(tokens[0])
    values = np.array(tokens[1:1 + element_count], dtype=np.int64)
    query_count = int(tokens[1 + element_count])
    cursor = 2 + element_count
    answers = []
    for _ in range(query_count):
        query_type = int(tokens[cursor])
        if query_type == 0:
            left = int(tokens[cursor + 1])
            right = int(tokens[cursor + 2])
            threshold = int(tokens[cursor + 3])
            cursor += 4
            answers.append(str(int(np.count_nonzero(values[left - 1:right] >= threshold))))
        else:
            index = int(tokens[cursor + 1])
            value = int(tokens[cursor + 2])
            cursor += 3
            values[index - 1] = value
    if not answers:
        return ""
    return "\n".join(answers) + "\n"


def slow_oracle(text):
    tokens = [int(token) for token in text.split()]
    element_count = tokens[0]
    values = tokens[1:1 + element_count]
    query_count = tokens[1 + element_count]
    cursor = 2 + element_count
    answers = []
    for _ in range(query_count):
        query_type = tokens[cursor]
        if query_type == 0:
            left, right, threshold = tokens[cursor + 1:cursor + 4]
            cursor += 4
            answers.append(str(sum(1 for value in values[left - 1:right] if value >= threshold)))
        else:
            index, value = tokens[cursor + 1:cursor + 3]
            cursor += 3
            values[index - 1] = value
    if not answers:
        return ""
    return "\n".join(answers) + "\n"


assert oracle(SAMPLE) == "0\n1\n"
assert oracle(render([1], [(0, 1, 1, 1), (0, 1, 1, 2), (1, 1, MAX_VALUE), (0, 1, 1, MAX_VALUE)])) == "1\n0\n1\n"
assert oracle(render([1, 1, 1], [(0, 1, 3, 1), (0, 2, 2, 2)])) == "3\n0\n"
assert oracle(render([5, 1, 9, 3], [(1, 2, 7), (0, 1, 4, 5), (0, 1, 4, 10), (0, 1, 4, 1)])) == "3\n0\n4\n"
assert oracle(render([1], [(1, 1, 5)])) == ""

for seed in range(40):
    checker = random.Random(9000 + seed)
    size = checker.randint(1, 12)
    values = [checker.randint(1, 9) for _ in range(size)]
    queries = []
    for _ in range(checker.randint(1, 15)):
        if checker.random() < 0.7:
            left = checker.randint(1, size)
            right = checker.randint(left, size)
            queries.append((0, left, right, checker.randint(1, 10)))
        else:
            queries.append((1, checker.randint(1, size), checker.randint(1, 10)))
    block = render(values, queries)
    assert oracle(block) == slow_oracle(block)


def random_values(rng, size, high):
    return [rng.randint(1, high) for _ in range(size)]


def random_queries(rng, size, count, high, update_share=0.25):
    queries = []
    for _ in range(count):
        if rng.random() < update_share:
            queries.append((1, rng.randint(1, size), rng.randint(1, high)))
        else:
            left = rng.randint(1, size)
            right = rng.randint(left, size)
            queries.append((0, left, right, rng.randint(1, high)))
    return queries


def random_block(rng, count):
    size = rng.choice([1, 2, 3, 7, 40, 130, 300])
    high = rng.choice([1, 2, 5, 1000, MAX_VALUE])
    values = random_values(rng, size, high)
    return render(values, random_queries(rng, size, count, high))


def exhaustive_blocks():
    for length in (1, 2, 3):
        for pattern in range(1, 1 << length):
            values = [1 + ((pattern >> bit) & 1) for bit in range(length)]
            queries = []
            for left in range(1, length + 1):
                for right in range(left, length + 1):
                    for threshold in (1, 2, 3):
                        queries.append((0, left, right, threshold))
            for index in range(1, length + 1):
                queries.append((1, index, 1))
                queries.append((1, index, 2))
            yield f"n{length}_{pattern:02d}", render(values, queries)


def add_named(cls, items):
    for label, text in items:
        suite.add(cls, label, text)


def big_values(seed, size):
    generator = np.random.default_rng(seed)
    return generator.integers(1, MAX_VALUE + 1, size=size, dtype=np.int64).tolist()


suite = Suite("GIVEAWAY", oracle, ROOT, level=2,
              max_input_bytes=7500000, max_output_bytes=700000,
              max_total_bytes=100 * 1024 * 1024)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    render([1], [(0, 1, 1, 1), (0, 1, 1, 2), (1, 1, MAX_VALUE), (0, 1, 1, MAX_VALUE), (0, 1, 1, 1)]),
    render([1], [(1, 1, 7)]),
    render([1, 1], [(0, 1, 2, 1), (1, 2, MAX_VALUE), (0, 1, 2, 1), (0, 1, 2, MAX_VALUE), (0, 2, 2, 1)]),
    render([MAX_VALUE, 1], [(0, 1, 2, 1), (0, 1, 2, MAX_VALUE), (1, 1, 1), (0, 1, 2, MAX_VALUE)]),
    render([4, 4, 4], [(0, 1, 3, 5), (0, 1, 3, 4), (1, 2, 4), (0, 1, 3, 4), (0, 2, 2, 4)]),
    render([1, 2], [(1, 1, 2), (1, 2, 1), (1, 1, 1), (0, 1, 2, 1)]),
])

suite.add_many("03_boundary", [
    render([1], [(0, 1, 1, 1), (0, 1, 1, MAX_VALUE), (1, 1, MAX_VALUE), (0, 1, 1, MAX_VALUE), (1, 1, 1)]),
    render([MAX_VALUE], [(0, 1, 1, 1), (0, 1, 1, MAX_VALUE - 1), (0, 1, 1, MAX_VALUE)]),
    render([1] * 8 + [MAX_VALUE] * 8, [
        (0, 1, 1, 1), (0, 8, 8, 1), (0, 9, 9, MAX_VALUE), (0, 16, 16, 1),
        (0, 1, 16, 1), (0, 1, 16, MAX_VALUE), (1, 1, MAX_VALUE), (1, 16, 1),
        (0, 1, 16, MAX_VALUE), (0, 1, 16, 1), (0, 8, 9, MAX_VALUE), (0, 8, 9, 1),
    ]),
    render(big_values(31, MAX_N), [(0, 1, MAX_N, MAX_VALUE)]),
    render(big_values(32, 200000), [(0, 1, 200000, 1), (0, 200000, 200000, MAX_VALUE), (1, 200000, 1), (0, 1, 200000, MAX_VALUE)]),
])

structured_specs = []
ascending = [index + 1 for index in range(2000)]
descending = list(reversed(ascending))
equal = [777] * 2000
distinct = random.Random(41).sample(range(1, MAX_VALUE + 1), 2000)
alternating = [1 if index % 2 == 0 else MAX_VALUE for index in range(2000)]
clustered = [1 + (index // 400) * 250000000 for index in range(2000)]
duplicates = [1 + (index * 7919) % 3 for index in range(2000)]
structured_specs.append(("ascending", ascending, random.Random(42)))
structured_specs.append(("descending", descending, random.Random(43)))
structured_specs.append(("equal", equal, random.Random(44)))
structured_specs.append(("distinct", distinct, random.Random(45)))
structured_specs.append(("alternating", alternating, random.Random(46)))
structured_specs.append(("clustered", clustered, random.Random(47)))
structured_specs.append(("duplicates", duplicates, random.Random(48)))
structured_cases = []
for label, values, rng in structured_specs:
    structured_cases.append((label, render(values, random_queries(rng, 2000, 2500, MAX_VALUE, 0.2))))
add_named("04_structured", structured_cases)

full_range_queries = [(0, 1, MAX_N, int(value)) for value in big_values(51, MAX_Q)]
random_range_queries = []
range_rng = random.Random(52)
for _ in range(MAX_Q):
    left = range_rng.randint(2, MAX_N // 2)
    right = range_rng.randint(MAX_N // 2, MAX_N - 1)
    random_range_queries.append((0, left, right, int(range_rng.randint(1, MAX_VALUE))))
mixed_queries = []
mixed_rng = random.Random(53)
for index in range(MAX_Q):
    if index % 2 == 1:
        mixed_queries.append((1, mixed_rng.randint(1, MAX_N), mixed_rng.randint(1, MAX_VALUE)))
    else:
        left = mixed_rng.randint(1, MAX_N)
        right = mixed_rng.randint(left, MAX_N)
        mixed_queries.append((0, left, right, mixed_rng.randint(1, MAX_VALUE)))
hot_queries = [(1, 1, int(value)) for value in big_values(54, MAX_Q)]
spread_positions = [1 + index % 2000 for index in range(MAX_Q)]
spread_values = big_values(55, MAX_Q)
spread_queries = [(1, spread_positions[index], int(spread_values[index])) for index in range(MAX_Q)]
add_named("05_adversarial", [
    ("full_range_counts", render(big_values(50, MAX_N), full_range_queries)),
    ("random_range_counts", render(big_values(56, MAX_N), random_range_queries)),
    ("mixed_updates_counts", render(big_values(57, MAX_N), mixed_queries)),
    ("single_position_updates", render(big_values(58, 100000), hot_queries[:MAX_Q])),
    ("spread_updates", render(big_values(59, MAX_N), spread_queries)),
])

suite.random_cases(random_block, seeds=32, per_seed=60)
suite.exhaustive_cases(exhaustive_blocks)

small_range_rng = random.Random(61)
max_input_queries = []
for index in range(MAX_Q):
    if index % 10 == 0:
        max_input_queries.append((1, small_range_rng.randint(1, MAX_N), small_range_rng.randint(1, MAX_VALUE)))
    else:
        left = small_range_rng.randint(1, MAX_N - 40)
        max_input_queries.append((0, left, left + 40, small_range_rng.randint(1, MAX_VALUE)))
suite.add("08_max_input", "lines", render(big_values(60, MAX_N), max_input_queries))

wide_rng = random.Random(62)
max_output_queries = [(0, 1, MAX_N, 1) for _ in range(MAX_Q)]
suite.add("09_max_output", "full_counts", render(big_values(63, MAX_N), max_output_queries))

format_cases = []
format_values = [9, 1, 7, 3, 5]
format_queries = [(0, 1, 5, 5), (1, 2, 10), (0, 1, 5, 5), (0, 2, 4, 7), (0, 5, 5, 1)]
flat_tokens = [len(format_values)] + format_values + [len(format_queries)]
for query in format_queries:
    flat_tokens.extend(query)
format_cases.append(("single_line", " ".join(str(token) for token in flat_tokens) + "\n"))
format_cases.append(("blank_lines", f"\n{len(format_values)}\n\n{' '.join(map(str, format_values))}\n\n{len(format_queries)}\n" + "\n".join(" ".join(map(str, query)) for query in format_queries) + "\n\n"))
format_cases.append(("spare_spaces", f"  {len(format_values)}  \n" + "   ".join(map(str, format_values)) + f"\n  {len(format_queries)}\n" + "\n".join("  " + "   ".join(map(str, query)) + "  " for query in format_queries) + "\n"))
format_cases.append(("crlf", f"{len(format_values)}\r\n" + " ".join(map(str, format_values)) + f"\r\n{len(format_queries)}\r\n" + "\r\n".join(" ".join(map(str, query)) for query in format_queries) + "\r\n"))
add_named("10_format", format_cases)

repeat_rng = random.Random(64)
state_cases = []
state_cases.append(("repeat_block", render([3, 1, 4, 1, 5, 9, 2, 6], [(0, 1, 8, 4), (1, 3, 8), (0, 1, 8, 4), (1, 3, 4)] * 500)))
state_cases.append(("alternating_updates", render([5, 5, 5, 5], [(1, (index % 4) + 1, 1 + index % 7) for index in range(2000)] + [(0, 1, 4, 4)])))
state_cases.append(("same_update", render([MAX_VALUE, MAX_VALUE, MAX_VALUE], [(1, 2, 1)] * 1000 + [(0, 1, 3, 1), (1, 2, MAX_VALUE), (0, 1, 3, 2)])))
state_cases.append(("mixed_blocks", render(random_values(repeat_rng, 200, 10), random_queries(repeat_rng, 200, 600, 10, 0.5) + random_queries(repeat_rng, 200, 600, 10, 0.1))))
state_cases.append(("threshold_sweep", render([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], [(0, 1, 10, threshold) for threshold in range(11)] * 100)))
add_named("11_state", state_cases)

numeric_cases = []
numeric_cases.append(("max_values", render([MAX_VALUE] * MAX_N, [(0, 1, MAX_N, MAX_VALUE), (0, 1, MAX_N, 1), (1, 1, 1), (0, 1, MAX_N, MAX_VALUE)])))
numeric_cases.append(("min_values", render([1] * MAX_N, [(0, 1, MAX_N, 1), (0, 1, MAX_N, 2), (1, MAX_N, MAX_VALUE), (0, MAX_N, MAX_N, MAX_VALUE)])))
numeric_cases.append(("small_n_extremes", render([1, MAX_VALUE, 1, MAX_VALUE, 1], [
    (0, 1, 5, 1), (0, 1, 5, MAX_VALUE), (0, 1, 5, MAX_VALUE - 1), (1, 1, MAX_VALUE),
    (0, 1, 1, MAX_VALUE), (1, 5, 1), (0, 5, 5, 1), (0, 1, 5, MAX_VALUE),
])))
numeric_cases.append(("wide_counts", render(big_values(65, 300000), [(0, 1, 300000, 1), (0, 1, 300000, MAX_VALUE), (0, 2, 299999, 500000000), (1, 150000, 1), (0, 1, 300000, 1)])))
add_named("12_numeric", numeric_cases)

long_rng = random.Random(66)
suite.add("13_long_run", "full_range_sweep", render(
    big_values(66, MAX_N),
    [(0, 1, MAX_N, int(long_rng.randint(1, MAX_VALUE))) for _ in range(MAX_Q)]))
extreme_rng = random.Random(67)
extreme_queries = []
for index in range(MAX_Q):
    if index % 2 == 1:
        extreme_queries.append((1, extreme_rng.randint(1, MAX_N),
                                extreme_rng.randint(1, MAX_VALUE)))
    else:
        extreme_queries.append((0, 1, MAX_N,
                                extreme_rng.randint(1, MAX_VALUE)))
suite.add("14_extreme", "mixed_full_range",
          render(big_values(68, MAX_N), extreme_queries))
suite.add("15_envelope", "no_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "leading_zeros",
          "0005\n0001 0002 0003 0004 0005\n0003\n0 0001 0005 0010\n1 0002 0020\n0 0001 0003 0010\n",
          raw=True)
suite.add("15_envelope", "tabs",
          "5\n1\t2\t3\t4\t5\n3\n0\t1\t5\t10\n1\t2\t20\n0\t1\t3\t10\n", raw=True)
suite.add("15_envelope", "crlf",
          "5\r\n1 2 3 4 5\r\n3\r\n0 1 5 10\r\n1 2 20\r\n0 1 3 10\r\n", raw=True)
suite.add("17_memory", "all_positions_updated", render(
    big_values(70, MAX_N),
    [(1, index + 1, int(value))
     for index, value in enumerate(big_values(69, MAX_Q))]))
suite.skip("16_recursion", "The segment tree and Fenwick tallies are flat arrays walked by index loops; the statement has no recursion.")
suite.skip("18_precision", "Every array value, threshold and answer is an integer; the statement has no floating-point values.")
suite.skip("19_collision", "The solution uses dense value slots and Fenwick arrays, never a hash table, so no key set can collide.")
suite.skip("20_heuristic_trap", "The statement asks for an exact count of entries at least a threshold; the tree makes no greedy or approximate choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
