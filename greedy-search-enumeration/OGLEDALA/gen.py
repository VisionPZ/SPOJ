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

MAX_BASINS = 10 ** 14
MAX_LADIES = 100000
MAX_QUERIES = 100000


def solve_by_heap(washbasin_count, occupied, requested):
    gaps = []
    if occupied[0] > 1:
        gaps.append((1, occupied[0] - 1))
    for index in range(len(occupied) - 1):
        length = occupied[index + 1] - occupied[index] - 1
        if length > 0:
            gaps.append((occupied[index] + 1, length))
    if occupied[-1] < washbasin_count:
        gaps.append((occupied[-1] + 1, washbasin_count - occupied[-1]))
    heap = [(-length, left) for left, length in gaps]
    heapq.heapify(heap)
    arrival_answer = {}
    initial_count = len(occupied)
    max_arrival = max(requested) - initial_count
    for step in range(1, max_arrival + 1):
        negative_length, left = heapq.heappop(heap)
        length = -negative_length
        midpoint = left + (length - 1) // 2
        arrival_answer[initial_count + step] = midpoint
        first_length = (length - 1) // 2
        second_length = length - 1 - first_length
        if first_length > 0:
            heapq.heappush(heap, (-first_length, left))
        if second_length > 0:
            heapq.heappush(heap, (-second_length, midpoint + 1))
    answers = []
    for label in requested:
        if label <= initial_count:
            answers.append(occupied[label - 1])
        else:
            answers.append(arrival_answer[label])
    return answers


def oracle(text):
    tokens = [int(value) for value in text.split()]
    cursor = 0
    washbasin_count = tokens[cursor]
    initial_count = tokens[cursor + 1]
    query_count = tokens[cursor + 2]
    cursor += 3
    occupied = tokens[cursor:cursor + initial_count]
    cursor += initial_count
    requested = tokens[cursor:cursor + query_count]
    answers = solve_by_heap(washbasin_count, occupied, requested)
    return "".join(str(value) + "\n" for value in answers)


SAMPLE = "7 1 4 4 2 3 4 5\n"
SAMPLE_OUT = "2\n6\n1\n3\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("3 3 1\n1 2 3\n2\n") == "2\n"
assert oracle("5 1 4\n3\n1 2 4 5\n") == "3\n1\n2\n5\n"
assert oracle("6 2 4\n2 5\n1 3 4 6\n") == "2\n3\n1\n6\n"
assert oracle("10 2 4\n2 8\n1 3 5 8\n") == "2\n5\n6\n4\n"


def case_text(washbasin_count, occupied, requested):
    return (f"{washbasin_count} {len(occupied)} {len(requested)}\n"
            + " ".join(str(value) for value in occupied) + "\n"
            + " ".join(str(value) for value in requested) + "\n")


def random_block(rng, count):
    washbasin_count = rng.randint(60, 200)
    initial_count = rng.randint(1, 12)
    occupied = sorted(rng.sample(range(1, washbasin_count + 1), initial_count))
    available = washbasin_count - initial_count
    requested = sorted(rng.sample(range(1, washbasin_count + 1),
                                  min(count, washbasin_count)))
    return case_text(washbasin_count, occupied, requested)


def exhaustive_cases():
    washbasin_count = 6
    positions = list(range(1, washbasin_count + 1))
    for size in range(1, washbasin_count):
        for occupied in itertools.combinations(positions, size):
            yield ("n" + "_".join(str(value) for value in occupied),
                   case_text(washbasin_count, list(occupied),
                             list(range(1, washbasin_count + 1))))


small_rng = random.Random(20261204)

suite = Suite("OGLEDALA", oracle, ROOT, level=2,
              max_input_bytes=2100000, max_output_bytes=1600000)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    case_text(1, [1], [1]),
    case_text(2, [1], [1, 2]),
    case_text(3, [2], [1, 2, 3]),
    case_text(4, [1, 4], [1, 2, 3, 4]),
    case_text(5, [3], [1, 2, 3, 4, 5]),
])
suite.add("03_boundary", "giant_first",
          case_text(MAX_BASINS, [1], [2]), expected=oracle(case_text(MAX_BASINS, [1], [2])))
suite.add("03_boundary", "giant_edge",
          case_text(MAX_BASINS, [MAX_BASINS], [2]),
          expected=oracle(case_text(MAX_BASINS, [MAX_BASINS], [2])))
suite.add("03_boundary", "max_initial",
          case_text(MAX_BASINS, list(range(1, MAX_LADIES + 1)), [MAX_LADIES + 1]),
          expected=oracle(case_text(MAX_BASINS, list(range(1, MAX_LADIES + 1)),
                                    [MAX_LADIES + 1])))
suite.add("03_boundary", "max_query_one",
          case_text(MAX_BASINS, list(range(1, MAX_LADIES + 1)),
                    [MAX_LADIES + MAX_QUERIES]),
          expected=oracle(case_text(MAX_BASINS, list(range(1, MAX_LADIES + 1)),
                                    [MAX_LADIES + MAX_QUERIES])))
suite.add_many("04_structured", [
    case_text(20, [1, 20], [1, 2, 3, 4, 5]),
    case_text(20, [2, 4, 6, 8, 10], list(range(1, 11))),
    case_text(20, list(range(2, 21, 2)), list(range(11, 21))),
    case_text(21, [11], list(range(1, 22))),
    case_text(20, [1, 2, 3, 18, 19, 20], list(range(1, 15))),
])
suite.add("05_adversarial", "wide_gap",
          case_text(MAX_BASINS, [1], list(range(2, 1002))))
suite.add("05_adversarial", "middle_block",
          case_text(MAX_BASINS, list(range(200000, 300000)),
                    list(range(100001, 200001))))
suite.add("05_adversarial", "two_blocks",
          case_text(MAX_BASINS, list(range(1, 50001)) + list(range(50002, 100002)),
                    list(range(100001, 200001))))
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_cases)
random_occupied = sorted(small_rng.sample(range(1, MAX_BASINS + 1), MAX_LADIES))
random_requests = list(range(MAX_LADIES + 1, MAX_LADIES + MAX_QUERIES + 1))
suite.add("08_max_input", "full",
          case_text(MAX_BASINS, random_occupied, random_requests),
          expected=oracle(case_text(MAX_BASINS, random_occupied, random_requests)))
other_occupied = sorted(small_rng.sample(range(1, MAX_BASINS + 1), MAX_LADIES))
suite.add("09_max_output", "full",
          case_text(MAX_BASINS, other_occupied,
                    [MAX_LADIES + 1 + index for index in range(MAX_QUERIES)]),
          expected=oracle(case_text(MAX_BASINS, other_occupied,
                                    [MAX_LADIES + 1 + index for index in range(MAX_QUERIES)])))
suite.add_many("10_format", [
    case_text(20, [3, 7], [1, 2, 3]).replace("\n", "\r\n"),
    "\n" + case_text(20, [3, 7], [1, 2, 3]),
    case_text(20, [3, 7], [1, 2, 3]).replace(" ", "\t"),
    case_text(20, [3, 7], [1, 2, 3]).replace(" ", "  "),
    "0020 0002 0003\n0003 0007\n0001 0002 0003\n",
])
suite.add_many("11_state", [
    case_text(200, list(range(2, 101)), list(range(101, 201))),
    case_text(200, [1], list(range(2, 201))),
    case_text(200, list(range(1, 200)), [199, 200]),
])
suite.add("12_numeric", "near_max",
          case_text(MAX_BASINS, [1], [3]),
          expected=oracle(case_text(MAX_BASINS, [1], [3])))
suite.add("12_numeric", "block",
          case_text(MAX_BASINS, list(range(1, 1001)), list(range(1001, 2001))),
          expected=oracle(case_text(MAX_BASINS, list(range(1, 1001)),
                                    list(range(1001, 2001)))))
suite.add("13_long_run", "full",
          case_text(MAX_BASINS, list(range(2, 2 * MAX_LADIES + 1, 2)),
                    list(range(MAX_LADIES + 1, MAX_LADIES + MAX_QUERIES + 1))),
          expected=oracle(case_text(MAX_BASINS, list(range(2, 2 * MAX_LADIES + 1, 2)),
                                    list(range(MAX_LADIES + 1,
                                               MAX_LADIES + MAX_QUERIES + 1)))))
suite.add("14_extreme", "full",
          case_text(MAX_BASINS, list(range(1, MAX_LADIES + 1)),
                    list(range(MAX_LADIES + 1, MAX_LADIES + MAX_QUERIES + 1))),
          expected=oracle(case_text(MAX_BASINS, list(range(1, MAX_LADIES + 1)),
                                    list(range(MAX_LADIES + 1,
                                               MAX_LADIES + MAX_QUERIES + 1)))))
suite.add_many("15_envelope", [
    "5 1 2\n3\n2 4",
    "\r\n\r\n5\t1\t2\n3\n2\t4",
    "0005\n0001\n0002\n0003\n0002 0004\n",
    "5 1 2\n3\n2 4\n\n\n",
])
suite.add("17_memory", "full",
          case_text(MAX_BASINS, random_occupied,
                    list(range(1, MAX_QUERIES + 1))),
          expected=oracle(case_text(MAX_BASINS, random_occupied,
                                    list(range(1, MAX_QUERIES + 1)))))
suite.skip("16_recursion",
            "the gap selection is a logarithmic loop over stored lengths, not recursion shaped by the input")
suite.skip("18_precision",
            "all basin labels and counts are integers and the statement uses no floating-point arithmetic")
suite.skip("19_collision",
            "the statement has no hash container or string keys, only integer basin labels")
suite.skip("20_heuristic_trap",
            "the seat choice is fixed by the statement and there is no greedy or approximate decision")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
