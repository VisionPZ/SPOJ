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
MAX_INPUT_BYTES = 3697004
MAX_OUTPUT_BYTES = 2750000

SAMPLE = """2
3
12 13 14
0 0 2
3
12 14 13
0 1 0
"""
SAMPLE_OUT = "13 14 12\n13 12 14\n"

validated_cases = set()


def counted_containers(arrangement):
    ordered = sorted(set(arrangement))
    index_of = {value: position + 1 for position, value in enumerate(ordered)}
    tree = [0] * (len(ordered) + 1)
    seen = 0
    result = []
    for height in arrangement:
        position = index_of[height]
        strictly_below = 0
        cursor = position - 1
        while cursor > 0:
            strictly_below += tree[cursor]
            cursor -= cursor & -cursor
        result.append(seen - strictly_below)
        cursor = position
        while cursor <= len(ordered):
            tree[cursor] += 1
            cursor += cursor & -cursor
        seen += 1
    return result


def reference_answer(heights, counts):
    remaining = sorted(heights)
    answer = [0] * len(heights)
    for place in range(len(heights) - 1, -1, -1):
        rank = counts[place] + 1
        if rank > len(remaining):
            rank = len(remaining)
        if rank < 1:
            rank = 1
        answer[place] = remaining.pop(len(remaining) - rank)
    return answer


def brute_reconstruct(heights, counts):
    for candidate in set(itertools.permutations(heights)):
        candidate = list(candidate)
        if counted_containers(candidate) == counts:
            return candidate
    return None


def case_line(heights, counts):
    return "\n".join([
        str(len(heights)),
        " ".join(str(value) for value in heights),
        " ".join(str(value) for value in counts),
    ])


def block(cases):
    lines = [str(len(cases))]
    for heights, counts in cases:
        key = (tuple(heights), tuple(counts))
        if key not in validated_cases:
            assert counted_containers(reference_answer(heights, counts)) == counts
            validated_cases.add(key)
        lines.append(case_line(heights, counts))
    return "\n".join(lines) + "\n"


def legal_case(arrangement):
    return arrangement[:], counted_containers(arrangement)


def random_case(rng, doll_count, ceiling):
    heights = [rng.randint(1, ceiling) for _ in range(doll_count)]
    arrangement = heights[:]
    rng.shuffle(arrangement)
    counts = counted_containers(arrangement)
    given = heights[:]
    rng.shuffle(given)
    return given, counts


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


def mixed_block(rng, per_seed):
    cases = []
    for _ in range(per_seed):
        doll_count = rng.randint(1, 45)
        ceiling = rng.choice((3, 12, 60, MAX_HEIGHT))
        cases.append(random_case(rng, doll_count, ceiling))
    return block(cases)


def exhaustive_blocks():
    for doll_count in range(1, 5):
        for heights in itertools.product((1, 2), repeat=doll_count):
            cases = []
            ranges = [range(0, place + 1) for place in range(doll_count)]
            for counts in itertools.product(*ranges):
                arrangement = reference_answer(list(heights), list(counts))
                if counted_containers(arrangement) == list(counts):
                    cases.append((list(heights), list(counts)))
            label = "n{}_{}".format(doll_count, "".join(str(value) for value in heights))
            yield label, block(cases)


assert oracle(SAMPLE) == SAMPLE_OUT
assert reference_answer([1], [0]) == [1]
assert reference_answer([5, 5, 5], [0, 1, 2]) == [5, 5, 5]
assert reference_answer([12, 13, 14], [0, 0, 2]) == [13, 14, 12]
assert reference_answer([1, 2, 3], [0, 0, 2]) == [2, 3, 1]
for doll_count in range(1, 7):
    for heights in itertools.combinations_with_replacement((1, 2, 3), doll_count):
        for arrangement in set(itertools.permutations(heights)):
            arrangement = list(arrangement)
            measured = counted_containers(arrangement)
            assert reference_answer(heights, measured) == arrangement
            if doll_count <= 4:
                assert brute_reconstruct(heights, measured) == arrangement

suite = Suite("RLTOUR", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    block([([1], [0]), ([MAX_HEIGHT], [0])]),
    block([([7, 7], [0, 1]), ([2, 1], [0, 1])]),
    block([([2, 1], [0, 0]), ([1, 2], [0, 0])]),
    block([([1, 2, 3], [0, 0, 0]), ([3, 2, 1], [0, 1, 2])]),
    block([([5, 5, 5], [0, 1, 2])]),
])

suite.add_many("03_boundary", [
    block([([MAX_HEIGHT], [0])]),
    block([([1, MAX_HEIGHT], [0, 1])]),
    block([([MAX_HEIGHT, 1], [0, 1])]),
    block([([MAX_HEIGHT, MAX_HEIGHT], [0, 1])]),
    block([([1] * MAX_DOLLS, list(range(MAX_DOLLS)))]),
    block([([2, 2, 1], [0, 1, 2])]),
    block([([MAX_HEIGHT] * 2 + [1], [0, 1, 2])]),
])

suite.add_many("04_structured", [
    block([legal_case(list(range(1, 8)))]),
    block([legal_case(list(range(7, 0, -1)))]),
    block([legal_case([4, 4, 4, 4, 4, 4])]),
    block([legal_case([1, 6, 1, 6, 1, 6, 1, 6])]),
    block([legal_case([1, 1, 1, 2, 2, 2, 3, 3, 3])]),
    block([legal_case([9, 8, 7, 6, 5, 4, 3, 2, 1])]),
    block([legal_case([5, 5, 4, 4, 3, 3, 2, 2, 1, 1])]),
    block([legal_case([2, 9, 2, 9, 2, 9, 2])]),
])

adversarial_descending = [MAX_HEIGHT - offset for offset in range(MAX_DOLLS)]
suite.add_many("05_adversarial", [
    block([legal_case(adversarial_descending)]),
    block([legal_case([9] * 250 + [1] * 250)]),
    block([legal_case([1] * 250 + [9] * 250)]),
    block([legal_case([4] * MAX_DOLLS)]),
    block([legal_case([7, 7, 3, 3, 7, 7, 3, 3, 7, 7])]),
])

suite.random_cases(mixed_block, seeds=32, per_seed=40)
suite.exhaustive_cases(exhaustive_blocks)

max_height_case = ([MAX_HEIGHT] * MAX_DOLLS, list(range(MAX_DOLLS)))
max_input_text = block([max_height_case] * MAX_CASES)
max_output_text = block([max_height_case] * (MAX_CASES - 1))
suite.add("08_max_input", "full", max_input_text)
suite.add("09_max_output", "full", max_output_text)
assert len(max_input_text.encode("utf-8")) == MAX_INPUT_BYTES
assert len(max_output_text.encode("utf-8")) >= 9 * MAX_OUTPUT_BYTES // 10

suite.add_many("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    "\n\n1\n\n3\n\n12   13  014\n\n0 0 2\n\n",
    "1 3 12 13 14 0 0 2\n",
    "\t2\t\n3\t12\t13\t14\n0\t0\t2\n3\n12 14 13\n0 1 0\n",
    " 2 \n 3 \n 12 13 14 \n 0 0 2 \n 3 \n 12 14 13 \n 0 1 0 \n",
    "2\n3\n12 13 14\n0 0 2\n3\n12 14 13\n0 1 0\n\n\n",
])

state_primary = random_case(random.Random(770001), 60, 5)
state_secondary = random_case(random.Random(770002), 35, 7)
state_tertiary = random_case(random.Random(770003), 35, 4)
short_shapes = [legal_case([2]), legal_case([4, 4, 4]),
                legal_case([9, 1, 9, 1]), legal_case([3])]
suite.add_many("11_state", [
    block([state_primary] * 30),
    block([state_secondary, state_tertiary] * 15),
    block(short_shapes * 10),
    block([random_case(random.Random(770010 + index), 50, 6) for index in range(24)]),
])

suite.add_many("12_numeric", [
    block([legal_case([MAX_HEIGHT] * (MAX_DOLLS - 1) + [1])]),
    block([legal_case([MAX_HEIGHT, MAX_HEIGHT - 1])]),
    block([legal_case([MAX_HEIGHT - 1, MAX_HEIGHT])]),
    block([legal_case([MAX_HEIGHT, 1, MAX_HEIGHT, 1])]),
    block([legal_case([1, MAX_HEIGHT] * 250)]),
    block([legal_case([MAX_HEIGHT] * 3 + [1] * 3)]),
])

long_run_heights = [1 + (index * 37) % 211 for index in range(MAX_DOLLS)]
long_run_case = legal_case(long_run_heights)
suite.add("13_long_run", "full", block([long_run_case] * MAX_CASES))

suite.add("14_extreme", "combined", block([max_height_case]))

envelope_tables = ("\t3\r\n"
                   "0003\t3\r\n"
                   "0000000012   0000000013\t14\r\n"
                   "00 00 002\r\n"
                   "0003\n"
                   "12 14 13\n"
                   "0 1 0\n"
                   "1\n"
                   "1000000000\n"
                   "0")
envelope_plain = "1\n3\n0012 0013 0014\n0 0 2"
suite.add("15_envelope", "tables", envelope_tables, raw=True)
suite.add("15_envelope", "eof", envelope_plain, raw=True)

suite.add("20_heuristic_trap", "layered", block([
    ([12, 13, 14], [0, 0, 2]),
    ([4, 5, 6], [0, 0, 2]),
    legal_case([2, 3, 2]),
    ([3, 2, 1], [0, 0, 0]),
    legal_case([6, 1, 6, 1, 6]),
]))

suite.skip("16_recursion",
           "The statement caps the doll count at 500 and the rebuild is a loop over places, so no recursion exists.")
suite.skip("17_memory",
           "One case holds at most 500 dolls, so the arrays stay at a few thousand bytes and no large allocation is needed.")
suite.skip("18_precision",
           "Every height and count is an integer and the output is integer text, so no floating point value appears.")
suite.skip("19_collision",
           "The program sorts heights and indexes a compressed counter array with no hash container, so no key set can collide.")

report = suite.write()
print("{} cases across {} classes".format(
    report["case_count"], len(set(case["class"] for case in report["cases"]))))

trace_heights = [12, 13, 14]
trace_counts = [0, 0, 2]
print("given heights: {}  counts: {}".format(trace_heights, trace_counts))
trace_remaining = sorted(trace_heights, reverse=True)
print("remaining tallest first: {}".format(trace_remaining))
trace_answer = [0] * 3
for place in range(2, -1, -1):
    rank = trace_counts[place] + 1
    if rank > len(trace_remaining):
        rank = len(trace_remaining)
    chosen = trace_remaining[rank - 1]
    print("place {}: rank {} of {} gives {}".format(
        place, rank, len(trace_remaining), chosen))
    trace_answer[place] = chosen
    trace_remaining.pop(rank - 1)
print("rebuilt line: {}".format(trace_answer))
print("recounted containers: {}".format(counted_containers(trace_answer)))
