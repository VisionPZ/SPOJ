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

SAMPLE = "2\n2 false\n1 true\n2\n2 false\n1 false\n0\n"


def brute(statements):
    count = len(statements)
    for mask in range(1 << count):
        satisfied = True
        for index, (target, weight) in enumerate(statements):
            truth = (mask >> index) & 1
            target_truth = (mask >> (target - 1)) & 1
            if (truth ^ target_truth) != weight:
                satisfied = False
                break
        if satisfied:
            return "NOT PARADOX"
    return "PARADOX"


def solve(statements):
    count = len(statements)
    adjacency = [[] for _ in range(count + 1)]
    for index, (target, weight) in enumerate(statements, start=1):
        adjacency[index].append((target, weight))
        adjacency[target].append((index, weight))
    value = [-1] * (count + 1)
    for start in range(1, count + 1):
        if value[start] != -1:
            continue
        value[start] = 0
        pending = [start]
        while pending:
            node = pending.pop()
            for neighbour, weight in adjacency[node]:
                expected = value[node] ^ weight
                if value[neighbour] == -1:
                    value[neighbour] = expected
                    pending.append(neighbour)
                elif value[neighbour] != expected:
                    return "PARADOX"
    return "NOT PARADOX"


for trial in range(300):
    generator = random.Random(9000 + trial)
    count = generator.randint(1, 7)
    statements = [(generator.randint(1, count), generator.randint(0, 1))
                  for _ in range(count)]
    assert solve(statements) == brute(statements), statements


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position < len(tokens):
        count = int(tokens[position])
        position += 1
        if count == 0:
            break
        statements = []
        for _ in range(count):
            target = int(tokens[position])
            weight = 0 if tokens[position + 1] == "true" else 1
            position += 2
            statements.append((target, weight))
        lines.append(solve(statements))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "PARADOX\nNOT PARADOX\n"


def document(cases):
    text = ""
    for statements in cases:
        text += f"{len(statements)}\n"
        for target, weight in statements:
            text += f"{target} {'false' if weight else 'true'}\n"
    return text + "0\n"


def cycle_chain(count, weight=0, closing=1):
    statements = [(index + 1, weight) for index in range(1, count)]
    statements.append((closing, weight))
    return statements


def reverse_chain(count, weight=0):
    return [(index - 1 if index > 1 else count, weight) for index in range(1, count + 1)]


MAX_INPUT = ("100\n" + "100 false\n" * 100) * 10000 + "0\n"
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_INPUT = ("1\n1 true\n") * 10000 + "0\n"
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT_INPUT)
EXTREME_INPUT = ("100\n" + "100 true\n" * 100) * 10000 + "0\n"
assert len(MAX_INPUT) == 10040002
assert len(MAX_OUTPUT_EXPECTED) == 120000

suite = Suite("PARADOX", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[(1, 0)]]),
    document([[(1, 1)]]),
    document([[(1, 0), (1, 0)]]),
    document([[(1, 1), (2, 1)]]),
    document([[(2, 0), (1, 0)]]),
    document([[(2, 1), (1, 1)]]),
    document([[(1, 0), (2, 0)]]),
])
suite.add_many("03_boundary", [
    document([[(100, 0)] * 100]),
    document([[(100, 1)] * 100]),
    document([[(1, 0)] * 100]),
    document([[(1, 1)] * 100]),
    document([[(100, 0), (1, 1)] * 50]),
    document([[(1, 1), (100, 0)] * 50]),
])
suite.add_many("04_structured", [
    document([cycle_chain(100, 0), [(1, 0)]]),
    document([reverse_chain(100, 0)]),
    document([reverse_chain(100, 1)]),
    document([[(1, 0)] * 99 + [(2, 0)]]),
    document([[(1, 1)] * 99 + [(2, 1)]]),
    document([[(index, index % 2) for index in range(1, 101)]]),
])
adversarial_heads = [
    cycle_chain(99, 1) + [(1, 0)],
    cycle_chain(100, 0)[:-1] + [(1, 1)],
    [(index % 100 + 1, 1 if index in (10, 60) else 0) for index in range(1, 101)],
    [(index + 1, 1) for index in range(1, 100)] + [(100, 0)],
    [(50, 1)] * 100,
    [(index, 0) for index in range(1, 51)] + [(index, 1) for index in range(51, 101)],
]
suite.add_many("05_adversarial", [document([statements]) for statements in adversarial_heads])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        size = rng.randint(1, 100)
        cases.append([(rng.randint(1, size), rng.randint(0, 1)) for _ in range(size)])
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    small = [[(target, weight)] for target in (1,) for weight in (0, 1)]
    small += [[(first, first_weight), (second, second_weight)]
              for first in (1, 2) for first_weight in (0, 1)
              for second in (1, 2) for second_weight in (0, 1)]
    yield "small", document(small)
    triples = [
        [(first, first_weight), (second, second_weight), (third, third_weight)]
        for first in (1, 2, 3) for first_weight in (0, 1)
        for second in (1, 2, 3) for second_weight in (0, 1)
        for third in (1, 2, 3) for third_weight in (0, 1)
    ]
    for index in range(0, len(triples), 72):
        yield f"t{index:03d}", document(triples[index:index + 72])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_thousand_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_consistent", MAX_OUTPUT_INPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 1   true \n 0 \n",
    "1\n1\ttrue\n0\n",
    "1\r\n1 true\r\n0\r\n",
    "1\n1 true\n\n\n1\n1 false\n0\n",
    "01\n001 true\n0\n",
])
suite.add("10_format", "no_final_newline", "1\n1 true\n0", raw=True)
suite.add("11_state", "alternating", document([
    [(1, 1)],
    [(1, 0)],
    [(2, 1), (1, 0)],
    [(2, 1), (1, 1)],
    [(1, 1)] * 100,
    [(1, 0)] * 100,
    [(1, 1)],
    [(1, 0)],
]))
numeric = []
for step in range(300):
    size = (1, 2, 99, 100)[step % 4]
    target = size if step % 3 else 1
    numeric.append([(target, step % 2)] * size)
suite.add("12_numeric", "boundary_sweep", document(numeric))
suite.add("13_long_run", "ten_thousand_short", document([[(2, 1), (1, 0)]] * 10000))
suite.add("14_extreme", "ten_thousand_max_consistent", EXTREME_INPUT)
suite.add_many("15_envelope", [
    "  1\n1 true\n0\n",
    "1\n1 true \n0 \n",
    "1\n1 true\n0\n\n\n",
    "1\r\n1 false\r\n0\r\n",
])
suite.add_many("16_recursion", [
    document([cycle_chain(100, 0)]),
    document([cycle_chain(100, 1)]),
    document([[(index + 1, 0) for index in range(1, 100)] + [(100, 1)]]),
])
suite.add("17_memory", "ten_thousand_triples", document([[(2, 0), (3, 0), (1, 0)]] * 10000))
suite.skip("18_precision", "truth values are single bits combined with XOR, so there is no rounding or overflow")
suite.skip("19_collision", "no hashing, map or keyed lookup is used to solve this problem")
suite.add_many("20_heuristic_trap", [
    document([[(index + 1, 1) for index in range(1, 100)] + [(1, 0)]]),
    document([[(2, 0), (3, 0), (1, 1)]]),
    document([[(2, 1), (3, 1), (2, 0)]]),
    document([[(2, 0), (1, 1)]]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
