#!/usr/bin/env python3
import heapq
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

CODE = "QTDIVIDE"
MAX_COINS = 500000
MAX_VALUE = 1000000000
MAX_INPUT_BYTES = 10000009
MAX_OUTPUT_BYTES = 3388911


def select_kept(tn_values, db_values):
    count = len(tn_values)
    order = sorted(range(count), key=lambda coin: tn_values[coin])
    heap = []
    rejected = [False] * count
    rejected_count = 0
    for position, coin in enumerate(order):
        heapq.heappush(heap, (-db_values[coin], coin))
        rejected[coin] = True
        rejected_count += 1
        if 2 * rejected_count > position + 1:
            _, dropped = heapq.heappop(heap)
            rejected[dropped] = False
            rejected_count -= 1
    return order, [not rejected[coin] for coin in range(count)]


def oracle(text):
    tokens = [int(token) for token in text.split()]
    count = tokens[0]
    tn_values = tokens[1:1 + count]
    db_values = tokens[1 + count:1 + 2 * count]
    order, kept = select_kept(tn_values, db_values)
    db_coins = [coin for coin in order if kept[coin]]
    tn_coins = [coin for coin in order if not kept[coin]]
    total = sum(db_values[coin] for coin in db_coins)
    lines = [str(total)]
    lines.extend(f"{db_coin + 1} {tn_coin + 1}"
                 for db_coin, tn_coin in zip(db_coins, tn_coins))
    return "\n".join(lines) + "\n"


def brute(text):
    tokens = [int(token) for token in text.split()]
    count = tokens[0]
    tn_values = tokens[1:1 + count]
    db_values = tokens[1 + count:1 + 2 * count]
    order = sorted(range(count), key=lambda coin: -tn_values[coin])
    position = {coin: index for index, coin in enumerate(order)}
    best = -1
    for chosen in itertools.combinations(range(count), count // 2):
        valid = True
        for prefix in range(count):
            if 2 * sum(1 for coin in chosen if position[coin] <= prefix) > prefix + 1:
                valid = False
                break
        if valid:
            total = sum(db_values[coin] for coin in chosen)
            if total > best:
                best = total
    return best


def case_text(tn_values, db_values):
    count = len(tn_values)
    return (str(count) + "\n" + " ".join(map(str, tn_values)) + "\n" +
            " ".join(map(str, db_values)) + "\n")


SAMPLE = """6
6 10 11 18 5 14
1 7 6 12 15 1
"""
SAMPLE_OUT = """28
5 1
2 6
3 4
"""
assert oracle(SAMPLE) == SAMPLE_OUT

rng_check = random.Random(111)
for size in (2, 4, 6, 8, 10):
    for _ in range(80):
        tn_values = rng_check.sample(range(1, 100000), size)
        db_values = rng_check.sample(range(1, 100000), size)
        text = case_text(tn_values, db_values)
        assert int(oracle(text).splitlines()[0]) == brute(text)

suite = Suite(CODE, oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    case_text([1, 2], [3, 4]),
    case_text([2, 1], [4, 3]),
    case_text([1, 1000000000], [1000000000, 1]),
    case_text([5, 7, 11, 13], [1, 2, 3, 4]),
    case_text([13, 11, 7, 5], [4, 3, 2, 1]),
])

suite.add_many("03_boundary", [
    case_text([1, 1000000000], [1, 1000000000]),
    case_text([1000000000, 999999999], [999999999, 1000000000]),
    case_text(list(range(1, 101)), list(range(100, 0, -1))),
    case_text(list(range(100, 0, -1)), list(range(1, 101))),
    case_text([1, 3, 2, 4], [1, 2, 3, 4]),
])

suite.add_many("04_structured", [
    case_text(list(range(1, 201)), list(range(1, 201))),
    case_text(list(range(200, 0, -1)), list(range(1, 201))),
    case_text(list(range(1, 201)), list(range(200, 0, -1))),
    case_text([1 + (index * 53) % 200 for index in range(200)],
              [1 + (index * 97) % 200 for index in range(200)]),
    case_text([1000 - index for index in range(200)],
              [1000 + index * 3 for index in range(200)]),
])

suite.add("05_adversarial", "increasing_decreasing",
         case_text(list(range(1, 100001)), list(range(100000, 0, -1))))
suite.add("05_adversarial", "decreasing_increasing",
         case_text(list(range(50000, 0, -1)), list(range(1, 50001))))
suite.add("05_adversarial", "alternating",
         case_text([index // 2 + 1 if index % 2 == 0 else 50000 - index // 2
                    for index in range(50000)],
                   [index + 1 for index in range(50000)]))


def random_block(rng, count):
    size = max(2, count if count % 2 == 0 else count + 1)
    tn_values = rng.sample(range(1, MAX_VALUE + 1), size)
    db_values = rng.sample(range(1, MAX_VALUE + 1), size)
    return case_text(tn_values, db_values)


suite.random_cases(random_block, seeds=32, per_seed=400)


def exhaustive_blocks():
    for first in range(1, 3):
        for second in range(1, 3):
            if first == second:
                continue
            for left in range(1, 3):
                for right in range(1, 3):
                    yield (f"n2a{first}{second}b{left}{right}",
                           case_text([first, second], [left, right]))
    for permutation in itertools.permutations(range(1, 5)):
        yield ("n4b" + "".join(map(str, permutation)),
               case_text([1, 2, 3, 4], list(permutation)))


suite.exhaustive_cases(exhaustive_blocks)

random_source = random.Random(20261206)
max_tn = random_source.sample(range(1, MAX_VALUE + 1), MAX_COINS)
max_db = random_source.sample(range(1, MAX_VALUE + 1), MAX_COINS)
suite.add("08_max_input", "random_full", case_text(max_tn, max_db))

output_tn = list(range(1, MAX_COINS + 1))
output_db = list(range(1, MAX_COINS // 2 + 1)) + list(
    range(MAX_VALUE - MAX_COINS // 2 + 1, MAX_VALUE + 1))
suite.add("09_max_output", "wide_output", case_text(output_tn, output_db))

for label, text in [
    ("blank", "2\n\n1 2\n\n3 4\n"),
    ("spaces", "  2 \n 1  2 \n 3  4 \n"),
    ("tab", "2\n1\t2\n3\t4\n"),
    ("crlf", "2\r\n1 2\r\n3 4\r\n"),
    ("around", "\n\n2\n1 2\n3 4\n\n"),
]:
    suite.add("10_format", label, text, raw=True)

suite.add("11_state", "repeat_block",
         case_text([(index * 37) % 1000 + 1 for index in range(1000)],
                   [(index * 53) % 1000 + 1 for index in range(1000)]))
suite.add("11_state", "mixed_blocks",
         case_text([(index * 7919) % 1000 + 1 for index in range(1000)],
                   [(index * 104729) % 1000 + 1 for index in range(1000)]))
suite.add("11_state", "growing",
         case_text(list(range(1, 1001)), list(range(1000, 0, -1))))

suite.add_many("12_numeric", [
    case_text([1, 1000000000], [1000000000, 999999999]),
    case_text([1000000000, 1], [999999999, 1000000000]),
    case_text(list(range(1, 1001)), [MAX_VALUE - index for index in range(1000)]),
    case_text([MAX_VALUE - index for index in range(1000)],
              [index + 1 for index in range(1000)]),
])

suite.add("13_long_run", "random_150k",
         case_text(max_tn[:150000][::-1], max_db[:150000]))
suite.add("14_extreme", "high_values",
         case_text(list(range(1, MAX_COINS + 1)),
                   [MAX_VALUE - index * 1000 for index in range(MAX_COINS)]))
suite.add("17_memory", "max_arrays",
         case_text(max_tn[1:] + max_tn[:1], max_db[::-1]))

for label, text in [
    ("no_newline", "2\n1 2\n3 4"),
    ("leading_zeros", "02\n0001 0002\n0003 0004\n"),
    ("trailing_spaces", "2\n1 2\n3 4   "),
    ("crlf_no_newline", "2\r\n1 2\r\n3 4"),
]:
    suite.add("15_envelope", label, text, raw=True)

suite.skip("16_recursion",
           "The sweep is iterative and the statement exposes no nested or recursive structure.")
suite.skip("18_precision",
           "Every value and the total are exact integers; the statement has no floating-point arithmetic.")
suite.skip("19_collision",
           "The solution keeps a binary heap and sorts indices; it uses no hash container to cluster.")
suite.skip("20_heuristic_trap",
           "The balance sweep is an exact matroid argument, with no greedy or approximate choice to trap.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
