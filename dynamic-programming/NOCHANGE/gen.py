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

SAMPLE = "13 3 9 2 1\n"


def solve(amount, values):
    reachable = [False] * (amount + 1)
    reachable[0] = True
    running = 0
    for value in values:
        running += value
        for total in range(running, amount + 1):
            if reachable[total - running]:
                reachable[total] = True
    return "YES" if reachable[amount] else "NO"


def brute(amount, values):
    def search(index, limit, remaining):
        if index == len(values):
            return remaining == 0
        value = values[index]
        for count in range(min(limit, remaining // value), -1, -1):
            if search(index + 1, count, remaining - count * value):
                return True
        return False

    return search(0, amount, amount)


for trial in range(200):
    generator = random.Random(5300 + trial)
    amount = generator.randint(1, 30)
    values = [generator.randint(1, 6) for _ in range(generator.randint(1, 4))]
    expected = "YES" if brute(amount, values) else "NO"
    assert solve(amount, values) == expected, (amount, values)


def oracle(text):
    tokens = list(map(int, text.split()))
    position = 0
    lines = []
    while position < len(tokens):
        amount = tokens[position]
        kinds = tokens[position + 1]
        position += 2
        values = tokens[position:position + kinds]
        position += kinds
        lines.append(solve(amount, values))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "NO\n"


def document(cases):
    text = ""
    for amount, values in cases:
        text += f"{amount} {len(values)} " + " ".join(map(str, values)) + "\n"
    return text


def random_case(rng):
    amount = rng.randint(1, 100000)
    kinds = rng.randint(1, 5)
    values = rng.sample(range(1, 10001), kinds)
    return amount, values


MAX_INPUT = document([(100000, [10000, 9999, 9998, 9997, 9996])])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(100000, [10000, 9000, 8000, 7000, 6000])])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("NOCHANGE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, [1])]),
    document([(1, [2])]),
    document([(2, [2])]),
    document([(5, [2, 1])]),
])
suite.add_many("03_boundary", [
    document([(100000, [10000])]),
    document([(100000, [9999])]),
    document([(1, [5, 4, 3, 2, 1])]),
    document([(99999, [10000, 9999])]),
])
suite.add_many("04_structured", [
    document([(100, [1, 2, 3, 4, 5])]),
    document([(100, [5, 4, 3, 2, 1])]),
    document([(1000, [7, 14, 21, 28, 35])]),
    document([(1000, [250, 260, 270, 280])]),
    document([(999, [111, 222, 333])]),
])
suite.add_many("05_adversarial", [
    document([(100000, [9999, 9998, 9997, 9996, 9995])]),
    document([(99991, [10000, 9999, 9998, 9997, 9996])]),
    document([(100000, [1, 9999, 2, 9998, 3])]),
])

suite.random_cases(lambda rng, count: document([random_case(rng)]),
                   seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for values in ([1], [2], [3], [1, 2], [2, 1], [1, 3], [3, 1],
                   [2, 3], [3, 2], [1, 2, 3], [3, 2, 1]):
        for amount in range(1, 13):
            cases.append((amount, list(values)))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_values", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "payable", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 13  3  9 2 1 \n",
    "13 3 9 2 1\r\n",
    "13\t3\t9\t2\t1\n",
])
suite.add_many("11_state", [
    document([(5, [2, 1]), (5, [2, 1])]),
    document([(13, [9, 2, 1]), (5, [2, 1])]),
    document([(5, [2, 1]), (13, [9, 2, 1])]),
])
suite.add_many("12_numeric", [
    document([(99999, [9999, 9998, 9997, 9996, 9995])]),
    document([(100000, [5001, 4999, 4997, 4995, 4993])]),
    document([(100000, [10000, 9999, 1, 9998, 2])]),
])
suite.add("13_long_run", "repeated_max",
          document([(100000, [10000, 9000, 8000, 7000, 6000])] * 20))
suite.add("14_extreme", "largest_prefixes",
          document([(100000, [10000, 8000, 6000, 4000, 2000])]))
suite.add("15_envelope", "leading_zeros",
          "00013 03 09 2 1\n")
suite.add("15_envelope", "trailing_whitespace",
          "13 3 9 2 1\t \n")
suite.add("15_envelope", "no_final_newline", "13 3 9 2 1", raw=True)
suite.skip("16_recursion", "the knapsack is an iterative loop over amounts, with no recursion")
suite.skip("17_memory", "the whole state is one 100001-entry boolean table")
suite.skip("18_precision", "all arithmetic is integer addition bounded by 100000")
suite.skip("19_collision", "no hashing or keyed structure is used anywhere")
suite.add("20_heuristic_trap", "greedy_order_violation", "12 3 9 4 3\n")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
