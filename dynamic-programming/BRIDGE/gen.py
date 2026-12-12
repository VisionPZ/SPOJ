#!/usr/bin/env python3
import itertools
import random
import sys
from bisect import bisect_right
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = (
    "3\n"
    "4\n2 5 8 10\n6 4 1 2\n"
    "3\n5 3 10\n6 4 1\n"
    "6\n1 2 3 4 5 6\n3 4 5 6 1 2\n"
)


def longest(pairs):
    tails = []
    for _, second in sorted(pairs):
        slot = bisect_right(tails, second)
        if slot == len(tails):
            tails.append(second)
        else:
            tails[slot] = second
    return len(tails)


def cuts(first, second):
    if first == second:
        return True
    return (first[0] - second[0]) * (first[1] - second[1]) < 0


def brute(pairs):
    best = 0
    for mask in range(1 << len(pairs)):
        if bin(mask).count("1") <= best:
            continue
        chosen = [pairs[index] for index in range(len(pairs)) if mask >> index & 1]
        if all(not cuts(a, b) for a, b in itertools.combinations(chosen, 2)):
            best = len(chosen)
    return best


for trial in range(200):
    generator = random.Random(9100 + trial)
    count = generator.randint(1, 8)
    pairs = []
    while len(pairs) < count:
        pair = (generator.randint(-2, 2), generator.randint(-2, 2))
        if pair not in pairs:
            pairs.append(pair)
    assert longest(pairs) == brute(pairs), pairs


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for _ in range(case_count):
        count = int(tokens[position])
        position += 1
        first_side = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        pairs = [(first_side[offset], int(tokens[position + offset]))
                 for offset in range(count)]
        position += count
        lines.append(str(longest(pairs)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "2\n2\n4\n"


def document(cases):
    text = f"{len(cases)}\n"
    for first_side, second_side in cases:
        assert len(first_side) == len(second_side)
        text += f"{len(first_side)}\n"
        text += " ".join(map(str, first_side)) + "\n"
        text += " ".join(map(str, second_side)) + "\n"
    return text


def ascending(start, count, step=1):
    return [start + step * index for index in range(count)]


generator = random.Random(20261212)
MAX_INPUT = document([([-1000] * 1000, [-1000] * 1000) for _ in range(50)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([([0] * 1000, ascending(1, 1000)) for _ in range(50)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "1000\n" * 50

suite = Suite("BRIDGE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([([0], [0])]),
    document([([0, 1], [1, 0])]),
    document([([0, 1], [0, 1])]),
    document([([5, 5], [1, 2])]),
])
suite.add_many("03_boundary", [
    document([([-1000], [1000])]),
    document([([-1000, 1000, 0], [1000, -1000, 0])]),
    document([([-1000] * 1000, [-1000] * 1000)]),
])
suite.add_many("04_structured", [
    document([(ascending(1, 1000), ascending(1, 1000))]),
    document([(ascending(1, 1000), ascending(1000, 1000, -1))]),
    document([([7] * 1000, ascending(1, 1000))]),
    document([(ascending(1, 1000), [5] * 1000)]),
    document([(ascending(1, 1000, 2), [index % 2 for index in range(1000)])]),
])
suite.add_many("05_adversarial", [
    document([(ascending(0, 1000),
               [500 + index for index in range(500)] +
               [index for index in range(500)])]),
    document([(ascending(0, 1000), [(index * 997) % 1000 for index in range(1000)])]),
    document([([index // 2 for index in range(1000)],
               [1000 - index // 2 for index in range(1000)])]),
])


def random_block(rng, count):
    cases = []
    for _ in range(rng.randint(1, 4)):
        size = rng.randint(1, 40)
        cases.append((rng.sample(range(-1000, 1001), size),
                      rng.sample(range(-1000, 1001), size)))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for count in (1, 2, 3):
        for first_side in itertools.product((0, 1), repeat=count):
            for second_side in itertools.product((0, 1), repeat=count):
                cases.append((list(first_side), list(second_side)))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "fifty_full_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "fifty_full_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 1  2  3 \n 1 2 3 \n",
    "1\r\n3\r\n1 2 3\r\n1 2 3\r\n",
    "1\n3\n1\t2\t3\n1\t2\t3\n",
    "\n1\n\n1\n5\n\n7\n\n",
])
suite.add_many("11_state", [
    document([([1, 2, 3], [3, 2, 1]), ([1, 2, 3], [3, 2, 1])]),
    document([([1, 2, 3], [3, 2, 1]), ([1, 2, 3], [1, 2, 3])]),
    document([([1], [1]), ([1, 2], [2, 1]), ([1, 2, 3], [3, 2, 1])]),
])
suite.add_many("12_numeric", [
    document([([-1000, 1000], [-1000, 1000])]),
    document([([1000, -1000], [-1000, 1000])]),
    document([([-1000] * 4, [1000] * 4)]),
])
suite.add("13_long_run", "full_chain",
          document([(ascending(0, 1000), ascending(0, 1000))]))
suite.add("14_extreme", "alternating_extremes", document([
    ([(-1000 if index % 2 == 0 else 1000) for index in range(1000)],
     [(1000 if index % 2 == 0 else -1000) for index in range(1000)])
    for _ in range(50)
]))
suite.add("15_envelope", "no_final_newline", "1\n3\n1 2 3\n1 2 3", raw=True)
suite.add("15_envelope", "trailing_spaces", "1\n3\n1 2 3   \n1 2 3   \n")
suite.skip("16_recursion", "the chain search is iterative with no recursion at all")
suite.skip("17_memory", "one vector of a thousand pairs per case is the whole state")
suite.skip("18_precision", "all arithmetic is exact small integer comparisons")
suite.skip("19_collision", "no hashing is used, only sorting and binary search")
suite.add("20_heuristic_trap", "greedy_first_choice", document([([1, 2, 3], [3, 1, 2])]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
