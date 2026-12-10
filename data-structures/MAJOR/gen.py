#!/usr/bin/env python3
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "3\n4\n2 1 2 2\n6\n1 1 1 2 2 2\n5\n1 2 4 5 1\n"


def parse(text):
    tokens = text.split()
    position = 1
    cases = []
    for _ in range(int(tokens[0])):
        count = int(tokens[position])
        position += 1
        cases.append([int(tokens[position + offset]) for offset in range(count)])
        position += count
    return cases


def oracle(text):
    lines = []
    for values in parse(text):
        counts = Counter(values)
        winner = [value for value, times in counts.items() if times > len(values) / 2]
        lines.append(f"YES {winner[0]}" if winner else "NO")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "YES 2\nNO\nNO\n"


def document(cases):
    text = f"{len(cases)}\n"
    for values in cases:
        text += f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text


generator = random.Random(20261210)
MAX_CASES = []
for _ in range(2):
    count = generator.randint(1, 1000000)
    values = [generator.randint(-1000, 1000) for _ in range(count)]
    if generator.random() < 0.5:
        target = generator.randint(-1000, 1000)
        for index in range(count // 2 + 1):
            values[index] = target
        generator.shuffle(values)
    MAX_CASES.append(values)
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[7] * 1000000])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MAJOR", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[]]),
    document([[5]]),
    document([[1, 2]]),
    document([[1, 1]]),
    document([[-1000, -1000, 1000]]),
])
suite.add_many("03_boundary", [
    document([[-1000] * 1000000]),
    document([[1000] * 100000]),
    document([[index % 2001 - 1000 for index in range(100000)]]),
])
suite.add_many("04_structured", [
    document([[1] * 500000 + [2] * 500000]),
    document([[1] * 500001 + [2] * 499999]),
    document([list(range(-1000, 1001))]),
])
suite.add_many("05_adversarial", [
    document([[1, 2, 1, 2, 1, 2]]),
    document([[1] * 4 + [2] * 3]),
    document([[-1000] * 3 + [1000] * 3]),
])

suite.random_cases(lambda rng, count: document([
    [rng.randint(-1000, 1000) for _ in range(rng.randint(0, 50))] for _ in range(3)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for values in ([0], [0, 1], [1, 0, 1], [1, 1, 2, 2], [-1, -1, 1]):
        cases.append(values)
    for start in range(0, len(cases), 3):
        yield f"g{start:03d}", document(cases[start:start + 3])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_million", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "five_million", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 4 \n 2 1 2 2 \n 6 \n 1 1 1 2 2 2 \n 5 \n 1 2 4 5 1 \n",
    "3\r\n4\r\n2 1 2 2\r\n6\r\n1 1 1 2 2 2\r\n5\r\n1 2 4 5 1\r\n",
    "2\n4\n2 1 2 2\n5\n1 2 4 5 1",
])
suite.add_many("11_state", [
    document([[1, 2], [1, 2], [1, 2]]),
    document([[1, 2], [2], [1, 2]]),
])
suite.add("12_numeric", "extreme_values",
          document([[-1000] * 1000, [1000] * 1000, list(range(-1000, 1001))]))
suite.add("13_long_run", "repeated_max", document([[5, 6, 5, 6, 5]] * 200000))
suite.add("14_extreme", "combined_maxima", document([[1000] * 1000000, [-1000] * 100000]))
suite.add("15_envelope", "no_final_newline", "1\n3\n1 2 1", raw=True)
suite.add("15_envelope", "tabs", "1\n3\n1\t2\t1\n")
suite.skip("16_recursion", "the counting pass is iterative")
suite.skip("17_memory", "a 2001-entry counter array")
suite.skip("18_precision", "counts are exact integers")
suite.skip("19_collision", "values map directly to counter indices")
suite.skip("20_heuristic_trap", "the exact count decides, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
