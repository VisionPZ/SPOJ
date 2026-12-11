#!/usr/bin/env python3
import random
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "2\n4\n5 4 3 2\n6\n10 8 7 11 15 20\n"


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
    for prices in parse(text):
        count = len(prices)
        prefix = [0]
        for price in prices:
            prefix.append(prefix[-1] + price)
        best = [0] * (count + 4)
        for index in range(count - 1, -1, -1):
            value = 0
            for take in range(1, 4):
                if index + take > count:
                    break
                mine = prefix[index + take] - prefix[index]
                nxt = index + 2 * take
                value = max(value, mine + (best[nxt] if nxt <= count else 0))
            best[index] = value
        lines.append(str(best[0]))
    return "\n".join(lines) + "\n"


def brute(prices):
    count = len(prices)

    @lru_cache(maxsize=None)
    def play(position):
        if position >= count:
            return 0
        best = 0
        for take in range(1, 4):
            if position + take > count:
                break
            mine = sum(prices[position:position + take])
            rest = position + 2 * take
            best = max(best, mine + play(rest))
        return best

    return play(0)


assert oracle(SAMPLE) == "12\n53\n"

for trial in range(150):
    generator = random.Random(9300 + trial)
    prices = [generator.randint(1, 100) for _ in range(generator.randint(1, 12))]
    text = f"1\n{len(prices)}\n" + " ".join(map(str, prices)) + "\n"
    assert int(oracle(text)) == brute(prices), prices


def document(cases):
    return f"{len(cases)}\n" + "".join(
        f"{len(prices)}\n" + " ".join(map(str, prices)) + "\n" for prices in cases)


generator = random.Random(20261210)
MAX_CASES = [[generator.randint(1, 1000000) for _ in range(100000)] for _ in range(3)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[999999] * 100000])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("DCEPC501", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1]]),
    document([[1, 2]]),
    document([[2, 1]]),
    document([[1, 2, 3]]),
])
suite.add_many("03_boundary", [
    document([[1000000] * 100000]),
    document([[1] * 100000]),
    document([list(range(100000))]),
])
suite.add_many("04_structured", [
    document([list(range(1, 1001))]),
    document([list(range(1000, 0, -1))]),
    document([[index % 7 + 1 for index in range(1000)]]),
])
suite.add_many("05_adversarial", [
    document([[1000000, 1, 1, 1000000]]),
    document([[1, 1000000, 1000000, 1, 1]]),
    document([[5, 5, 5, 5, 5, 5, 5]]),
])


def random_block(rng, count):
    return document([[rng.randint(1, 100) for _ in range(rng.randint(1, 30))]])
    return ""


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    import itertools
    cases = []
    for length in (1, 2, 3, 4):
        for values in itertools.product((1, 2), repeat=length):
            cases.append(list(values))
    for index in range(0, len(cases), 6):
        yield f"g{index:03d}", document(cases[index:index + 6])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "three_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_maximum", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 1  2  3 \n",
    "1\r\n3\r\n1 2 3\r\n",
])
suite.add_many("11_state", [
    document([[5, 4, 3, 2], [5, 4, 3, 2]]),
    document([[5, 4, 3, 2], [1], [5, 4, 3, 2]]),
])
suite.add("12_numeric", "maximum_prices", document([[1000000, 1000000, 1000000]]))
suite.add("13_long_run", "many_toys", document([[index % 1000 + 1 for index in range(50000)]]))
suite.add("14_extreme", "combined_maxima", document([[1000000] * 99999]))
suite.add("15_envelope", "no_final_newline", "1\n3\n1 2 3", raw=True)
suite.add("15_envelope", "tabs", "1\n3\n1\t2\t3\n")
suite.skip("16_recursion", "the backward table is iterative")
suite.skip("17_memory", "an array of a hundred thousand 64-bit values")
suite.skip("18_precision", "the total is below 10^11 and exact in 64 bits")
suite.skip("19_collision", "positions are indexed directly")
suite.skip("20_heuristic_trap", "the minimax table is exact, with no greedy choice")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
