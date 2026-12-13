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
    "4\n1003 1 200 2\n10\n1 1 1 0 1 1 0 1 1 1\n"
    "7\n6 5 4 3 2 1 0\n0\n"
)


def hindex_by_sorting(values):
    ordered = sorted(values, reverse=True)
    best = 0
    for rank, citations in enumerate(ordered, start=1):
        if citations < rank:
            break
        best = rank
    return best


def hindex_by_counting(values):
    limit = len(values)
    counts = [0] * (limit + 1)
    for citations in values:
        counts[min(citations, limit)] += 1
    at_least = 0
    for citations in range(limit, -1, -1):
        at_least += counts[citations]
        if at_least >= citations:
            return citations
    return 0


for trial in range(200):
    generator = random.Random(4200 + trial)
    count = generator.randint(1, 6)
    values = [generator.randint(0, 7) for _ in range(count)]
    assert hindex_by_sorting(values) == hindex_by_counting(values), values


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position < len(tokens):
        count = int(tokens[position])
        position += 1
        if count == 0:
            break
        values = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        lines.append(str(hindex_by_counting(values)))
    return "\n".join(lines) + ("\n" if lines else "")


assert oracle(SAMPLE) == "2\n1\n3\n"


def document(cases):
    text = ""
    for values in cases:
        text += f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text + "0\n"


generator = random.Random(20261213)
MAX_INPUT = document([[1000] * 1000 for _ in range(500)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[1] for _ in range(10000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("BOPERISH", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[0]]),
    document([[1]]),
    document([[0, 0, 0]]),
    document([[1, 0]]),
])
suite.add_many("03_boundary", [
    document([[1000] * 1000]),
    document([[0] * 1000]),
    document([[1000] + [0] * 999]),
    document([[1000]]),
    document([[999, 1000]]),
])
suite.add_many("04_structured", [
    document([list(range(1000))]),
    document([list(range(999, -1, -1))]),
    document([[7] * 1000]),
    document([[1000 if index % 2 == 0 else 0 for index in range(1000)]]),
    document([[5, 5, 5, 1, 1, 1, 1, 0]]),
])
suite.add_many("05_adversarial", [
    document([[1000] * 500 + [0] * 500]),
    document([[3] * 1000]),
    document([[2, 2, 2]]),
    document([[1] * 999 + [1000]]),
])

suite.random_cases(lambda rng, count: document(
    [[rng.randint(0, 1000) for _ in range(rng.randint(1, 1000))]
     for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [[a, b] for a in range(0, 5) for b in range(0, 5)]
    triples = [[a, b, c] for a in range(0, 3) for b in range(0, 3)
               for c in range(0, 3)]
    for label_set, cases in (("pairs", pairs), ("triples", triples)):
        for index in range(0, len(cases), 10):
            yield f"{label_set}{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_hundred_max_cases", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_thousand_tiny_cases", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 1  2  3 \n 0 \n",
    "3\r\n1 2 3\r\n0\r\n",
    "\n3\n1 2 3\n\n0\n",
])
suite.add_many("11_state", [
    document([[1, 2], [1, 2], [1, 2]]),
    document([[2, 1], [1, 2], [2, 1]]),
    document([[1000], [0], [1000], [0]]),
])
suite.add_many("12_numeric", [
    document([[1003, 1, 200, 2]]),
    document([[1000000, 1]]),
    document([[1000000000]]),
])
LONG_RUN = document([[generator.randint(0, 1000) for _ in range(1000)]
                    for _ in range(300)])
suite.add("13_long_run", "three_hundred_max_cases", LONG_RUN)
suite.add("14_extreme", "combined_maxima",
          document([[1000] * 1000 for _ in range(200)]))
suite.add("15_envelope", "no_final_newline", "4\n1003 1 200 2\n0", raw=True)
suite.add_many("15_envelope", [
    "3\n1\t2\t3\n0\n",
    "003\n001 002 003\n0\n",
    "3 \n1 2 3 \n0 \n",
])
suite.add("15_envelope", "crlf_two_cases", "2\r\n2 1\r\n0\r\n", raw=True)
suite.skip("16_recursion",
           "the program is iterative: it reads, sorts and scans one array")
suite.skip("17_memory",
           "the largest allocation is one 1000-element citation vector")
suite.skip("18_precision",
           "every value is an exact integer, with no floating point arithmetic")
suite.skip("19_collision",
           "the algorithm sorts plain integers and uses no hash container")
suite.skip("20_heuristic_trap",
           "the h-index scan is exact, with no greedy or heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
