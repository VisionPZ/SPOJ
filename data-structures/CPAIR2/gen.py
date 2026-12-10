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

MAX_N = 50000
MAX_M = 50000
MAX_VALUE = 100000
SAMPLE = """3 1 2
1 2 3
1 3
"""


def parse(text):
    tokens = text.split()
    cursor = 0
    element_count = int(tokens[cursor])
    query_count = int(tokens[cursor + 1])
    difference_limit = int(tokens[cursor + 2])
    cursor += 3
    values = [int(token) for token in tokens[cursor:cursor + element_count]]
    cursor += element_count
    queries = []
    for _ in range(query_count):
        left = int(tokens[cursor]) - 1
        right = int(tokens[cursor + 1]) - 1
        cursor += 2
        queries.append((left, right))
    return element_count, query_count, difference_limit, values, queries


def pair_count(values, left, right, difference_limit):
    segment = sorted(values[left:right + 1])
    close_pairs = 0
    following = 0
    for index, value in enumerate(segment):
        if following < index + 1:
            following = index + 1
        while following < len(segment) and segment[following] - value < difference_limit:
            following += 1
        close_pairs += following - index - 1
    total_pairs = len(segment) * (len(segment) - 1) // 2
    return total_pairs - close_pairs


def oracle(text):
    element_count, query_count, difference_limit, values, queries = parse(text)
    answers = [str(pair_count(values, left, right, difference_limit))
               for left, right in queries]
    return "\n".join(answers) + "\n"


def render(values, queries, difference_limit):
    lines = [f"{len(values)} {len(queries)} {difference_limit}",
             " ".join(str(value) for value in values)]
    lines.extend(f"{left} {right}" for left, right in queries)
    return "\n".join(lines) + "\n"


def total_pair_answers(queries):
    answers = [str((right - left + 1) * (right - left) // 2) for left, right in queries]
    return "\n".join(answers) + "\n"


def random_queries(rng, element_count, query_count):
    queries = []
    for _ in range(query_count):
        left = rng.randint(1, element_count)
        right = rng.randint(left, element_count)
        queries.append((left, right))
    return queries


def random_block(rng, per_seed):
    element_count = rng.randint(20, 120)
    query_count = per_seed
    difference_limit = rng.choice([1, 2, 3, 10, 100, 1000, 50000, 100000])
    values = [rng.randint(1, MAX_VALUE) for _ in range(element_count)]
    queries = random_queries(rng, element_count, query_count)
    return render(values, queries, difference_limit)


def exhaustive_blocks():
    for length in range(1, 5):
        for code in range(3 ** length):
            digits = []
            remaining = code
            for _ in range(length):
                digits.append(remaining % 3 + 1)
                remaining //= 3
            queries = [(left + 1, right + 1)
                       for left in range(length) for right in range(left, length)]
            yield f"n{length}c{code:03d}", render(digits, queries, 2)


assert oracle(SAMPLE) == "1\n"
assert oracle("2 1 1 5 5 1 2\n") == "0\n"
assert oracle("3 1 100 4 8 15 1 3\n") == "0\n"
assert oracle("4 1 3 1 1 4 5 1 4\n") == "4\n"
assert oracle("2 1 0 7 7 1 2\n") == "1\n"

suite = Suite("CPAIR2", oracle, ROOT, level=2,
              max_input_bytes=900000, max_output_bytes=600000)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    render([7], [(1, 1)], 1),
    render([7], [(1, 1)], 100000),
    render([1, 100000], [(1, 2)], 99999),
    render([1, 100000], [(1, 2)], 100000),
    render([5, 5], [(1, 2)], 1),
    render([5, 5], [(1, 2)], 2),
])
suite.add_many("03_boundary", [
    render([1] * 100, [(1, 100)], 1),
    render([MAX_VALUE] * 100, [(1, 100)], 1),
    render([1, MAX_VALUE] * 50, [(1, 100)], MAX_VALUE),
    render(list(range(1, 101)), [(1, 100), (1, 1), (100, 100), (50, 51)], 100),
    render([1, 2, 3], [(1, 2), (2, 3), (1, 3)], 3),
])
suite.add_many("04_structured", [
    render(list(range(1, 201)), random_queries(random.Random(1), 200, 100), 50),
    render(list(range(200, 0, -1)), random_queries(random.Random(2), 200, 100), 50),
    render([17] * 200, random_queries(random.Random(3), 200, 100), 1),
    render([index % 7 + 1 for index in range(200)], random_queries(random.Random(4), 200, 100), 3),
    render([1 if index % 2 == 0 else MAX_VALUE for index in range(200)],
           random_queries(random.Random(5), 200, 100), 2),
    render([(index * 37) % 1000 + 1 for index in range(200)],
           random_queries(random.Random(6), 200, 100), 100),
])
suite.add_many("05_adversarial", [
    render([1] * 5000, [(1, 5000), (2500, 5000), (1, 2500)] * 100, 2),
    render(list(range(1, 5001)), [(1, 5000), (2, 5000), (1, 4999)] * 100, 1),
    render([1 if index % 2 == 0 else MAX_VALUE for index in range(5000)],
           [(1, 5000), (1, 2500), (2501, 5000)] * 100, MAX_VALUE),
])
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)

max_rng = random.Random(6001)
max_values = list(range(1, MAX_N + 1))
max_queries = random_queries(max_rng, MAX_N, MAX_M)
max_text = render(max_values, max_queries, 1)
suite.add("08_max_input", "distinct_values", max_text,
          expected=total_pair_answers(max_queries))

out_rng = random.Random(6005)
out_values = list(range(MAX_N, 0, -1))
out_queries = random_queries(out_rng, MAX_N, MAX_M)
suite.add("09_max_output", "long_answers", render(out_values, out_queries, 1),
          expected=total_pair_answers(out_queries))

format_rng = random.Random(6006)
format_values = [format_rng.randint(1, 500) for _ in range(80)]
format_queries = random_queries(format_rng, 80, 30)
format_text = render(format_values, format_queries, 25)
format_answer = oracle(format_text)
suite.add("10_format", "extra_spaces",
          format_text.replace(" ", "   "), expected=format_answer)
suite.add("10_format", "blank_between",
          format_text.replace("\n", "\n\n"), expected=format_answer)
suite.add("10_format", "trailing_spaces",
          "\n".join(line + "   " for line in format_text.splitlines()) + "\n",
          expected=format_answer)
suite.add("10_format", "repeated_queries",
          render(format_values, format_queries * 3, 25),
          expected=format_answer * 3)

state_rng = random.Random(6002)
state_values = [state_rng.randint(1, MAX_VALUE) for _ in range(2000)]
state_queries = [(1, 2000)] * 500 + [(1, 1000)] * 250 + [(1001, 2000)] * 250
suite.add("11_state", "repeated_blocks", render(state_values, state_queries, 500))

numeric_cases = [
    ("diff_exactly_limit", render([1, 2, 3, 4, 5], [(1, 5), (2, 4)], 1)),
    ("all_equal", render([MAX_VALUE] * 1000, random_queries(random.Random(7), 1000, 100), 1)),
    ("value_edges", render([1, MAX_VALUE, 1, MAX_VALUE], [(1, 4), (1, 2), (3, 4)], MAX_VALUE)),
    ("wide_answer", render(list(range(1, 1001)), [(1, 1000)], 100000)),
]
suite.add_many("12_numeric", [text for _, text in numeric_cases])

envelope_rng = random.Random(6003)
envelope_values = [envelope_rng.randint(1, 1000) for _ in range(50)]
envelope_queries = random_queries(envelope_rng, 50, 20)
envelope_text = render(envelope_values, envelope_queries, 10)
envelope_answer = oracle(envelope_text)
suite.add("15_envelope", "no_newline", envelope_text.rstrip("\n"), raw=True,
          expected=envelope_answer)
suite.add("15_envelope", "crlf", envelope_text.replace("\n", "\r\n"), raw=True,
          expected=envelope_answer)
suite.add("15_envelope", "tabs", envelope_text.replace(" ", "\t"), raw=True,
          expected=envelope_answer)
suite.add("15_envelope", "leading_zeros",
          "0003 0001 0002\n0001 0002 0003\n0001 0003\n", raw=True,
          expected="1\n")
suite.add("15_envelope", "blank_lines",
          "\n" + envelope_text.replace("\n", "\n\n") + "\n", raw=True,
          expected=envelope_answer)

long_queries = [(1, MAX_N)] * MAX_M
long_text = render(max_values, long_queries, 1)
suite.add("13_long_run", "full_range_repeat", long_text,
          expected=total_pair_answers(long_queries))

extreme_rng = random.Random(6004)
extreme_values = [(index * 7919) % MAX_VALUE + 1 for index in range(MAX_N)]
extreme_queries = random_queries(extreme_rng, MAX_N, MAX_M)
extreme_text = render(extreme_values, extreme_queries, 1)
suite.add("14_extreme", "max_combined", extreme_text,
          expected=total_pair_answers(extreme_queries))

memory_queries = [(1, MAX_N), (1, 1), (MAX_N, MAX_N)] * 1000
memory_text = render([MAX_VALUE] * MAX_N, memory_queries, 1)
suite.add("17_memory", "full_value_table", memory_text,
          expected="\n".join("0" for _ in memory_queries) + "\n")

collision_queries = [(1, MAX_N)] * 1000
collision_text = render([1] * MAX_N, collision_queries, 1)
suite.add("19_collision", "all_equal_keys", collision_text,
          expected="\n".join("0" for _ in collision_queries) + "\n")

suite.skip("16_recursion", "The solution uses iterative Mo ordering and a flat Fenwick tree; the statement has no recursion.")
suite.skip("18_precision", "Every value, difference limit and answer is an integer; the statement has no floating-point data.")
suite.skip("20_heuristic_trap", "The solution counts every qualifying pair exactly with Mo's algorithm; it makes no greedy or approximate choice.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
