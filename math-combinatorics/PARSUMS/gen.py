#!/usr/bin/env python3
import random
import sys
from itertools import accumulate
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

N_MAX = 1000000
VALUE_MAX = 1000
SAMPLE = "3\n2 2 1\n3\n-1 1 1\n1\n-1\n0\n"


def formula(values):
    n = len(values)
    prefix = list(accumulate(values, initial=0))
    total = prefix[-1]
    if total < 0:
        return 0
    suffix = list(accumulate(reversed(prefix), min))[::-1]
    answer = 0
    prefix_min = None
    for k in range(n):
        if k > 0:
            prefix_min = prefix[k] if prefix_min is None else min(prefix_min, prefix[k])
        if prefix[k] <= suffix[k + 1] and (k == 0 or prefix[k] <= prefix_min + total):
            answer += 1
    return answer


def brute(values):
    n = len(values)
    good = 0
    for k in range(n):
        running = 0
        ok = True
        for offset in range(n):
            running += values[(k + offset) % n]
            if running < 0:
                ok = False
                break
        if ok:
            good += 1
    return good


for trial in range(300):
    generator = random.Random(9000 + trial)
    count = generator.randint(1, 7)
    probe = [generator.randint(-3, 3) for _ in range(count)]
    assert formula(probe) == brute(probe), probe


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position < len(tokens):
        count = int(tokens[position])
        position += 1
        if count == 0:
            break
        values = [int(token) for token in tokens[position:position + count]]
        position += count
        lines.append(str(formula(values)))
    return "\n".join(lines) + "\n" if lines else ""


assert oracle(SAMPLE) == "3\n2\n0\n"


def document(cases):
    text = ""
    for values in cases:
        text += f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text + "0\n"


generator = random.Random(20261214)
MAX_INPUT = document([[generator.randint(-VALUE_MAX, VALUE_MAX) for _ in range(N_MAX)]])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[1] * 1000 for _ in range(1000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("PARSUMS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[-VALUE_MAX]]),
    document([[-1]]),
    document([[0]]),
    document([[1]]),
    document([[VALUE_MAX]]),
    document([[1, -1]]),
    document([[-1, 1]]),
])
suite.add_many("03_boundary", [
    document([[-VALUE_MAX, VALUE_MAX]]),
    document([[VALUE_MAX, -VALUE_MAX]]),
    document([[-VALUE_MAX] * 100000]),
    document([[VALUE_MAX] * 100000]),
    document([[-VALUE_MAX] * 99999 + [VALUE_MAX]]),
])
suite.add_many("04_structured", [
    document([list(range(1000))]),
    document([list(range(1000, 0, -1))]),
    document([[7] * 1000]),
    document([[0] * 1000]),
    document([[index % 5 for index in range(1000)]]),
    document([[VALUE_MAX if index % 2 == 0 else -VALUE_MAX for index in range(1000)]]),
    document([[index - 500 for index in range(1000)]]),
])
suite.add_many("05_adversarial", [
    document([[VALUE_MAX] * 999 + [-VALUE_MAX] * 999]),
    document([[-VALUE_MAX] * 999 + [VALUE_MAX] * 999]),
    document([[-1] * 1000 + [1000]]),
    document([[-1, 1] * 1000]),
    document([[1, -1] * 1000]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        size = rng.randint(1, 40)
        cases.append([rng.randint(-5, 5) for _ in range(size)])
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = [[value] for value in range(-2, 3)]
    cases += [[a, b] for a in range(-2, 3) for b in range(-2, 3)]
    cases += [[a, b, c] for a in range(-2, 3) for b in range(-2, 3) for c in range(-2, 3)]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "one_million_values", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "thousand_cases", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 2  2  1 \n 0 \n",
    "3\r\n2 2 1\r\n0\r\n",
])
suite.add_many("11_state", [
    document([[1, 2], [1, 2]]),
    document([[1, 2], [2, 1]]),
    document([[-3, 5], [-3, 5], [5, -3]]),
])
suite.add("12_numeric", "largest_sum", document([[VALUE_MAX] * N_MAX]))
suite.add("13_long_run", "alternating_repeated", document([[1, -1] * (N_MAX // 2)]))
suite.add("14_extreme", "combined_maxima",
          document([[VALUE_MAX] * (N_MAX - 1) + [-VALUE_MAX]]))
suite.add("15_envelope", "no_final_newline", "3\n2 2 1\n0", raw=True)
suite.add("15_envelope", "tabs", "3\n2\t2\t1\n0\n")
suite.add("15_envelope", "leading_zeros", "2\n0002 -0001\n0\n")
suite.add("15_envelope", "trailing_spaces", "3\n2 2 1   \n0   \n")
suite.skip("16_recursion", "the algorithm is one linear scan with no recursion or nested chain")
suite.skip("17_memory", "the peak allocation is two arrays of n+1 sums, already reached by the maximum input case")
suite.add_many("18_precision", [
    document([[VALUE_MAX] * 500 + [-VALUE_MAX] * 500]),
    document([[VALUE_MAX] * 501 + [-VALUE_MAX] * 500]),
    document([[999, -VALUE_MAX] * 500 + [500]]),
])
suite.skip("19_collision", "no hashing or keyed lookup is used anywhere, only exact integer prefix sums")
suite.add_many("20_heuristic_trap", [
    document([[-10, 5, 6]]),
    document([[-5, 3, 4]]),
    document([[-10, 5, 6, -3, 4]]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
