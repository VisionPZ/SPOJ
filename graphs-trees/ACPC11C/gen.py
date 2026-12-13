#!/usr/bin/env python3
import heapq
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

SAMPLE = "2\n5 1 1 1 1 1\n7 100 15 20 42 33 15 24\n"


def formula(lengths):
    total = sum(lengths)
    prefix = 0
    best = total * 2
    for length in lengths:
        remaining = total - prefix - length
        candidate = total - length + min(prefix, remaining)
        if candidate < best:
            best = candidate
        prefix += length
    return best


def brute(lengths):
    count = len(lengths)
    full = (1 << count) - 1
    dist = {(0, 1): 0}
    heap = [(0, 0, 1)]
    while heap:
        cost, room, mask = heapq.heappop(heap)
        if cost != dist.get((room, mask)):
            continue
        if mask == full:
            return cost
        for step in (-1, 1):
            following = (room + step) % count
            edge = lengths[room] if step == 1 else lengths[following]
            state = (following, mask | (1 << following))
            candidate = cost + edge
            if candidate < dist.get(state, 1 << 60):
                dist[state] = candidate
                heapq.heappush(heap, (candidate, following, mask | (1 << following)))


for trial in range(200):
    generator = random.Random(6800 + trial)
    count = generator.randint(2, 6)
    values = [generator.randint(1, 9) for _ in range(count)]
    assert formula(values) == brute(values), values


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        count = int(tokens[position])
        position += 1
        lengths = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        lines.append(str(formula(lengths)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "4\n149\n"


def document(cases):
    text = f"{len(cases)}\n"
    for lengths in cases:
        text += f"{len(lengths)} " + " ".join(map(str, lengths)) + "\n"
    return text


MAX_INPUT = document([[10000] * 10000 for _ in range(100)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[1000000] * 1000 for _ in range(100)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ACPC11C", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1, 1]]),
    document([[1, 2]]),
    document([[1000000, 1000000]]),
    document([[2, 3], [3, 2]]),
])
suite.add_many("03_boundary", [
    document([[1, 1000000]]),
    document([[1000000] * 1000]),
    document([[1] * 100000]),
    document([[10000] * 100000]),
])
suite.add_many("04_structured", [
    document([list(range(1, 201))]),
    document([list(range(200, 0, -1))]),
    document([[7] * 300]),
    document([[1, 2] * 100]),
    document([[5] * 50 + [9] * 50]),
])
suite.add_many("05_adversarial", [
    document([[99, 100, 99, 1]]),
    document([[100, 1, 100, 100]]),
    document([[1, 1000000, 1, 1000000]]),
    document([[1000000, 1, 1, 1]]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        rooms = rng.randint(2, 30)
        budget = 10 ** rng.randint(3, 9)
        cap = max(1, min(1000000, budget // rooms))
        cases.append([rng.randint(1, cap) for _ in range(rooms)])
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=5)


def exhaustive_blocks():
    cases = []
    for rooms in range(2, 6):
        stack = [[]]
        for _ in range(rooms):
            stack = [prefix + [value] for prefix in stack for value in (1, 2, 3)]
        cases.extend(stack)
    for index in range(0, len(cases), 20):
        yield f"g{index:03d}", document(cases[index:index + 20])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_nine_digit", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 1  2  3 \n",
    "1\r\n3\r\n1 2 3\r\n",
    "\n\n2\n2 1 1\n\n2 5 5\n\n",
    "2\t\n2\t1\t1\n3 1 2\t3\n",
])
suite.add_many("11_state", [
    document([[1, 2], [1, 2]]),
    document([[1, 2], [2, 1]]),
])
suite.add_many("12_numeric", [
    document([[1000000] * 999 + [1000]]),
    document([[1] + [999001] + [1000000] * 998]),
    document([[999999, 1, 1000000]]),
])
suite.add("13_long_run", "long_case", document([[9999] * 100000]))
suite.add("14_extreme", "combined_maxima", document([
    [1000000] * 999 + [1] * 99001,
    [5000] * 100000,
]))
suite.add_many("15_envelope", [
    ("no_final_newline", "1\n3\n1 2 3", ""),
    ("tabs", "1\n3\n1\t2\t3\n", ""),
    ("leading_zeros", "1\n3\n0001 002 3\n", ""),
    ("crlf_cases", "2\r\n2 3 4\r\n2 5 5\r\n", ""),
])
suite.skip("16_recursion", "the solution is a flat linear scan over the cycle with no recursion")
suite.add("17_memory", "largest_allocation", document([[2] * 100000]))
suite.skip("18_precision", "all arithmetic is exact integer arithmetic within the 64-bit range")
suite.skip("19_collision", "no hashing or keyed lookup is used anywhere in the solution")
suite.add("20_heuristic_trap", "skip_not_maximum", document([[50, 100, 50, 1]]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
