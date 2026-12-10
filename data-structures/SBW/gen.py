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

CODE = "SBW"
MAX_OPERATIONS = 100000
MAX_VALUE = 100000000000000
MAX_OUTPUT_BYTES = 1600000


def parse_cases(text):
    tokens = [int(token) for token in text.split()]
    cursor = 0
    cases = []
    while cursor < len(tokens):
        count = tokens[cursor]
        cursor += 1
        if count == 0:
            break
        operations = []
        for _ in range(count):
            operations.append((tokens[cursor], tokens[cursor + 1], tokens[cursor + 2]))
            cursor += 3
        cases.append(operations)
    return cases


def best_subarray_xor(values):
    best = 0
    for start in range(len(values)):
        running = 0
        for index in range(start, len(values)):
            running ^= values[index]
            if running > best:
                best = running
    return best


def brute_cases(cases):
    lines = []
    for operations in cases:
        lists = {}
        for kind, first, second in operations:
            if kind == 2:
                lists.setdefault(first, []).append(second)
            elif kind == 1:
                for key in [key for key in lists if first <= key <= second]:
                    del lists[key]
            else:
                best = 0
                for key, values in lists.items():
                    if first <= key <= second:
                        candidate = best_subarray_xor(values)
                        if candidate > best:
                            best = candidate
                lines.append(str(best))
    return "\n".join(lines) + ("\n" if lines else "")


def single_list_cases(cases):
    lines = []
    for operations in cases:
        key = None
        prefixes = [0]
        prefix = 0
        best = 0
        for kind, first, second in operations:
            if kind == 2:
                if key is None:
                    key = first
                if first == key:
                    prefix ^= second
                    for earlier in prefixes:
                        candidate = prefix ^ earlier
                        if candidate > best:
                            best = candidate
                    prefixes.append(prefix)
            elif kind == 1:
                if key is not None and first <= key <= second:
                    prefixes = [0]
                    prefix = 0
                    best = 0
            else:
                if key is not None and first <= key <= second:
                    lines.append(str(best))
                else:
                    lines.append("0")
    return "\n".join(lines) + ("\n" if lines else "")


def oracle(text):
    cases = parse_cases(text)
    operations = [operation for case in cases for operation in case]
    if not any(kind == 0 for kind, _, _ in operations):
        return ""
    keys = {first for kind, first, _ in operations if kind == 2}
    if len(keys) <= 1:
        return single_list_cases(cases)
    if len(operations) <= 5000:
        return brute_cases(cases)
    raise ValueError("oracle cannot handle this shape")


def case_text(operations):
    return str(len(operations)) + "\n" + "".join(
        f"{kind} {first} {second}\n" for kind, first, second in operations)


def block(cases):
    return "".join(case_text(case) for case in cases) + "0\n"


SAMPLE = """14
2 2 1
2 2 2
2 2 1
2 2 1
2 2 2
2 3 1
2 3 2
2 3 7
0 1 2
0 2 3
1 3 3
0 1 3
1 1 3
0 1 3
0
"""
SAMPLE_OUT = "3\n7\n3\n0\n"
assert oracle(SAMPLE) == SAMPLE_OUT

rng_check = random.Random(707)
for _ in range(300):
    count = rng_check.randrange(1, 25)
    operations = []
    for _ in range(count):
        kind = rng_check.randrange(3)
        first = rng_check.randrange(0, 6)
        second = rng_check.randrange(0, 6)
        if first > second:
            first, second = second, first
        if kind == 2:
            operations.append((2, first, rng_check.randrange(0, 32)))
        else:
            operations.append((kind, first, second))
    text = block([operations])
    assert oracle(text) == brute_cases([operations])

max_operations = [(2, MAX_VALUE - index, MAX_VALUE - index) for index in range(MAX_OPERATIONS)]
max_text = block([max_operations])

suite = Suite(CODE, oracle, ROOT, level=2,
              max_input_bytes=len(max_text), max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    block([[(0, 0, 0)]]),
    block([[(2, 0, 5), (0, 0, 0)]]),
    block([[(2, 0, 5), (1, 0, 0), (0, 0, 0)]]),
    block([[(2, 0, 1), (2, 0, 2), (0, 0, 0)]]),
    block([[(2, 0, 1), (2, 1, 2), (0, 0, 5)]]),
    block([[(2, 0, 0), (0, 0, 0)]]),
])

suite.add_many("03_boundary", [
    block([[(2, MAX_VALUE, MAX_VALUE), (0, 0, MAX_VALUE)]]),
    block([[(2, MAX_VALUE, MAX_VALUE), (1, 0, MAX_VALUE), (0, 0, MAX_VALUE)]]),
    block([[(2, 0, MAX_VALUE), (0, 0, MAX_VALUE)]]),
    block([[(2, 0, 0), (0, 0, MAX_VALUE)]]),
    block([[(1, 0, MAX_VALUE)]]),
])

suite.add_many("04_structured", [
    block([[(2, 5, value) for value in (1, 2, 4, 8, 16, 32, 64)] + [(0, 0, 10)]]),
    block([[(2, 5, value) for value in range(64)] + [(0, 0, 10)]]),
    block([[(2, 5, value) for value in range(63, -1, -1)] + [(0, 0, 10)]]),
    block([[(2, 5, MAX_VALUE - index) for index in range(64)] + [(0, 0, 10)]]),
    block([[(2, 5, 0) for _ in range(64)] + [(0, 0, 10)]]),
])

suite.add("05_adversarial", "many_lists", block([[
    (2, index, (index * 2654435761) % (1 << 46)) for index in range(2500)
] + [
    (0, index, index + 10) for index in range(2500)
]]))
suite.add("05_adversarial", "clear_all", block([[
    (2, index, index) for index in range(1000)
] + [
    (1, 0, 999), (0, 0, 999)
]]))
suite.add("05_adversarial", "reverse_queries", block([[
    (2, index, 1 << (index % 46)) for index in range(1500)
] + [
    (0, 1500 - index, 1500 - index) for index in range(1500)
]]))


def random_block(rng, count):
    cases = []
    for _ in range(5):
        operations = []
        for _ in range(count):
            kind = rng.randrange(3)
            first = rng.randrange(0, 20)
            second = rng.randrange(0, 20)
            if first > second:
                first, second = second, first
            if kind == 2:
                operations.append((2, first, rng.randrange(0, 1 << 46)))
            else:
                operations.append((kind, first, second))
        cases.append(operations)
    return block(cases)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_blocks():
    alphabet = [(2, 0, 1), (2, 0, 2), (1, 0, 1), (0, 0, 0), (0, 0, 1)]
    import itertools
    cases = []
    for chosen in itertools.product(range(len(alphabet)), repeat=3):
        cases.append([alphabet[index] for index in chosen])
    yield "all_triples", block(cases)


suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "all_appends", max_text)

output_value = (1 << 46) + (1 << 45) + 12345
output_operations = [(2, 7, output_value)] + [(0, 7, 7) for _ in range(MAX_OPERATIONS - 1)]
suite.add("09_max_output", "many_queries", block([output_operations]))

for label, text in [
    ("blank", "2\n2 0 1\n\n0 0 0\n0\n"),
    ("spaces", " 2 \n 2  0  1 \n 0  0  0 \n 0 \n"),
    ("tab", "2\n2\t0\t1\n0\t0\t0\n0\n"),
    ("crlf", "2\r\n2 0 1\r\n0 0 0\r\n0\r\n"),
    ("around", "\n\n2\n2 0 1\n0 0 0\n\n0\n\n"),
]:
    suite.add("10_format", label, text, raw=True)

suite.add("11_state", "ten_same",
         block([[(2, 0, 1), (2, 0, 2), (0, 0, 0)]] * 10))
suite.add("11_state", "mixed_cases", block([
    [(2, 0, 5), (0, 0, 0)],
    [(2, 0, 6), (0, 0, 0)],
    [(1, 0, 0), (0, 0, 0)],
] * 5))

suite.add_many("12_numeric", [
    block([[(2, 0, MAX_VALUE), (0, 0, 0)]]),
    block([[(2, 0, MAX_VALUE), (2, 0, MAX_VALUE), (0, 0, 0)]]),
    block([[(2, 0, (1 << 46) - 1), (2, 0, 1 << 45), (0, 0, 0)]]),
    block([[(2, MAX_VALUE, 1), (2, 0, MAX_VALUE), (0, 0, MAX_VALUE)]]),
])

long_operations = [(2, 3, (index * 2654435761) % (1 << 46)) for index in range(1000)]
long_operations += [(0, 3, 3) for _ in range(MAX_OPERATIONS - 1000)]
suite.add("13_long_run", "one_list", block([long_operations]))
suite.add("14_extreme", "one_list_long",
         block([[(2, 9, (index * 40503 + 7) % (1 << 46)) for index in range(2000)] +
                [(0, 9, 9) for _ in range(MAX_OPERATIONS - 2000)]]))

for label, text in [
    ("no_newline", "1\n2 0 1\n0"),
    ("leading_zeros", "02\n02 000 001\n00 000 000\n0\n"),
    ("trailing_spaces", "1\n2 0 1\n0 0 0   \n0\n"),
    ("crlf_no_newline", "1\r\n2 0 1\r\n0 0 0\r\n0"),
]:
    suite.add("15_envelope", label, text, raw=True)

suite.add("17_memory", "max_lists",
         block([[(2, MAX_VALUE - index, index) for index in range(MAX_OPERATIONS)]]))
suite.add("19_collision", "high_bits",
         block([[(2, 0, (1 << 46) ^ (index % 2)) for index in range(2000)] +
                [(0, 0, 0)] * 1000]))
suite.add("20_heuristic_trap", "prefix_beats_element",
         block([[(2, 0, 7), (2, 0, 8), (0, 0, 0)]]))

suite.skip("16_recursion",
           "The trie walk and the segment tree are iterative; the statement exposes no recursive structure.")
suite.skip("18_precision",
           "All list values and answers are exact integers below 2^47; the statement has no floating-point value.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
