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

LETTERS = "abcdefghijklmnopqrstuvwxyz"
SAMPLE = "2 6\ndobarz\nadatak\n"


def oracle(text):
    tokens = text.split()
    row_count = int(tokens[0])
    column_count = int(tokens[1])
    rows = tokens[2:2 + row_count]
    group = [ord(letter) for letter in rows[-1]]
    if len(set(group)) == column_count:
        return f"{row_count - 1}\n"
    for start in range(row_count - 2, -1, -1):
        row = rows[start]
        mapping = {}
        updated = [0] * column_count
        for column_index in range(column_count):
            key = (row[column_index], group[column_index])
            identifier = mapping.get(key)
            if identifier is None:
                identifier = len(mapping)
                mapping[key] = identifier
            updated[column_index] = identifier
        group = updated
        if len(mapping) == column_count:
            return f"{start}\n"
    return "0\n"


assert oracle(SAMPLE) == "0\n"
assert oracle("3 4\nalfa\nbeta\nzeta\n") == "2\n"
assert oracle("4 6\nmrvica\nmrvica\nmarica\nmateja\n") == "1\n"


def document(rows):
    return f"{len(rows)} {len(rows[0])}\n" + "".join(row + "\n" for row in rows)


def columns_of(rows):
    return ["".join(row[index] for row in rows) for index in range(len(rows[0]))]


def has_distinct_columns(rows):
    columns = columns_of(rows)
    return len(set(columns)) == len(columns)


def random_grid(rng, row_count, column_count):
    while True:
        rows = ["".join(rng.choices(LETTERS, k=column_count)) for _ in range(row_count)]
        if has_distinct_columns(rows):
            return rows


def encoded_grid(row_count, column_count, filler):
    encode_rows = 0
    capacity = 1
    while capacity < column_count:
        capacity *= 26
        encode_rows += 1
    rows = []
    for row_index in range(encode_rows):
        unit = 26 ** row_index
        rows.append("".join(LETTERS[(column_index // unit) % 26]
                            for column_index in range(column_count)))
    while len(rows) < row_count:
        rows.append(filler[(len(rows) - encode_rows) % len(filler)])
    return rows


MAX_RNG = random.Random(20261210)
MAX_INPUT = document(random_grid(MAX_RNG, 1000, 1000))
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_ROWS = ["a" * 26] * 999 + [LETTERS]
MAX_OUTPUT = document(MAX_OUTPUT_ROWS)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert MAX_OUTPUT_EXPECTED == "999\n", MAX_OUTPUT_EXPECTED

suite = Suite("ZNANSTVE", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "2 2\nab\ncd\n",
    "2 2\naa\nbc\n",
    "2 2\nab\nac\n",
    "3 4\nalfa\nbeta\nzeta\n",
    "4 6\nmrvica\nmrvica\nmarica\nmateja\n",
])
suite.add_many("03_boundary", [
    document(["".join(LETTERS[index % 26] for index in range(676)),
              "".join(LETTERS[index // 26] for index in range(676))]),
    document(["ab"] * 1000),
    "2 2\nqq\nqr\n",
    document(["aa"] * 999 + ["ab"]),
    "3 2\naa\nab\nba\n",
])
suite.add_many("04_structured", [
    document(["abc", "abd", "abe"]),
    document(["abe", "abd", "abc"]),
    document(["abc", "abc", "abc", "abc"]),
    document(["abab", "baba", "abba", "baab"]),
    document(["aaxy", "aayz", "abzz"]),
    document(["abcd", "abcd", "abce"]),
])
suite.add_many("05_adversarial", [
    document(["ac"] + ["ab"] * 999),
    document(["bc"] + ["ba"] * 999),
])
suite.random_cases(lambda rng, count: document(
    random_grid(rng, rng.randint(2, 20), rng.randint(2, 40))),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    pairs = [(first, second) for first in "ab" for second in "ab"]
    for first in pairs:
        for second in pairs:
            rows = [first[0] + second[0], first[1] + second[1]]
            if has_distinct_columns(rows):
                cases.append(document(rows))
    for first in pairs:
        for second in pairs:
            for third in pairs:
                if len({first, second, third}) == 3:
                    rows = [first[0] + second[0] + third[0],
                            first[1] + second[1] + third[1]]
                    cases.append(document(rows))
    for index, text in enumerate(cases):
        yield f"g{index:03d}", text


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_grid", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "max_answer", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2   6 \n dobarz \n adatak \n",
    "2\t6\n\ndobarz\n\nadatak\n",
    "02 6\ndobarz\nadatak\n",
    "\n\n2 6\n\ndobarz\n\nadatak\n\n",
])
suite.add_many("11_state", [
    document(["abcd", "abcd", "abcd"]),
    document(["ab", "cd", "ab", "cd"]),
    document(["abc", "def", "abc", "def", "abc"]),
])
suite.add_many("12_numeric", [
    document(["".join(LETTERS[(row_index + column_index) % 26]
                      for column_index in range(26)) for row_index in range(1000)]),
    document(["ab"] + ["ba"] * 999),
    document(["".join(LETTERS[index % 26] for index in range(676)),
              "".join(LETTERS[index // 26] for index in range(676)),
              "a" * 676]),
])
suite.add("13_long_run", "repeated_filler",
          document(encoded_grid(1000, 1000,
                                ["".join(LETTERS[(offset + index) % 26]
                                         for index in range(1000))
                                 for offset in range(3)])))
suite.add("14_extreme", "combined_maxima",
          document(encoded_grid(1000, 1000, ["a" * 1000])))
suite.add("15_envelope", "no_final_newline", "2 6\ndobarz\nadatak", raw=True)
suite.add("15_envelope", "tabs", "2\t6\ndobarz\nadatak\n")
suite.add("15_envelope", "trailing_spaces", "2 6 \r\ndobarz \r\nadatak \r\n")
suite.skip("16_recursion", "the solution is iterative: one pass over rows plus one string sort")
suite.skip("17_memory", "the grid is at most 1000x1000 letters, about 1 MB, far below 1536 MB")
suite.skip("18_precision", "all arithmetic is integer row and column indices, with no floating point")
suite.skip("19_collision", "columns are ordered by std::sort on strings, with no hash container")
suite.skip("20_heuristic_trap", "the longest common suffix gives the exact answer by construction")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
