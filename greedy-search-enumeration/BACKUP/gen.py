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

SAMPLE = "1\n5 2\n1\n3\n4\n6\n12\n"
INF = 10 ** 18


def fast(points, cables):
    gaps = [right - left for left, right in zip(points, points[1:])]
    count = len(gaps)
    value = [INF] + gaps + [INF]
    previous = list(range(-1, count + 1))
    following = list(range(1, count + 3))
    previous[0] = 0
    following[count + 1] = count + 1
    removed = [False] * (count + 2)
    heap = [(value[index], index) for index in range(1, count + 1)]
    heapq.heapify(heap)
    total = 0
    for _ in range(cables):
        while removed[heap[0][1]]:
            heapq.heappop(heap)
        best, index = heapq.heappop(heap)
        total += best
        left, right = previous[index], following[index]
        value[index] = min(INF, value[left] + value[right] - best)
        removed[left] = removed[right] = True
        previous[index] = previous[left]
        following[previous[index]] = index
        following[index] = following[right]
        previous[following[index]] = index
        heapq.heappush(heap, (value[index], index))
    return total


def adjacent_dp(points, cables):
    gaps = [right - left for left, right in zip(points, points[1:])]
    count = len(gaps)
    best = [[INF] * (cables + 1) for _ in range(count + 1)]
    best[0][0] = 0
    for index in range(1, count + 1):
        for used in range(cables + 1):
            best[index][used] = best[index - 1][used]
            if used == 0:
                continue
            before = best[index - 2][used - 1] if index >= 2 else (0 if used == 1 else INF)
            best[index][used] = min(best[index][used], before + gaps[index - 1])
    return best[count][cables]


def matching(points, cables):
    count = len(points)
    size = 1 << count
    best = [INF] * size
    best[0] = 0
    for mask in range(1, size):
        if bin(mask).count("1") % 2:
            continue
        low = mask & -mask
        first = low.bit_length() - 1
        rest = mask ^ low
        while rest:
            bit = rest & -rest
            rest ^= bit
            other = bit.bit_length() - 1
            cost = best[mask ^ low ^ bit] + points[other] - points[first]
            if cost < best[mask]:
                best[mask] = cost
    return min(best[mask] for mask in range(size) if bin(mask).count("1") == 2 * cables)


for trial in range(250):
    generator = random.Random(4200 + trial)
    count = generator.randint(2, 8)
    points = sorted(generator.sample(range(0, 20), count))
    for cables in range(1, count // 2 + 1):
        expect = matching(points, cables)
        assert adjacent_dp(points, cables) == expect, (points, cables)
        assert fast(points, cables) == expect, (points, cables)
for count in range(2, 7):
    for points in itertools.combinations(range(7), count):
        points = list(points)
        for cables in range(1, count // 2 + 1):
            expect = matching(points, cables)
            assert adjacent_dp(points, cables) == expect, (points, cables)
            assert fast(points, cables) == expect, (points, cables)


def oracle(text):
    tokens = text.split()
    position = 0
    tests = int(tokens[position])
    position += 1
    lines = []
    for _ in range(tests):
        count = int(tokens[position])
        cables = int(tokens[position + 1])
        position += 2
        points = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        lines.append(str(fast(points, cables)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "4\n"


def case_text(points, cables, per_line=False):
    body = "\n".join(map(str, points)) if per_line else " ".join(map(str, points))
    return f"{len(points)} {cables}\n{body}\n"


def document(cases, per_line=False):
    return f"{len(cases)}\n" + "".join(
        case_text(points, cables, per_line) for points, cables in cases)


def from_gaps(gaps, start=0):
    points = [start]
    for gap in gaps:
        points.append(points[-1] + gap)
    return points


entries = []


def add(cls, label, text, seed="", raw=False):
    if not raw and not text.endswith("\n"):
        text += "\n"
    entries.append((cls, label, text, str(seed)))


add("01_sample", "sample", SAMPLE)

for index, (points, cables) in enumerate([
        ([0, 1], 1),
        ([0, 1, 10], 1),
        ([0, 1, 2, 3], 2),
        ([0, 5, 6], 1),
        ([0, 1, 2, 3, 4], 2)]):
    add("02_tiny", f"c{index:03d}", document([(points, cables)]))

add("03_boundary", "min_pair_max_value", document([([0, 999999999], 1)]))
add("03_boundary", "max_n_min_k", document([(list(range(100000)), 1)]))

descending = [0]
for gap in range(1000, 0, -1):
    descending.append(descending[-1] + gap)
clustered = []
for block in range(10):
    for offset in range(100):
        clustered.append(block * 100000000 + offset * 7)
alternating = from_gaps(([1, 1000] * 500)[:999])
packed_jump = list(range(999)) + [1000000000]
add("04_structured", "arithmetic", document([([index * 1000 for index in range(1000)], 500)]))
add("04_structured", "descending_gaps", document([(descending, 300)]))
add("04_structured", "clustered", document([(clustered, 50)]))
add("04_structured", "alternating", document([(alternating, 400)]))
add("04_structured", "packed_then_jump", document([(packed_jump, 10)]))

add("05_adversarial", "regret_small", document([(from_gaps([10, 1, 10]), 2)]))
add("05_adversarial", "regret_chain", document([(from_gaps([100, 1, 100, 1, 100]), 2)]))
add("05_adversarial", "regret_deep", document([(from_gaps([1000, 1] * 10 + [1000]), 11)]))
add("05_adversarial", "equal_ends", document([(from_gaps([5, 1, 1, 5]), 2)]))
add("05_adversarial", "zigzag", document([(from_gaps([2, 1] * 7 + [2]), 4)]))

for seed in range(32):
    generator = random.Random(20260000 + seed * 7919)
    blocks = []
    for _ in range(20):
        count = generator.randint(2, 40)
        bound = generator.choice([50, 1000, 10 ** 9])
        points = sorted(generator.sample(range(bound + 1), count))
        blocks.append((points, generator.randint(1, count // 2)))
    add("06_random", f"s{seed:02d}", document(blocks), seed=seed)

exhaustive = []
for count in range(2, 7):
    for points in itertools.combinations(range(7), count):
        for cables in range(1, count // 2 + 1):
            exhaustive.append((list(points), cables))
for index in range(0, len(exhaustive), 25):
    add("07_exhaustive", f"g{index:03d}", document(exhaustive[index:index + 25]))

max_generator = random.Random(20261213)
max_points = sorted(max_generator.sample(range(1000000001), 100000))
add("08_max_input", "random_max", document([(max_points, 50000)], per_line=True))

add("09_max_output", "full_span_repeated", document([([0, 1000000000], 1)] * 1000))

add("10_format", "spaces", "  1 \n 5  2 \n 1  3 4  6 12 \n")
add("10_format", "crlf", "1\r\n5 2\r\n1\r\n3\r\n4\r\n6\r\n12\r\n")
add("10_format", "blank_lines", "1\n\n5 2\n\n1\n\n3\n4\n6\n12\n")
add("10_format", "tabs", "1\n5\t2\n1\t3\t4\t6\t12\n")
add("10_format", "two_cases", "2\n2 1\n0 5\n4 2\n0 1 2 3\n")
add("10_format", "trailing_spaces", "1   \n5 2   \n1 3 4 6 12   \n")

add("11_state", "repeat_five", document([([0, 10, 11, 21], 2)] * 5))
add("11_state", "repeat_fifty", document([([0, 2, 5], 1)] * 50))
add("11_state", "same_points_all_k", document(
    [([0, 1, 3, 6, 10, 15], cables) for cables in range(1, 4)]))
add("11_state", "alternating", document(
    [([0, 100], 1), ([0, 100], 1), ([0, 1], 1), ([0, 1], 1)]))

add("12_numeric", "max_gap", document([([1, 1000000000], 1)]))
add("12_numeric", "near_max_gap", document([([0, 999999999, 1000000000], 1)]))
add("12_numeric", "wide_many", document([([index * 10000 for index in range(100000)], 50000)]))
add("12_numeric", "many_big", document([([0, 999999937], 1)] * 1000))
add("12_numeric", "half_span", document([([0, 500000000, 1000000000], 1)]))

add("13_long_run", "unit_gaps", document([(list(range(100000)), 50000)]))
add("13_long_run", "even_points", document([([index * 2 for index in range(100000)], 50000)]))
add("13_long_run", "odd_n", document([(list(range(99999)), 49999)]))

extreme_generator = random.Random(777)
extreme_points = sorted(extreme_generator.sample(range(1000000001), 100000))
second_generator = random.Random(778)
second_points = sorted(second_generator.sample(range(1000000001), 100000))
two_clusters = [index * 10 for index in range(50000)] + [
    1000000000 - (49999 - index) * 10 for index in range(50000)]
add("14_extreme", "combined_max", document([(extreme_points, 50000)]))
add("14_extreme", "nearly_max_k", document([(second_points, 49999)]))
add("14_extreme", "two_clusters", document([(two_clusters, 50000)]))

add("15_envelope", "no_final_newline", "1\n3 1\n0 1 5", raw=True)
add("15_envelope", "leading_zeros", "1\n3 1\n000 001 005\n")
add("15_envelope", "tabs_and_spaces", "1\n4\t2\n0  1\t2 10\n")
add("15_envelope", "crlf_two_cases", "2\r\n2 1\r\n0 4\r\n3 1\r\n0 2 9\r\n")
add("15_envelope", "blank_lines", "\n\n1\n\n3 1\n\n0\n1\n5\n\n")

memory_generator = random.Random(424242)
memory_blocks = []
for _ in range(2):
    memory_blocks.append((sorted(memory_generator.sample(range(1000000001), 100000)), 50000))
add("17_memory", "two_max_cases", document(memory_blocks))

add("18_precision", "merged_arithmetic", document([([0, 333333333, 666666666, 1000000000], 2)]))
add("18_precision", "quarter_gaps", document([([index * 250000000 for index in range(5)], 2)]))
add("18_precision", "repeat_merge", document([([0, 100, 101, 201, 202, 302], 3)]))

add("19_collision", "equal_gaps", document([([index * 9999 for index in range(99998)], 49999)]))

add("20_heuristic_trap", "large_regret", document([(from_gaps([1000, 1, 1000]), 2)]))
add("20_heuristic_trap", "double_regret", document([(from_gaps([1000, 1, 1000, 1, 1000]), 3)]))
add("20_heuristic_trap", "long_alternating", document([(from_gaps([1000, 1] * 250), 250)]))
add("20_heuristic_trap", "spike", document([(from_gaps([999999, 1, 999999]), 2)]))

expected_all = [(cls, label, text, oracle(text), seed) for cls, label, text, seed in entries]
max_input_bytes = max(len(text) for _, _, text, _, _ in expected_all)
max_output_bytes = max(len(expected) for _, _, _, expected, _ in expected_all)

suite = Suite("BACKUP", oracle, ROOT, level=2,
              max_input_bytes=max_input_bytes,
              max_output_bytes=max_output_bytes)
for cls, label, text, expected, seed in expected_all:
    suite.add(cls, label, text, seed=seed, expected=expected, raw=True)
suite.skip("16_recursion",
           "the solution is an iterative heap plus linked list with no recursive call")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
print(f"max input {max_input_bytes} bytes, max output {max_output_bytes} bytes")
