#!/usr/bin/env python3
import bisect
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


def build_positions(values):
    positions = {}
    for index, value in enumerate(values):
        positions.setdefault(value, []).append(index)
    return positions


def oracle(text):
    tokens = [int(value) for value in text.split()]
    element_count = tokens[0]
    query_count = tokens[1]
    values = tokens[2:2 + element_count]
    cursor = 2 + element_count
    positions = build_positions(values)
    answers = []
    for _ in range(query_count):
        left = tokens[cursor] - 1
        right = tokens[cursor + 1]
        factor = tokens[cursor + 2]
        cursor += 3
        span = right - left
        required = (span + factor - 1) // factor
        if required <= 1:
            answers.append("YES")
            continue
        found = False
        for where in positions.values():
            if bisect.bisect_right(where, right - 1) - bisect.bisect_left(where, left) >= required:
                found = True
                break
        answers.append("YES" if found else "NO")
    return "\n".join(answers) + "\n"


def brute(text):
    tokens = [int(value) for value in text.split()]
    element_count = tokens[0]
    query_count = tokens[1]
    values = tokens[2:2 + element_count]
    cursor = 2 + element_count
    answers = []
    for _ in range(query_count):
        left = tokens[cursor]
        right = tokens[cursor + 1]
        factor = tokens[cursor + 2]
        cursor += 3
        span = right - left + 1
        required = (span + factor - 1) // factor
        counts = {}
        for value in values[left - 1:right]:
            counts[value] = counts.get(value, 0) + 1
        answers.append("YES" if max(counts.values()) >= required else "NO")
    return "\n".join(answers) + "\n"


SAMPLE = """8 3
1 4 2 3 2 2 5 3
2 6 2
1 8 2
1 8 3
"""
SAMPLE_OUT = "YES\nNO\nYES\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1 1\n1\n1 1 1\n") == "YES\n"
assert oracle("2 1\n1 2\n1 2 1\n") == "NO\n"
assert oracle("3 1\n1 1 1\n1 3 1\n") == "YES\n"
assert oracle("4 1\n1 2 3 4\n1 4 2\n") == "NO\n"
check_rng = random.Random(909)
for _ in range(120):
    size = check_rng.randint(1, 30)
    query_count = check_rng.randint(1, 40)
    values = [check_rng.randint(1, 4) for _ in range(size)]
    lines = [f"{size} {query_count}", " ".join(str(value) for value in values)]
    for _ in range(query_count):
        left = check_rng.randint(1, size)
        right = check_rng.randint(left, size)
        lines.append(f"{left} {right} {check_rng.randint(1, 6)}")
    check_text = "\n".join(lines) + "\n"
    assert oracle(check_text) == brute(check_text)


def render(values, queries):
    return (f"{len(values)} {len(queries)}\n" +
            " ".join(str(value) for value in values) + "\n" +
            "".join(f"{left} {right} {factor}\n" for left, right, factor in queries))


def add_named(cls, items):
    for label, text in items:
        suite.add(cls, label, text)


suite = Suite("KDOMINO", oracle, ROOT, level=2,
              max_input_bytes=1, max_output_bytes=1,
              max_total_bytes=112 * 1024 * 1024)
suite.sample(SAMPLE)

add_named("02_tiny", [
    ("one_element", render([7], [(1, 1, 1), (1, 1, 2), (1, 1, 31)])),
    ("two_elements", render([1, 2], [(1, 2, 1), (1, 2, 2), (2, 2, 1)])),
    ("three_equal", render([3, 3, 3], [(1, 3, 1), (1, 3, 2), (1, 3, 3)])),
    ("all_distinct", render([1, 2, 3, 4], [(1, 4, 1), (1, 4, 2), (1, 4, 3)])),
])

add_named("03_boundary", [
    ("max_values", render([2 ** 31 - 1] * 10 + [1] * 10,
                          [(1, 20, 1), (1, 20, 2), (1, 20, 20)])),
    ("max_factor", render([5, 5, 6], [(1, 3, 2 ** 31 - 1), (1, 3, 1)])),
    ("single_positions", render([1, 2, 3, 2, 1],
                                [(1, 1, 1), (5, 5, 1), (2, 4, 1), (2, 4, 3)])),
    ("full_range", render([1] * 200000,
                          [(1, 200000, 1), (1, 200000, 2), (1, 200000, 200000)])),
])

structured_rng = random.Random(9201)
add_named("04_structured", [
    ("sorted", render(list(range(1, 101)), [(1, 100, 1), (1, 100, 2), (50, 100, 3)])),
    ("reverse", render(list(range(100, 0, -1)), [(1, 100, 1), (1, 100, 50)])),
    ("all_equal", render([42] * 1000, [(1, 1000, 1), (1, 1000, 2), (500, 1000, 3)])),
    ("duplicates", render([index % 7 for index in range(1000)],
                          [(1, 1000, 1), (1, 1000, 2), (1, 1000, 7)])),
    ("alternating", render([1, 2] * 500, [(1, 1000, 2), (2, 999, 2), (1, 1000, 3)])),
    ("clustered", render([1] * 300 + [2] * 300 + [3] * 400,
                         [(1, 1000, 1), (1, 600, 2), (301, 1000, 2)])),
])

adversarial_rng = random.Random(9301)
adversarial = []
for pattern in range(4):
    values = [1 + (index % 2) for index in range(20000)]
    queries = []
    for index in range(50000):
        if pattern == 0:
            left = 1
            right = 20000
        elif pattern == 1:
            left = index % 20000 + 1
            right = 20000 if index % 2 == 0 else left
        elif pattern == 2:
            left = 1
            right = index % 20000 + 1
        else:
            left = adversarial_rng.randint(1, 20000)
            right = adversarial_rng.randint(left, 20000)
        queries.append((left, right, 2))
    adversarial.append(render(values, queries))
add_named("05_adversarial", [(f"a{index:02d}", text)
                             for index, text in enumerate(adversarial)])

random_rng = random.Random(20261204)
for seed in range(32):
    block_rng = random.Random(790000 + seed * 7919)
    size = block_rng.randint(1, 300)
    query_count = block_rng.randint(20, 300)
    values = [block_rng.randint(1, 5) for _ in range(size)]
    queries = []
    for _ in range(query_count):
        left = block_rng.randint(1, size)
        right = block_rng.randint(left, size)
        queries.append((left, right, block_rng.randint(1, 8)))
    suite.add("06_random", f"s{seed:02d}", render(values, queries), seed=seed)


def exhaustive_blocks():
    for size in range(1, 7):
        for pattern in range(2 ** size):
            values = [1 + ((pattern >> position) & 1) for position in range(size)]
            queries = []
            for left in range(1, size + 1):
                for right in range(left, size + 1):
                    for factor in range(1, size + 2):
                        queries.append((left, right, factor))
            yield f"n{size}p{pattern:02d}", render(values, queries)


suite.exhaustive_cases(exhaustive_blocks)

max_rng = random.Random(940001)
max_values = [1 + (index % 2) for index in range(200000)]
max_queries = []
for _ in range(200000):
    left = max_rng.randint(1, 200000)
    right = max_rng.randint(left, 200000)
    max_queries.append((left, right, max_rng.randint(1, 3)))
max_input_text = render(max_values, max_queries)
suite.add("08_max_input", "binary_random", max_input_text, expected=oracle(max_input_text))

output_queries = []
for index in range(200000):
    left = index % 200000 + 1
    output_queries.append((left, 200000, 1))
max_output_text = render(max_values, output_queries)
max_output_expected = oracle(max_output_text)
suite.add("09_max_output", "all_yes", max_output_text, expected=max_output_expected)

format_base = "4 3\n1 2 3 2\n1 4 2\n2 3 1\n1 4 4\n"
suite.add("10_format", "crlf", format_base.replace("\n", "\r\n"), raw=True)
suite.add("10_format", "tabs", format_base.replace(" ", "\t"), raw=True)
suite.add("10_format", "spaces", "  4   3 \n1  2   3 2 \n1 4  2\n 2 3 1 \n1  4 4\n", raw=True)
suite.add("10_format", "no_final_newline", format_base.rstrip("\n"), raw=True)
suite.add("10_format", "blank_runs", "\n\n4 3\n\n1 2 3 2\n\n1 4 2\n2 3 1\n\n1 4 4\n\n", raw=True)

suite.add("11_state", "repeat_block", render([1, 2, 1, 2, 1, 2, 1, 2],
                                              [(1, 8, 2)] * 100))
suite.add("11_state", "same_query", render([1] * 1000, [(1, 1000, 1)] * 100))
suite.add("11_state", "mixed_blocks", render([index % 3 for index in range(999)],
                                             [(1, 999, 1), (1, 999, 3), (500, 999, 2)] * 30))

add_named("12_numeric", [
    ("max_value_full", render([2 ** 31 - 1] * 1000,
                              [(1, 1000, 1), (1, 1000, 2), (1, 1000, 1000)])),
    ("max_factor", render([1, 1, 1, 2], [(1, 4, 2 ** 31 - 1), (1, 4, 1)])),
    ("long_repeat", render([7] * 200000, [(1, 200000, 1), (1, 200000, 100000)])),
])

long_rng = random.Random(950001)
long_values = [1 + (index % 2) for index in range(200000)]
long_queries = []
for index in range(200000):
    if index % 2 == 0:
        left = long_rng.randint(1, 200000)
        right = long_rng.randint(left, 200000)
    else:
        left = index % 200000 + 1
        right = 200000
    long_queries.append((left, right, 2 + index % 2))
long_text = render(long_values, long_queries)
suite.add("13_long_run", "max_mixed", long_text, expected=oracle(long_text))

extreme_rng = random.Random(950002)
extreme_values = [1 + (index % 26) for index in range(200000)]
extreme_queries = []
for index in range(200000):
    left = extreme_rng.randint(1, 200000)
    right = extreme_rng.randint(left, 200000)
    extreme_queries.append((left, right, 2))
extreme_text = render(extreme_values, extreme_queries)
suite.add("14_extreme", "max_answers", extreme_text, expected=oracle(extreme_text))

suite.add("15_envelope", "crlf_no_newline",
          "4 3\r\n1 2 3 2\r\n1 4 2\r\n2 3 1\r\n1 4 4", raw=True)
suite.add("15_envelope", "leading_zeros",
          "0004 0003\n0001 0002 0003 0002\n0001 0004 0002\n0002 0003 0001\n0001 0004 0004\n",
          raw=True)
suite.add("15_envelope", "tabs_and_blank_lines",
          "\n\n\t4 3\n\t1 2 3 2\n\t1 4 2\n\n2 3 1\n\t1 4 4\n\n", raw=True)

suite.skip("16_recursion", "The Mo sweep updates one frequency at a time in a flat loop; the statement has no recursion, tree or chain to overflow.")
suite.add("17_memory", "max_distinct",
          render([2 ** 31 - 1 - index for index in range(200000)],
                 [(1, 200000, 200000), (1, 200000, 1), (100000, 200000, 100000)]))
suite.skip("18_precision", "All values and query arithmetic are exact 32-bit and 64-bit integers; the statement has no floating-point quantity.")
suite.skip("19_collision", "Sorting and binary search replace every hash lookup, so a deliberately colliding key set cannot change the running time.")
suite.skip("20_heuristic_trap", "The answer is an exact maximum frequency comparison over every value; no greedy or approximate choice exists.")

suite.max_input_bytes = len(max_input_text.encode("utf-8"))
suite.max_output_bytes = len(max_output_expected.encode("utf-8"))
report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
