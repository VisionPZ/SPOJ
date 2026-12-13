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

SAMPLE = "3\n3 2 1\n4\n8 1 2 4\n5\n1 8 9 7 6\n6\n8 4 5 3 2 7\n0\n"
MAX_SIZE = 999
MAX_CASES = 128


def cycle_cost(values):
    order = sorted(values)
    rank = {value: index for index, value in enumerate(order)}
    seen = [False] * len(values)
    total = 0
    global_minimum = order[0]
    for start in range(len(values)):
        if seen[start]:
            continue
        current = start
        length = 0
        cycle_sum = 0
        smallest = values[start]
        while not seen[current]:
            seen[current] = True
            length += 1
            cycle_sum += values[current]
            smallest = min(smallest, values[current])
            current = rank[values[current]]
        if length > 1:
            local = cycle_sum + (length - 2) * smallest
            borrowed = cycle_sum + smallest + (length + 1) * global_minimum
            total += min(local, borrowed)
    return total


def brute(values):
    start = tuple(values)
    target = tuple(sorted(values))
    distance = {start: 0}
    queue = [(0, start)]
    while queue:
        cost, state = heapq.heappop(queue)
        if cost != distance[state]:
            continue
        if state == target:
            return cost
        for first in range(len(state)):
            for second in range(first + 1, len(state)):
                following = list(state)
                following[first], following[second] = following[second], following[first]
                candidate = cost + state[first] + state[second]
                key = tuple(following)
                if candidate < distance.get(key, 1 << 60):
                    distance[key] = candidate
                    heapq.heappush(queue, (candidate, key))
    return distance[target]


for trial in range(40):
    generator = random.Random(4100 + trial)
    size = generator.randint(2, 5)
    values = generator.sample(range(1, 20), size)
    arrangements = list(itertools.permutations(values))
    if len(arrangements) > 30:
        arrangements = generator.sample(arrangements, 30)
    for arrangement in arrangements:
        assert cycle_cost(list(arrangement)) == brute(list(arrangement)), arrangement


def oracle(text):
    tokens = text.split()
    position = 0
    case_number = 0
    lines = []
    while position < len(tokens):
        count = int(tokens[position])
        position += 1
        if count == 0:
            break
        values = [int(token) for token in tokens[position:position + count]]
        position += count
        case_number += 1
        lines.append(f"Case {case_number}: {cycle_cost(values)}")
    return "".join(line + "\n\n" for line in lines)


assert oracle(SAMPLE) == ("Case 1: 4\n\nCase 2: 17\n\n"
                          "Case 3: 41\n\nCase 4: 34\n\n")


def document(cases):
    text = ""
    for values in cases:
        text += f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text + "0\n"


def big_cycle(minimum):
    tail = list(range(minimum, 1000))
    return [1] + [tail[-1]] + tail[:-1]


WORST = max((big_cycle(minimum) for minimum in range(2, 999)), key=cycle_cost)

generator = random.Random(20261213)
MAX_INPUT = document([generator.sample(range(1, 1000), MAX_SIZE)
                      for _ in range(MAX_CASES)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([WORST] * MAX_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("SSORT", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[2, 1]]),
    document([[1, 2]]),
    document([[1, 3, 2]]),
    document([[2, 1, 3]]),
    document([[1, 2, 4, 3]]),
])
suite.add_many("03_boundary", [
    document([list(range(1, 1000))]),
    document([list(range(999, 0, -1))]),
    document([[1, 999]]),
    document([[999, 998]]),
    document([[1, 2, 3, 4, 5, 6, 7, 8, 9]]),
])
suite.add_many("04_structured", [
    document([list(range(1, 1000)), list(range(999, 0, -1))]),
    document([list(range(500, 1000)) + list(range(1, 500))]),
    document([[2, 1, 4, 3, 6, 5, 8, 7, 10, 9]]),
    document([[1, 999, 2, 998, 3, 997, 4, 996, 5, 995]]),
    document([[6, 5, 4, 3, 2, 1], [1, 2, 3, 4, 5, 6]]),
])
suite.add_many("05_adversarial", [
    document([[2] + list(range(3, 1000)) + [1]]),
    document([[999] + list(range(1, 999))]),
    document([[500] + list(range(1, 500)) + list(range(501, 1000))]),
    document([[9, 8, 7, 6, 5, 4, 3, 2, 1], [1, 2, 3, 4, 5, 6, 7, 8, 9]]),
])

suite.random_cases(lambda rng, count: document([
    rng.sample(range(1, 1000), rng.randint(2, MAX_SIZE)) for _ in range(count)
]), seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [list(permutation) for permutation in itertools.permutations([1, 2, 3])]
    cases += [list(permutation) for permutation in itertools.permutations([1, 2, 3, 4])]
    cases += [list(permutation) for permutation in itertools.permutations([1, 5, 9])]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "many_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "worst_repeated", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 5 \r\n 1  8  9  7  6 \r\n 0 \r\n",
    "3\t3\t2\t1\n0\n",
    "002\n002 001\n000\n",
])
suite.add_many("11_state", [
    document([[3, 2, 1], [3, 2, 1]]),
    document([[3, 2, 1], [1, 2, 3]]),
    document([[5, 4, 3, 2, 1], [5, 4, 3, 2, 1], [5, 4, 3, 2, 1]]),
])
suite.add_many("12_numeric", [
    document([[999, 1]]),
    document([list(range(980, 1000))]),
    document([[500, 999, 998, 997, 996, 995, 994, 993, 992, 991]]),
])
suite.add("13_long_run", "reverse_repeated", document([list(range(999, 0, -1))] * 64))
suite.add_many("14_extreme", [
    document([[1, 999] + list(range(2, 999))]),
    document([list(range(2, 1000)) + [1], [1] + list(range(999, 1, -1))]),
])
suite.add("15_envelope", "no_terminator", "4\n8 1 2 4\n", raw=True)
suite.add("15_envelope", "no_final_newline", "3\n3 2 1\n0", raw=True)
suite.add("15_envelope", "crlf", "4\r\n8 1 2 4\r\n0\r\n")
suite.skip("16_recursion", "the cycle walk is an explicit loop, so there is no recursion to bound")
suite.skip("17_memory", "n is at most 999, so the working vectors stay a few kilobytes")
suite.skip("18_precision", "the cost stays below 10^7, far inside exact 64-bit integer arithmetic")
suite.skip("19_collision", "values are ranked through a sorted array, with no hashing anywhere")
suite.add("20_heuristic_trap", "borrow_global_minimum",
          document([[1, 2, 999] + list(range(350, 999))]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
