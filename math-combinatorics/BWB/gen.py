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

MOD = 1000000007
MAX_BEADS = 10000
MAX_BLACK = 100
SAMPLE = "3\n2 3\n2 1\n3 4\n"


def build_table():
    powers = [1] * MAX_BEADS
    for index in range(1, MAX_BEADS):
        powers[index] = powers[index - 1] * 2 % MOD
    table = {}
    for black_limit in range(1, MAX_BLACK + 1):
        values = [0] * MAX_BEADS
        values[0] = 1
        for length in range(1, MAX_BEADS):
            if length < black_limit:
                values[length] = powers[length]
            elif length == black_limit:
                values[length] = (2 * values[length - 1] - 1) % MOD
            else:
                values[length] = (
                    2 * values[length - 1] - values[length - black_limit - 1]
                ) % MOD
        table[black_limit] = values
    return table


TABLE = build_table()


def brute(length, black_limit):
    total = 0
    for mask in range(1 << length):
        run = 0
        valid = True
        for bit in range(length):
            if mask >> bit & 1:
                run += 1
                if run >= black_limit:
                    valid = False
                    break
            else:
                run = 0
        if valid:
            total += 1
    return total


for check_length in range(0, 13):
    for check_limit in range(1, 7):
        assert TABLE[check_limit][check_length] == brute(check_length, check_limit), (
            check_length,
            check_limit,
        )


def oracle(text):
    length = len(text)
    position = 0

    def next_int():
        nonlocal position
        while position < length and text[position] <= " ":
            position += 1
        value = 0
        while position < length and text[position] > " ":
            value = value * 10 + (ord(text[position]) - 48)
            position += 1
        return value

    case_count = next_int()
    answers = []
    append = answers.append
    table = TABLE
    for _ in range(case_count):
        bead_count = next_int()
        black_limit = next_int()
        append(str(table[black_limit][bead_count - 1]))
    return "\n".join(answers) + "\n"


assert oracle(SAMPLE) == "2\n1\n4\n"


def document(queries):
    parts = [str(len(queries))]
    parts.extend(f"{bead_count} {black_limit}" for bead_count, black_limit in queries)
    return "\n".join(parts) + "\n"


def repeated_document(pair, count):
    bead_count, black_limit = pair
    return f"{count}\n" + f"{bead_count} {black_limit}\n" * count


def nine_digit_pair():
    for bead_count in range(MAX_BEADS, 0, -1):
        for black_limit in range(MAX_BLACK, 0, -1):
            if (bead_count, black_limit) == (MAX_BEADS, MAX_BLACK):
                continue
            if TABLE[black_limit][bead_count - 1] >= 100000000:
                return bead_count, black_limit
    return MAX_BEADS, MAX_BLACK - 1


def residue_pairs():
    wanted = (0, 1, MOD - 1, MOD - 2)
    found = []
    for black_limit in range(1, MAX_BLACK + 1):
        for length in range(MAX_BEADS):
            if TABLE[black_limit][length] in wanted:
                found.append((length + 1, black_limit))
                break
    return found


MAX_INPUT = repeated_document((MAX_BEADS, MAX_BLACK), 1000000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
OUTPUT_PAIR = nine_digit_pair()
MAX_OUTPUT = repeated_document(OUTPUT_PAIR, 1000000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

numeric_queries = [
    (MAX_BEADS, MAX_BLACK),
    (MAX_BEADS, 1),
    (MAX_BEADS, 2),
    (1, MAX_BLACK),
    (MAX_BEADS, MAX_BLACK - 1),
]
numeric_queries += residue_pairs()[:8]

extreme_queries = []
for index in range(100000):
    if index % 4 == 0:
        extreme_queries.append([MAX_BEADS, MAX_BLACK])
    elif index % 4 == 1:
        extreme_queries.append([MAX_BEADS, 2])
    elif index % 4 == 2:
        extreme_queries.append([1, MAX_BLACK])
    else:
        extreme_queries.append([MAX_BEADS, 1])

suite = Suite(
    "BWB",
    oracle,
    ROOT,
    level=2,
    max_input_bytes=len(MAX_INPUT.encode("ascii")),
    max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")),
)
suite.sample(SAMPLE)
suite.add_many(
    "02_tiny",
    [
        "1\n1 1\n",
        "1\n1 100\n",
        "1\n2 1\n",
        "1\n2 2\n",
        "1\n3 100\n",
    ],
)
suite.add_many(
    "03_boundary",
    [
        "1\n10000 1\n",
        "1\n10000 100\n",
        "1\n9999 100\n",
        "1\n10000 99\n",
        "2\n1 1\n10000 100\n",
    ],
)
suite.add_many(
    "04_structured",
    [
        document([[n, 50] for n in range(1, 101)]),
        document([[n, 50] for n in range(100, 0, -1)]),
        document([[5000, k] for k in range(1, 101)]),
        document([[777, 7]] * 100),
        document([[n, 1 if n % 2 else 100] for n in range(1, 201)]),
        document([[5000, k] for k in range(1, 11)] * 10),
    ],
)
suite.add_many(
    "05_adversarial",
    [
        document([[10000, 2]]),
        document([[10000, 100]] * 1000),
        document([[n, 100] for n in range(9901, 10001)]),
        document([[10000, k] for k in (1, 2, 3, 50, 99, 100)]),
        document([[10000, 100] if index % 2 else [10000, 2] for index in range(10000)]),
    ],
)
suite.random_cases(
    lambda rng, count: document(
        [
            [rng.randint(1, MAX_BEADS), rng.randint(1, MAX_BLACK)]
            for _ in range(count)
        ]
    ),
    seeds=32,
    per_seed=200,
)


def exhaustive_blocks():
    cases = [
        [bead_count, black_limit]
        for bead_count in range(1, 9)
        for black_limit in range(1, 9)
    ]
    for index in range(0, len(cases), 8):
        yield f"g{index:03d}", document(cases[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "million_max_queries", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "million_nine_digit", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many(
    "10_format",
    [
        " 3 \n 2   3 \n 2 1 \n 3\t4 \n",
        "3\r\n2 3\r\n2 1\r\n3 4\r\n",
        "2\n\n2 3\n\n\n3 4\n",
        "3 2 3 2 1 3 4\n",
    ],
)
suite.add_many(
    "11_state",
    [
        document([[10000, 100]] * 3),
        document([[10000, 100], [1, 1], [10000, 100]]),
        document([[500, 50], [500, 50], [500, 49], [500, 50]]),
    ],
)
suite.add("12_numeric", "residues_and_maxima", document(numeric_queries))
suite.add(
    "13_long_run",
    "three_hundred_thousand",
    repeated_document((MAX_BEADS, MAX_BLACK), 300000),
)
suite.add("14_extreme", "combined", document(extreme_queries))
suite.add("15_envelope", "no_final_newline", "2\n2 3\n3 4", raw=True)
suite.add_many(
    "15_envelope",
    [
        "2\n2\t3\n3\t4\n",
        "2\n0002 0003\n0003 0004\n",
        "2 \r\n2 3 \r\n3 4 \r\n",
    ],
)
suite.skip(
    "16_recursion",
    "the solution is an iterative table build with no recursive call, so the statement has no recursion depth",
)
suite.skip(
    "17_memory",
    "the only allocation is a fixed 10000 by 101 answer table, independent of the input values",
)
suite.skip(
    "18_precision",
    "all arithmetic is exact integer arithmetic modulo 1000000007, with no floating point",
)
suite.skip(
    "19_collision",
    "no hash container is used; answers are direct table lookups indexed by K and N",
)
suite.skip(
    "20_heuristic_trap",
    "the count follows the exact linear recurrence, so there is no greedy or heuristic choice to trap",
)

report = suite.write()
print(
    f"{report['case_count']} cases across "
    f"{len(set(case['class'] for case in report['cases']))} classes"
)
