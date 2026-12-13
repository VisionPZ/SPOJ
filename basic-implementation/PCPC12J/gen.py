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

SAMPLE = "2\n5\n2 2 3 3 3\n7\n2 2 2 2 3 3 3\n"


def luckiest(values):
    counts = {}
    for value in values:
        counts[value] = counts.get(value, 0) + 1
    best = -1
    best_count = 0
    for value in sorted(counts):
        count = counts[value]
        if count % value == 0 and count > best_count:
            best_count = count
            best = value
    return best


def brute(values):
    counts = {}
    for value in values:
        counts[value] = counts.get(value, 0) + 1
    lucky = sorted(((count, value) for value, count in counts.items()
                    if count % value == 0), key=lambda pair: (-pair[0], pair[1]))
    return lucky[0][1] if lucky else -1


for trial in range(300):
    generator = random.Random(1200 + trial)
    values = [generator.randint(1, 12) for _ in range(generator.randint(0, 30))]
    assert luckiest(values) == brute(values), values


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        count = int(tokens[position])
        position += 1
        values = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        lines.append(str(luckiest(values)))
    return "".join(line + "\n" for line in lines)


assert oracle(SAMPLE) == "3\n2\n"


def document(cases):
    text = f"{len(cases)}\n"
    for values in cases:
        text += f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text


MAX_INPUT = document([[100] * 10000 for _ in range(100)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[100] * 100 for _ in range(100)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("PCPC12J", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1]]),
    document([[2]]),
    document([[100]]),
    document([[2, 2]]),
    document([[1, 2]]),
    document([[3, 3, 3]]),
])
suite.add_many("03_boundary", [
    document([[100] * 100]),
    document([[100] * 99]),
    document([[99] * 99]),
    document([[1] * 10000]),
    document([[100] * 10000]),
])
suite.add_many("04_structured", [
    document([list(range(1, 101))]),
    document([list(range(100, 0, -1))]),
    document([[7] * 700]),
    document([[2, 2, 4, 4, 4, 4]]),
    document([[5, 3, 5, 3, 5, 3]]),
    document([[1, 2] * 1000]),
])
suite.add_many("05_adversarial", [
    document([[2, 2, 2]]),
    document([[4] * 6]),
    document([[2, 2, 3, 3, 3, 3, 3]]),
    document([[6] * 12]),
    document([[5] * 10]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        length = rng.randint(1, 200)
        cases.append([rng.randint(1, 100) for _ in range(length)])
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [[a] for a in range(1, 4)]
    cases += [[a, b] for a in range(1, 4) for b in range(1, 4)]
    cases += [[a, b, c] for a in range(1, 4)
              for b in range(1, 4) for c in range(1, 4)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_full_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_max_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 5 \n 2  2 3 3 3 \n 7\n 2 2 2 2 3 3 3\n",
    "2\r\n5\r\n2 2 3 3 3\r\n7\r\n2 2 2 2 3 3 3\r\n",
])
suite.add_many("11_state", [
    document([[2, 2], [2, 2]]),
    document([[2, 2], [3, 3, 3], [2, 2], [1], [100]]),
    document([[100] * 100, [99] * 99, [100] * 100]),
])
suite.add_many("12_numeric", [
    document([[100] * 9999 + [99]]),
    document([[100] * 10000, [1] * 10000]),
])
suite.add("13_long_run", "cycle_of_hundred", document([list(range(1, 101)) * 100]))
suite.add("14_extreme", "hundred_cycles",
          document([[index % 100 + 1 for index in range(10000)] for _ in range(100)]))
suite.add("15_envelope", "no_final_newline", "1\n3\n1 2 3", raw=True)
suite.add("15_envelope", "tabs", "1\n3\n1\t2\t3\n")
suite.skip("16_recursion", "the statement has no recursion; a flat scan is the whole algorithm")
suite.skip("17_memory", "the solution keeps only a fixed 101-entry frequency array")
suite.skip("18_precision", "all arithmetic is exact integer counting below 10001")
suite.skip("19_collision", "values index a fixed array, so nothing is hashed")
suite.add("20_heuristic_trap", "unlucky_max_frequency",
          document([[4] * 6, [2, 2, 3, 3, 3, 3, 3]]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
