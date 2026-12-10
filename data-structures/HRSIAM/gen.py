#!/usr/bin/env python3
import itertools
import random
import sys
from bisect import bisect_left, bisect_right, insort
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_N = 100000
MAX_Q = 100000
MAX_VALUE = 100000
MAX_INPUT_BYTES = 2900000
MAX_OUTPUT_BYTES = 1700000

SPARSE_DIFFICULTIES = [90001, 91393, 92791, 94193, 95597, 97003, 98411, 99877]


def repeat_pattern(items, count):
    return [items[index % len(items)] for index in range(count)]


def descending_anger(count):
    return [MAX_VALUE - (index * 13) % 9999 for index in range(count)]


def mixed_anger(count):
    return [1 + (index * 7919) % MAX_VALUE for index in range(count)]


def oracle(text):
    if not text.strip():
        return ""
    tokens = text.split()
    cursor = 0
    problem_count = int(tokens[cursor])
    cursor += 1
    values = list(map(int, tokens[cursor:cursor + problem_count]))
    cursor += problem_count
    anger = list(map(int, tokens[cursor:cursor + problem_count]))
    cursor += problem_count
    operation_count = int(tokens[cursor])
    cursor += 1
    operation_tokens = tokens[cursor:cursor + 3 * operation_count]

    query_count = 0
    range_work = 0
    known_values = set(values)
    index = 0
    while index < len(operation_tokens):
        if int(operation_tokens[index]) == 1:
            left = int(operation_tokens[index + 1])
            right = int(operation_tokens[index + 2])
            query_count += 1
            range_work += right - left + 1
        else:
            known_values.add(int(operation_tokens[index + 2]))
        index += 3

    anger_prefix = [0] * (problem_count + 1)
    running = 0
    for count_index in range(1, problem_count + 1):
        running += anger[count_index - 1]
        anger_prefix[count_index] = running

    answers = []
    if query_count * len(known_values) * 4 < range_work:
        positions = {}
        for position, difficulty in enumerate(values, 1):
            positions.setdefault(difficulty, []).append(position)
        for value in known_values:
            positions.setdefault(value, [])
        current = values[:]
        index = 0
        while index < len(operation_tokens):
            if int(operation_tokens[index]) == 1:
                left = int(operation_tokens[index + 1])
                right = int(operation_tokens[index + 2])
                total = 0
                for difficulty, occurrences in positions.items():
                    count = bisect_right(occurrences, right) - bisect_left(occurrences, left)
                    if count:
                        total += difficulty * anger_prefix[count]
                answers.append(str(total))
            else:
                position = int(operation_tokens[index + 1])
                replacement = int(operation_tokens[index + 2])
                original = current[position - 1]
                if original != replacement:
                    original_occurrences = positions[original]
                    del original_occurrences[bisect_left(original_occurrences, position)]
                    insort(positions[replacement], position)
                    current[position - 1] = replacement
            index += 3
    else:
        current = values[:]
        seen_counts = {}
        index = 0
        while index < len(operation_tokens):
            if int(operation_tokens[index]) == 1:
                left = int(operation_tokens[index + 1])
                right = int(operation_tokens[index + 2])
                seen_counts.clear()
                total = 0
                for position in range(left - 1, right):
                    difficulty = current[position]
                    seen = seen_counts.get(difficulty, 0) + 1
                    seen_counts[difficulty] = seen
                    total += difficulty * anger[seen - 1]
                answers.append(str(total))
            else:
                current[int(operation_tokens[index + 1]) - 1] = int(operation_tokens[index + 2])
            index += 3
    return "\n".join(answers) + "\n" if answers else ""


def render(values, anger, operations):
    parts = [
        str(len(values)),
        " ".join(map(str, values)),
        " ".join(map(str, anger)),
        str(len(operations)),
    ]
    parts.extend(f"{kind} {first} {second}" for kind, first, second in operations)
    return "\n".join(parts) + "\n"


def assembled_case(values, anger, queries, updates, operation_count, update_stride):
    query_stream = itertools.cycle(queries)
    update_stream = itertools.cycle(updates)
    operations = []
    for index in range(operation_count):
        if (index + 1) % update_stride == 0:
            operations.append(next(update_stream))
        else:
            operations.append(next(query_stream))
    return render(values, anger, operations)


def random_range_operations(rng, count, problem_count):
    operations = []
    for _ in range(count):
        left = rng.randint(1, problem_count)
        right = rng.randint(1, problem_count)
        operations.append((1, min(left, right), max(left, right)))
    return operations


def random_case(rng, operation_count):
    problem_count = rng.choice([1, 2, 3, 5, 8, 20, 60, 200])
    value_ceiling = rng.choice([2, 3, 10, 1000, MAX_VALUE])
    values = [rng.randint(1, value_ceiling) for _ in range(problem_count)]
    anger = [rng.randint(1, MAX_VALUE) for _ in range(problem_count)]
    operations = []
    for _ in range(operation_count):
        if rng.random() < 0.55:
            left = rng.randint(1, problem_count)
            right = rng.randint(1, problem_count)
            operations.append((1, min(left, right), max(left, right)))
        else:
            operations.append((2, rng.randint(1, problem_count), rng.randint(1, value_ceiling)))
    return render(values, anger, operations)


def exhaustive_cases():
    for problem_count in range(1, 5):
        total_arrays = 3 ** problem_count
        for code in range(total_arrays):
            digits = []
            remainder = code
            for _ in range(problem_count):
                digits.append(remainder % 3 + 1)
                remainder //= 3
            values = list(reversed(digits))
            anger = list(range(1, problem_count + 1))
            operations = []
            for left in range(1, problem_count + 1):
                for right in range(left, problem_count + 1):
                    operations.append((1, left, right))
            yield f"n{problem_count}_{code:03d}", render(values, anger, operations)


def random_stress_case(seed, problem_count, operation_count, distinct_count, update_stride):
    rng = random.Random(seed)
    values = [rng.randint(1, distinct_count) for _ in range(problem_count)]
    anger = [rng.randint(1, MAX_VALUE) for _ in range(problem_count)]
    operations = []
    for index in range(operation_count):
        if (index + 1) % update_stride == 0:
            operations.append((2, rng.randint(1, problem_count), rng.randint(1, distinct_count)))
        else:
            left = rng.randint(1, problem_count)
            right = rng.randint(1, problem_count)
            operations.append((1, min(left, right), max(left, right)))
    return render(values, anger, operations)


def sorted_blocks_case(seed, problem_count, operation_count):
    rng = random.Random(seed)
    values = [(position // 50) + 1 for position in range(problem_count)]
    anger = [rng.randint(1, MAX_VALUE) for _ in range(problem_count)]
    operations = []
    for _ in range(operation_count):
        if rng.random() < 0.7:
            left = rng.randint(1, problem_count)
            right = rng.randint(1, problem_count)
            operations.append((1, min(left, right), max(left, right)))
        else:
            operations.append((2, rng.randint(1, problem_count), rng.randint(1, 200)))
    return render(values, anger, operations)


SAMPLE = """8
1 2 3 3 1 1 2 3
1 2 3 4 5 6 7 8
2
1 3 6
1 1 5
"""

SAMPLE_OUT = """12
14
"""

assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n5\n2\n1\n1 1 1\n") == "10\n"
assert oracle("3\n2 2 2\n1 2 3\n1\n1 1 3\n") == "12\n"
assert oracle("2\n1 2\n3 4\n3\n1 1 2\n2 2 1\n1 1 2\n") == "9\n7\n"
assert oracle("1\n100000\n100000\n1\n2 1 100000\n") == ""

list_check = render([5] * 2000, list(range(1, 2001)), [(1, 1, 2000)] * 100)
assert oracle(list_check) == "10005000\n" * 100

small_check = render([1, 2, 1, 3, 2, 1], [3, 1, 4, 1, 5, 9], [
    (1, 1, 6), (2, 3, 2), (1, 2, 5), (1, 1, 1), (2, 1, 2), (1, 1, 6), (1, 4, 4)])
assert oracle(small_check) == "25\n25\n3\n30\n9\n"

assert oracle("3\n4 4 7\n2 5 11\n5\n1 1 3\n2 2 4\n1 1 3\n2 2 7\n1 2 3\n") == "42\n42\n49\n"
assert oracle("4\n1 1 2 2\n100 10 1 1\n4\n1 1 4\n1 2 3\n2 4 1\n1 1 4\n") == "330\n300\n311\n"

suite = Suite("HRSIAM", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    "1\n5\n2\n1\n1 1 1\n",
    "1\n100000\n100000\n1\n1 1 1\n",
    "1\n1\n1\n1\n2 1 1\n",
    "2\n1 1\n1 2\n3\n1 1 2\n1 2 2\n1 1 1\n",
    "3\n5 5 5\n7 2 9\n4\n1 1 3\n2 2 1\n1 1 3\n1 2 2\n",
    "4\n1 2 1 2\n1 1 1 1\n3\n1 1 4\n1 2 3\n1 3 3\n",
    "5\n100000 1 100000 1 100000\n100000 1 100000 1 100000\n5\n1 1 5\n1 2 4\n1 3 3\n2 3 1\n1 1 5\n",
    "2\n100000 100000\n100000 100000\n2\n1 1 1\n1 1 2\n",
])

suite.add_many("03_boundary", [
    render([MAX_VALUE] * MAX_N, [MAX_VALUE] * MAX_N, [(1, 1, MAX_N), (1, MAX_N, MAX_N), (1, 1, 1)]),
    render([1] * MAX_N, [1] * MAX_N, [(1, 1, 1), (1, MAX_N, MAX_N), (1, 1, MAX_N)]),
    render(list(range(1, MAX_N + 1)), [MAX_VALUE] * MAX_N, [(1, 1, MAX_N), (1, 50000, 100000)]),
    render([1, MAX_VALUE] * 50000, [MAX_VALUE] * MAX_N, [(1, 1, MAX_N), (1, 2, MAX_N - 1), (1, 1, 2)]),
    render([1] * MAX_N, [1] * MAX_N, [(2, 1, MAX_VALUE)] + [(1, 1, 1)] * 3),
    render([MAX_VALUE] * 1000, [1] * 1000, [(2, 1, 1), (2, 1000, MAX_VALUE), (1, 1, 1000)]),
    render([MAX_VALUE], [MAX_VALUE], [(1, 1, 1) if index % 2 == 0 else (2, 1, 1 + (index * 7919) % MAX_VALUE)
                                      for index in range(MAX_Q)]),
    render([7] * MAX_N, [MAX_VALUE] * MAX_N, [(1, 1 + index, MAX_N - index) for index in range(0, 50000, 777)]),
])

staircase_values = [(position // 50) + 1 for position in range(2000)]
suite.add_many("04_structured", [
    render(list(range(1, 2001)), [100000] * 2000, random_range_operations(random.Random(101), 1500, 2000)),
    render(list(range(2000, 0, -1)), [99999] * 2000, random_range_operations(random.Random(102), 1500, 2000)),
    render([7] * 2000, list(range(1, 2001)), random_range_operations(random.Random(103), 1500, 2000)),
    render([1, 2] * 1000, [7] * 2000, random_range_operations(random.Random(104), 1500, 2000)),
    render(staircase_values, [3] * 2000, random_range_operations(random.Random(105), 1500, 2000)),
    sorted_blocks_case(106, 2000, 1500),
])

near_full_queries = [(1, 1 + (index % 97), MAX_N - (index % 89)) for index in range(4000)]
fixed_left_queries = [(1, 1 + (index % 64), MAX_N - (index % 53)) for index in range(4000)]
expanding_queries = [(1, 1 + (index % 2000), MAX_N - (index % 2000)) for index in range(4000)]
corner_pairs = []
for index in range(900):
    first_block = 3000 * (index % 30)
    second_block = 3000 * ((index * 7) % 30)
    low_block = min(first_block, second_block)
    high_block = max(first_block, second_block)
    corner_pairs.append((1, 1 + low_block, min(MAX_N, high_block + 3000)))
sparse_updates = [(2, 1 + (index * 7919) % MAX_N, SPARSE_DIFFICULTIES[index % 8])
                  for index in range(2000)]

suite.add_many("05_adversarial", [
    ("near_full_periodic", assembled_case(repeat_pattern(SPARSE_DIFFICULTIES, MAX_N), descending_anger(MAX_N),
                                          near_full_queries, sparse_updates, MAX_Q, 5), 501),
    ("fixed_left_periodic", assembled_case(repeat_pattern(SPARSE_DIFFICULTIES, MAX_N), mixed_anger(MAX_N),
                                           fixed_left_queries, sparse_updates, MAX_Q, 5), 502),
    ("expanding_window", assembled_case(repeat_pattern(SPARSE_DIFFICULTIES, MAX_N), descending_anger(MAX_N),
                                        expanding_queries, sparse_updates, MAX_Q, 4), 503),
    ("corner_pairs", assembled_case(repeat_pattern(SPARSE_DIFFICULTIES, MAX_N), mixed_anger(MAX_N),
                                    corner_pairs, sparse_updates, MAX_Q, 3), 504),
    ("random_long_ranges", random_stress_case(505, 20000, 20000, 40, 2), 505),
])

suite.random_cases(random_case, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_cases)

max_input_queries = [(1, 1 + (index % 997), MAX_N - (index % 991)) for index in range(4000)]
max_input_updates = [(2, 1 + (index * 7331) % MAX_N, SPARSE_DIFFICULTIES[index % 8]) for index in range(600)]
suite.add("08_max_input", "percentile_maximum_bytes",
          assembled_case(repeat_pattern(SPARSE_DIFFICULTIES, MAX_N), descending_anger(MAX_N),
                         max_input_queries, max_input_updates, MAX_Q, 61))

suite.add("09_max_output", "wide_answers",
          render([MAX_VALUE] * MAX_N, [MAX_VALUE] * MAX_N,
                 [(1, 1, MAX_N - (index % 2)) for index in range(MAX_Q)]))

suite.add_many("10_format", [
    "8\r\n1 2 3 3 1 1 2 3\r\n1 2 3 4 5 6 7 8\r\n2\r\n1 3 6\r\n1 1 5\r\n",
    "8\n 1  2 3 3 1 1 2 3 \n1 2 3 4 5 6 7 8\n\n2\n1 3 6\n 1 1 5\n",
    "8\n1 2 3 3 1 1 2 3 \n1 2 3 4 5 6 7 8\n2\n1 3 6\n1 1 5",
    " \n8\n1 2 3 3 1 1 2 3 \n1 2 3 4 5 6 7 8\n2 \n1 3 6\n1 1 5 \n\n",
    "\t8\n1\t2\t3\t3\t1\t1\t2\t3\n1 2 3 4 5 6 7 8\n2\n1\t3\t6\n1 1 5\n",
])

suite.add_many("11_state", [
    render([1, 2, 1, 2, 1, 2, 1, 2, 1, 2], [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
           [(1, 1, 10), (1, 1, 10)] + [(2, 1 + index % 10, 1 + (index * 3) % 4) if index % 2 == 0 else (1, 1, 10)
                                        for index in range(40)] + [(1, 1, 10)]),
    render([5] * 12, [1] * 12, [(1, 1, 12)] * 30),
    render([1, 2, 3, 1, 2, 3] * 5,
           [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97, 101, 103,
            107, 109, 113],
           [(1, 1, 30), (1, 2, 29), (1, 1, 30), (2, 15, 4), (1, 1, 30), (1, 1, 30), (1, 2, 29)]),
])

suite.add_many("12_numeric", [
    render([MAX_VALUE] * MAX_N, [MAX_VALUE] * MAX_N, [(1, 1, MAX_N), (2, 1, 1), (1, 1, MAX_N)]),
    render([1, MAX_VALUE] * 50000, [MAX_VALUE] * MAX_N, [(1, 1, MAX_N), (1, 3, MAX_N - 2), (1, 2, 2)]),
    render(list(range(1, MAX_N + 1)), [MAX_VALUE] * MAX_N, [(1, 1, MAX_N), (1, 40000, 90000)]),
    render([MAX_VALUE], [MAX_VALUE], [(1, 1, 1), (2, 1, MAX_VALUE), (1, 1, 1), (2, 1, 1), (1, 1, 1)]),
])

long_run_queries = [(1, 1 + (index % 1000), MAX_N - (index % 1000)) for index in range(20000)]
suite.add("13_long_run", "maximum_operations_repeated",
          assembled_case([3] * MAX_N, descending_anger(MAX_N), long_run_queries, [(2, 1, 3)], MAX_Q, 100))

suite.add("14_extreme", "combined_maxima",
          assembled_case([MAX_VALUE] * MAX_N, [MAX_VALUE] * MAX_N,
                         [(1, 1, MAX_N), (1, 1, MAX_N - 1), (1, 2, MAX_N)], [(2, 1, MAX_VALUE)], MAX_Q, 50))

for label, text, raw in [
    ("no_trailing_newline", "3\n1 2 1\n4 5 6\n1\n1 1 3", True),
    ("tabs_everywhere", "3\t\n1\t2\t1\n4\t5\t6\n1\n1\t1\t3\n", True),
    ("crlf_layout", "3\r\n1 2 1\r\n4 5 6\r\n1\r\n1 1 3\r\n", True),
    ("leading_zeros", "003\n001 002 001\n004 005 006\n001\n001 001 003\n", True),
    ("blank_separators", "\n\n3\n\n1 2 1\n\n4 5 6\n\n1\n\n1 1 3\n\n", True),
]:
    suite.add("15_envelope", label, text, raw=raw)

suite.add("17_memory", "full_value_spread",
          render(list(range(1, MAX_N + 1)), [MAX_VALUE] * MAX_N,
                 [(1, index + 1, index + 1) for index in range(MAX_Q)]))

clustered_queries = [(1, 1 + (index % 200), MAX_N - (index % 200)) for index in range(20000)]
suite.add("19_collision", "clustered_keys",
          assembled_case(repeat_pattern(SPARSE_DIFFICULTIES, MAX_N), mixed_anger(MAX_N),
                         clustered_queries, sparse_updates, MAX_Q, 7))

suite.add_many("20_heuristic_trap", [
    ("equal_values_need_full_rank",
     render([5] * 3000, mixed_anger(3000), [(1, 1, 3000)] * 5 + [(1, 2, 2999)] * 5), 701),
    ("update_outside_window_matters",
     "3\n1 2 3\n10 20 30\n4\n1 1 1\n2 3 1\n1 1 3\n1 2 2\n", 702),
    ("repeated_pairs_need_time_order",
     assembled_case(repeat_pattern([1, 2, 3], 500), mixed_anger(500),
                    [(1, 2, 400), (1, 1, 500)], [(2, 1, 3), (2, 500, 1)], 60000, 3), 703),
])

suite.skip("16_recursion", "Mo's sweep moves four pointers with plain loops; the statement defines no recursive structure or call depth.")
suite.skip("18_precision", "Every difficulty, angry value and reported score is an integer; the statement has no floating-point quantity.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
