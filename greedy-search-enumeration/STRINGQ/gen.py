#!/usr/bin/env python3
import math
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

MODULUS = 106109099
MAX_LENGTH = 50000
MAX_QUERIES = 2000


def palindrome_permutation_count(letters):
    counts = {}
    for letter in letters:
        counts[letter] = counts.get(letter, 0) + 1
    odd = 0
    for count in counts.values():
        if count % 2:
            odd += 1
    if odd > 1:
        return 0
    half = len(letters) // 2
    result = 1
    remaining = half
    for count in counts.values():
        choose = count // 2
        if choose:
            result *= math.comb(remaining, choose)
            remaining -= choose
    return result % MODULUS


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    answers = []
    for _ in range(case_count):
        current = list(tokens[position])
        position += 1
        query_count = int(tokens[position])
        position += 1
        for _ in range(query_count):
            kind = tokens[position]
            left = int(tokens[position + 1]) - 1
            right = int(tokens[position + 2]) - 1
            position += 3
            if kind == 'U':
                current[left:right + 1] = sorted(current[left:right + 1])
            else:
                answers.append(str(palindrome_permutation_count(
                    current[left:right + 1])))
        answers.append(''.join(current))
    return "\n".join(answers) + "\n"


def rendered(cases):
    lines = [str(len(cases))]
    for current, queries in cases:
        lines.append(current)
        lines.append(str(len(queries)))
        lines.extend(f"{kind} {left} {right}" for kind, left, right in queries)
    return "\n".join(lines) + "\n"


SAMPLE = """2
nittirichy
3
Q 2 5
U 1 4
Q 1 5
shabba
5
Q 2 3
Q 2 6
U 1 4
Q 2 5
Q 1 6
"""
SAMPLE_OUT = """2
2
inttirichy
0
2
0
0
abhsba
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert palindrome_permutation_count("itti") == 2
assert palindrome_permutation_count("ha") == 0
assert palindrome_permutation_count("aaaa") == 1
assert palindrome_permutation_count("abcabc") == 6

suite = Suite("STRINGQ", oracle, ROOT, level=2,
              max_input_bytes=800000, max_output_bytes=520000)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    rendered([('a', [('Q', 1, 1)])]),
    rendered([('ab', [('Q', 1, 2), ('Q', 2, 2), ('U', 1, 2)])]),
    rendered([('aabb', [('Q', 1, 4), ('U', 2, 4), ('Q', 2, 4)])]),
    rendered([('zzzz', [('Q', 1, 4), ('U', 1, 4), ('Q', 2, 3)])]),
    rendered([('abcabc', [('Q', 2, 5), ('U', 3, 6), ('Q', 2, 5)])]),
    rendered([('a', [('U', 1, 1), ('Q', 1, 1), ('U', 1, 1)])]),
    rendered([('ab', [('Q', 1, 1), ('Q', 2, 2), ('Q', 1, 2)])]),
    rendered([('abc', [('Q', 1, 3), ('U', 1, 3), ('Q', 1, 3)])]),
])

suite.add_many("03_boundary", [
    rendered([('a', [('Q', 1, 1), ('U', 1, 1)])]),
    rendered([('a' * MAX_LENGTH, [('Q', 1, MAX_LENGTH), ('Q', 25000, 25000),
                                  ('Q', 1, 2)])]),
    rendered([('ab' * (MAX_LENGTH // 2), [('Q', 1, MAX_LENGTH),
                                          ('U', 1, MAX_LENGTH),
                                          ('Q', 1, MAX_LENGTH)])]),
    rendered([('a' * (MAX_LENGTH - 1), [('Q', 1, MAX_LENGTH - 1),
                                        ('U', 2, MAX_LENGTH - 1),
                                        ('Q', 1, MAX_LENGTH - 1)])]),
    rendered([('a' * MAX_LENGTH, [('Q', 1, 1), ('Q', MAX_LENGTH, MAX_LENGTH)])]),
    rendered([('abcde' * 10000, [('Q', 1, 5), ('U', 1, 50000),
                                 ('Q', 1, 50000)])]),
    rendered([('a' * 10000, [('Q', 1, 10000), ('U', 5000, 10000),
                             ('Q', 1, 10000)])]),
    rendered([('ab' * 25000, [('Q', 1, MAX_LENGTH), ('Q', 2, MAX_LENGTH),
                              ('U', 1, MAX_LENGTH)])]),
])

suite.add_many("04_structured", [
    rendered([('a' * 20, [('Q', 1, 20), ('U', 1, 20), ('Q', 1, 20)])]),
    rendered([('ab' * 10, [('Q', 1, 20), ('U', 1, 10), ('Q', 1, 20)])]),
    rendered([('abc' * 7, [('Q', 1, 21), ('U', 5, 15), ('Q', 1, 21)])]),
    rendered([('abcdefghij' * 5, [('Q', 1, 50), ('U', 1, 50), ('Q', 1, 50)])]),
    rendered([('zyxwvutsrq' * 5, [('Q', 1, 50), ('U', 1, 50), ('Q', 1, 50)])]),
    rendered([('aabbccddee' * 5, [('Q', 1, 50), ('U', 11, 20), ('Q', 1, 50)])]),
    rendered([('a' * 25 + 'b' * 25, [('Q', 1, 50), ('Q', 26, 50),
                                     ('U', 1, 25), ('Q', 1, 50)])]),
    rendered([('ab' * 25, [('Q', 2, 49), ('U', 1, 50), ('Q', 1, 50)])]),
])

suite.add_many("05_adversarial", [
    rendered([('abcde' * 1000, [('U', 1, 5000), ('Q', 1, 5000)] * 1000)]),
    rendered([('a' * 5000, [('Q', 1, 5000), ('U', 1, 5000)] * 1000)]),
    rendered([('ab' * 2500, [('Q', 1, 5000), ('Q', 2, 5000)] * 1000)]),
    rendered([('abcdefghij' * 500, [('Q', 1, 100), ('U', 1, 100)] * 1000)]),
    rendered([('z' * 5000, [('Q', 1, 5000)] * 2000)]),
])


def random_block(rng, per_seed):
    cases = []
    for _ in range(per_seed):
        length = rng.randint(1, 60)
        current = ''.join(rng.choice('abcdef') for _ in range(length))
        queries = []
        for _ in range(20):
            left = rng.randint(1, length)
            if rng.random() < 0.5:
                right = min(length, left + rng.randint(0, 8))
                queries.append(('Q', left, right))
            else:
                right = rng.randint(left, length)
                queries.append(('U', left, right))
        cases.append((current, queries))
    return rendered(cases)


suite.random_cases(random_block, seeds=32, per_seed=5)


def exhaustive_cases():
    import itertools
    for length in (1, 2, 3):
        for letters in itertools.product('ab', repeat=length):
            current = ''.join(letters)
            yield (f"n{length}_" + current,
                   rendered([(current, [('Q', 1, length), ('U', 1, length),
                                        ('Q', 1, length)])]))


suite.exhaustive_cases(exhaustive_cases)

max_cases = []
for index in range(10):
    current = ''.join(chr(97 + (index + position) % 6)
                      for position in range(MAX_LENGTH))
    queries = []
    for query_index in range(MAX_QUERIES):
        left = 1 + (query_index * 37 + index) % (MAX_LENGTH - 10)
        queries.append(('Q', left, left + 4))
        left = 1 + (query_index * 53 + index) % (MAX_LENGTH - 10)
        queries[-1] = ('Q', left, left + 4)
    max_cases.append((current, queries))
suite.add("08_max_input", "ten_max_cases_short_queries", rendered(max_cases))

output_cases = []
for index in range(10):
    current = ''.join(chr(97 + (index * 3 + position) % 7)
                      for position in range(MAX_LENGTH))
    output_cases.append((current, [('Q', 1, MAX_LENGTH)]))
suite.add("09_max_output", "ten_max_strings", rendered(output_cases))

suite.add_many("10_format", [
    "2\r\nnittirichy\r\n3\r\nQ 2 5\r\nU 1 4\r\nQ 1 5\r\nshabba\r\n5\r\nQ 2 3\r\nQ 2 6\r\nU 1 4\r\nQ 2 5\r\nQ 1 6\r\n",
    "2\n nittirichy \n 3 \n Q 2 5 \n U 1 4 \n Q 1 5 \n shabba \n 5 \n Q 2 3 \n Q 2 6 \n U 1 4 \n Q 2 5 \n Q 1 6 \n",
    "2\tnittirichy\t3\nQ\t2\t5\nU\t1\t4\nQ\t1\t5\nshabba\t5\nQ\t2\t3\nQ\t2\t6\nU\t1\t4\nQ\t2\t5\nQ\t1\t6\n",
    "\n2\n\nnittirichy\n\n3\n\nQ 2 5\n\nU 1 4\n\nQ 1 5\n\nshabba\n\n5\n\nQ 2 3\n\nQ 2 6\n\nU 1 4\n\nQ 2 5\n\nQ 1 6\n\n",
])

suite.add_many("11_state", [
    rendered([('aabb', [('Q', 1, 4), ('U', 1, 4), ('Q', 1, 4)] * 5)]),
    rendered([('abcabc', [('U', 1, 3), ('Q', 1, 6)] * 5)]),
    rendered([('aaaa', [('U', 2, 3), ('Q', 1, 4)] * 5)]),
    rendered([('ab', [('Q', 1, 2), ('U', 1, 2)] * 10)]),
])

suite.add_many("12_numeric", [
    rendered([('a' * MAX_LENGTH, [('Q', 1, MAX_LENGTH)])]),
    rendered([('ab' * 25000, [('Q', 1, MAX_LENGTH), ('U', 1, 2),
                              ('Q', 1, MAX_LENGTH)])]),
    rendered([('a' * 49999 + 'b', [('Q', 1, MAX_LENGTH)])]),
    rendered([(('abcdefghijklmnopqrstuvwxyz' * 1923)[:49999] + 'a',
               [('Q', 1, MAX_LENGTH)])]),
    rendered([('a' * 25000 + 'b' * 25000, [('Q', 1, MAX_LENGTH),
                                          ('Q', 1, 25000),
                                          ('Q', 25001, MAX_LENGTH)])]),
])

long_cases = []
for index in range(10):
    current = ''.join(chr(97 + (index * 5 + position) % 11)
                      for position in range(MAX_LENGTH))
    queries = []
    for query_index in range(MAX_QUERIES):
        left = 1 + (query_index * 97 + index) % (MAX_LENGTH - 100)
        queries.append(('U', left, left + 99))
    long_cases.append((current, queries))
suite.add("13_long_run", "ten_max_cases_thousand_updates", rendered(long_cases))

extreme_cases = []
for index in range(10):
    current = ''.join(chr(97 + (index * 7 + position) % 13)
                      for position in range(MAX_LENGTH))
    queries = []
    for query_index in range(MAX_QUERIES):
        left = 1 + (query_index * 89 + index) % (MAX_LENGTH - 200)
        if query_index % 2:
            queries.append(('Q', left, left + 199))
        else:
            queries.append(('U', left, left + 199))
    extreme_cases.append((current, queries))
suite.add("14_extreme", "ten_max_cases_mixed_queries", rendered(extreme_cases))

suite.add("15_envelope", "no_final_newline",
          "1\nabc\n2\nQ 1 3\nU 1 3", raw=True)
suite.add("15_envelope", "tabs",
          "1\tabc\t2\nQ\t1\t3\nU\t1\t3\n", raw=True)
suite.add("15_envelope", "crlf",
          "1 abc 2\r\nQ 1 3\r\nU 1 3\r\n", raw=True)
suite.add("15_envelope", "leading_zeros",
          "0001\nabc\n0002\nQ 0001 0003\nU 0001 0003\n", raw=True)
suite.add("15_envelope", "blank_lines",
          "\n\n1\n\nabc\n\n2\n\nQ 1 3\n\nU 1 3\n\n", raw=True)

memory_cases = []
for index in range(10):
    current = ''.join(chr(97 + (index + position * 3) % 5)
                      for position in range(MAX_LENGTH))
    memory_cases.append((current, [('Q', 1, MAX_LENGTH)] * 100))
suite.add("17_memory", "ten_max_tables", rendered(memory_cases))

suite.skip("16_recursion", "The updates are counting sorts over a flat string and the counts use a loop over twenty-six letters; the statement defines no recursion.")
suite.skip("18_precision", "Every count is an integer modulo a fixed prime; the statement has no floating-point quantity.")
suite.skip("19_collision", "Letters are indexed in a fixed twenty-six counter array; the statement has no hash container or key family.")
suite.skip("20_heuristic_trap", "The palindrome count is a closed multinomial formula computed exactly; the statement offers no greedy choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
