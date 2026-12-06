#!/usr/bin/env python3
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


def parse_case(text):
    tokens = text.split()
    cursor = 0
    problem_count = int(tokens[cursor])
    cursor += 1
    values = [int(token) for token in tokens[cursor:cursor + problem_count]]
    cursor += problem_count
    anger = [int(token) for token in tokens[cursor:cursor + problem_count]]
    cursor += problem_count
    operation_count = int(tokens[cursor])
    cursor += 1
    operations = []
    for _ in range(operation_count):
        kind = int(tokens[cursor])
        first = int(tokens[cursor + 1])
        second = int(tokens[cursor + 2])
        cursor += 3
        operations.append((kind, first, second))
    return problem_count, values, anger, operations


def oracle(text):
    if not text.strip():
        return ""
    problem_count, values, anger, operations = parse_case(text)
    anger_prefix = [0] * (problem_count + 1)
    for index in range(1, problem_count + 1):
        anger_prefix[index] = anger_prefix[index - 1] + anger[index - 1]
    current = values[:]
    positions = {}
    for index, value in enumerate(current, 1):
        positions.setdefault(value, []).append(index)
    query_count = 0
    range_work = 0
    for kind, first, second in operations:
        if kind == 1:
            query_count += 1
            range_work += second - first + 1
        else:
            positions.setdefault(second, [])
    answers = []
    if query_count * len(positions) * 4 < range_work:
        for kind, first, second in operations:
            if kind == 1:
                total = 0
                for value, occurrences in positions.items():
                    count = bisect_right(occurrences, second) - bisect_left(occurrences, first)
                    if count:
                        total += value * anger_prefix[count]
                answers.append(str(total))
            elif current[first - 1] != second:
                old_occurrences = positions[current[first - 1]]
                del old_occurrences[bisect_left(old_occurrences, first)]
                insort(positions[second], first)
                current[first - 1] = second
        return "\n".join(answers) + "\n" if answers else ""
    counts = {}
    for kind, first, second in operations:
        if kind == 1:
            counts.clear()
            total = 0
            for position in range(first - 1, second):
                difficulty = current[position]
                seen = counts.get(difficulty, 0) + 1
                counts[difficulty] = seen
                total += difficulty * anger[seen - 1]
            answers.append(str(total))
        else:
            current[first - 1] = second
    return "\n".join(answers) + "\n" if answers else ""


def render(values, anger, operations):
    parts = [
        str(len(values)),
        " ".join(str(value) for value in values),
        " ".join(str(anger_value) for anger_value in anger),
        str(len(operations)),
    ]
    parts.extend(f"{kind} {first} {second}" for kind, first, second in operations)
    return "\n".join(parts) + "\n"


def random_ranges(rng, count, problem_count):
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


def block_extreme_queries(rng, problem_count, block_width):
    block_total = (problem_count + block_width - 1) // block_width
    groups = [(left_block, right_block)
              for left_block in range(block_total)
              for right_block in range(left_block, block_total)]
    queries = []
    for index in range(MAX_Q // 2):
        left_block, right_block = groups[index % len(groups)]
        left = left_block * block_width + 1 if index % 2 == 0 else min(left_block * block_width + block_width, problem_count)
        right = right_block * block_width + 1 if index % 4 < 2 else min(right_block * block_width + block_width, problem_count)
        right = max(right, left)
        queries.append((1, left, right))
    return queries


def interleave(operations_queries, rng, n, distinct):
    operations = []
    updates_left = MAX_Q // 2
    query_index = 0
    for step in range(MAX_Q):
        if step % 2 == 0 and updates_left > 0:
            operations.append((2, rng.randint(1, n), rng.choice(distinct)))
            updates_left -= 1
        elif query_index < len(operations_queries):
            operations.append(operations_queries[query_index])
            query_index += 1
        else:
            operations.append((2, rng.randint(1, n), rng.choice(distinct)))
            updates_left -= 1
    return operations


def mixed_max_case(seed, distinct):
    rng = random.Random(seed)
    problem_count = MAX_N
    values = [rng.choice(distinct) for _ in range(problem_count)]
    anger = [rng.randint(1, MAX_VALUE) for _ in range(problem_count)]
    queries = random_ranges(rng, MAX_Q // 2, problem_count)
    operations = interleave(queries, rng, problem_count, distinct)
    return render(values, anger, operations)


def static_max_case(seed, distinct):
    rng = random.Random(seed)
    problem_count = MAX_N
    values = [rng.choice(distinct) for _ in range(problem_count)]
    anger = [rng.randint(1, MAX_VALUE) for _ in range(problem_count)]
    queries = random_ranges(rng, MAX_Q, problem_count)
    return render(values, anger, queries)


def block_max_case(seed, distinct):
    rng = random.Random(seed)
    problem_count = MAX_N
    values = [rng.choice(distinct) for _ in range(problem_count)]
    anger = [rng.randint(1, MAX_VALUE) for _ in range(problem_count)]
    queries = block_extreme_queries(rng, problem_count, 3000)
    operations = interleave(queries, rng, problem_count, distinct)
    return render(values, anger, operations)


def update_heavy_case(seed, distinct):
    rng = random.Random(seed)
    problem_count = MAX_N
    values = [rng.choice(distinct) for _ in range(problem_count)]
    anger = [rng.randint(1, MAX_VALUE) for _ in range(problem_count)]
    operations = []
    for step in range(MAX_Q):
        if step % 4 == 0:
            operations.append((2, rng.randint(1, problem_count), rng.choice(distinct)))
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

suite = Suite("HRSIAM", oracle, ROOT)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1\n5\n2\n1\n1 1 1\n",
    "1\n100000\n100000\n1\n1 1 1\n",
    "1\n1\n1\n1\n2 1 1\n",
    "2\n1 1\n1 2\n3\n1 1 2\n1 2 2\n1 1 1\n",
    "3\n5 5 5\n7 2 9\n4\n1 1 3\n2 2 1\n1 1 3\n1 2 2\n",
    "4\n1 2 1 2\n1 1 1 1\n3\n1 1 4\n1 2 3\n1 3 3\n",
])
suite.add_many("03_boundary", [
    render([MAX_VALUE] * MAX_N, [MAX_VALUE] * MAX_N, [(1, 1, MAX_N)]),
    render([1] * MAX_N, [1] * MAX_N, [(1, 1, 1), (1, MAX_N, MAX_N), (1, 1, MAX_N)]),
    render([1, MAX_VALUE], [MAX_VALUE, 1], [(1, 1, 1), (1, 2, 2), (1, 1, 2)]),
    render([MAX_VALUE] * 1000, [1] * 1000, [(2, 1, 1), (2, 1000, MAX_VALUE), (1, 1, 1000)]),
    render([1] * MAX_N, [1] * MAX_N, [(2, 1, MAX_VALUE)] + [(1, 1, 1)] * 3),
    render([MAX_VALUE], [MAX_VALUE], [(1, 1, 1) if index % 2 == 0 else (2, 1, 1 + (index * 7919) % MAX_VALUE)
                                        for index in range(MAX_Q)]),
])
suite.add_many("04_structured", [
    render([7] * 2000, list(range(1, 2001)), random_ranges(random.Random(101), 1500, 2000)),
    render(list(range(1, 2001)), [100000] * 2000, random_ranges(random.Random(102), 1500, 2000)),
    render(list(range(2000, 0, -1)), [99999] * 2000, random_ranges(random.Random(103), 1500, 2000)),
    render([1, 2] * 1000, [7] * 2000, random_ranges(random.Random(104), 1500, 2000)),
    render([(position * 37) % 2000 + 1 for position in range(2000)], [3] * 2000, random_ranges(random.Random(105), 1500, 2000)),
    sorted_blocks_case(106, 2000, 1500),
])
suite.add_many("05_adversarial", [
    ("random_mix", mixed_max_case(501, [17, 101, 1009, 10007, 50021, 77773, 90001, 99991]), 501),
    ("block_extreme", block_max_case(502, [3, 29, 313, 2999, 30011, 60013, 90007, 99991]), 502),
    ("update_heavy", update_heavy_case(503, [13, 199, 2003, 20011, 40009, 60013, 80021, 99991]), 503),
    ("static_mix", static_max_case(504, [5, 101, 1009, 10007, 30011, 60013, 90001, 99991]), 504),
])
suite.random_cases(random_case, seeds=16, per_seed=60)
suite.exhaustive_cases(exhaustive_cases)
suite.add("08_max_input", "max", update_heavy_case(801, [90001, 91009, 92003, 93001, 94009, 95003, 96001, 97003]))
suite.add("09_max_output", "max", render(
    [MAX_VALUE] * MAX_N,
    [MAX_VALUE] * MAX_N,
    [(1, 1 + (index * 37) % 500, MAX_N - (index * 53) % 500) for index in range(MAX_Q)]))
suite.add_many("10_format", [
    "8\r\n1 2 3 3 1 1 2 3\r\n1 2 3 4 5 6 7 8\r\n2\r\n1 3 6\r\n1 1 5\r\n",
    "8\n 1  2 3 3 1 1 2 3 \n1 2 3 4 5 6 7 8\n\n2\n1 3 6\n 1 1 5\n",
    "8\n1 2 3 3 1 1 2 3 \n1 2 3 4 5 6 7 8\n2\n1 3 6\n1 1 5",
    " \n8\n1 2 3 3 1 1 2 3 \n1 2 3 4 5 6 7 8\n2 \n1 3 6\n1 1 5 \n\n",
])
suite.add_many("11_state", [
    render([1, 2, 1, 2, 1, 2, 1, 2, 1, 2], [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
           [(1, 1, 10), (1, 1, 10)] + [(2, 1 + index % 10, 1 + (index * 3) % 4) if index % 2 == 0 else (1, 1, 10)
                                        for index in range(40)] + [(1, 1, 10)]),
    render([5] * 12, [1] * 12, [(1, 1, 12)] * 30),
    render([1, 2, 3, 1, 2, 3] * 5, [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113],
           [(1, 1, 30), (1, 2, 29), (1, 1, 30), (2, 15, 4), (1, 1, 30), (1, 1, 30), (1, 2, 29)]),
])
suite.add_many("12_numeric", [
    render([MAX_VALUE] * MAX_N, [MAX_VALUE] * MAX_N, [(1, 1, MAX_N), (2, 1, 1), (1, 1, MAX_N)]),
    render([1, MAX_VALUE] * 50000, [MAX_VALUE] * MAX_N, [(1, 1, MAX_N), (1, 2, MAX_N - 1), (1, 1, 2)]),
    render(list(range(1, MAX_N + 1)), [MAX_VALUE] * MAX_N, [(1, 1, MAX_N), (1, 50000, 100000)]),
    render([MAX_VALUE], [MAX_VALUE], [(1, 1, 1), (2, 1, MAX_VALUE), (1, 1, 1)]),
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
