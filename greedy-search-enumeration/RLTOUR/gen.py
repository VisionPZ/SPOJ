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

MAX_HEIGHT = 1000000000
MAX_DOLLS = 500
MAX_CASES = 500

SAMPLE = """2
3
12 13 14
0 0 2
3
12 14 13
0 1 0
"""
SAMPLE_OUT = "13 14 12\n13 12 14\n"


def counts_at_least(arrangement):
    values = sorted(set(arrangement))
    position_of = {value: index + 1 for index, value in enumerate(values)}
    tree = [0] * (len(values) + 1)
    seen = 0
    result = []
    for height in arrangement:
        position = position_of[height]
        below = 0
        cursor = position - 1
        while cursor > 0:
            below += tree[cursor]
            cursor -= cursor & -cursor
        result.append(seen - below)
        cursor = position
        while cursor <= len(values):
            tree[cursor] += 1
            cursor += cursor & -cursor
        seen += 1
    return result


def counts_strictly_greater(arrangement):
    values = sorted(set(arrangement))
    position_of = {value: index + 1 for index, value in enumerate(values)}
    tree = [0] * (len(values) + 1)
    seen = 0
    result = []
    for height in arrangement:
        position = position_of[height]
        at_or_below = 0
        cursor = position
        while cursor > 0:
            at_or_below += tree[cursor]
            cursor -= cursor & -cursor
        result.append(seen - at_or_below)
        cursor = position
        while cursor <= len(values):
            tree[cursor] += 1
            cursor += cursor & -cursor
        seen += 1
    return result


def reference_answer(heights, counts):
    remaining = sorted(heights)
    answer = [0] * len(heights)
    for position in range(len(heights) - 1, -1, -1):
        rank = counts[position] + 1
        if rank > len(remaining):
            rank = len(remaining)
        answer[position] = remaining.pop(len(remaining) - rank)
    return answer


def brute_reconstruct(heights, counts, strict):
    for candidate in set(itertools.permutations(heights)):
        candidate = list(candidate)
        measured = (counts_strictly_greater(candidate) if strict
                    else counts_at_least(candidate))
        if measured == counts:
            return candidate
    return None


def block(cases):
    lines = [str(len(cases))]
    for heights, counts in cases:
        lines.append(str(len(heights)))
        lines.append(" ".join(str(value) for value in heights))
        lines.append(" ".join(str(value) for value in counts))
    return "\n".join(lines) + "\n"


def oracle(text):
    tokens = [int(value) for value in text.split()]
    cursor = 0
    case_count = tokens[cursor]
    cursor += 1
    answers = []
    for _ in range(case_count):
        doll_count = tokens[cursor]
        cursor += 1
        heights = tokens[cursor:cursor + doll_count]
        cursor += doll_count
        counts = tokens[cursor:cursor + doll_count]
        cursor += doll_count
        answers.append(" ".join(str(value) for value in reference_answer(heights, counts)))
    return "\n".join(answers) + "\n"


def valid_pair(rng, doll_count, distinct, strict, wide):
    if wide:
        heights = [rng.randint(1, MAX_HEIGHT) for _ in range(doll_count)]
    else:
        heights = [rng.randint(1, distinct) for _ in range(doll_count)]
    arrangement = heights[:]
    rng.shuffle(arrangement)
    counts = (counts_strictly_greater(arrangement) if strict
              else counts_at_least(arrangement))
    shuffled = heights[:]
    rng.shuffle(shuffled)
    return shuffled, counts


def mixed_block(rng, per_seed):
    cases = []
    for _ in range(per_seed):
        mode = rng.random()
        doll_count = rng.randint(1, 45)
        if mode < 0.4:
            heights, counts = valid_pair(rng, doll_count, 6, False, False)
        elif mode < 0.75:
            heights, counts = valid_pair(rng, doll_count, 6, True, False)
        elif mode < 0.9:
            heights, counts = valid_pair(rng, doll_count, 6, False, True)
        else:
            heights = [rng.randint(1, MAX_HEIGHT) for _ in range(doll_count)]
            counts = [rng.randint(0, position) for position in range(doll_count)]
        cases.append((heights, counts))
    return block(cases)


def exhaustive_blocks():
    for doll_count in range(1, 5):
        for heights in itertools.product((1, 2), repeat=doll_count):
            cases = []
            ranges = [range(position + 1) for position in range(doll_count)]
            for counts in itertools.product(*ranges):
                cases.append((list(heights), list(counts)))
            label = "n{}_{}".format(doll_count, "".join(str(value) for value in heights))
            yield label, block(cases)


assert oracle(SAMPLE) == SAMPLE_OUT
assert reference_answer([1], [0]) == [1]
assert reference_answer([5, 5, 5], [0, 0, 0]) == [5, 5, 5]
assert reference_answer([12, 13, 14], [0, 0, 2]) == [13, 14, 12]
assert reference_answer([1, 2, 3], [0, 0, 2]) == [2, 3, 1]
for doll_count in range(1, 7):
    for heights in itertools.combinations_with_replacement((1, 2, 3), doll_count):
        for arrangement in set(itertools.permutations(heights)):
            arrangement = list(arrangement)
            assert reference_answer(heights, counts_at_least(arrangement)) == arrangement
            assert reference_answer(heights, counts_strictly_greater(arrangement)) == arrangement
            if doll_count <= 4:
                assert brute_reconstruct(heights, counts_at_least(arrangement), False) == arrangement
                assert brute_reconstruct(heights, counts_strictly_greater(arrangement), True) == arrangement

suite = Suite("RLTOUR", oracle, ROOT)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    block([([1], [0]), ([2], [0])]),
    block([([7, 7], [1, 0])]),
    block([([7, 7], [0, 0]), ([2, 1], [1, 0])]),
    block([([1, 2], [0, 0])]),
    block([([1, 2, 3], [0, 0, 0])]),
    block([([3, 2, 1], [0, 1, 2])]),
])
suite.add_many("03_boundary", [
    block([([1000000000], [0])]),
    block([([2, 1000000000], [1, 0])]),
    block([([1000000000, 1], [1, 0])]),
    block([([1000000000, 1000000000, 1000000000], [0, 0, 0])]),
    block([([1000000000, 1000000000, 1], [2, 1, 0])]),
    block([([1] * MAX_DOLLS, [position for position in range(MAX_DOLLS)])]),
    block([([1] * MAX_DOLLS, [0] * MAX_DOLLS)]),
    block([([MAX_HEIGHT] * MAX_DOLLS, [0] * MAX_DOLLS)]),
])
suite.add_many("04_structured", [
    block([(list(range(1, 8)), [0] * 7)]),
    block([(list(range(7, 0, -1)), [0] * 7)]),
    block([([4] * 6, [0, 1, 2, 3, 4, 5])]),
    block([([4] * 6, [0] * 6)]),
    block([([1, 6, 1, 6, 1, 6, 1, 6], [0, 0, 1, 1, 2, 2, 3, 3])]),
    block([([1, 1, 1, 2, 2, 2, 3, 3, 3], [0, 1, 2, 0, 1, 2, 0, 1, 2])]),
    block([([9, 8, 7, 6, 5, 4, 3, 2, 1], [0, 0, 1, 2, 3, 4, 5, 6, 7])]),
    block([([5, 5, 4, 4, 3, 3, 2, 2, 1, 1], [0, 1, 0, 1, 0, 1, 0, 1, 0, 1])]),
])
suite.add_many("05_adversarial", [
    block([([5, 5, 5], [2, 1, 0])]),
    block([([5, 5, 5], [0, 0, 0])]),
    block([([1, 2, 2, 2, 3], [0, 0, 1, 2, 1])]),
    block([([5, 5, 5, 1], [0, 0, 0, 0])]),
    block([([9] * MAX_DOLLS,
            [0] + [position - 1 for position in range(1, MAX_DOLLS)])]),
    block([([9] * 250 + [1] * 250,
            [0] * 250 + [250] * 250)]),
    block([([3, 3, 3, 3, 7, 7, 7, 7, 7, 7],
            [0, 1, 0, 1, 0, 1, 2, 3, 4, 5])]),
    block([([1000000000] * 10,
            [0, 1, 0, 1, 2, 3, 0, 1, 2, 3])]),
])
suite.random_cases(mixed_block, seeds=16, per_seed=60)
suite.exhaustive_cases(exhaustive_blocks)
max_input_cases = []
max_output_cases = []
rng_input = random.Random(880001)
for case_index in range(MAX_CASES):
    heights, counts = valid_pair(rng_input, MAX_DOLLS, 6, case_index % 2 == 0, True)
    max_input_cases.append((heights, counts))
    output_counts = [0] * MAX_DOLLS
    for position in range(1, MAX_DOLLS):
        output_counts[position] = (position + case_index) % (position + 1)
    max_output_cases.append(([MAX_HEIGHT] * MAX_DOLLS, output_counts))
suite.add("08_max_input", "max", block(max_input_cases))
suite.add("09_max_output", "max", block(max_output_cases))
sample_crlf = SAMPLE.replace("\n", "\r\n")
suite.add_many("10_format", [
    sample_crlf,
    "\n\n1\n\n3\n\n12   13  14\n0 0 2\n\n",
    "1 3 12 13 14 0 0 2\n",
    "2\r\n3\r\n12 13 14\r\n0 0 2\r\n3\r\n12 14 13\r\n0 1 0\r\n\r\n",
    "2\n\n3\n12 13 14\n\n0 0 2\n\n3\n12 14 13\n\n0 1 0\n\n",
    " 2 \n 3 \n 12 13 14 \n 0 0 2 \n 3 \n 12 14 13 \n 0 1 0 \n",
])
state_case = valid_pair(random.Random(770001), 40, 5, True, False)
alternate_a = valid_pair(random.Random(770002), 30, 4, True, False)
alternate_b = valid_pair(random.Random(770003), 30, 4, False, False)
mixed_lengths = [([2], [0]), ([1], [0]), ([4, 4, 4], [0, 0, 0]),
                 ([9, 1, 9, 1], [0, 1, 0, 1])]
suite.add_many("11_state", [
    block([state_case] * 30),
    block([alternate_a, alternate_b] * 15),
    block(mixed_lengths * 10),
    block([valid_pair(random.Random(770010 + index), 50, 6, index % 2 == 0, False)
           for index in range(24)]),
])
suite.add_many("12_numeric", [
    block([([1, 1000000000], [1, 0])]),
    block([([1000000000, 999999999, 1, 2], [3, 2, 0, 1])]),
    block([([MAX_HEIGHT] * MAX_DOLLS,
            [position for position in range(MAX_DOLLS)])]),
    block([(list(range(MAX_HEIGHT, MAX_HEIGHT - 12, -1)),
            [0, 1, 0, 1, 2, 3, 0, 1, 2, 3, 4, 5])]),
    block([([1, 1, 1000000000, 1000000000],
            [0, 1, 0, 1])]),
])

report = suite.write()
print("{} cases across {} classes".format(
    report["case_count"], len(set(case["class"] for case in report["cases"]))))

trace_heights = [12, 13, 14]
trace_counts = [0, 0, 2]
remaining = sorted(trace_heights, reverse=True)
print("remaining sorted: {}  counts: {}".format(remaining, trace_counts))
answer = [0] * 3
for position in range(2, -1, -1):
    rank = trace_counts[position] + 1
    chosen = remaining[rank - 1]
    print("position {}: rank {} -> height {}".format(position, rank, chosen))
    answer[position] = chosen
    remaining.pop(rank - 1)
print("reconstructed: {}".format(answer))
print("checked counts: {}".format(counts_at_least(answer)))
