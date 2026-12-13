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

SAMPLE = "6 4\n1 1 1 -1 -1 -1\n1 3\n1 4\n1 5\n1 6\n"


def document(values, queries):
    lines = [f"{len(values)} {len(queries)}", " ".join(map(str, values))]
    lines.extend(f"{left} {right}" for left, right in queries)
    return "\n".join(lines) + "\n"


def answers_brute(pref, queries):
    out = [0] * len(queries)
    for index, (left, right) in enumerate(queries):
        first = {}
        best = 0
        for position in range(left, right + 1):
            value = pref[position]
            seen = first.get(value)
            if seen is None:
                first[value] = position
            else:
                length = position - seen
                if length > best:
                    best = length
        out[index] = best
    return out


def answers_blocks(pref, queries, n):
    m = len(queries)
    block_size = max(1, int(n / max(1, m) ** 0.5))
    order = sorted(range(m), key=lambda index: (queries[index][0] // block_size,
                                               queries[index][1]))
    size = 2 * n + 1
    off = n
    first_pos = [-1] * size
    last_pos = [-1] * size
    first_left = [-1] * size
    out = [0] * m
    current_block = -1
    block_end = 0
    current_right = 0
    suffix_best = 0
    touched = []
    for qi in order:
        left, right = queries[qi]
        block = left // block_size
        if block != current_block:
            for value in touched:
                first_pos[value] = -1
                last_pos[value] = -1
            touched.clear()
            current_block = block
            block_end = min(n, block * block_size + block_size - 1)
            current_right = block_end
            suffix_best = 0
        if right <= block_end:
            first = {}
            best = 0
            for position in range(left, right + 1):
                value = pref[position]
                seen = first.get(value)
                if seen is None:
                    first[value] = position
                else:
                    length = position - seen
                    if length > best:
                        best = length
            out[qi] = best
            continue
        while current_right < right:
            current_right += 1
            value = pref[current_right] + off
            if first_pos[value] == -1:
                first_pos[value] = current_right
                touched.append(value)
            last_pos[value] = current_right
            length = last_pos[value] - first_pos[value]
            if length > suffix_best:
                suffix_best = length
        best = suffix_best
        left_touched = []
        for position in range(left, block_end + 1):
            value = pref[position] + off
            seen = first_left[value]
            if seen == -1:
                first_left[value] = position
                left_touched.append(value)
                last = last_pos[value]
                if last != -1:
                    length = last - position
                    if length > best:
                        best = length
            else:
                length = position - seen
                if length > best:
                    best = length
        for value in left_touched:
            first_left[value] = -1
        out[qi] = best
    return out


def oracle(text):
    tokens = text.split()
    position = 0
    n = int(tokens[position])
    position += 1
    m = int(tokens[position])
    position += 1
    pref = [0] * (n + 1)
    smallest = 1
    largest = -1
    for index in range(n):
        value = int(tokens[position])
        position += 1
        pref[index + 1] = pref[index] + value
        if value < smallest:
            smallest = value
        if value > largest:
            largest = value
    queries = []
    for _ in range(m):
        left = int(tokens[position])
        right = int(tokens[position + 1])
        position += 2
        queries.append((left - 1, right))
    if smallest == largest:
        return "0\n" * m
    if n * m <= 1500000:
        result = answers_brute(pref, queries)
    else:
        result = answers_blocks(pref, queries, n)
    return "".join(f"{value}\n" for value in result)


assert oracle(SAMPLE) == "0\n2\n4\n6\n"
assert oracle("1 1\n1\n1 1\n") == "0\n"
assert oracle("1 1\n-1\n1 1\n") == "0\n"
assert oracle("2 1\n1 -1\n1 2\n") == "2\n"

for trial in range(400):
    checker = random.Random(9000 + trial)
    count = checker.randint(1, 14)
    sample_values = [checker.choice((-1, 1)) for _ in range(count)]
    sample_pref = [0]
    for value in sample_values:
        sample_pref.append(sample_pref[-1] + value)
    sample_queries = []
    for _ in range(checker.randint(1, 10)):
        left = checker.randint(0, count - 1)
        right = checker.randint(left + 1, count)
        sample_queries.append((left, right))
    assert answers_brute(sample_pref, sample_queries) == answers_blocks(
        sample_pref, sample_queries, count), (sample_values, sample_queries)

wide = random.Random(424242)
wide_values = [wide.choice((-1, 1)) for _ in range(150)]
wide_pref = [0]
for value in wide_values:
    wide_pref.append(wide_pref[-1] + value)
wide_queries = []
for _ in range(90):
    left = wide.randint(0, 149)
    right = wide.randint(left + 1, 150)
    wide_queries.append((left, right))
assert answers_brute(wide_pref, wide_queries) == answers_blocks(
    wide_pref, wide_queries, 150)

generator = random.Random(20261213)
MAX_N = 50000
max_values = [generator.choice((-1, 1)) for _ in range(MAX_N)]
max_queries = []
for _ in range(MAX_N):
    left = generator.randint(1, MAX_N)
    right = generator.randint(left, MAX_N)
    max_queries.append((left, right))
MAX_INPUT = document(max_values, max_queries)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

alternating = [1 if index % 2 == 0 else -1 for index in range(MAX_N)]
MAX_OUTPUT = document(alternating, [(1, MAX_N)] * MAX_N)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ZQUERY", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1 1\n-1\n1 1\n",
    "1 1\n1\n1 1\n",
    "2 2\n1 -1\n1 2\n2 2\n",
    "2 1\n-1 -1\n1 2\n",
])
suite.add_many("03_boundary", [
    "2 2\n1 1\n1 2\n1 1\n",
    "3 3\n1 -1 1\n1 3\n1 1\n2 3\n",
    document([1] * MAX_N, [(1, MAX_N)]),
])
structured_queries = []
structure_rng = random.Random(777)
for _ in range(1000):
    left = structure_rng.randint(1, 1000)
    right = structure_rng.randint(left, 1000)
    structured_queries.append((left, right))
suite.add_many("04_structured", [
    document([1] * 1000, structured_queries),
    document([-1] * 1000, structured_queries),
    document([1 if index % 2 == 0 else -1 for index in range(1000)], structured_queries),
    document([1] * 500 + [-1] * 500, structured_queries),
    document([1, 1, -1, -1] * 250, structured_queries),
])
adversarial_queries = []
for index in range(5000):
    left = (index % 100) + 1
    right = 5000 - (index % 50)
    if right < left:
        right = left
    adversarial_queries.append((left, right))
suite.add_many("05_adversarial", [
    document([1 if index % 2 == 0 else -1 for index in range(5000)],
             adversarial_queries),
    document([1] * 2500 + [-1] * 2500, adversarial_queries),
    document([1, -1] * 2500, list(reversed(adversarial_queries))),
])


def random_document(rng, count):
    n = rng.randint(1, 40)
    m = rng.randint(1, 40)
    values = [rng.choice((-1, 1)) for _ in range(n)]
    queries = []
    for _ in range(m):
        left = rng.randint(1, n)
        right = rng.randint(left, n)
        queries.append((left, right))
    return document(values, queries)


suite.random_cases(random_document, seeds=32, per_seed=20)


def exhaustive_documents():
    documents = []
    for n in range(3, 6):
        for mask in range(1 << n):
            values = [1 if (mask >> bit) & 1 else -1 for bit in range(n)]
            queries = [(left, right) for left in range(1, n + 1)
                       for right in range(left, n + 1)]
            documents.append(document(values, queries))
    for index, text in enumerate(documents):
        yield f"g{index:03d}", text


suite.exhaustive_cases(exhaustive_documents)
suite.add("08_max_input", "random_full", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_maximum", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "6 4\r\n1 1 1 -1 -1 -1\r\n1 3\r\n1 4\r\n1 5\r\n1 6\r\n",
    "  6   4 \n 1  1 1 -1 -1 -1 \n 1 3 \n1 4\n1 5\n 1 6 \n",
])
suite.add_many("11_state", [
    "6 4\n1 1 1 -1 -1 -1\n1 6\n1 6\n1 6\n1 6\n",
    "6 4\n-1 1 1 -1 1 -1\n1 6\n1 6\n3 5\n3 5\n",
])
suite.add("12_numeric", "prefix_extreme",
          document([1] * (MAX_N - 1) + [-1], [(1, MAX_N), (MAX_N, MAX_N)]))
long_queries = []
long_rng = random.Random(555)
for _ in range(MAX_N):
    left = long_rng.randint(1, MAX_N)
    right = long_rng.randint(left, MAX_N)
    long_queries.append((left, right))
suite.add("13_long_run", "all_positive", document([1] * MAX_N, long_queries))
extreme_rng = random.Random(314159)
extreme_values = [1 if index % 2 == 0 else -1 for index in range(MAX_N)]
extreme_queries = []
for _ in range(MAX_N):
    left = extreme_rng.randint(1, MAX_N)
    right = extreme_rng.randint(left, MAX_N)
    extreme_queries.append((left, right))
suite.add("14_extreme", "alternating_full", document(extreme_values, extreme_queries))
suite.add("15_envelope", "no_final_newline", "6 4\n1 1 1 -1 -1 -1\n1 3\n1 4\n1 5\n1 6",
          raw=True)
suite.add("15_envelope", "tabs", "6\t4\n1\t1\t1\t-1\t-1\t-1\n1\t3\n1\t4\n1\t5\n1\t6\n")
suite.skip("16_recursion", "the algorithm is iterative, with no recursion or call chain")
suite.skip("17_memory", "the state is a few O(N) integer arrays, far under the 1536 MB limit")
suite.skip("18_precision", "prefix sums of plus or minus one stay within 32 bits, magnitude at most 50000")
suite.skip("19_collision", "no hashing is used; prefix values are exact small integers")
suite.skip("20_heuristic_trap", "the answer maximizes over all equal-prefix pairs, so no greedy choice exists")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
