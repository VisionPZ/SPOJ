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

SAMPLE = "2\n2\n0 1\n3\n2 3 2\n"
BYTE_WEIGHT = [sum(bit for bit in range(8) if (byte >> bit) & 1) for byte in range(256)]
BYTE_COUNT = [bin(byte).count("1") for byte in range(256)]


def mask_sum(mask):
    data = mask.to_bytes((mask.bit_length() + 7) // 8, "little")
    total = 0
    for index, byte in enumerate(data):
        total += BYTE_WEIGHT[byte] + BYTE_COUNT[byte] * 8 * index
    return total


def answer(values):
    mask = 1
    for value in values:
        mask |= mask << value
    return mask_sum(mask)


def brute(values):
    sums = {0}
    for value in values:
        sums |= {total + value for total in sums}
    return sum(sums)


for trial in range(200):
    generator = random.Random(7700 + trial)
    values = [generator.randint(0, 20) for _ in range(generator.randint(1, 12))]
    assert answer(values) == brute(values), values


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        count = int(tokens[position])
        position += 1
        values = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        lines.append(str(answer(values)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1\n21\n"


def document(tests):
    text = f"{len(tests)}\n"
    for values in tests:
        text += f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text


generator = random.Random(20261212)
MAX_TESTS = [[generator.randint(0, 1000) for _ in range(100)] for _ in range(100)]
MAX_INPUT = document(MAX_TESTS)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
WIDE = [1, 2, 4, 8, 16, 32, 64, 128, 256, 512] + [999] * 90
MAX_OUTPUT = document([WIDE] * 100)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("MAIN72", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[0]]),
    document([[1000]]),
    document([[0, 0]]),
    document([[1, 1]]),
])
suite.add_many("03_boundary", [
    document([[1000] * 100]),
    document([[0] * 100]),
    document([[1] * 100]),
    document([[1]] * 100),
])
suite.add_many("04_structured", [
    document([list(range(1, 101))]),
    document([list(range(100, 0, -1))]),
    document([[500] * 100]),
])
suite.add_many("05_adversarial", [
    document([[1000, 999] * 50]),
    document([[1, 1000] * 50]),
    document([WIDE]),
])
suite.random_cases(lambda rng, count: document([
    [rng.randint(0, 5) for _ in range(rng.randint(1, 20))] for _ in range(count)]),
    seeds=32, per_seed=5)


def exhaustive_blocks():
    cases = [list(values) for values in itertools.product(range(3), repeat=3)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "widest_sums", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 2 \n 0 1 \n 3 \n 2 3 2 \n",
    "2\r\n2\r\n0 1\r\n3\r\n2 3 2\r\n",
    "\n2\n\n2\n\n0 1\n\n3\n\n2 3 2\n\n",
])
suite.add_many("11_state", [
    document([[2, 3, 2], [2, 3, 2]]),
    document([[1, 2], [2, 1], [1, 2]]),
])
suite.add("12_numeric", "all_thousand", document([[1000] * 100] * 2))
suite.add("13_long_run", "repeat_small", document([[2, 3, 2]] * 100))
suite.add("14_extreme", "combined_maxima",
         document([[1000] * 100] * 50 + [WIDE] * 50))
suite.add("15_envelope", "no_final_newline", "1\n3\n2 3 2", raw=True)
suite.add("15_envelope", "tabs", "2\n2\n0\t1\n3\n2\t3\t2\n")
suite.skip("16_recursion", "the reachable sums are iterated with a bitset, no recursion")
suite.add("17_memory", "max_bitset", document([[1000] * 100, [999] * 100]))
suite.add("18_precision", "answer_over_32_bits", document([WIDE[:-1] + [1000]]))
suite.skip("19_collision", "no hashing or keyed container is used")
suite.add("20_heuristic_trap", "greedy_coin_fails", document([[6, 4, 1]]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
