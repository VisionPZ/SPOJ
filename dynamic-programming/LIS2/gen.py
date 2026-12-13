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

MAX_COORD = 10 ** 9
MAX_N = 100000
SAMPLE = "8\n1 3\n3 2\n1 1\n4 5\n6 3\n9 9\n8 7\n7 6\n"


def longest_increasing(pairs):
    count = len(pairs)
    dp = [1] * count
    best = 0
    for i in range(count):
        xi, yi = pairs[i]
        for j in range(i):
            if pairs[j][0] < xi and pairs[j][1] < yi and dp[j] + 1 > dp[i]:
                dp[i] = dp[j] + 1
        if dp[i] > best:
            best = dp[i]
    return best


def oracle(text):
    tokens = text.split()
    position = 0
    answers = []
    while position < len(tokens):
        count = int(tokens[position])
        position += 1
        pairs = []
        for _ in range(count):
            pairs.append((int(tokens[position]), int(tokens[position + 1])))
            position += 2
        answers.append(str(longest_increasing(pairs)))
    return "\n".join(answers) + ("\n" if answers else "")


def brute(pairs):
    count = len(pairs)
    best = 0
    for mask in range(1, 1 << count):
        members = [pairs[index] for index in range(count) if mask >> index & 1]
        if all(members[a][0] < members[b][0] and members[a][1] < members[b][1]
               for a in range(len(members)) for b in range(a + 1, len(members))):
            best = max(best, len(members))
    return best


def document(cases):
    text = ""
    for pairs in cases:
        text += f"{len(pairs)}\n" + "".join(f"{x} {y}\n" for x, y in pairs)
    return text


def chain(count, offset=0):
    return [(offset + index, offset + index) for index in range(count)]


def anti_chain(count):
    return [(index, count - index) for index in range(count)]


def equal_points(count, value=(0, 0)):
    return [value] * count


def blocks(block_count, block_size):
    pairs = []
    for block in range(block_count):
        for step in range(block_size):
            pairs.append((block * block_size + step, block * block_size + block_size - 1 - step))
    return pairs


assert oracle(SAMPLE) == "3\n"
assert longest_increasing([(0, 0), (1, 1)]) == 2
assert longest_increasing([(1, 1), (0, 0)]) == 1
assert longest_increasing(chain(5)) == 5
assert longest_increasing(anti_chain(5)) == 1
assert longest_increasing(blocks(3, 4)) == 3
assert longest_increasing(equal_points(6)) == 1

for trial in range(60):
    generator = random.Random(9100 + trial)
    sample_pairs = [(generator.randint(-3, 3), generator.randint(-3, 3))
                    for _ in range(generator.randint(1, 8))]
    assert longest_increasing(sample_pairs) == brute(sample_pairs), sample_pairs

MAX_INPUT = document([chain(MAX_N, -MAX_COORD)])
MAX_INPUT_EXPECTED = f"{MAX_N}\n"
MAX_OUTPUT = document([chain(MAX_N, 0)])
MAX_OUTPUT_EXPECTED = f"{MAX_N}\n"
MAX_INPUT_BYTES = 7 + MAX_N * len("-1000000000 -1000000000\n")
MAX_OUTPUT_BYTES = len(MAX_OUTPUT_EXPECTED.encode("ascii"))

suite = Suite("LIS2", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES,
              max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([[(0, 0), (0, 0)]]),
    document([[(0, 0), (1, 1)]]),
    document([[(1, 1), (0, 0)]]),
    document([[(5, 5), (5, 5), (5, 5)]]),
    document([[(0, 1), (1, 0), (2, 2)]]),
    document([[(2, 2), (1, 1), (0, 0), (1, 2)]]),
    document([[(0, 0), (1, 0), (0, 1), (1, 1)]]),
    document([[(0, 0), (-1, -1)]]),
])
suite.add_many("03_boundary", [
    document([[(-MAX_COORD, -MAX_COORD), (MAX_COORD, MAX_COORD)]]),
    document([[(MAX_COORD, MAX_COORD), (-MAX_COORD, -MAX_COORD)]]),
    document([[(-MAX_COORD, MAX_COORD), (0, 0), (MAX_COORD, -MAX_COORD)]]),
    document([[(-MAX_COORD, -MAX_COORD), (-MAX_COORD, 0), (0, -MAX_COORD), (0, 0)]]),
    document([equal_points(1000, (MAX_COORD, MAX_COORD))]),
    document([[(index, MAX_COORD) for index in range(1000)]]),
    document([[(MAX_COORD, index) for index in range(1000)]]),
    document([chain(1000, -1000)]),
])
suite.add_many("04_structured", [
    document([chain(64)]),
    document([anti_chain(64)]),
    document([equal_points(64, (7, 7))]),
    document([[(index % 8, index % 8) for index in range(64)]]),
    document([[(index, index % 2) for index in range(64)]]),
    document([[(index, (index * 37) % 64) for index in range(64)]]),
    document([[(index // 4, 63 - index) for index in range(64)]]),
    document([[(63 - index // 4, index) for index in range(64)]]),
    document([[(index // 8, index % 8) for index in range(64)]]),
])
suite.add_many("05_adversarial", [
    document([chain(1200)]),
    document([anti_chain(1200)]),
    document([[(index // 40, index % 40) for index in range(1200)]]),
    document([[(index, (index * 7919) % 1200) for index in range(1200)]]),
    document([[(index % 50, index % 50) for index in range(1200)]]),
    document([[(index // 100, 100 - index % 100) for index in range(1200)]]),
    document([[(index % 3, index % 5) for index in range(1200)]]),
])


def random_block(rng, count):
    cases = []
    for _ in range(rng.randint(1, 3)):
        spread = rng.choice([2, 5, 100, MAX_COORD])
        cases.append([(rng.randint(-spread, spread), rng.randint(-spread, spread))
                      for _ in range(rng.randint(1, 60))])
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    alphabet = [(0, 0), (0, 1), (1, 0), (1, 1)]
    sequences = []
    for length in (1, 2, 3):
        for combination in itertools.product(alphabet, repeat=length):
            sequences.append(list(combination))
    for start in range(0, len(sequences), 20):
        yield f"g{start:03d}", document(sequences[start:start + 20])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_chain", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "full_answer", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 1  2 \n 3 4 \n",
    "2\r\n0 0\r\n1 1\r\n",
    "2\n1\t2\n3\t4\n",
    "2\n1 2\n3 4\n\n2\n1 2\n3 4\n",
    "2\n0001 0002\n0003 0004\n",
    "2\n1 2   \n3 4   \n",
])
suite.add("10_format", "no_final_newline", "2\n1 2\n3 4", raw=True)
suite.add_many("11_state", [
    document([chain(50), anti_chain(50), chain(50)]),
    document([chain(30), chain(30)]),
    document([equal_points(40), chain(40), equal_points(40)]),
    document([anti_chain(40), chain(40), anti_chain(40)]),
    document([blocks(4, 10), blocks(4, 10), blocks(4, 10)]),
])
suite.add_many("12_numeric", [
    document([[(-MAX_COORD, -MAX_COORD), (0, 0), (MAX_COORD, MAX_COORD)]]),
    document([[(MAX_COORD - 1, MAX_COORD - 1), (MAX_COORD, MAX_COORD)]]),
    document([[(-MAX_COORD, MAX_COORD - 1), (MAX_COORD - 1, -MAX_COORD), (0, 0)]]),
    document([chain(100, -MAX_COORD)]),
    document([[(index - MAX_COORD, MAX_COORD - index) for index in range(100)]]),
    document([[(index, MAX_COORD - index) for index in range(100)]]),
])
suite.add("13_long_run", "repeated_maxima",
          document([blocks(500, 200), chain(MAX_N), blocks(400, 250)]),
          expected="500\n100000\n400\n")
suite.add("14_extreme", "combined_maxima",
          document([[(index - MAX_COORD, MAX_COORD - MAX_N + index) for index in range(MAX_N)]]),
          expected=f"{MAX_N}\n")
suite.add("15_envelope", "no_newline", "3\n1 2\n3 4\n5 6", raw=True)
suite.add("15_envelope", "tabs", "3\n1\t2\n3\t4\n5\t6\n", raw=True)
suite.add("15_envelope", "leading_zeros", "3\n0001 0002\n0003 0004\n0005 0006\n", raw=True)
suite.add("15_envelope", "crlf", "3\r\n1 2\r\n3 4\r\n5 6\r\n", raw=True)
suite.add("15_envelope", "trailing_spaces", "3\n1 2   \n3 4   \n5 6   \n", raw=True)
suite.add("17_memory", "max_allocation", document([equal_points(MAX_N)]),
          expected="1\n")
suite.skip("16_recursion", "The only recursion is divide-and-conquer with depth at most 17 for N=100000; the statement defines no recursive structure.")
suite.skip("18_precision", "The statement has only integer coordinates, so no floating-point rounding can occur.")
suite.skip("19_collision", "The statement has no hash-based keys; the solution compares integers after sorting.")
suite.add_many("20_heuristic_trap", [
    document([[(1, 1), (2, 5), (3, 2), (4, 3), (5, 4)]]),
    document([[(1, 10), (2, 1), (3, 2), (4, 3), (5, 4)]]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
