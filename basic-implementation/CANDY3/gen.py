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

SAMPLE = "2\n\n5\n5\n2\n7\n3\n8\n\n6\n7\n11\n2\n7\n3\n4\n"
HUGE = 2 ** 63 + 12345


def parse(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    cases = []
    for _ in range(case_count):
        count = int(tokens[position])
        position += 1
        values = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        cases.append(values)
    return cases


def oracle(text):
    lines = []
    for values in parse(text):
        count = len(values)
        lines.append("YES" if count > 0 and sum(values) % count == 0 else "NO")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "YES\nNO\n"


def document(cases):
    return f"{len(cases)}\n" + "".join(
        f"\n{len(values)}\n" + "".join(f"{value}\n" for value in values)
        for values in cases)


generator = random.Random(20261210)
BIG_CASES = []
for index in range(50):
    count = generator.randint(1, 3000)
    BIG_CASES.append([generator.randint(0, 10 ** 9) for _ in range(count)])
MAX_INPUT = document(BIG_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MANY_CASES = [[index + 1] for index in range(20000)]
MAX_OUTPUT = document(MANY_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CANDY3", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[0]]),
    document([[5]]),
    document([[1, 1]]),
    document([[1, 2]]),
    document([[]]),
])
suite.add_many("03_boundary", [
    document([[2 ** 63 + 1]]),
    document([[2 ** 64 - 1]]),
    document([[1, 2, 3, 4, 5]]),
    document([[10 ** 9] * 1000]),
])
suite.add_many("04_structured", [
    document([[7] * 100]),
    document([list(range(1, 101))]),
    document([list(reversed(range(1, 101)))]),
    document([[2 ** power for power in range(40)]]),
])
suite.add_many("05_adversarial", [
    document([[1, 1, 1, 1, 2]]),
    document([[k * 6 + 1 for k in range(100)]]),
    document([[(1 << 62) + index for index in range(4)]]),
    document([[HUGE, HUGE, HUGE]]),
])


def random_block(generator, count):
    cases = []
    for _ in range(4):
        size = generator.randint(1, 50)
        cases.append([generator.randint(0, 10 ** 9) for _ in range(size)])
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for count in (1, 2, 3):
        for total in range(0, 7):
            values = [total] + [0] * (count - 1)
            cases.append(values)
            cases.append([total - index for index in range(count)] if total >= count else values)
    for start in range(0, len(cases), 10):
        yield f"g{start:03d}", document(cases[start:start + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "fifty_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "twenty_thousand_cases", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "1\n\n3\n1\n2\n3\n",
    " 1 \n 3 \n 1 \n 2 \n 3 \n",
    "1\r\n\r\n3\r\n1\r\n2\r\n3\r\n",
])
suite.add_many("11_state", [
    document([[3, 3, 3], [3, 3, 3]]),
    document([[1, 2], [2, 1], [1, 2]]),
    document([[6, 6], [5, 5]]),
])
suite.add("12_numeric", "sixty_four_bit_sums",
          document([[(2 ** 63) + 1, (2 ** 63) + 1],
                    [(2 ** 64) - 1, 1],
                    [(2 ** 64) - 2, 2]]))
suite.add("13_long_run", "eight_max_inputs", document(BIG_CASES * 8))
suite.add("14_extreme", "combined_maxima",
          document([[(2 ** 63) + index for index in range(1000)],
                    [10 ** 9] * 5000]))
suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs", "1\n\n3\n1\t2\t3\n")
suite.skip("16_recursion", "a single accumulation loop with no recursion")
suite.skip("17_memory", "one 128-bit sum and an input buffer")
suite.skip("18_precision", "the sum is exact in 128 bits; 12_numeric covers the 64-bit edge")
suite.skip("19_collision", "no hashing is used, only exact integer arithmetic")
suite.skip("20_heuristic_trap", "the divisibility check is exact, with no heuristic choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
