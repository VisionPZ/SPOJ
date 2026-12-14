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

SAMPLE = "5 5\n2 3\n1 2\n2 1\n2 3\n2 2\n"
BUCKET_BITS = 1024
MAX_SIZE = 1000000
MAX_QUERIES = 1000000


class IndexSet:
    def __init__(self, size):
        self.bucket_count = (size + BUCKET_BITS - 1) // BUCKET_BITS
        self.buckets = [0] * self.bucket_count
        self.occupied = 0

    def add(self, index):
        position = index - 1
        bucket = position // BUCKET_BITS
        self.buckets[bucket] |= 1 << (position % BUCKET_BITS)
        self.occupied |= 1 << bucket

    def first_at_least(self, index):
        position = index - 1
        bucket = position // BUCKET_BITS
        offset = position % BUCKET_BITS
        word = self.buckets[bucket] >> offset
        if word:
            return position + (word & -word).bit_length()
        rest = self.occupied >> (bucket + 1)
        if not rest:
            return -1
        next_bucket = bucket + 1 + (rest & -rest).bit_length() - 1
        word = self.buckets[next_bucket]
        return next_bucket * BUCKET_BITS + (word & -word).bit_length()


def int_stream(text):
    number = 0
    in_number = False
    for character in text:
        if '0' <= character <= '9':
            number = number * 10 + (ord(character) - 48)
            in_number = True
        elif in_number:
            yield number
            number = 0
            in_number = False
    if in_number:
        yield number


def oracle(text):
    stream = int_stream(text)
    try:
        size = next(stream)
        query_count = next(stream)
    except StopIteration:
        return ""
    marked = IndexSet(size)
    lines = []
    for _ in range(query_count):
        query_type = next(stream)
        argument = next(stream)
        if query_type == 1:
            marked.add(argument)
        else:
            lines.append(str(marked.first_at_least(argument)))
    return "\n".join(lines) + ("\n" if lines else "")


def brute(text):
    tokens = [int(token) for token in text.split()]
    size = tokens[0]
    query_count = tokens[1]
    marked = [False] * (size + 1)
    lines = []
    position = 2
    for _ in range(query_count):
        query_type = tokens[position]
        argument = tokens[position + 1]
        position += 2
        if query_type == 1:
            marked[argument] = True
        else:
            answer = -1
            for index in range(argument, size + 1):
                if marked[index]:
                    answer = index
                    break
            lines.append(str(answer))
    return "\n".join(lines) + ("\n" if lines else "")


def document(size, queries):
    lines = [f"{size} {len(queries)}"]
    for query_type, argument in queries:
        lines.append(f"{query_type} {argument}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "-1\n2\n-1\n2\n"
assert brute(SAMPLE) == "-1\n2\n-1\n2\n"

for trial in range(300):
    generator = random.Random(4200 + trial)
    size = generator.randint(1, 8)
    queries = [(generator.randint(1, 2), generator.randint(1, size))
               for _ in range(generator.randint(1, 12))]
    text = document(size, queries)
    assert oracle(text) == brute(text), text

MAX_INPUT = document(
    MAX_SIZE, [(1, MAX_SIZE - (index % 1000)) for index in range(MAX_QUERIES)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(
    MAX_SIZE, [(1, MAX_SIZE)] + [(2, 1)] * (MAX_QUERIES - 1))
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("SOLVEIT", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(1, [(2, 1)]),
    document(1, [(1, 1), (2, 1)]),
    document(2, [(1, 2), (2, 1)]),
    document(2, [(2, 2)]),
])
suite.add_many("03_boundary", [
    document(MAX_SIZE, [(1, MAX_SIZE), (2, MAX_SIZE), (2, 1), (1, 1), (2, 1)]),
    document(MAX_SIZE, [(2, MAX_SIZE)]),
    document(MAX_SIZE, [(1, 1), (2, MAX_SIZE)]),
    document(1, [(1, 1), (2, 1), (1, 1), (2, 1)]),
])
increasing = ([(1, index) for index in range(1, 2001)] +
              [(2, index) for index in range(1, 2001)])
decreasing = ([(1, index) for index in range(2000, 0, -1)] +
              [(2, index) for index in range(2000, 0, -1)])
all_equal = [(1, 1000)] * 3000 + [(2, 1000)] * 3000
alternating = []
for index in range(1, 3001):
    alternating.append((1, index))
    alternating.append((2, max(1, index - 500)))
suite.add_many("04_structured", [
    document(2000, increasing),
    document(2000, decreasing),
    document(2000, all_equal),
    document(3000, alternating),
])
suite.add("05_adversarial", "full_descent",
          document(MAX_SIZE, [(1, 1)] * 1000 + [(2, MAX_SIZE)] * 199000))


def random_block(generator, count):
    size = generator.choice([1, 2, 10, 1000, 100000, MAX_SIZE])
    queries = []
    for _ in range(count):
        if generator.random() < 0.5:
            queries.append((1, generator.randint(1, size)))
        else:
            queries.append((2, generator.randint(1, size)))
    return document(size, queries)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_blocks():
    cases = []
    for query_count in (1, 2):
        options = [(query_type, argument)
                   for query_type in (1, 2) for argument in range(1, 4)]
        for combination in itertools.product(options, repeat=query_count):
            cases.append(document(3, list(combination)))
    for index, text in enumerate(cases):
        yield f"g{index:03d}", text


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_queries", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "max_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 5   5 \n2 3\n1 2\n\n2 1\n2 3\n2 2\n",
    "5 5\r\n2 3\r\n1 2\r\n2 1\r\n2 3\r\n2 2\r\n",
    "\t5\t5\t\n\t2\t3\t\n1 2\n2\t1\n2 3\n2 2\n",
])
suite.add_many("11_state", [
    document(5, [(1, 3), (2, 1), (2, 3)] * 3),
    document(6, [(1, 4), (2, 5), (1, 2), (2, 1), (2, 5), (1, 4), (2, 4)] * 2),
])
suite.add_many("12_numeric", [
    document(MAX_SIZE, [(1, MAX_SIZE), (2, MAX_SIZE), (2, 1),
                        (1, MAX_SIZE), (2, MAX_SIZE)]),
    document(MAX_SIZE, [(2, 1)] * 1000 + [(1, 1)] + [(2, 1)] * 1000),
    document(MAX_SIZE, [(1, MAX_SIZE - 1), (2, MAX_SIZE)]),
])
long_run_queries = []
for _ in range(1000):
    long_run_queries.extend((1, index) for index in range(1, 501))
    long_run_queries.extend((2, index) for index in range(1, 501))
suite.add("13_long_run", "repeated_block", document(MAX_SIZE, long_run_queries))
suite.add("14_extreme", "combined_maxima",
          document(MAX_SIZE, [(1, 500000 + index) for index in range(500000)] +
                   [(2, 1)] * 500000))
suite.add("15_envelope", "no_final_newline",
          "5 5\n2 3\n1 2\n2 1\n2 3\n2 2", raw=True)
suite.add("15_envelope", "tabs", "5 5\n2\t3\n1\t2\n2\t1\n2\t3\n2\t2\n")
suite.add("15_envelope", "leading_zeros",
          "0005 0005\n0002 0003\n0001 0002\n0002 0001\n0002 0002\n0001 0001\n")
suite.add("15_envelope", "trailing_spaces",
          "5 5 \n2 3 \n1 2 \n2 1 \n2 3 \n2 2 \n")
suite.skip("16_recursion",
           "the solution is fully iterative: flat arrays and loops only, no recursion")
suite.add("17_memory", "full_table",
          document(MAX_SIZE, [(1, MAX_SIZE - index) for index in range(100000)]))
suite.skip("18_precision",
           "all arithmetic is exact integer counting; the statement has no floating point")
suite.skip("19_collision",
           "the solution has no hash container: it indexes a fenwick array by position")
suite.skip("20_heuristic_trap",
           "every type-2 answer is an exact minimum from the fenwick tree, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
