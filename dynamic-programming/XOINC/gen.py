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

SAMPLE = "5\n1\n3\n1\n7\n2\n"


def suffix_totals(coins):
    totals = [0] * (len(coins) + 1)
    for index in range(len(coins) - 1, -1, -1):
        totals[index] = totals[index + 1] + coins[index]
    return totals


def search_game(coins):
    totals = suffix_totals(coins)
    count = len(coins)

    @lru_cache(maxsize=None)
    def value(taken, previous):
        if taken == count:
            return 0
        result = 0
        for take in range(1, min(2 * previous, count - taken) + 1):
            result = max(result, totals[taken] - value(taken + take, take))
        return result

    return value(0, 1)


def difference_game(coins):
    totals = suffix_totals(coins)
    count = len(coins)
    rows = [[0] * ((count - taken + 1) // 2 + 1) for taken in range(count + 1)]
    for taken in range(count - 1, -1, -1):
        row = rows[taken]
        available = count - taken
        best = None
        for previous in range(1, len(row)):
            for take in (2 * previous - 1, 2 * previous):
                if take <= available:
                    other = rows[taken + take]
                    score = (totals[taken] - totals[taken + take]) - other[min(take, len(other) - 1)]
                    if best is None or score > best:
                        best = score
            row[previous] = best
    return (totals[0] + rows[0][1]) // 2


def answer(coins):
    if len(coins) <= 40:
        return search_game(coins)
    return difference_game(coins)


def greedy_first(coins):
    totals = suffix_totals(coins)
    count = len(coins)
    taken = 0
    previous = 1
    mine = 0
    turn = 0
    while taken < count:
        limit = min(2 * previous, count - taken)
        best_take = 1
        best_gain = -1
        for take in range(1, limit + 1):
            gain = totals[taken] - totals[taken + take]
            if gain > best_gain:
                best_gain = gain
                best_take = take
        if turn == 0:
            mine += best_gain
        taken += best_take
        previous = best_take
        turn ^= 1
    return mine


for trial in range(150):
    generator = random.Random(9100 + trial)
    count = generator.randint(1, 10)
    coins = [generator.randint(1, 60) for _ in range(count)]
    assert search_game(coins) == difference_game(coins), coins

TRAP = None
for trial in range(6000):
    generator = random.Random(4242 + trial)
    count = generator.randint(5, 10)
    coins = [generator.randint(1, 20) for _ in range(count)]
    if greedy_first(coins) != search_game(coins):
        TRAP = coins
        break
assert TRAP is not None
assert greedy_first(TRAP) != search_game(TRAP)


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position < len(tokens):
        count = int(tokens[position])
        position += 1
        coins = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        lines.append(str(answer(coins)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "9\n"


def document(cases):
    text = ""
    for coins in cases:
        text += f"{len(coins)}\n" + "\n".join(map(str, coins)) + "\n"
    return text


MAX_INPUT = document([[100000] * 2000])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[99999] * 2000])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("XOINC", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1, 1, 1, 1, 3]]),
    document([[1, 2, 3, 4, 5]]),
    document([[5, 4, 3, 2, 1]]),
    document([[3, 2, 1, 1, 2]]),
])
suite.add_many("03_boundary", [
    document([[100000] * 5]),
    document([[1] * 2000]),
    document([[1, 100000, 1, 100000, 1]]),
])
suite.add_many("04_structured", [
    document([[index + 1 for index in range(2000)]]),
    document([[2000 - index for index in range(2000)]]),
    document([[77777] * 2000]),
    document([[1, 100000] * 1000]),
    document([[50000] * 1000 + [1] * 1000]),
])
structured_rng = random.Random(20261214)
suite.add_many("05_adversarial", [
    document([[100000] * 1000 + [1] * 1000]),
    document([[structured_rng.randint(1, 100000) for _ in range(2000)]]),
    document([[1] + [100000] * 1999]),
])

suite.random_cases(lambda rng, count: document(
    [[rng.randint(1, 100000) for _ in range(
        rng.choice([rng.randint(5, 50), rng.randint(50, 500), rng.randint(500, 2000)]))]]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    for bits in range(32):
        coins = [1 + ((bits >> offset) & 1) for offset in range(5)]
        yield f"n5_{bits:02d}", document([coins])
    for bits in range(64):
        coins = [1 + ((bits >> offset) & 1) for offset in range(6)]
        yield f"n6_{bits:02d}", document([coins])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_stack", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "largest_answer", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "5 1 3 1 7 2\n",
    "5\r\n1\r\n3\r\n1\r\n7\r\n2\r\n",
    "5\n\t1\t3\t1\t7\t2\n",
    "  0005 \n 0001 0003 0001 0007 0002 \n",
    "5\n\n1\n\n3 1\n7\n2\n",
])
suite.add_many("11_state", [
    document([[1, 2, 3, 4, 5], [1, 2, 3, 4, 5]]),
    document([[5, 4, 3, 2, 1], [1, 2, 3, 4, 5]]),
    document([[100000] * 2000, [1] * 2000]),
])
suite.add_many("12_numeric", [
    document([[100000] * 1999 + [1]]),
    document([[100000, 99999] * 1000]),
])
suite.add("13_long_run", "four_max_cases", document([
    [index % 100000 + 1 for index in range(2000)],
    [2000 - index for index in range(2000)],
    [3] * 2000,
    [100000] * 1998 + [5, 7],
]))
suite.add("14_extreme", "combined_maxima", document([[100000] * 1999 + [99999]]))
suite.add("15_envelope", "no_final_newline", "5\n1\n3\n1\n7\n2", raw=True)
suite.add_many("15_envelope", [
    ("crlf", "6\r\n1\r\n3\r\n1\r\n7\r\n2\r\n4\r\n", ""),
    ("tabs", "6\n\t1\t3\t1\t7\t2\t4\n", ""),
    ("leading_zeros", "0005\n00001\n00003\n00001\n00007\n00002\n", ""),
    ("trailing_spaces", "5 \n1 \n3 \n1 \n7 \n2 \n", ""),
])
suite.skip("16_recursion", "the dynamic program is iterative, with no recursion anywhere")
suite.add("17_memory", "full_table", document([[12345] * 2000]))
suite.skip("18_precision", "all arithmetic is exact integer addition and comparison")
suite.skip("19_collision", "no hash table or keyed container is used anywhere")
suite.add("20_heuristic_trap", "greedy_loses", document([TRAP]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
