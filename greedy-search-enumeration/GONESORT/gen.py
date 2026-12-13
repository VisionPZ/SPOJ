#!/usr/bin/env python3
import itertools
import random
import sys
from bisect import bisect_right
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "3\n7\n2 3 1 7 4 5 6\n5\n1 2 3 4 5\n6\n6 5 4 3 2 1\n"
MAX_SIZE = 300000
MAX_VALUE = 10000000


def solve(values):
    count = len(values)
    if count <= 1:
        return 0
    ordered = sorted(set(values))
    distinct = len(ordered)
    index = {value: position for position, value in enumerate(ordered)}
    occurrences = [[] for _ in range(distinct)]
    for position, value in enumerate(values):
        occurrences[index[value]].append(position)
    sizes = [len(entry) for entry in occurrences]
    first = [entry[0] for entry in occurrences]
    last = [entry[-1] for entry in occurrences]
    prefix = [0] * (distinct + 1)
    for v in range(distinct):
        prefix[v + 1] = prefix[v] + sizes[v]
    if distinct == count:
        best = 1
        run = 1
        for v in range(1, distinct):
            run = run + 1 if occurrences[v - 1][0] < occurrences[v][0] else 1
            best = max(best, run)
        return count - best
    chain = [False] * distinct
    for v in range(1, distinct):
        chain[v] = first[v] > last[v - 1]
    reach = [0] * distinct
    reach[distinct - 1] = distinct - 1 if chain[distinct - 1] else distinct - 2
    for v in range(distinct - 2, 0, -1):
        reach[v] = reach[v + 1] if chain[v] else v - 1
    best = 0
    for start in range(distinct):
        for taken in range(1, sizes[start] + 1):
            end = occurrences[start][taken - 1]
            best = max(best, taken)
            if start + 1 >= distinct:
                continue
            following = occurrences[start + 1]
            if first[start + 1] > end:
                stop = reach[start + 2] if start + 2 < distinct else start + 1
                stop = max(stop, start + 1)
                total = taken + prefix[stop + 1] - prefix[start + 1]
                if stop + 1 < distinct:
                    tail = occurrences[stop + 1]
                    total += sizes[stop + 1] - bisect_right(tail, last[stop])
                best = max(best, total)
            else:
                extra = sizes[start + 1] - bisect_right(following, end)
                best = max(best, taken + extra)
    return count - best


def brute(values):
    total = len(values)
    target = tuple(sorted(values))
    start = tuple(values)
    if start == target:
        return 0
    seen = {start}
    pending = deque([(start, 0)])
    while pending:
        state, distance = pending.popleft()
        for position in range(total):
            rest = state[:position] + state[position + 1:]
            book = state[position]
            for following in (rest + (book,), (book,) + rest):
                if following == target:
                    return distance + 1
                if following not in seen:
                    seen.add(following)
                    pending.append((following, distance + 1))
    return -1


for trial in range(300):
    generator = random.Random(3100 + trial)
    size = generator.randint(1, 5)
    values = [generator.randint(0, 2) for _ in range(size)]
    assert solve(values) == brute(values), values

assert solve([2, 3, 1, 7, 4, 5, 6]) == 2
assert solve([1, 2, 3, 4, 5]) == 0
assert solve([6, 5, 4, 3, 2, 1]) == 5


def document(cases):
    text = f"{len(cases)}\n"
    for values in cases:
        text += f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        count = int(tokens[position])
        position += 1
        values = [int(token) for token in tokens[position:position + count]]
        position += count
        lines.append(str(solve(values)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "2\n0\n5\n"

MAX_INPUT = document([[random.Random(4242 + case).randint(0, MAX_VALUE)
                       for _ in range(20000)] for case in range(100)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([list(range(20000, 0, -1)) for _ in range(100)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("GONESORT", oracle, ROOT, level=2,
              max_input_bytes=max(len(MAX_INPUT.encode("ascii")),
                                  len(MAX_OUTPUT.encode("ascii"))),
              max_output_bytes=max(len(MAX_INPUT_EXPECTED.encode("ascii")),
                                   len(MAX_OUTPUT_EXPECTED.encode("ascii"))))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[0]]),
    document([[MAX_VALUE]]),
    document([[0, 0]]),
    document([[0, MAX_VALUE]]),
    document([[MAX_VALUE, 0]]),
    document([[1, 1, 1]]),
])
suite.add_many("03_boundary", [
    document([list(range(MAX_SIZE))]),
    document([list(range(MAX_SIZE, 0, -1))]),
    document([[MAX_VALUE] * MAX_SIZE]),
    document([[0] * MAX_SIZE]),
    document([[MAX_VALUE, 0] * (MAX_SIZE // 2)]),
])
suite.add_many("04_structured", [
    document([list(range(1000))]),
    document([list(range(1000, 0, -1))]),
    document([[index % 3 for index in range(1000)]]),
    document([[index % 2 for index in range(999)]]),
    document([list(range(500, 1000)) + list(range(500))]),
    document([[7] * 999 + [3]]),
])
suite.add_many("05_adversarial", [
    document([[value // 2 for value in range(1000)]]),
    document([[2 * (index // 2) + (index % 2) * 1000 for index in range(1000)]]),
    document([list(range(999, -1, -1)) + list(range(1000, 2000))]),
    document([[index % 100 for index in range(10000)]]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        size = rng.randint(1, 400)
        spread = rng.choice([1, 2, 5, 100, MAX_VALUE])
        cases.append([rng.randint(0, spread) for _ in range(size)])
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    for values in itertools.product(range(3), repeat=3):
        if list(values) == [1, 1, 1]:
            continue
        yield f"n3_{''.join(map(str, values))}", document([list(values)])
    for values in itertools.permutations(range(4)):
        yield f"p4_{''.join(map(str, values))}", document([list(values)])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_random_shelves", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_reversed_shelves", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 7 \n 2  3  1  7  4  5  6 \n 5 \n 1 2 3 4 5 \n 6 \n 6 5 4 3 2 1 \n",
    "3\r\n7\r\n2 3 1 7 4 5 6\r\n5\r\n1 2 3 4 5\r\n6\r\n6 5 4 3 2 1\r\n",
    "3\n7\n2\t3\t1\t7\t4\t5\t6\n5\n1\t2\t3\t4\t5\n6\n6\t5\t4\t3\t2\t1\n",
    "1\n\n3\n\n1 1 1\n",
])
suite.add_many("11_state", [
    document([[3, 1, 2], [3, 1, 2]]),
    document([[3, 1, 2], [2, 1, 3]]),
    document([[5, 4, 3, 2, 1], [1, 2, 3, 4, 5], [5, 4, 3, 2, 1]]),
    document([[1, 2, 1, 2], [2, 1, 2, 1]]),
])
suite.add_many("12_numeric", [
    document([[MAX_VALUE] * 1000 + [0] * 1000]),
    document([[0] * 1000 + [MAX_VALUE] * 1000]),
    document([[MAX_VALUE, MAX_VALUE - 1, 0, 1] * 250]),
    document([[index * 10000 for index in range(1000)]]),
])
suite.add("13_long_run", "ascending_tail", document(
    [random.Random(99).sample(range(MAX_SIZE), 150000) + list(range(150000, MAX_SIZE))]))
suite.add("13_long_run", "rotation", document(
    [list(range(1000, MAX_SIZE)) + list(range(1000))]))
suite.add("14_extreme", "combined_maxima", document(
    [[MAX_VALUE - index % 2 for index in range(MAX_SIZE)]]
    + [[random.Random(5 + case).randint(0, MAX_VALUE) for _ in range(1000)]
       for case in range(99)]))
for label, text in [("no_final_newline", "1\n3\n3 2 1"),
                    ("tabs", "1\n3\t3\t2\t1\n"),
                    ("crlf", "1\r\n3\r\n3 2 1\r\n"),
                    ("trailing_spaces", "1 \n3 \n3 2 1 \n"),
                    ("leading_zeros", "2\n3\n0003 0002 0001\n2\n0000 0010\n")]:
    suite.add("15_envelope", label, text, raw=True)
suite.skip("16_recursion", "The scan over value groups is iterative; the statement has no recursive structure.")
suite.skip("17_memory", "A linear array of positions is the whole state; no deeper allocation exists.")
suite.skip("18_precision", "All arithmetic is exact integer counting; the statement has no fractions.")
suite.skip("19_collision", "Values are ranked by sorting, with no hash container or key clustering.")
suite.skip("20_heuristic_trap", "Greedy block extension is matched against exhaustive search for small arrays.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
