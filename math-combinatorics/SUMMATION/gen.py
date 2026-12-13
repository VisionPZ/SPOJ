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

MOD = 100000007
SAMPLE = "2\n3\n1 2 3\n3\n4 1 2\n"


def answer(values):
    return sum(values) % MOD * pow(2, len(values) - 1, MOD) % MOD


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for case_index in range(1, case_count + 1):
        count = int(tokens[position])
        position += 1
        values = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        lines.append(f"Case {case_index}: {answer(values)}")
    return "\n".join(lines) + "\n"


def brute(values):
    total = 0
    for mask in range(1 << len(values)):
        total += sum(values[index] for index in range(len(values)) if mask >> index & 1)
    return total % MOD


for trial in range(200):
    generator = random.Random(7300 + trial)
    count = generator.randint(1, 8)
    values = [generator.randint(0, 1000000000) for _ in range(count)]
    assert answer(values) == brute(values), values


assert oracle(SAMPLE) == "Case 1: 24\nCase 2: 28\n"


def document(cases):
    text = f"{len(cases)}\n"
    for values in cases:
        text += f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text


MAX_VALUES = [1000000000] * 1000
MAX_INPUT = document([MAX_VALUES] * 10)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)


def max_output_document():
    best = None
    for seed in range(200):
        generator = random.Random(9000 + seed)
        cases = [[generator.randint(1, 1000000000) for _ in range(1000)]
                 for _ in range(10)]
        text = document(cases)
        expected = oracle(text)
        if best is None or len(expected) > len(best[1]):
            best = (text, expected)
        if len(expected) == 171:
            break
    return best


MAX_OUTPUT, MAX_OUTPUT_EXPECTED = max_output_document()

suite = Suite("SUMMATION", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1]]),
    document([[1000000000]]),
    document([[1, 2]]),
    document([[100000007]]),
])
suite.add_many("03_boundary", [
    document([[1] * 1000]),
    document([[1000000000] * 1000]),
    document([[100000006], [100000007], [100000008]]),
    document([[2] * 1000]),
])
suite.add_many("04_structured", [
    document([list(range(1, 1001))]),
    document([list(range(1000, 0, -1))]),
    document([[7] * 1000]),
    document([[index % 2 + 1 for index in range(1000)]]),
    document([[index % 5 for index in range(1000)]]),
    document([[2 ** (index % 30) for index in range(1000)]]),
])
suite.add_many("05_adversarial", [
    document([[100000007] * 1000]),
    document([[100000006] * 1000]),
    document([[99999999, 8]]),
    document([[50000004, 50000003]]),
    document([[1, 100000006]]),
])
suite.add_many("10_format", [
    " 2 \n 3 \n 1  2  3 \n 1 \n 5 \n",
    "2\r\n3\r\n1 2 3\r\n1\r\n5\r\n",
    "2\n\n3\n1 2 3\n\n1\n5\n",
    "2\t3\t1\t2\t3\t1\t5\n",
])
suite.add_many("11_state", [
    document([[1, 2], [1, 2]]),
    document([[1, 2], [2, 1]]),
    document([[1000000000], [1], [1000000000]]),
])
suite.add_many("12_numeric", [
    document([[1000000000] * 999 + [1]]),
    document([[1000000000, 1000000000, 1000000000]]),
    document([[1000000000] * 5]),
])
suite.add_many("18_precision", [
    document([[100000007, 100000007, 100000007]]),
    document([[99999999] * 1000]),
    document([[50000004] * 1000]),
    document([[1000000000] * 1000, [1] * 1000]),
])


def random_block(rng, count):
    case_count = rng.randint(1, min(count, 10))
    cases = []
    for _ in range(case_count):
        size = rng.choice([1, 2, 3, 10, 100, 1000])
        cases.append([rng.randint(1, 1000000000) for _ in range(size)])
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    items = []
    for size in range(1, 4):
        items += list(itertools.product(range(1, 4), repeat=size))
    for index in range(0, len(items), 8):
        chunk = items[index:index + 8]
        yield f"e{index:03d}", document([list(values) for values in chunk])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "longest_output", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add("13_long_run", "ten_full_cases", document([[123456789] * 1000] * 10))
suite.add("14_extreme", "alternating_extremes",
          document([[1000000000 if index % 2 == 0 else 1 for index in range(1000)]
                    for _ in range(10)]))
suite.add("15_envelope", "no_final_newline", "2\n3\n1 2 3\n1\n5", raw=True)
suite.add("15_envelope", "trailing_spaces", "2\n3\n1 2 3   \n1\n5 \n")
suite.add("15_envelope", "leading_zeros", "2\n3\n0001 0002 0003\n1\n0000000005\n")
suite.add("15_envelope", "crlf_no_final", "2\r\n3\r\n1 2 3\r\n1\r\n5", raw=True)
suite.add("15_envelope", "tabs", "2\n3\n1\t2\t3\n1\n5\n")
suite.skip("16_recursion", "the solution is fully iterative, with no recursion anywhere")
suite.skip("17_memory", "the largest state is two 64-bit integers, no allocation scales with n")
suite.skip("19_collision", "no hashing is used; the modulus arithmetic has no keys")
suite.skip("20_heuristic_trap", "the closed form is exact, so there is no heuristic to trap")

suite.max_input_bytes = max(len(case["text"].encode("utf-8")) for case in suite.cases)
suite.max_output_bytes = max(len(case["expected"].encode("utf-8")) for case in suite.cases)

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
