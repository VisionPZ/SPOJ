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
from spoj_hardcases import Suite, digest

MAX_HEIGHT = 2 * 10 ** 9
MAX_PEOPLE = 100000

SAMPLE = ("12\n120\n167\n163\n172\n145\n134\n182\n155\n167\n120\n119\n156\n"
          "0 1 0 0 3 2 6 7 4 6 9 4\n")
SAMPLE_OUTPUT = "134\n167\n120\n119\n156\n120\n167\n182\n155\n163\n172\n145\n"


def direct_ranks(line):
    ranks = []
    for index, height in enumerate(line):
        ranks.append(sum(1 for other in line[:index] if other <= height))
    return ranks


def ranks_from_line(line):
    ordered = sorted(set(line))
    position = {height: index + 1 for index, height in enumerate(ordered)}
    size = len(ordered)
    tree = [0] * (size + 1)
    ranks = []
    for height in line:
        index = position[height]
        count = 0
        cursor = index
        while cursor > 0:
            count += tree[cursor]
            cursor -= cursor & -cursor
        ranks.append(count)
        cursor = index
        while cursor <= size:
            tree[cursor] += 1
            cursor += cursor & -cursor
    return ranks


def document(line):
    ranks = ranks_from_line(line)
    text = f"{len(line)}\n" + "".join(f"{height}\n" for height in line)
    text += " ".join(map(str, ranks)) + "\n"
    return text


def output_of(line):
    return "".join(f"{height}\n" for height in line)


def oracle(text):
    tokens = list(map(int, text.split()))
    personCount = tokens[0]
    heights = tokens[1:1 + personCount]
    ranks = tokens[1 + personCount:1 + 2 * personCount]
    values = sorted(set(heights))
    remaining = {value: heights.count(value) for value in values}
    placed = []

    def search(position):
        if position == personCount:
            return True
        for value in values:
            if remaining[value] == 0:
                continue
            shorterOrSame = 0
            for other in placed:
                if other <= value:
                    shorterOrSame += 1
            if shorterOrSame != ranks[position]:
                continue
            remaining[value] -= 1
            placed.append(value)
            if search(position + 1):
                return True
            placed.pop()
            remaining[value] += 1
        return False

    if not search(0):
        raise ValueError("no line matches the given ranks")
    return output_of(placed)


assert oracle(SAMPLE) == SAMPLE_OUTPUT
for trial in range(300):
    generator = random.Random(9000 + trial)
    line = [generator.randint(1, 7) for _ in range(generator.randint(1, 8))]
    assert ranks_from_line(line) == direct_ranks(line), line
    assert oracle(document(line)) == output_of(line), line


def add_line(cls, label, line):
    suite.add(cls, label, document(line), expected=output_of(line))


def exhaustive_cases():
    for length in range(1, 6):
        for line in itertools.product([1, 2, 3], repeat=length):
            label = "n" + str(length) + "_" + "".join(map(str, line))
            yield label, document(list(line))


generator = random.Random(20261214)
MAX_INPUT_LINE = [generator.randint(1, MAX_HEIGHT) for _ in range(MAX_PEOPLE)]
MAX_INPUT = document(MAX_INPUT_LINE)
MAX_INPUT_EXPECTED = output_of(MAX_INPUT_LINE)
MAX_OUTPUT_LINE = [MAX_HEIGHT] * MAX_PEOPLE
MAX_OUTPUT = document(MAX_OUTPUT_LINE)
MAX_OUTPUT_EXPECTED = output_of(MAX_OUTPUT_LINE)

suite = Suite("KOILINE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.add("01_sample", "sample", SAMPLE, expected=SAMPLE_OUTPUT)
suite.add_many("02_tiny", [
    document([5]),
    document([6, 6]),
    document([7, 8]),
    document([8, 7]),
    document([9, 9, 9]),
    document([6, 6, 1]),
])
suite.add_many("03_boundary", [
    document([MAX_HEIGHT]),
    document([1, 1, 1, 1, 1, 1]),
    document([MAX_HEIGHT, MAX_HEIGHT]),
    document([1, MAX_HEIGHT]),
    document([MAX_HEIGHT, 1]),
    document([1] * 7),
    document([MAX_HEIGHT] * 7),
])
add_line("04_structured", "ascending", list(range(1, 1001)))
add_line("04_structured", "descending", list(range(1000, 0, -1)))
add_line("04_structured", "all_equal", [42] * 1000)
add_line("04_structured", "alternating", [1, MAX_HEIGHT] * 500)
add_line("04_structured", "clustered_duplicates", [5, 5, 5, 1, 1, 1, 9, 9, 9, 3] * 50)
shuffled = list(range(1, MAX_PEOPLE + 1))
random.Random(99).shuffle(shuffled)
add_line("05_adversarial", "shuffled_distinct", shuffled)
add_line("05_adversarial", "alternating_min_first", [1, MAX_HEIGHT] * 50000)
add_line("05_adversarial", "descending", list(range(MAX_PEOPLE, 0, -1)))
suite.exhaustive_cases(exhaustive_cases)
for seed in range(32):
    rng = random.Random(20260000 + seed * 7919)
    line = [rng.randint(1, 6) for _ in range(rng.randint(1, 10))]
    text = document(line)
    while digest(text) in suite.input_hashes:
        line = [rng.randint(1, 6) for _ in range(rng.randint(1, 10))]
        text = document(line)
    suite.add("06_random", f"s{seed:02d}", text, seed=seed, expected=output_of(line))
suite.add("08_max_input", "random_heights", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_max_height", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    ("spaces", " 1 \n 5 \n 0 \n", ""),
    ("tabs", "3\n1\t2\t3\n0 1 2\n", ""),
    ("crlf", document([1, 2, 3, 4]).replace("\n", "\r\n"), ""),
    ("blank_lines", "3\n\n4\n\n5\n\n7\n\n0 0 2\n", ""),
    ("leading_zeros", "2\n007\n010\n0 1\n", ""),
    ("no_final_newline", document([6, 4, 5]).rstrip("\n"), ""),
])
suite.add_many("11_state", [
    document([5, 7, 9]),
    document([9, 7, 5]),
    document([1, 2, 3, 4, 5, 6]),
    document([6, 5, 4, 3, 2, 1]),
])
suite.add_many("12_numeric", [
    document([MAX_HEIGHT - 1]),
    document([MAX_HEIGHT, MAX_HEIGHT - 1]),
    document([MAX_HEIGHT - 1, MAX_HEIGHT]),
    document([MAX_HEIGHT - 1] * 3),
])
add_line("13_long_run", "ascending", list(range(1, MAX_PEOPLE + 1)))
add_line("13_long_run", "all_seven", [7] * MAX_PEOPLE)
add_line("14_extreme", "alternating_max_first",
         [MAX_HEIGHT if index % 2 == 0 else 1 for index in range(MAX_PEOPLE)])
add_line("14_extreme", "repeating_ramp", [index % 1000 + 1 for index in range(MAX_PEOPLE)])
suite.add("15_envelope", "no_newline", document([9, 8, 7]).rstrip("\n"), raw=True)
suite.add("15_envelope", "crlf", document([8, 6, 7, 6]).replace("\n", "\r\n"), raw=True)
add_line("17_memory", "distinct_heights", [MAX_HEIGHT - index for index in range(MAX_PEOPLE)])
suite.add_many("20_heuristic_trap", [
    document([4, 5, 3]),
    document([2, 5, 4, 7, 6]),
])
suite.skip("16_recursion", "The solution is fully iterative: Fenwick updates and binary lifting use loops, so no recursion can overflow.")
suite.skip("18_precision", "Every value is an integer no larger than 2e9 and all comparisons are exact, so no rounding exists.")
suite.skip("19_collision", "The Fenwick tree is indexed by compressed height positions; the program has no hash container.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
