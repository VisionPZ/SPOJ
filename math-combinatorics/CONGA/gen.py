#!/usr/bin/env python3
import itertools
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

LIMIT = 10 ** 9
MAX_N = 10 ** 6

SAMPLE = (
    "4\n2 4 5 8\n"
    "1\n10\n"
    "4\n20 24 25 26\n"
    "2\n1 2\n"
    "2\n1 1000000000\n"
    "0\n"
)


def formula(values):
    shifted = [value - index for index, value in enumerate(values)]
    median = sorted(shifted)[len(shifted) // 2]
    return sum(abs(value - median) for value in shifted)


def brute(values):
    start = tuple(values)
    seen = {start}
    pending = deque([(start, 0)])
    while pending:
        state, seconds = pending.popleft()
        if state[-1] - state[0] + 1 == len(state):
            return seconds
        occupied = set(state)
        for index, spot in enumerate(state):
            for step in (-1, 1):
                target = spot + step
                if target >= 1 and target not in occupied:
                    following = list(state)
                    following[index] = target
                    following = tuple(sorted(following))
                    if following not in seen:
                        seen.add(following)
                        pending.append((following, seconds + 1))
    return None


for count in range(1, 5):
    for values in itertools.combinations(range(1, 8), count):
        assert formula(list(values)) == brute(list(values)), values


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position < len(tokens):
        count = int(tokens[position])
        position += 1
        if count == 0:
            break
        values = [int(tokens[position + offset]) for offset in range(count)]
        position += count
        lines.append(str(formula(values)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "3\n0\n3\n0\n999999998\n"


def document(cases):
    text = ""
    for values in cases:
        text += f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text + "0\n"


def dense(start, count):
    return list(range(start, start + count))


def spread(rng, count, limit=LIMIT):
    extra = limit - count
    cuts = sorted(rng.randrange(extra + 1) for _ in range(count - 1))
    return [1 + index + cut for index, cut in enumerate(cuts)] + [limit]


generator = random.Random(20261210)
MAX_INPUT = document([spread(generator, MAX_N), spread(generator, MAX_N)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[1, LIMIT] for _ in range(20000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("CONGA", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[1]]),
    document([[2]]),
    document([[1, 2]]),
    document([[1, LIMIT]]),
    document([[5, 6, 7]]),
])
suite.add_many("03_boundary", [
    document([dense(LIMIT - MAX_N + 1, MAX_N)]),
    document([[1], [LIMIT], [LIMIT - 1, LIMIT]]),
    document([[1, 2, LIMIT - 1, LIMIT]]),
])
suite.add_many("04_structured", [
    document([[1 + 3 * index for index in range(1000)]]),
    document([dense(1, 500) + dense(LIMIT - 499, 500)]),
    document([[500000000 + 2 * index for index in range(1000)]]),
    document([[1 + index * index for index in range(1000)]]),
])
suite.add_many("05_adversarial", [
    document([dense(1, 999) + [LIMIT]]),
    document([dense(1, 1000) + dense(LIMIT - 999, 1000)]),
    document([[1, 2, 3, LIMIT]]),
    document([dense(LIMIT - 999, 1000)]),
])

suite.random_cases(lambda rng, count: document(
    [sorted(rng.sample(range(1, LIMIT + 1), rng.randint(1, 50))) for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for count in range(1, 5):
        cases += [list(values) for values in itertools.combinations(range(1, 7), count)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "two_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "many_extreme_pairs", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4 \n 2 4 5 8 \n 0 \n",
    "4\r\n2 4 5 8\r\n0\r\n",
    "\n\n4\n\n2\t4\t5\t8\n\n0\n\n",
])
suite.add_many("11_state", [
    document([[1, 2], [1, 2]]),
    document([[1, 2], [2, 3]]),
    document([[5], [5], [5]]),
])
suite.add("12_numeric", "wide_sum", document([spread(random.Random(777), 200000)]))
suite.add("13_long_run", "dense_run", document([dense(1, MAX_N)]))
suite.add("14_extreme", "span_max", document([spread(random.Random(424242), MAX_N)]))
suite.add("15_envelope", "no_final_newline", "1\n5\n0", raw=True)
suite.add("15_envelope", "tabs_and_spaces", "1\t\n5 \t\n0 \n")
suite.add("15_envelope", "leading_zeros", "01\n005\n0\n")
suite.add("20_heuristic_trap", "mean_is_not_median", document([[1, 2, 3, 1000]]))
suite.skip("16_recursion", "the solution is a flat loop with no recursive calls")
suite.skip("17_memory", "the whole state is one 4 MB vector against a 1536 MB limit")
suite.skip("18_precision", "the answer is an exact integer sum with no division or rounding")
suite.skip("19_collision", "no hashing or unordered container appears in the solution")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
