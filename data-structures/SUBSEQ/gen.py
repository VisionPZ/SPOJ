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

TARGET = 47
SAMPLE = ("2\n\n13\n2 7 1 8 2 8 1 8 2 8 4 5 9\n\n"
          "7\n2 47 10047 47 1047 47 47\n")


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(case_count):
        length = int(tokens[position])
        position += 1
        counts = {0: 1}
        prefix = 0
        answer = 0
        for _ in range(length):
            prefix += int(tokens[position])
            position += 1
            answer += counts.get(prefix - TARGET, 0)
            counts[prefix] = counts.get(prefix, 0) + 1
        lines.append(str(answer))
    return "".join(line + "\n" for line in lines)


def brute(values):
    total = 0
    for start in range(len(values)):
        running = 0
        for end in range(start, len(values)):
            running += values[end]
            if running == TARGET:
                total += 1
    return total


for trial in range(300):
    generator = random.Random(4700 + trial)
    values = [generator.randint(-60, 60) for _ in range(generator.randint(0, 12))]
    text = f"1\n{len(values)}\n" + " ".join(map(str, values)) + "\n"
    assert int(oracle(text)) == brute(values), values

assert oracle(SAMPLE) == "3\n4\n", oracle(SAMPLE)


def document(cases):
    text = f"{len(cases)}\n"
    for values in cases:
        text += f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text


def exact_document(target_bytes, rng):
    length = (target_bytes - 10) // 2
    values = [rng.randint(0, 9) if rng.random() < 0.3 else 0 for _ in range(length)]
    text = "1\n" + f"{length}\n" + " ".join(map(str, values)) + "\n"
    assert len(text) == target_bytes, (len(text), target_bytes)
    return text


MAX_INPUT_TARGET = 4000000
MAX_OUTPUT_CASES = 799998
generator = random.Random(20261213)
MAX_INPUT = exact_document(MAX_INPUT_TARGET, generator)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = f"{MAX_OUTPUT_CASES}\n" + "1\n47\n" * MAX_OUTPUT_CASES
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_OUTPUT) <= MAX_INPUT_TARGET
assert len(MAX_OUTPUT_EXPECTED) == 2 * MAX_OUTPUT_CASES

suite = Suite("SUBSEQ", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_TARGET,
              max_output_bytes=len(MAX_OUTPUT_EXPECTED))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[47]]),
    document([[0]]),
    document([[46]]),
    document([[48]]),
    document([]),
    document([[-47]]),
])
suite.add_many("03_boundary", [
    document([[0] * 100000]),
    document([[47] * 100000]),
    document([[0] * 99999 + [47]]),
    document([[47] + [0] * 99999]),
    document([[2147483647, -2147483600]]),
    document([[-2147483648, 2147483695]]),
])
suite.add_many("04_structured", [
    document([list(range(100))]),
    document([list(range(100, 0, -1))]),
    document([[47] * 1000]),
    document([[0] * 1000]),
    document([[47, -47] * 500]),
    document([[7] * 7 + [47] + [7] * 7]),
])
suite.add_many("05_adversarial", [
    document([[0] * 50000 + [47] + [0] * 50000]),
    document([[47] * 99999 + [0]]),
    document([[47, -47] * 50000]),
    document([[4096] * 1000 + [47] + [4096] * 1000]),
    document([[100, -53] + [0] * 1000]),
])
suite.random_cases(lambda rng, count: document(
    [[rng.randint(-100, 100) for _ in range(rng.randint(1, 60))]
     for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    alphabet = [-47, 0, 1, 46, 47]
    cases = []
    for length in range(1, 5):
        stack = [[]]
        for _ in range(length):
            stack = [prefix + [value] for prefix in stack for value in alphabet]
        cases.extend(stack)
    for index in range(0, len(cases), 40):
        yield f"g{index:04d}", document(cases[index:index + 40])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "four_megabytes", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "eighty_thousand_lines", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n\n 1 \n 47 \n\n 1 \n 0 \n",
    "2\r\n\r\n1\r\n47\r\n\r\n3\r\n0 47 0\r\n",
    "2\n1\n\t47\t\n1\n\n0\n",
])
suite.add_many("11_state", [
    document([[47, 0], [47, 0]]),
    document([[47, 0], [0, 47]]),
    document([[47], [-47, 47]]),
])
suite.add_many("12_numeric", [
    document([[10 ** 9] * 1000 + [-10 ** 9] * 1000 + [47]]),
    document([[2147483647, 2147483647, -2147483600]]),
])
suite.add("13_long_run", "half_million", document([[0, 47] * 250000]))
suite.add("14_extreme", "many_full_cases",
          document([[47 if index % 1000 == 0 else 0 for index in range(1000)]
                    for _ in range(1000)]))
suite.add("15_envelope", "no_final_newline", "1\n3\n0 47 0", raw=True)
suite.add("15_envelope", "leading_zeros", "1\n3\n047 000 000\n")
suite.add("15_envelope", "tabs_and_spaces", "1\n2\n\t47 \t 0 \n")
suite.add("16_recursion", "iterative_only",
          document([[47, -47] * 1000]))
suite.add("17_memory", "million_elements",
          document([[generator.randint(0, 9) for _ in range(1000000)]]))
suite.skip("18_precision", "the answer is an exact integer count, no floating point")
suite.add("19_collision", "clustered_prefixes",
          document([[4096, 0] * 50000 + [47]]))
suite.add("20_heuristic_trap", "negative_gap",
          document([[50, -3, 0, 0, 0], [100, -53, 0, 0, 0]]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
