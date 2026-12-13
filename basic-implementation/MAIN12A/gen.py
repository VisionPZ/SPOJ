#!/usr/bin/env python3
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
from spoj_hardcases import Suite

SAMPLE = "4\n1\n2\n3\n4\n"
SAMPLE_EXPECTED = "Case #1: 1\nCase #2: 2\nCase #3: 3\nCase #4: 3\n"


def build_sequence(limit):
    terms = [1]
    pending = deque([1])
    symbol = 2
    while len(terms) < limit:
        length = pending.popleft()
        terms.extend([symbol] * length)
        pending.extend([symbol] * length)
        symbol += 1
    return terms


def naive_sequence(limit):
    blocks = [[1]]
    while sum(len(block) for block in blocks) < limit:
        flat = [value for block in blocks for value in block]
        next_symbol = len(blocks) + 1
        blocks.append([next_symbol] * flat[len(blocks) - 1])
    flat = [value for block in blocks for value in block]
    return flat[:limit]


assert naive_sequence(4000) == build_sequence(4000)[:4000]

_cached_limit = 0
_cached_terms = [1]


def sequence(limit):
    global _cached_limit, _cached_terms
    if limit > _cached_limit:
        _cached_terms = build_sequence(limit)
        _cached_limit = limit
    return _cached_terms


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    case_count = int(tokens[0])
    queries = [int(tokens[index + 1]) for index in range(case_count)]
    if not queries:
        return ""
    terms = sequence(max(queries))
    return "".join(
        f"Case #{index + 1}: {terms[query - 1]}\n"
        for index, query in enumerate(queries))


assert oracle(SAMPLE) == SAMPLE_EXPECTED


def document(cases):
    return f"{len(cases)}\n" + "".join(f"{value}\n" for value in cases)


generator = random.Random(20261210)
MAX_INPUT = document([1000000] * 10000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([1000000] * 9999 + [999999])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MAIN12A", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_INPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([3]),
    document([1, 1]),
    document([1, 2, 3, 4, 5]),
])

suite.add_many("03_boundary", [
    document([999999, 1000000]),
    document([2, 1000000]),
    document([1000000, 1]),
])

suite.add_many("04_structured", [
    document(list(range(1, 1001))),
    document(list(range(1000, 0, -1))),
    document([7] * 1000),
    document([1, 1000000] * 500),
    document([index % 10 + 1 for index in range(1000)]),
])

terms = sequence(1000000)
boundaries = [index + 1 for index in range(1, len(terms))
              if terms[index] != terms[index - 1]][:400]
adversarial = [position for boundary in boundaries
               for position in (boundary - 1, boundary, boundary + 1)
               if 1 <= position <= 1000000]
suite.add("05_adversarial", "block_boundaries", document(adversarial))

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, 1000000) for _ in range(rng.randint(1, count))]),
    seeds=32, per_seed=100)

suite.add("07_exhaustive", "all_prefixes", document(list(range(1, 501))))

suite.add("08_max_input", "ten_thousand_max", MAX_INPUT,
          expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "near_max_output", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)

suite.add_many("10_format", [
    " 1 \n 3 \n 1  2  3 \n",
    "2\n\n1\n\n2\n\n",
    "1\n3\n1 2 3\n\n",
])

suite.add_many("11_state", [
    document([5, 5, 5, 5, 5]),
    document([10, 5, 10, 5]),
    document([1000000, 1, 1000000, 1]),
])

suite.add_many("12_numeric", [
    document([1000000, 999999, 1000000]),
    document([1, 1000000, 2, 999999]),
])

suite.add("13_long_run", "max_repeated",
          document([1000000] * 9998 + [999998, 999997]))
suite.add("14_extreme", "combined_maxima", document([1000000, 999999] * 5000))

suite.add("15_envelope", "no_final_newline", "1\n3\n1 2 3", raw=True)
suite.add_many("15_envelope", [
    "1\r\n3\r\n1 2 3\r\n",
    "1\n3\n000001 000002 000003\n",
    "1\n3\n1\t2\t3\n",
    "1\n3\n1 2 3   \n",
])

suite.skip("16_recursion", "the generator is one flat iterative loop with no recursion")
suite.add("17_memory", "full_table", document([1000000]))
suite.skip("18_precision", "the sequence is pure integer indexing, with no arithmetic rounding")
suite.skip("19_collision", "no hash container or keyed lookup is used anywhere")
suite.skip("20_heuristic_trap", "the sequence is fully determined, with no greedy or heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
