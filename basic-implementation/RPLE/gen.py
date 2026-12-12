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

SAMPLE = """3
3 2
0 1
2 1
3 3
0 1
2 1
0 2
4 2
2 3
0 1
"""

SAMPLE_EXPECTED = """Scenario #1: spying
Scenario #2: spied
Scenario #3: spying
"""


def oracle(text):
    tokens = text.split()
    position = 0
    scenario_count = int(tokens[position])
    position += 1
    lines = []
    for scenario in range(1, scenario_count + 1):
        person_count = int(tokens[position])
        position += 1
        relation_count = int(tokens[position])
        position += 1
        spies = [False] * person_count
        edges = []
        for _ in range(relation_count):
            source = int(tokens[position])
            position += 1
            target = int(tokens[position])
            position += 1
            edges.append((source, target))
            spies[source] = True
        exposed = False
        for _, target in edges:
            if spies[target]:
                exposed = True
                break
        lines.append(f"Scenario #{scenario}: {'spied' if exposed else 'spying'}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == SAMPLE_EXPECTED


def document(cases):
    text = f"{len(cases)}\n"
    persons = 0
    for person_count, edges in cases:
        text += f"{person_count} {len(edges)}\n"
        persons = max(persons, person_count)
        for source, target in edges:
            text += f"{source} {target}\n"
    assert persons >= 1
    return text


def max_case(person_count, relation_count, generator):
    edges = [(generator.randrange(person_count), generator.randrange(person_count))
             for _ in range(relation_count)]
    for index in range(person_count):
        edges[index] = (index, generator.randrange(person_count))
    return person_count, edges


def random_block(rng, count):
    cases = []
    for _ in range(count):
        person_count = rng.randint(2, 40)
        relation_count = rng.randint(1, 80)
        if rng.random() < 0.5:
            split = rng.randint(1, person_count - 1)
            sources = list(range(split))
            civilians = list(range(split, person_count))
            edges = [(rng.choice(sources), rng.choice(civilians))
                     for _ in range(relation_count)]
        else:
            edges = [(rng.randrange(person_count), rng.randrange(person_count))
                     for _ in range(relation_count)]
        cases.append((person_count, edges))
    return cases


generator = random.Random(20261212)
MAX_INPUT = document([max_case(1000, 10000, generator) for _ in range(20)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(1, [(0, 0)]) for _ in range(2000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("RPLE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, [(0, 0)])]),
    document([(2, [(0, 1)])]),
    document([(2, [(0, 1), (1, 0)])]),
    document([(2, [(0, 1), (1, 1)])]),
    document([(3, [(0, 1), (0, 2)])]),
])
suite.add_many("03_boundary", [
    document([(1, [(0, 0), (0, 0)])]),
    document([(1000, [(0, 999)])]),
    document([(1000, [(999, 0)])]),
    document([(1000, [(0, 999)] * 10000)]),
    document([(1000, [(0, 999), (999, 0)])]),
])
suite.add_many("04_structured", [
    document([(1000, [(index, index + 1) for index in range(999)])]),
    document([(1000, [(index + 1, index) for index in range(999)])]),
    document([(1000, [(0, 0)] * 10000)]),
    document([(1000, [(5, 6)] * 10000)]),
    document([(1000, [(index, index + 1) for index in range(0, 999, 2)])]),
    document([(1000, [(index, 0) for index in range(1, 1000)])]),
])
suite.add_many("05_adversarial", [
    document([(1000, [(index, index + 1) for index in range(998)] + [(0, 999)])]),
    document([(1000, [(0, index) for index in range(1, 1000)]
               + [(index, 0) for index in range(1, 1000)])]),
    document([(1000, [(index, 1000 - index) for index in range(1, 500)] * 20)]),
    document([(1000, [(index, (index + 1) % 999) for index in range(999)]
               + [(0, 999)])]),
])
suite.random_cases(lambda rng, count: document(random_block(rng, count)),
                   seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [(a, b) for a in range(2) for b in range(2)]
    small = []
    for mask in range(1 << len(pairs)):
        small.append((2, [pairs[index] for index in range(len(pairs))
                          if mask >> index & 1]))
    triples = [(a, b) for a in range(3) for b in range(3)]
    for edge in triples:
        small.append((3, [edge]))
    for first in range(len(triples)):
        for second in range(first + 1, len(triples)):
            small.append((3, [triples[first], triples[second]]))
    for index in range(0, len(small), 8):
        yield f"g{index:03d}", document(small[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "two_thousand_cases", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 2  1 \n 0  1 \n",
    "1\n\n2 1\n\n0 1\n\n",
    "1\r\n2 1\r\n0 1\r\n",
    "1\n2\t1\n0\t1\n",
    "1\n2 1\n0 1 \n",
])
suite.add_many("11_state", [
    document([(3, [(0, 1), (1, 2), (2, 0)]), (3, [(0, 1)])]),
    document([(3, [(0, 1)]), (3, [(0, 1), (1, 2), (2, 0)])]),
    document([(5, [(4, 4), (3, 3), (2, 2)]), (2, [(0, 1)])]),
])
suite.add("12_numeric", "largest_values",
          document([(1000, [(999, 999), (0, 999), (999, 0), (999, 0)])]))
suite.add("13_long_run", "repeated_max_case",
          document([max_case(1000, 10000, generator) for _ in range(32)]))
suite.add("14_extreme", "combined_maxima",
          document([(1000, [(index % 1000, (index * 7 + 3) % 1000)
                            for index in range(10000)])]))
suite.add("15_envelope", "no_final_newline", "1\n2 1\n0 1", raw=True)
suite.add("15_envelope", "tabs", "1\n3\t2\n0\t1\n1\t2\n")
suite.add("15_envelope", "leading_zeros", "1\n1000 1\n007 001\n")
suite.skip("16_recursion", "the solution is one flat pass over the edge list, with no recursion or nesting")
suite.skip("17_memory", "the largest allocation is a 1000-entry flag array plus 10000 stored edges")
suite.skip("18_precision", "only small integer indices are compared, so there is no rounding or overflow")
suite.skip("19_collision", "no hashing is used: an index addresses a plain flag array directly")
suite.skip("20_heuristic_trap", "exact set membership decides every case, with no greedy or heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
