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

FURROW_LIMIT = 20000
KIND_LIMIT = 20000


def oracle(text):
    tokens = text.split()
    query_count = int(tokens[0])
    cursor = 1
    furrows = {}
    answers = []
    for _ in range(query_count):
        operation = tokens[cursor]
        first = int(tokens[cursor + 1])
        second = int(tokens[cursor + 2])
        cursor += 3
        if operation == '+':
            furrows[first] = furrows.get(first, 0) | (1 << second)
        elif operation == '-':
            furrows[first] = furrows.get(first, 0) & ~(1 << second)
        else:
            left = furrows.get(first, 0)
            right = furrows.get(second, 0)
            if operation == 'v':
                answers.append((left | right).bit_count())
            elif operation == '^':
                answers.append((left & right).bit_count())
            elif operation == '!':
                answers.append((left ^ right).bit_count())
            else:
                answers.append((left & ~right).bit_count())
    if not answers:
        return ""
    return "\n".join(str(value) for value in answers) + "\n"


def naive(text):
    tokens = text.split()
    query_count = int(tokens[0])
    cursor = 1
    furrows = {}
    answers = []
    for _ in range(query_count):
        operation = tokens[cursor]
        first = int(tokens[cursor + 1])
        second = int(tokens[cursor + 2])
        cursor += 3
        first_set = furrows.setdefault(first, set())
        second_set = furrows.get(second, set())
        if operation == '+':
            first_set.add(second)
        elif operation == '-':
            first_set.discard(second)
        elif operation == 'v':
            answers.append(len(first_set | second_set))
        elif operation == '^':
            answers.append(len(first_set & second_set))
        elif operation == '!':
            answers.append(len(first_set ^ second_set))
        else:
            answers.append(len(first_set - second_set))
    if not answers:
        return ""
    return "\n".join(str(value) for value in answers) + "\n"


SAMPLE = """10
+ 1 4
! 0 2
+ 0 2
\\ 0 2
^ 0 1
v 2 0
+ 2 4
! 2 0
+ 1 0
! 0 2
"""
SAMPLE_OUT = """0
1
0
1
2
2
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert naive(SAMPLE) == SAMPLE_OUT
assert oracle("2\n+ 0 0\n! 0 0\n") == "0\n"
assert oracle("4\n+ 0 5\n+ 1 5\n^ 0 1\n\\ 0 1\n") == "1\n0\n"
assert oracle("3\n+ 3 3\nv 3 9\n! 3 3\n") == "1\n0\n"
assert oracle("3\n+ 0 1\n- 0 1\nv 0 0\n") == "0\n"

check_rng = random.Random(20261203)
for _ in range(400):
    query_count = check_rng.randint(1, 40)
    lines = [str(query_count)]
    for _ in range(query_count):
        operation = check_rng.choice("+-v^!\\")
        if operation in "+-":
            lines.append(f"{operation} {check_rng.randrange(5)} {check_rng.randrange(8)}")
        else:
            lines.append(f"{operation} {check_rng.randrange(5)} {check_rng.randrange(5)}")
    body = "\n".join(lines) + "\n"
    assert oracle(body) == naive(body), body


def case_text(queries):
    return f"{len(queries)}\n" + "".join(query + "\n" for query in queries)


suite = Suite("ADAFUROW", oracle, ROOT, level=2,
              max_input_bytes=4200000, max_output_bytes=1800000)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    case_text(["! 1 0"]),
    case_text(["v 1 0"]),
    case_text(["^ 1 0"]),
    case_text(["\\ 1 0"]),
    case_text(["+ 0 0", "v 0 0"]),
    case_text(["+ 0 0", "! 0 0"]),
    case_text(["+ 0 0", "+ 0 1", "^ 0 0"]),
    case_text(["+ 0 20000", "v 0 1"]),
    case_text(["+ 20000 20000", "v 20000 20000"]),
    case_text(["- 0 0", "v 0 0"]),
])

suite.add_many("03_boundary", [
    case_text(["+ 0 0", "+ 0 1", "+ 0 2", "v 0 0"]),
    case_text(["+ 20000 20000", "- 20000 20000", "v 20000 20000"]),
    case_text(["+ 0 20000", "+ 20000 0", "^ 0 20000"]),
    case_text(["+ 0 0", "+ 20000 0", "! 0 20000", "\\ 0 20000"]),
    case_text(["+ 0 10000", "+ 1 10000", "v 0 1"]),
    case_text(["+ 20000 20000" for _ in range(100)] + ["v 20000 20000"]),
])

suite.add_many("04_structured", [
    case_text([f"+ 0 {kind}" for kind in range(20001)] + ["v 0 0"]),
    case_text([f"+ 0 {kind}" for kind in range(20001)] +
              [f"+ 1 {kind}" for kind in range(20001)] + ["^ 0 1", "! 0 1", "\\ 0 1"]),
    case_text([f"+ 0 {kind}" for kind in range(0, 20001, 2)] +
              [f"+ 1 {kind}" for kind in range(1, 20001, 2)] + ["v 0 1", "^ 0 1", "! 0 1"]),
    case_text([f"+ 0 {kind}" for kind in range(20001)] + ["- 0 0", "- 0 20000", "v 0 0"]),
    case_text([f"+ {furrow} {furrow}" for furrow in range(100)] +
              [f"v {furrow} {furrow + 1}" for furrow in range(99)]),
])

suite.add_many("05_adversarial", [
    case_text([f"+ 0 {kind}" for kind in range(20001)] +
              ["v 0 1"] * 2000),
    case_text([f"+ 0 {kind}" for kind in range(20001)] +
              ["v 0 0"] * 2000),
    case_text([f"+ 0 {kind}" for kind in range(20001)] + ["v 1 0"] * 2000),
    case_text([f"+ {furrow} {furrow % 20001}" for furrow in range(20001)] +
              ["v 0 20000", "^ 0 20000", "! 0 20000", "\\ 0 20000"]),
])


def random_block(rng, per_seed):
    furrow_count = rng.choice([2, 3, 5, 20, 20001])
    kind_count = rng.choice([2, 3, 5, 20, 20001])
    lines = []
    for _ in range(per_seed):
        operation = rng.choice("+-v^!\\")
        if operation in "+-":
            lines.append(f"{operation} {rng.randrange(furrow_count)} {rng.randrange(kind_count)}")
        else:
            lines.append(f"{operation} {rng.randrange(furrow_count)} {rng.randrange(furrow_count)}")
    return case_text(lines)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_cases():
    for operation in "+-v^!\\":
        for first in (0, 1):
            for second in (0, 1):
                if operation in "+-":
                    label = f"op{ord(operation)}x{first}y{second}"
                    yield label, case_text([f"{operation} {first} {second}"])
                else:
                    label = f"op{ord(operation)}x{first}y{second}"
                    yield label, case_text(["+ 0 0", "+ 1 1", f"{operation} {first} {second}"])


suite.exhaustive_cases(exhaustive_cases)

max_query = "v 20000 20000"
suite.add("08_max_input", "max_indices",
          case_text([max_query] * 300000))

full_adds = [f"+ 0 {kind}" for kind in range(20001)]
suite.add("09_max_output", "count_growing",
          case_text(full_adds + ["v 0 1"] * (300000 - len(full_adds))))

suite.add_many("10_format", [
    "3\r\n+ 0 1\r\nv 0 1\r\n^ 0 1\r\n",
    "  3 \n + 0 1 \n v 0 1 \n ^ 0 1 \n",
    "3\n+\t0\t1\nv\t0\t1\n^\t0\t1\n",
    "\n3\n\n+ 0 1\n\nv 0 1\n\n^ 0 1\n\n",
    "3\n+ 0 1\nv 0 1\n^ 0 1",
])

suite.add_many("11_state", [
    case_text(["+ 0 1", "+ 1 1", "- 0 1", "v 0 1", "+ 0 1", "v 0 1"] * 2),
    case_text([f"+ 0 {kind}" for kind in range(50)] +
              [f"- 0 {kind}" for kind in range(49, -1, -1)] + ["v 0 0"]),
    case_text(["+ 0 0", "+ 1 0", "+ 2 0", "v 0 2", "- 1 0", "v 0 2", "v 1 2"]),
    case_text(["+ 0 20000", "+ 1 0", "! 0 1", "- 0 20000", "! 0 1"] * 2),
])

suite.add_many("12_numeric", [
    case_text(["+ 20000 20000", "v 20000 20000", "^ 20000 20000"]),
    case_text([f"+ 20000 {kind}" for kind in range(20001)] + ["v 20000 20000"]),
    case_text([f"+ 0 {kind}" for kind in range(0, 20001, 64)] + ["v 0 1"]),
    case_text([f"+ 0 {kind}" for kind in range(0, 20001, 64)] +
              [f"+ 1 {kind}" for kind in range(32, 20001, 64)] + ["^ 0 1", "! 0 1"]),
])

suite.add("13_long_run", "max_sets_max_queries",
          case_text(full_adds + (["v 0 1", "^ 0 1", "! 0 1", "\\ 0 1"] * 75000)[:300000 - len(full_adds)]))

suite.add("14_extreme", "max_everything",
          case_text([f"+ {furrow % 20001} {furrow % 20001}" for furrow in range(60000)] +
                    [f"v {index % 20001} {(index * 7) % 20001}" for index in range(240000)]))

suite.add("15_envelope", "no_final_newline", "2\n+ 0 1\nv 0 1", raw=True)
suite.add("15_envelope", "tabs", "2\n+\t0\t1\nv\t0\t1\n", raw=True)
suite.add("15_envelope", "crlf", "2\r\n+ 0 1\r\nv 0 1\r\n", raw=True)
suite.add("15_envelope", "leading_zeros", "002\n+ 000 001\nv 000 001\n", raw=True)
suite.add("15_envelope", "blank_separators", "\n2\n\n+ 0 1\n\nv 0 1\n\n", raw=True)

suite.add("17_memory", "max_furrow_table",
          case_text([f"+ {furrow} {furrow}" for furrow in range(20001)] +
                    [f"+ {furrow} {(furrow + 1) % 20001}" for furrow in range(20001)] +
                    ["v 0 20000", "^ 0 20000"]))
suite.skip("16_recursion", "Each query is one bit operation on a fixed row; the statement defines no recursive structure or depth limit.")
suite.skip("18_precision", "Set sizes and indexes are integers; the statement has no floating-point quantity.")
suite.skip("19_collision", "The rows are addressed by integer index, not by a hash of the key; no collision family is input-controlled.")
suite.skip("20_heuristic_trap", "Every operator has one fixed set meaning; the statement offers no greedy or approximate choice to trap.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
