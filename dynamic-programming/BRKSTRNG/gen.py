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

SAMPLE = "20 3\n3 8 10\n20 4\n2 3 8 10\n"


def merge_cost(weights):
    remaining = [float("inf")] + list(weights) + [float("inf")]
    total = 0
    while len(remaining) > 3:
        index = 1
        while remaining[index - 1] > remaining[index + 1]:
            index += 1
        combined = remaining[index - 1] + remaining[index]
        total += combined
        del remaining[index - 1:index + 1]
        place = index - 1
        while remaining[place - 1] < combined:
            place -= 1
        remaining.insert(place, combined)
    return total


def formula(length, cuts):
    positions = [0] + list(cuts) + [length]
    return merge_cost([positions[index + 1] - positions[index]
                       for index in range(len(positions) - 1)])


def brute(length, cuts):
    positions = [0] + list(cuts) + [length]
    pieces = len(cuts) + 1
    dp = [[0] * pieces for _ in range(pieces)]
    for span in range(2, pieces + 1):
        for left in range(0, pieces - span + 1):
            right = left + span - 1
            best = min(dp[left][split] + dp[split + 1][right]
                       for split in range(left, right))
            dp[left][right] = best + positions[right + 1] - positions[left]
    return dp[0][pieces - 1]


for trial in range(500):
    generator = random.Random(4100 + trial)
    length = generator.randint(2, 45)
    count = generator.randint(1, min(7, length - 1))
    cuts = sorted(generator.sample(range(1, length), count))
    assert formula(length, cuts) == brute(length, cuts), (length, cuts)


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position < len(tokens):
        length = int(tokens[position])
        count = int(tokens[position + 1])
        position += 2
        cuts = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        lines.append(str(formula(length, cuts)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "37\n40\n"


def document(cases):
    text = ""
    for length, cuts in cases:
        text += f"{length} {len(cuts)}\n" + " ".join(map(str, cuts)) + "\n"
    return text


def cuts_from_segments(segments):
    cuts = []
    position = 0
    for segment in segments[:-1]:
        position += segment
        cuts.append(position)
    return cuts


generator = random.Random(20261213)
MAX_INPUT_CASES = [(10000000, sorted(generator.sample(range(1, 10000000), 1000)))
                   for _ in range(100)]
MAX_INPUT = document(MAX_INPUT_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT_CASES = []
for index in range(100):
    length = 10000000 - index
    base = length // 1001
    segments = [base] * 1001
    segments[-1] += length - base * 1001
    MAX_OUTPUT_CASES.append((length, cuts_from_segments(segments)))
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("BRKSTRNG", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "2 1\n1\n",
    "3 1\n2\n",
    "3 2\n1 2\n",
    "4 2\n1 3\n",
    "5 2\n2 4\n",
    "10 3\n1 2 3\n",
    "10 3\n7 8 9\n",
    "100 1\n50\n",
    "100 99\n" + " ".join(map(str, range(1, 100))) + "\n",
    "10000000 1\n1\n",
])
suite.add_many("03_boundary", [
    "2 1\n1\n10000000 1\n9999999\n",
    "10000000 2\n1 9999999\n",
    "10000000 1000\n" + " ".join(str(10000 * k) for k in range(1, 1000)) + " 9999999\n",
    "10000000 999\n" + " ".join(str(10009 * k) for k in range(1, 1000)) + "\n",
])
suite.add_many("04_structured", [
    document([(1000, [9 * k for k in range(1, 101)])]),
    document([(1001, list(range(1, 1001)))]),
    document([(500, list(range(1, 101)))]),
    document([(1000, [2 ** k for k in range(9)])]),
    document([(10000000, [5000000 + k for k in range(1, 101)])]),
    document([(10000000, sorted(k if k % 2 else 10000000 - k for k in range(1, 201)))]),
])
suite.add_many("05_adversarial", [
    document([(100, [1, 99])]),
    document([(10000000, list(range(2, 1002)))]),
    document([(10000000, list(range(9999000, 10000000)))]),
    document([(10000000, cuts_from_segments(
        [2 ** k for k in range(22)] + [10000000 - (2 ** 22 - 1)]))]),
    document([(10000000, cuts_from_segments([1, 19998] * 500 + [500]))]),
    document([(999983, sorted(generator.sample(range(1, 999983), 700)))]),
])


def random_block(rng, count):
    cases = []
    for _ in range(rng.randint(1, 6)):
        length = rng.choice([rng.randint(2, 60), rng.randint(2, 10000000)])
        cut_count = rng.randint(1, min(200, length - 1))
        cases.append((length, sorted(rng.sample(range(1, length), cut_count))))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for length in range(2, 8):
        for mask in range(1, 1 << (length - 1)):
            cuts = [position for position in range(1, length)
                    if mask >> (position - 1) & 1]
            cases.append((length, cuts))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "near_balanced", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 20   3 \n 3  8   10 \n",
    "0020 003\n0003 0008 0010\n",
    "20\t3\n3\t8\t10\n",
    "20 3\r\n3 8 10\r\n",
    "20 3\n3 8 10\n\n\n20 4\n2 3 8 10\n",
    "20 3 \n3 8 10 \n",
])
suite.add_many("11_state", [
    "20 3\n3 8 10\n20 3\n3 8 10\n",
    "20 3\n3 8 10\n20 4\n2 3 8 11\n",
    "20 4\n2 3 8 10\n20 3\n3 8 10\n",
])
suite.add_many("12_numeric", [
    "10000000 1000\n" + " ".join(str(9999 * k) for k in range(1, 1000)) + " 9999999\n",
    "9999999 1000\n" + " ".join(str(9997 * k) for k in range(1, 1000)) + " 9999998\n",
    document([(10000000, [1, 2, 3, 9999997, 9999998, 9999999])]),
    document([(2, [1]), (10000000, [5000000])]),
])
LONG_RUN_CASE = (10000000, sorted(generator.sample(range(1, 10000000), 1000)))
suite.add("13_long_run", "hundred_max_cases", document([LONG_RUN_CASE] * 100))
suite.add_many("14_extreme", [
    document([(10000000, list(range(1, 1001)))]),
    document([(10000000, list(range(9998999, 9999999)))]),
])
suite.add("15_envelope", "no_final_newline", "20 3\n3 8 10", raw=True)
suite.add("15_envelope", "tabs", "100\t2\n40\t70\n")
suite.add("15_envelope", "leading_zeros", "00020 00003\n00003 00008 00010\n")
suite.add("15_envelope", "blank_start", "\n\n 20 3\n3 8 10\n")
suite.skip("16_recursion", "the span dynamic program is filled iteratively, with no recursion")
suite.add("17_memory", "full_table",
          document([(10000000, [5000000 + k for k in range(1, 1001)])]))
suite.add("18_precision", "largest_answer",
          document([(10000000, cuts_from_segments([9990] * 1000 + [10000]))]))
suite.skip("19_collision", "no hashing is used anywhere, only direct array indexing")
suite.add("20_heuristic_trap", "left_to_right_loses", document([(200, [1, 199])]))
suite.add("20_heuristic_trap", "huffman_order_loses", document([(6, [3, 4])]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
