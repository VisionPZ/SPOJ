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

SAMPLE = "5\n5 -4 1 -3 1\n6\n-1000 -1000 -1000 1000 1000 1000\n0\n"


def parse(text):
    tokens = text.split()
    position = 0
    cases = []
    while position < len(tokens):
        count = int(tokens[position])
        position += 1
        if count == 0:
            break
        cases.append([int(tokens[position + offset]) for offset in range(count)])
        position += count
    return cases


def oracle(text):
    lines = []
    for values in parse(text):
        balance = 0
        total = 0
        for value in values:
            balance += value
            total += abs(balance)
        lines.append(str(total))
    return "\n".join(lines) + "\n"


def brute(values):
    sellers = []
    buyers = []
    for position, amount in enumerate(values):
        if amount < 0:
            sellers.extend([position] * (-amount))
        else:
            buyers.extend([position] * amount)
    best = 10 ** 9
    for assignment in itertools.permutations(buyers):
        best = min(best, sum(abs(seller - buyer)
                             for seller, buyer in zip(sellers, assignment)))
    return best


assert oracle(SAMPLE) == "9\n9000\n"

for trial in range(120):
    generator = random.Random(6600 + trial)
    count = generator.randint(2, 5)
    values = [generator.randint(-2, 2) for _ in range(count)]
    total = sum(values)
    values[0] -= total
    assert sum(values) == 0
    expected = int(oracle(f"{count}\n" + " ".join(map(str, values)) + "\n0\n").strip())
    assert expected == brute(values), (values, expected, brute(values))


def document(cases):
    return "".join(f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
                   for values in cases) + "0\n"


def random_case(generator, limit):
    count = generator.randint(2, limit)
    values = []
    while len(values) + 2 <= count:
        amount = generator.randint(1, 1000)
        values += [amount, -amount]
    while len(values) < count:
        values.append(0)
    generator.shuffle(values)
    return values


generator = random.Random(20261210)
MAX_CASES = [random_case(generator, 100000) for _ in range(5)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[500, -500] * 50000])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("GERGOVIA", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[-1, 1]]),
    document([[1, -1]]),
    document([[-2, 1, 1]]),
    document([[3, -3]]),
    document([[-5, 2, 3]]),
])
suite.add_many("03_boundary", [
    document([[-1000, 1000]]),
    document([[-1000] * 50000 + [1000] * 50000]),
    document([[1000] * 50000 + [-1000] * 50000]),
])
suite.add_many("04_structured", [
    document([[-index, index] for index in range(1, 50)]),
    document([[-1] * 50 + [1] * 50]),
    document([[1] * 50 + [-1] * 50]),
])
suite.add_many("05_adversarial", [
    document([[-1, 1] * 50000]),
    document([[1, -1] * 50000]),
    document([[-1000, 1000] * 50000]),
])

suite.random_cases(lambda rng, count: document([random_case(rng, 20) for _ in range(2)]),
                   seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for values in ([-1, 1], [1, -1], [-2, 2], [2, -2], [-1, 2, -1], [1, -2, 1]):
        cases.append(values)
    for start in range(0, len(cases), 3):
        yield f"g{start:03d}", document(cases[start:start + 3])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "long_alternation", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n -1 1 \n 0 \n",
    "2\r\n-1 1\r\n0\r\n",
])
suite.add_many("11_state", [
    document([[-1, 1], [-1, 1]]),
    document([[-1, 1], [5, -5], [-1, 1]]),
])
suite.add("12_numeric", "hundred_thousand_houses",
          document([[-1000] * 100000 + [1000] * 100000]))
suite.add("13_long_run", "many_cases", document(MAX_CASES * 2))
suite.add("14_extreme", "combined_maxima",
          document([[-1000] * 50000 + [1000] * 50000,
                    [1000] * 50000 + [-1000] * 50000]))
suite.add("15_envelope", "no_final_newline", "2\n-1 1\n0", raw=True)
suite.add("15_envelope", "tabs", "2\n-1\t1\n0\n")
suite.skip("16_recursion", "a single prefix-sum pass with no recursion")
suite.skip("17_memory", "one balance accumulator")
suite.skip("18_precision", "the prefix sums fit comfortably in 64 bits")
suite.skip("19_collision", "no hashing is used, only running sums")
suite.skip("20_heuristic_trap", "the prefix-sum cost is the exact minimum")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
