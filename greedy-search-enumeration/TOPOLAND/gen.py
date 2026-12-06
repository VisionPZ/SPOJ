#!/usr/bin/env python3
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


def case_text(part_count, balloons, required, queries):
    values = " ".join(str(value) for value in required)
    query_block = "".join(query + "\n" for query in queries)
    return f"{part_count} {balloons}\n{values}\n{len(queries)}\n{query_block}"


def block_text(cases):
    return f"{len(cases)}\n" + "".join(case_text(*case) for case in cases)


def single_case(part_count, balloons, required, queries):
    return block_text([(part_count, balloons, required, queries)])


def oracle(text):
    tokens = iter(text.split())
    test_count = int(next(tokens))
    lines = []
    for case_index in range(test_count):
        part_count = int(next(tokens))
        balloons = int(next(tokens))
        required = [int(next(tokens)) for _ in range(part_count)]
        block_size = max(1, int(part_count ** 0.5))
        block_max = [max(required[start:start + block_size])
                     for start in range(0, part_count, block_size)]
        query_count = int(next(tokens))
        lines.append(f"Testcase {case_index}:")
        for _ in range(query_count):
            command = next(tokens)
            if command == "A":
                balloons += int(next(tokens))
            elif command == "B":
                part_index = int(next(tokens))
                new_value = int(next(tokens))
                required[part_index] = new_value
                block_start = (part_index // block_size) * block_size
                block_max[part_index // block_size] = max(
                    required[block_start:block_start + block_size])
            else:
                left = int(next(tokens))
                right = int(next(tokens))
                left_block = left // block_size
                right_block = right // block_size
                if left_block == right_block:
                    best = max(required[left:right + 1])
                else:
                    best = max(required[left:(left_block + 1) * block_size])
                    best = max(best, max(required[right_block * block_size:right + 1]))
                    if left_block + 1 < right_block:
                        best = max(best, max(block_max[left_block + 1:right_block]))
                lines.append(str(abs(balloons - best)))
        lines.append("")
    return "\n".join(lines) + "\n"


def brute_oracle(text):
    tokens = iter(text.split())
    test_count = int(next(tokens))
    lines = []
    for case_index in range(test_count):
        part_count = int(next(tokens))
        balloons = int(next(tokens))
        required = [int(next(tokens)) for _ in range(part_count)]
        query_count = int(next(tokens))
        lines.append(f"Testcase {case_index}:")
        for _ in range(query_count):
            command = next(tokens)
            if command == "A":
                balloons += int(next(tokens))
            elif command == "B":
                part_index = int(next(tokens))
                new_value = int(next(tokens))
                required[part_index] = new_value
            else:
                left = int(next(tokens))
                right = int(next(tokens))
                lines.append(str(abs(balloons - max(required[left:right + 1]))))
        lines.append("")
    return "\n".join(lines) + "\n"


SAMPLE = """2
3 11
5 2 4
1
C 0 2
3 11
16 2 17
5
C 0 2
A -2
C 1 2
B 0 0
C 0 1
"""
SAMPLE_OUT = """Testcase 0:
6

Testcase 1:
6
8
7

"""

assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n1 5\n7\n1\nC 0 0\n") == "Testcase 0:\n2\n\n"
assert oracle("1\n1 0\n1000000000\n1\nC 0 0\n") == "Testcase 0:\n1000000000\n\n"
assert oracle("1\n2 10\n0 9\n4\nA -3\nC 0 1\nB 1 0\nC 1 1\n") == "Testcase 0:\n2\n7\n\n"
assert oracle(block_text([(1, 1000, [1000000000], ["C 0 0"]),
                          (2, 0, [0, 1000000000], ["C 0 1", "B 0 1000000000", "C 0 0"])])) \
    == brute_oracle(block_text([(1, 1000, [1000000000], ["C 0 0"]),
                                (2, 0, [0, 1000000000], ["C 0 1", "B 0 1000000000", "C 0 0"])]))


def random_case(rng, max_parts, max_queries):
    part_count = rng.randint(1, max_parts)
    balloons = rng.randint(0, 1000)
    required = []
    for _ in range(part_count):
        mode = rng.random()
        if mode < 0.4:
            required.append(rng.randint(0, 3))
        elif mode < 0.7:
            required.append(rng.randint(0, 1000))
        else:
            required.append(rng.randint(0, 10 ** 9))
    available = balloons
    queries = []
    for _ in range(rng.randint(1, max_queries)):
        mode = rng.random()
        if mode < 0.3:
            step = rng.randint(-min(1000, available), 1000)
            available += step
            queries.append(f"A {step}")
        elif mode < 0.45:
            new_value = rng.choice([0, 10 ** 9, rng.randint(0, 10 ** 9)])
            queries.append(f"B {rng.randrange(part_count)} {new_value}")
        else:
            left = rng.randrange(part_count)
            right = rng.randint(left, part_count - 1)
            queries.append(f"C {left} {right}")
    return part_count, balloons, required, queries


def random_block(rng, count):
    return block_text([random_case(rng, 80, 80) for _ in range(count)])


def exhaustive_blocks():
    commands = ["A 1", "B 0 0", "B 0 2", "C 0 0"]
    single_cases = []
    for value in (0, 1, 2):
        for balloons in (0, 1, 2):
            for command in commands:
                single_cases.append((1, balloons, [value], [command]))
            if balloons > 0:
                single_cases.append((1, balloons, [value], ["A -1"]))
    for start in range(0, len(single_cases), 18):
        yield f"single_{start:03d}", block_text(single_cases[start:start + 18])

    programs = [("A 1", "C 0 0"), ("A 1", "B 0 2"), ("B 0 2", "C 0 0"),
                ("C 0 0", "A 1"), ("C 0 0", "B 0 2"), ("B 0 0", "C 0 0")]
    pair_cases = []
    for value in (0, 2):
        for balloons in (0, 2):
            for first, second in programs:
                pair_cases.append((1, balloons, [value], [first, second]))
    for start in range(0, len(pair_cases), 12):
        yield f"pair_{start:03d}", block_text(pair_cases[start:start + 12])

    two_cases = []
    for pair in ((0, 0), (0, 2), (2, 0), (2, 2)):
        for balloons in (0, 2):
            for left in range(2):
                for right in range(left, 2):
                    two_cases.append((2, balloons, list(pair), [f"C {left} {right}"]))
            for part in range(2):
                two_cases.append((2, balloons, list(pair), [f"B {part} 0", "C 0 1"]))
    for start in range(0, len(two_cases), 14):
        yield f"two_{start:03d}", block_text(two_cases[start:start + 14])

    for size, values, balloons in ((3, [1, 2, 3], 0), (4, [0, 1, 0, 1], 1),
                                   (5, [5, 0, 5, 0, 5], 2)):
        range_cases = []
        for left in range(size):
            for right in range(left, size):
                range_cases.append((size, balloons, list(values), [f"C {left} {right}"]))
        yield f"ranges_{size}", block_text(range_cases)


structured_ranges = ["C 0 999", "C 0 0", "C 999 999", "C 400 600", "C 1 998"]
structured_updates = ["B 0 0", "C 0 999", "B 999 1000000000", "C 0 999",
                      "B 500 0", "C 499 501"]

suite = Suite("TOPOLAND", oracle, ROOT, level=2,
              max_input_bytes=2000000, max_output_bytes=1500000)

suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    single_case(1, 0, [0], ["C 0 0"]),
    single_case(1, 1000, [1000000000], ["C 0 0"]),
    single_case(1, 0, [1], ["A 1000", "C 0 0"]),
    single_case(2, 0, [0, 0], ["C 0 1"]),
    single_case(2, 3, [0, 0], ["B 0 5", "C 0 1", "C 0 0"]),
    single_case(3, 1, [0, 0, 0], ["C 0 2", "A 1000", "C 1 1"]),
])

suite.add_many("03_boundary", [
    single_case(100000, 0, [0] * 100000, ["C 0 99999"]),
    single_case(1, 0, [1000000000], ["C 0 0"]),
    single_case(1, 1000, [0], ["C 0 0"]),
    single_case(2, 0, [0, 1000000000],
                ["C 0 1", "B 1 0", "C 1 1", "B 0 1000000000", "C 0 0"]),
    single_case(3, 0, [1000000000, 0, 1000000000],
                ["C 1 1", "A 1000", "C 0 2", "A -1000", "B 2 1000000000", "C 2 2"]),
    block_text([(1, index % 2, [1000000000 - index], ["C 0 0"]) for index in range(100)]),
])

suite.add_many("04_structured", [
    single_case(1000, 1000, [index * 1000000 for index in range(1000)],
                structured_ranges + structured_updates),
    single_case(1000, 1000, [(999 - index) * 1000000 for index in range(1000)],
                structured_ranges + structured_updates),
    single_case(1000, 1000, [1000000000] * 1000, structured_ranges + structured_updates),
    single_case(1000, 1000, [0] * 1000, structured_ranges + structured_updates),
    single_case(1000, 1000, [1000000000 if index % 2 else 0 for index in range(1000)],
                structured_ranges + structured_updates),
    single_case(1000, 1000, [index // 10 for index in range(1000)],
                structured_ranges + structured_updates),
    single_case(1000, 1000, [1000000000 if index < 500 else 0 for index in range(1000)],
                structured_ranges + structured_updates),
    single_case(1000, 1000, [(index * 37) % 1001 for index in range(1000)],
                structured_ranges + structured_updates),
])

adversarial_values = [10 ** 9 if index % 2 else 0 for index in range(100000)]
adversarial_queries = []
adversarial_balloons = 0
for index in range(50000):
    if index % 97 == 96:
        adversarial_queries.append(f"B {index % 100000} {10 ** 9 - index}")
    elif index % 53 == 52:
        adversarial_queries.append("A 1000")
        adversarial_balloons += 1000
    elif index % 3 == 0:
        adversarial_queries.append("C 1 99998")
    elif index % 3 == 1:
        adversarial_queries.append("C 0 99997")
    else:
        adversarial_queries.append("C 2 99999")

suite.add_many("05_adversarial", [
    single_case(4, 11, [16, 2, 17, 3], ["C 0 2", "A -2", "C 1 2", "B 0 0", "C 0 1"]),
    single_case(3, 0, [1000000000, 1000000000, 1000000000],
                ["C 0 2", "C 1 1", "A 1000", "C 0 2"]),
    single_case(5, 0, [0, 1000000000, 0, 1000000000, 0],
                ["C 0 4", "A 1000", "B 2 1000000000", "C 1 3", "A -1000", "C 2 2"]),
    single_case(2, 1000, [1000000000, 1000000000],
                ["C 0 1", "A -1000", "C 0 0", "B 0 0", "C 0 1"]),
    single_case(6, 0, [5, 1000000000, 5, 1000000000, 5, 1000000000],
                ["C 0 5", "B 1 0", "C 0 5", "B 3 0", "C 2 4", "A 1000", "C 1 3"]),
    block_text([(100000, 0, adversarial_values, adversarial_queries)]),
])

suite.random_cases(random_block, seeds=32, per_seed=50)
suite.exhaustive_cases(exhaustive_blocks)

max_input_rng = random.Random(80808)
max_input_values = [max_input_rng.choice([0, 10 ** 9, max_input_rng.randint(0, 10 ** 9)])
                    for _ in range(100000)]
max_input_queries = []
max_input_balloons = 1000
for _ in range(100000):
    mode = max_input_rng.random()
    if mode < 0.30:
        step = max_input_rng.randint(-min(1000, max_input_balloons), 1000)
        max_input_balloons += step
        max_input_queries.append(f"A {step}")
    elif mode < 0.50:
        max_input_queries.append(
            f"B {max_input_rng.randrange(100000)} {max_input_rng.randint(0, 10 ** 9)}")
    else:
        left = max_input_rng.randrange(50000)
        right = max_input_rng.randint(50000, 99999)
        max_input_queries.append(f"C {left} {right}")
suite.add("08_max_input", "max_nq",
          block_text([(100000, 1000, max_input_values, max_input_queries)]))

max_output_rng = random.Random(90909)
max_output_cases = []
for _ in range(3):
    max_output_values = [max_output_rng.randint(0, 10 ** 9) for _ in range(8)]
    max_output_queries = []
    for index in range(50000):
        if index % 200 == 199:
            max_output_queries.append("A 1000")
        elif index % 397 == 0:
            max_output_queries.append(
                f"B {index % 8} {max_output_rng.randint(0, 10 ** 9)}")
        else:
            max_output_queries.append("C 0 7")
    max_output_cases.append((8, 0, max_output_values, max_output_queries))
suite.add("09_max_output", "many_answers", block_text(max_output_cases))

suite.add_many("10_format", [
    single_case(3, 11, [5, 2, 4], ["C 0 2", "A -1", "C 1 1"]).replace("\n", "\r\n"),
    "2\n4 7\n0\n1\n2\n3\n2\nC 0 3\nC 2 2\n4 0\n9 8 7 6\n2\nB 0 0\nC 0 3\n",
    "  2 \n 3   11 \n 5  2   4 \n  1 \n   C   0   2 \n 2  1 \n 6 5 \n 2 \n C 0 1 \n A 4 \n",
    "2\n\n3 5\n1 2 3\n1\nC 0 2\n\n\n2 0\n0 0\n1\n\nC 0 1\n\n",
    "1\n2 9\n0 10\n3\nC 0 1\nA -9\nC 1 1\n",
])

repeated_case = (5, 1000, [0, 1000000000, 0, 1000000000, 0],
                 ["B 1 0", "C 0 4", "A -1000", "C 0 0", "B 3 5"])
alternating_case = (5, 1000, [0, 1, 2, 3, 4], ["B 2 1000000000", "C 0 4"])
suite.add_many("11_state", [
    block_text([repeated_case] * 50),
    block_text([repeated_case, alternating_case] * 25),
    block_text([(size, 1000, [size - index for index in range(size)],
                 [f"B {size // 2} 1000000000", "C 0 %d" % (size - 1)])
                for size in (1, 2, 3, 4, 5, 7, 8, 9, 16, 17)]),
    block_text([(3, 0, [1000000000, 0, 1000000000], ["C 0 2"]),
                (3, 1000, [1000000000, 0, 1000000000], ["C 0 2"]),
                (3, 0, [0, 0, 0], ["C 0 2"])]),
])

numeric_queries = []
numeric_balloons = 0
for index in range(100000):
    if index % 2 == 0:
        numeric_balloons += 1000
        numeric_queries.append("A 1000")
    else:
        numeric_queries.append("C 0 0")
suite.add_many("12_numeric", [
    single_case(1, 0, [1000000000], ["A 1000", "C 0 0"]),
    single_case(1, 1000, [0], ["A -1000", "C 0 0"]),
    single_case(3, 0, [1000000000] * 3, ["C 0 2", "A 1000", "C 1 1"]),
    single_case(2, 0, [0, 0], ["B 0 1000000000", "C 0 1", "C 0 0"]),
    single_case(2, 1000, [1000000000, 0], ["C 0 1", "B 0 0", "C 0 1"]),
    block_text([(1, 0, [1000000000], numeric_queries)]),
])

long_rng = random.Random(70707)
long_cases = []
for _ in range(2):
    values = [long_rng.randint(0, 10 ** 9) for _ in range(100000)]
    queries = []
    for index in range(100000):
        mode = index % 10
        if mode < 3:
            queries.append("A 1000")
        elif mode < 5:
            queries.append(f"B {long_rng.randrange(100000)} {long_rng.randint(0, 10 ** 9)}")
        else:
            left = long_rng.randrange(50000)
            right = long_rng.randint(50000, 99999)
            queries.append(f"C {left} {right}")
    long_cases.append((100000, 1000, values, queries))
suite.add("13_long_run", "two_cases", block_text(long_cases))

extreme_cases = []
for _ in range(100):
    values = [long_rng.randint(0, 10 ** 9) for _ in range(1000)]
    queries = [f"C {long_rng.randrange(500)} {long_rng.randint(500, 999)}" for _ in range(1000)]
    extreme_cases.append((1000, 1000, values, queries))
suite.add("14_extreme", "many_testcases", block_text(extreme_cases))

suite.add("15_envelope", "no_newline", "1\n1 5\n7\n1\nC 0 0", raw=True)
suite.add("15_envelope", "tabs", "1\n3\t11\n5\t2\t4\n1\nC\t0\t2\n", raw=True)
suite.add("15_envelope", "crlf", "1\r\n2 0\r\n0 9\r\n1\r\nC 0 1\r\n", raw=True)
suite.add("15_envelope", "spaces", "  1 \n 2   3 \n 1 2 \n 1 \n  C  0  1 \n", raw=True)
suite.add("17_memory", "max_tree",
          single_case(100000, 1000,
                      [long_rng.randint(0, 10 ** 9) for _ in range(100000)],
                      [f"C 0 99999", "B 50000 0", "C 0 99999"]))
suite.skip("16_recursion", "The segment tree is traversed by an explicit index loop; the statement has no recursion.")
suite.skip("18_precision", "All values and differences are integers; the statement has no floating-point values.")
suite.skip("19_collision", "The segment tree is an index array, not a hash container, so collisions cannot occur.")
suite.skip("20_heuristic_trap", "The segment tree returns the exact range maximum; there is no heuristic choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
