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

INT_MAX = 2147483647

SAMPLE = (
    "3 2\n"
    "3 4 2 5\n"
    "1 2 0 10\n"
    "6 5 5 8\n"
    "0 6\n"
    "8 2\n"
    "1 2\n"
    "8 9 0 10\n"
    "9 1\n"
    "10 1\n"
    "0 0\n"
)


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position < len(tokens):
        n = int(tokens[position])
        m = int(tokens[position + 1])
        position += 2
        if n == 0 and m == 0:
            break
        calls = []
        for _ in range(n):
            position += 2
            start = int(tokens[position])
            duration = int(tokens[position + 1])
            position += 2
            calls.append((start, start + duration))
        calls.sort()
        for _ in range(m):
            start = int(tokens[position])
            duration = int(tokens[position + 1])
            position += 2
            end = start + duration
            count = 0
            for callStart, callEnd in calls:
                if callStart >= end:
                    break
                if callEnd > start:
                    count += 1
            lines.append(str(count))
    return "\n".join(lines) + ("\n" if lines else "")


assert oracle(SAMPLE) == "3\n2\n1\n0\n"


def document(cases):
    pieces = []
    for calls, queries in cases:
        pieces.append(f"{len(calls)} {len(queries)}\n")
        for source, destination, start, duration in calls:
            pieces.append(f"{source} {destination} {start} {duration}\n")
        for start, duration in queries:
            pieces.append(f"{start} {duration}\n")
    pieces.append("0 0\n")
    return "".join(pieces)


def single(call, query):
    return document([([call], [query])])


def spanning(n, m, source=0, destination=0, start=0, duration=10000,
             queryStart=0, queryDuration=1):
    calls = [(source, destination, start, duration)] * n
    queries = [(queryStart, queryDuration)] * m
    return calls, queries


MAX_INPUT_CASES = []
for index in range(10):
    callStart = 2000000000 + index * 1000
    MAX_INPUT_CASES.append(spanning(
        9999, 99, source=10000000, destination=10000000,
        start=callStart, duration=10000,
        queryStart=callStart + 5000, queryDuration=10000))
MAX_INPUT = document(MAX_INPUT_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT_CASES = [spanning(1000, 99) for _ in range(10)]
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("HAPPYTL", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("utf-8")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("utf-8")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    single((0, 0, 0, 1), (0, 1)),
    single((0, 0, 0, 1), (1, 1)),
    single((0, 0, 5, 3), (4, 1)),
    document([([(0, 0, 0, 1)], [(0, 1)]), ([(0, 0, 0, 1)], [(1, 1)])]),
])

suite.add_many("03_boundary", [
    single((0, 0, 0, 10000), (9999, 1)),
    single((0, 0, 0, 10000), (10000, 1)),
    single((10000000, 10000000, INT_MAX - 10000, 10000), (INT_MAX - 1, 1)),
    single((0, 0, INT_MAX - 10000, 10000), (0, 10000)),
    single((10000000, 0, 0, 1), (0, 1)),
    single((0, 0, 0, 1), (INT_MAX - 1, 1)),
])

ascendingCalls = [(0, 0, index * 10, 100) for index in range(10)]
ascendingQueries = [(index * 10, 5) for index in range(10)]
suite.add_many("04_structured", [
    document([(ascendingCalls, ascendingQueries)]),
    document([(list(reversed(ascendingCalls)), ascendingQueries)]),
    document([([(0, 0, 7, 7)] * 10, [(7, 7)] * 10)]),
    document([([(0, 0, index % 3, 1 + index % 4) for index in range(12)],
               [(index % 5, 1 + index % 2) for index in range(6)])]),
    document([([(0, 0, index * 2 if index % 2 == 0 else 20 - index * 2, 5)
                for index in range(10)], [(index, 3) for index in range(8)])]),
])

suite.add_many("05_adversarial", [
    document([spanning(9999, 99, start=0, duration=1000000,
                       queryStart=0, queryDuration=10000)]),
    document([([(0, 0, index, 10) for index in range(99)],
               [(index + 10, 1) for index in range(99)])]),
    document([([(0, 0, index, 100000 - index) for index in range(1000)],
               [(500, 1), (0, 100000), (99999, 1)])]),
])


def random_block(rng, count):
    cases = []
    for _ in range(rng.randint(1, count)):
        n = rng.randint(1, 200)
        m = rng.randint(1, 8)
        calls = []
        for _ in range(n):
            start = rng.randint(0, 2000000000)
            duration = rng.randint(1, 10000)
            if start + duration > INT_MAX:
                start = INT_MAX - duration
            calls.append((rng.randint(0, 10000000), rng.randint(0, 10000000),
                          start, duration))
        queries = []
        for _ in range(m):
            start = rng.randint(0, 2000000000)
            duration = rng.randint(1, 10000)
            if start + duration > INT_MAX:
                start = INT_MAX - duration
            queries.append((start, duration))
        cases.append((calls, queries))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    intervals = [(0, 1), (0, 2), (1, 2), (1, 3), (2, 3), (0, 3)]
    cases = [([(0, 0, call[0], call[1])], [query])
             for call in intervals for query in intervals]
    for index in range(0, len(cases), 9):
        yield f"g{index:03d}", document(cases[index:index + 9])


suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "ten_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "wide_counts", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

suite.add("10_format", "spaced",
          " 3   2 \n3 4 2 5\n1 2 0 10\n6 5 5 8\n\n0 6\n8 2\n1 2\n8 9 0 10\n9 1\n10 1\n0 0\n",
          raw=True)
suite.add("10_format", "crlf", SAMPLE.replace("\n", "\r\n"), raw=True)
suite.add("10_format", "tabs", SAMPLE.replace(" ", "\t"), raw=True)
suite.add("10_format", "leading_zeros",
          "0003 0002\n0003 0004 0002 0005\n0001 0002 0000 0010\n"
          "0006 0005 0005 0008\n0000 0006\n0008 0002\n0001 0002\n"
          "0008 0009 0000 0010\n0009 0001\n0010 0001\n0000 0000\n",
          raw=True)

SAMPLE_CALLS = [(3, 4, 2, 5), (1, 2, 0, 10), (6, 5, 5, 8)]
SAMPLE_QUERIES = [(0, 6), (8, 2)]
OTHER_CALLS = [(0, 0, 10, 5), (0, 0, 0, 20)]
OTHER_QUERIES = [(5, 10), (25, 1)]
suite.add_many("11_state", [
    document([(SAMPLE_CALLS, SAMPLE_QUERIES), (SAMPLE_CALLS, SAMPLE_QUERIES)]),
    document([(SAMPLE_CALLS, SAMPLE_QUERIES), (OTHER_CALLS, OTHER_QUERIES)]),
    document([(OTHER_CALLS, OTHER_QUERIES), (SAMPLE_CALLS, SAMPLE_QUERIES)]),
])

suite.add_many("12_numeric", [
    single((0, 0, INT_MAX - 10000, 10000), (INT_MAX - 10000, 10000)),
    single((0, 0, INT_MAX - 10000, 10000), (INT_MAX - 1, 1)),
    document([([(0, 0, INT_MAX - 10000, 10000)], [(0, 1)]),
              ([(0, 0, 0, 10000)], [(INT_MAX - 10000, 10000)])]),
    single((10000000, 10000000, 2147473647, 10000), (2147473647, 10000)),
])

LONG_RUN_CASES = [spanning(9999, 99, source=index, destination=10000000 - index,
                           start=index * 100, duration=10000,
                           queryStart=index * 100 + 5000, queryDuration=5000)
                  for index in range(6)]
suite.add("13_long_run", "six_max_cases", document(LONG_RUN_CASES))

suite.add("14_extreme", "combined_maxima", document([spanning(
    9999, 99, source=10000000, destination=10000000,
    start=INT_MAX - 10000, duration=10000,
    queryStart=INT_MAX - 10000, queryDuration=10000)]))

suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "trailing_spaces",
          "3 2   \n3 4 2 5   \n1 2 0 10  \n6 5 5 8 \n0 6 \n8 2 \n1 2 \n"
          "8 9 0 10 \n9 1 \n10 1 \n0 0   ", raw=True)
suite.add("15_envelope", "blank_lines",
          "\n\n3 2\n\n3 4 2 5\n\n\n1 2 0 10\n6 5 5 8\n\n0 6\n8 2\n\n"
          "1 2\n8 9 0 10\n\n9 1\n10 1\n\n0 0\n\n", raw=True)

suite.skip("16_recursion", "there is no recursion: every query runs one flat loop over the calls")
suite.skip("18_precision", "all arithmetic is exact 32-bit integer addition and comparison, with no floating point")
suite.skip("19_collision", "the intervals live in plain arrays, so there is no hashing or key clustering")

suite.add("17_memory", "max_arrays", document([
    ([(0, 0, index, 10000) for index in range(9999)],
     [(index * 10, 10) for index in range(99)])]))

suite.add("20_heuristic_trap", "starts_outside_query", document([
    ([(0, 0, 0, 100)], [(50, 10)]),
    ([(0, 0, 50, 100)], [(0, 10)]),
    ([(0, 0, 0, 1000)], [(999, 1)]),
    ([(0, 0, 999, 1000)], [(0, 999)]),
]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
