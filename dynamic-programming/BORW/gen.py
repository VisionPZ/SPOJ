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

SAMPLE = ("8\n1 4 2 3 3 2 4 1\n"
          "12\n7 8 1 2 4 6 3 5 2 1 8 7\n"
          "-1\n")

NEGATIVE = -10 ** 9


def solve(values):
    n = len(values)
    a = [0] + list(values)
    table = [[NEGATIVE] * (n + 1) for _ in range(n + 1)]
    table[0][0] = 0
    for last in range(1, n + 1):
        for white in range(last):
            best = NEGATIVE
            for black in range(last):
                if black != 0 and a[black] >= a[last]:
                    continue
                if table[black][white] > best:
                    best = table[black][white]
            if best != NEGATIVE:
                table[last][white] = best + 1
        for black in range(last):
            best = NEGATIVE
            for white in range(last):
                if white != 0 and a[white] <= a[last]:
                    continue
                if table[black][white] > best:
                    best = table[black][white]
            if best != NEGATIVE:
                table[black][last] = best + 1
    painted = 0
    for row in table:
        for value in row:
            if value > painted:
                painted = value
    return n - painted


def brute(values):
    n = len(values)

    def search(position, black, white, painted):
        if position == n:
            return painted
        best = search(position + 1, black, white, painted)
        x = values[position]
        if black is None or x > black:
            best = max(best, search(position + 1, x, white, painted + 1))
        if white is None or x < white:
            best = max(best, search(position + 1, black, x, painted + 1))
        return best

    return n - search(0, None, None, 0)


for trial in range(300):
    generator = random.Random(9100 + trial)
    length = generator.randint(1, 8)
    values = [generator.randint(1, 6) for _ in range(length)]
    assert solve(values) == brute(values), values


def oracle(text):
    tokens = text.split()
    answers = []
    position = 0
    while position < len(tokens):
        n = int(tokens[position])
        position += 1
        if n == -1:
            break
        values = [int(tokens[position + offset]) for offset in range(n)]
        position += n
        answers.append(str(solve(values)))
    return "\n".join(answers) + "\n"


assert oracle(SAMPLE) == "0\n2\n"


def document(cases):
    text = ""
    for values in cases:
        text += f"{len(values)}\n" + " ".join(map(str, values)) + "\n"
    return text + "-1\n"


generator = random.Random(20261212)
MAX_CASES = [
    [generator.randint(1, 1000000) for _ in range(200)],
    list(range(1, 201)),
    list(range(200, 0, -1)),
    [1000000] * 200,
    [1 if index % 2 else 1000000 for index in range(200)],
    [index % 17 + 1 for index in range(200)],
    [generator.choice([1, 500000, 1000000]) for _ in range(200)],
    sorted(generator.randint(1, 1000000) for _ in range(200)),
    sorted((generator.randint(1, 1000000) for _ in range(200)), reverse=True),
    [((index * 37) % 200) + 1 for index in range(200)],
    [1000000 - index for index in range(200)],
    [index + 1 if index < 100 else 200 - index for index in range(200)],
    [generator.randint(1, 3) for _ in range(200)],
    [1] * 199 + [1000000],
    [1000000] * 199 + [1],
    [index // 2 + 1 for index in range(200)],
]
MAX_CASES = MAX_CASES * 2
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT = document([[777] * 200 for _ in range(32)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("BORW", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[5]]),
    document([[1, 2]]),
    document([[2, 1]]),
    document([[1, 1, 1]]),
    document([[1, 2, 3, 4]]),
    document([[4, 3, 2, 1]]),
])
suite.add_many("03_boundary", [
    document([list(range(1, 201))]),
    document([list(range(200, 0, -1))]),
    document([[1000000] * 200]),
    document([[1] * 200]),
    document([[1, 1000000] * 100]),
    document([[1000000, 1] * 100]),
])
suite.add_many("04_structured", [
    document([[value // 2 + 1 for value in range(200)]]),
    document([[200 - value // 2 for value in range(200)]]),
    document([[index % 4 + 1 for index in range(200)]]),
    document([[abs(index - 100) + 1 for index in range(200)]]),
    document([[1, 2, 3, 4, 3, 2, 1, 2, 3, 4] * 20]),
    document([[1000000 if index < 100 else 1 for index in range(200)]]),
])
suite.add_many("05_adversarial", [
    document([[3, 5, 4, 1, 2]]),
    document([[2, 4, 1, 3, 5, 2, 4]]),
    document([[5, 1, 4, 2, 3]]),
    document([[1, 4, 2, 3, 3, 2, 4, 1]]),
])

suite.random_cases(lambda rng, count: document(
    [[rng.randint(1, 1000000) for _ in range(rng.randint(1, 40))] for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for length in range(1, 6):
        for values in itertools.product(range(1, 4), repeat=length):
            cases.append(list(values))
    for start in range(0, len(cases), 15):
        yield f"g{start:03d}", document(cases[start:start + 15])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "sixty_four_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "maximal_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 8 \n 1 4 2 3 3 2 4 1 \n 12 \n 7 8 1 2 4 6 3 5 2 1 8 7 \n -1 \n",
    "8\r\n1 4 2 3 3 2 4 1\r\n12\r\n7 8 1 2 4 6 3 5 2 1 8 7\r\n-1\r\n",
    "8\n1\t4\t2\t3\t3\t2\t4\t1\n12\n7\t8\t1\t2\t4\t6\t3\t5\t2\t1\t8\t7\n-1\n",
])
suite.add_many("11_state", [
    document([[1, 2, 3], [1, 2, 3]]),
    document([[3, 2, 1], [1, 2, 3]]),
    document([[5, 5, 5], [5, 5, 5], [5, 5, 5]]),
])
suite.add_many("12_numeric", [
    document([[1000000, 999999, 1, 1000000, 1, 999999]]),
    document([list(range(999801, 1000001))]),
])
suite.add("13_long_run", "repeat_max_cases", document(MAX_CASES * 2))
suite.add("14_extreme", "combined_maxima",
          document([[1000000 if index % 2 else 1 for index in range(200)] for _ in range(32)]))
suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs", "8\t1 4 2 3 3 2 4 1\n12\t7 8 1 2 4 6 3 5 2 1 8 7\n-1\n")
suite.add("15_envelope", "blank_lines", "\n1\n\n5\n\n-1\n\n")
suite.add("20_heuristic_trap", "greedy_paint_fails", document([[1, 2, 1, 2], [1, 3, 1, 2]]))
suite.skip("16_recursion", "the dynamic program fills a table iteratively with no recursion")
suite.skip("17_memory", "the table is at most 201 by 201 integers, well under the memory limit")
suite.skip("18_precision", "values are compared by exact integer order with no arithmetic")
suite.skip("19_collision", "values are compared directly, with no hashing anywhere")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
