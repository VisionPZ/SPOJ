#!/usr/bin/env python3
import random
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "CF36D"
MAX_VALUE = 10 ** 9
MAX_CASES = 20202
MAX_INPUT_BYTES = 666672
MAX_OUTPUT_BYTES = 2 * MAX_CASES
DP_MAX_JUMP = 12
DP_MAX_COORD = 60

SAMPLE = (
    "10\n"
    "1 1 1\n"
    "1 2 1\n"
    "2 1 2\n"
    "2 2 2\n"
    "1 3 2\n"
    "2 3 2\n"
    "3 1 3\n"
    "3 2 3\n"
    "3 3 3\n"
    "4 3 3\n"
)
SAMPLE_ANSWER = "-\n+\n+\n-\n+\n+\n-\n+\n-\n-\n"


@lru_cache(maxsize=None)
def dp_losing(jump, down, right):
    if down == 0 and right == 0:
        return True
    if down > 0 and dp_losing(jump, down - 1, right):
        return False
    if right > 0 and dp_losing(jump, down, right - 1):
        return False
    if down >= jump and right >= jump and dp_losing(jump, down - jump, right - jump):
        return False
    return True


def parity_losing(down, right):
    return (down + right) % 2 == 0


def closed_losing(jump, down, right):
    if jump == 1:
        return down % 2 == 0 and right % 2 == 0
    shorter = min(down, right)
    gap = abs(down - right)
    if shorter % (jump + 1) == jump:
        return False
    block_index = shorter // (jump + 1)
    return gap % 2 == block_index % 2


def oracle_losing(jump, rows, cols):
    down = rows - 1
    right = cols - 1
    if min(down, right) < jump:
        return parity_losing(down, right)
    if jump <= DP_MAX_JUMP and max(down, right) <= DP_MAX_COORD:
        return dp_losing(jump, down, right)
    return closed_losing(jump, down, right)


def oracle(text):
    tokens = text.split()
    cursor = 0
    count = int(tokens[cursor])
    cursor += 1
    lines = []
    for _ in range(count):
        jump = int(tokens[cursor])
        rows = int(tokens[cursor + 1])
        cols = int(tokens[cursor + 2])
        cursor += 3
        lines.append("-" if oracle_losing(jump, rows, cols) else "+")
    return "\n".join(lines) + "\n"


def block(pairs):
    return str(len(pairs)) + "\n" + "".join(
        f"{jump} {rows} {cols}\n" for jump, rows, cols in pairs)


def full_block(make_pair):
    return block([make_pair(index) for index in range(MAX_CASES)])


def random_block(rng, per_seed):
    pairs = []
    for _ in range(per_seed):
        mode = rng.randrange(4)
        if mode == 0:
            pairs.append((rng.randint(1, 10), rng.randint(1, 60), rng.randint(1, 60)))
        elif mode == 1:
            pairs.append((rng.randint(1, MAX_VALUE), rng.randint(1, MAX_VALUE),
                          rng.randint(1, MAX_VALUE)))
        elif mode == 2:
            jump = rng.randint(1, MAX_VALUE)
            pairs.append((jump, rng.randint(1, max(1, jump)), rng.randint(1, max(1, jump))))
        else:
            pairs.append((rng.randint(1, 5), rng.randint(1, MAX_VALUE), rng.randint(1, MAX_VALUE)))
    return block(pairs)


def exhaustive_blocks():
    pairs = [(jump, rows, cols)
             for jump in range(1, 5)
             for rows in range(1, 9)
             for cols in range(1, 9)]
    for start in range(0, len(pairs), 64):
        yield f"c{start:03d}", block(pairs[start:start + 64])


assert oracle(SAMPLE) == SAMPLE_ANSWER
assert oracle("1\n1 1 1\n") == "-\n"
assert oracle("1\n2 3 3\n") == "+\n"
for probe_jump in range(1, 7):
    for probe_down in range(0, 21):
        for probe_right in range(0, 21):
            assert dp_losing(probe_jump, probe_down, probe_right) == \
                closed_losing(probe_jump, probe_down, probe_right), \
                (probe_jump, probe_down, probe_right)

suite = Suite(CODE, oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)

suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    "1\n1 1 1\n",
    "1\n1000000000 1 1\n",
    "2\n1 1 1000000000\n1 1000000000 1\n",
    "3\n1 2 2\n2 1 1\n3 1 1\n",
])

suite.add_many("03_boundary", [
    block([(1, MAX_VALUE, MAX_VALUE)]),
    block([(MAX_VALUE, MAX_VALUE, MAX_VALUE)]),
    block([(MAX_VALUE, 1, MAX_VALUE)]),
    block([(MAX_VALUE - 1, MAX_VALUE, MAX_VALUE)]),
    block([(2, MAX_VALUE, MAX_VALUE)]),
    block([(1, 1, 2)]),
])

suite.add_many("04_structured", [
    block([(index + 1, index + 1, index + 1) for index in range(50)]),
    block([(50 - index, 50 - index, 50 - index) for index in range(50)]),
    block([(3, 7, 7)] * 40),
    block([(1 if index % 2 == 0 else 2, 10, 10) for index in range(40)]),
    block([(index % 5 + 1, index % 13 + 1, index % 17 + 1) for index in range(60)]),
])

suite.add_many("05_adversarial", [
    block([(2, 5, 6)]),
    block([(2, 4, 4)]),
    block([(5, 6, 6)]),
    block([(5, 6, 7)]),
    block([(5, 11, 11)]),
    block([(2, MAX_VALUE, MAX_VALUE)] * 5000),
    block([(MAX_VALUE, MAX_VALUE, MAX_VALUE)] * 5000),
    block([(3, MAX_VALUE, MAX_VALUE - 1)] * 3000),
])

suite.random_cases(random_block, seeds=32, per_seed=200)

suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "all_max",
          full_block(lambda index: (MAX_VALUE, MAX_VALUE, MAX_VALUE)))
suite.add("09_max_output", "full_rows",
          full_block(lambda index: (MAX_VALUE, MAX_VALUE - 1, MAX_VALUE)))

suite.add_many("10_format", [
    " 2 \n 1 1 1 \n 2 3 3 \n",
    "2\r\n1 1 1\r\n2 3 3\r\n",
    "\n\n1\n\n1 1 1\n\n",
    "1\n\t1\t2\t3\t\n",
    "2\n1 2 3\n1 2 3\n",
])

suite.add_many("11_state", [
    block([(5, 7, 9)] * 500),
    block([(5, 7, 9), (5, 7, 9), (9, 11, 13), (9, 11, 13)] * 250),
    block([(index % 97 + 1, index % 89 + 1, index % 83 + 1) for index in range(500)]),
])

suite.add_many("12_numeric", [
    block([(1, MAX_VALUE, MAX_VALUE), (MAX_VALUE, MAX_VALUE, MAX_VALUE), (MAX_VALUE, 1, 1)]),
    block([(2, MAX_VALUE, MAX_VALUE - 1), (MAX_VALUE - 1, MAX_VALUE, MAX_VALUE)]),
    block([(1, 1, MAX_VALUE), (1, MAX_VALUE, 1), (MAX_VALUE - 2, MAX_VALUE, MAX_VALUE)]),
])

suite.add("13_long_run", "mixed_max",
          full_block(lambda index: (index % 1000 + 1, MAX_VALUE - (index % 7),
                                    MAX_VALUE - (index % 11))))

suite.add("14_extreme", "combined_maxima",
          full_block(lambda index: (MAX_VALUE, MAX_VALUE, MAX_VALUE - (index % 3))))

suite.add("15_envelope", "no_newline", "1\n1 1 1", raw=True)
suite.add("15_envelope", "leading_zeros", "1\n0000000002 0000000003 0000000003\n", raw=True)
suite.add("15_envelope", "tabs", "2\n1\t2\t2\n3\t4\t5\n", raw=True)
suite.add("15_envelope", "crlf", "2\r\n2 3 3\r\n4 5 6\r\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "1\n2 3 3   \n", raw=True)
suite.add("15_envelope", "blank_separators", "\n\n2\n\n1 1 1\n\n2 2 2\n", raw=True)
suite.add("15_envelope", "huge_token", "1\n" + "0" * 3000 + "1 1 1\n", raw=True)

suite.add("17_memory", "max_buffer",
          full_block(lambda index: (MAX_VALUE - (index % 1000), MAX_VALUE - (index % 37),
                                    MAX_VALUE - (index % 53))))

suite.add("20_heuristic_trap", "diagonal_trap", "1\n2 5 5\n")

suite.skip("16_recursion",
           "the statement asks only for a board game winner and the solution evaluates it with a closed-form rule in a loop, so no recursive depth can occur")
suite.skip("18_precision",
           "all values are integers up to 10^9 and the arithmetic is exact parity and integer division; the statement has no floating point")
suite.skip("19_collision",
           "the program uses no hash container; it reads integers into one flat buffer and indexes it by position")

report = suite.write()
print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")
