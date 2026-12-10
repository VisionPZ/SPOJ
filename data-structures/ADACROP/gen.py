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

MAX_FIELD = 200000
MAX_CHANGES = 200000
MAX_KIND = 10 ** 9


def oracle(text):
    tokens = [int(value) for value in text.split()]
    field_length = tokens[0]
    change_count = tokens[1]
    plants = tokens[2:2 + field_length]
    cursor = 2 + field_length
    events = {}
    for position, kind in enumerate(plants):
        events.setdefault(kind, []).append((-1, 0, 1, position, -1))
    answers = [0] * change_count
    for change_index in range(change_count):
        position = tokens[cursor]
        kind = tokens[cursor + 1]
        cursor += 2
        old_kind = plants[position]
        plants[position] = kind
        events.setdefault(old_kind, []).append((change_index, 0, -1, position, -1))
        events.setdefault(kind, []).append((change_index, 0, 1, position, -1))
        events.setdefault(kind, []).append((change_index, 1, 0, position, change_index))
    tree = [0] * (field_length + 1)
    stamp = [0] * (field_length + 1)
    epoch = 0
    for kind_events in events.values():
        kind_events.sort()
        epoch += 1
        for time, order, delta, position, query_id in kind_events:
            if order == 1:
                total = 0
                index = position
                while index > 0:
                    if stamp[index] == epoch:
                        total += tree[index]
                    index -= index & (-index)
                answers[query_id] = total
            else:
                index = position + 1
                while index <= field_length:
                    if stamp[index] != epoch:
                        stamp[index] = epoch
                        tree[index] = 0
                    tree[index] += delta
                    index += index & (-index)
    return "\n".join(str(value) for value in answers) + "\n"


def brute(text):
    tokens = [int(value) for value in text.split()]
    field_length = tokens[0]
    change_count = tokens[1]
    plants = tokens[2:2 + field_length]
    cursor = 2 + field_length
    answers = []
    for _ in range(change_count):
        position = tokens[cursor]
        kind = tokens[cursor + 1]
        cursor += 2
        total = 0
        for index in range(position):
            if plants[index] == kind:
                total += 1
        plants[position] = kind
        answers.append(str(total))
    return "\n".join(answers) + "\n"


SAMPLE = """5 5
1 2 1 2 1
2 2
4 2
2 3
3 3
4 3
"""
SAMPLE_OUT = """1
3
0
1
2
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert brute(SAMPLE) == SAMPLE_OUT
assert oracle("1 1\n5\n0 5\n") == "0\n"
assert oracle("3 2\n7 7 7\n2 1\n0 1\n") == "0\n0\n"
assert oracle("4 3\n1 2 1 2\n3 1\n0 2\n3 2\n") == "2\n0\n2\n"

check_rng = random.Random(20261203)
for _ in range(400):
    field_length = check_rng.randint(1, 30)
    change_count = check_rng.randint(1, 20)
    lines = [f"{field_length} {change_count}",
             " ".join(str(check_rng.randint(0, 6)) for _ in range(field_length))]
    for _ in range(change_count):
        lines.append(f"{check_rng.randrange(field_length)} {check_rng.randint(0, 6)}")
    body = "\n".join(lines) + "\n"
    assert oracle(body) == brute(body), body


def case_text(plants, queries):
    lines = [f"{len(plants)} {len(queries)}", " ".join(str(value) for value in plants)]
    lines.extend(f"{position} {kind}" for position, kind in queries)
    return "\n".join(lines) + "\n"


suite = Suite("ADACROP", oracle, ROOT, level=2,
              max_input_bytes=5600000, max_output_bytes=1400000)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    case_text([5], [(0, 5)]),
    case_text([1, 2], [(0, 1), (1, 2)]),
    case_text([1, 2], [(1, 1), (0, 2)]),
    case_text([1, 1], [(0, 1), (1, 1), (0, 1)]),
    case_text([MAX_KIND, 0], [(1, 0), (0, MAX_KIND)]),
    case_text([1, 2, 3], [(2, 3), (2, 2), (2, 1)]),
    case_text([0, 0, 0], [(2, 0), (1, 0), (0, 0)]),
    case_text([1, 2, 1, 2], [(3, 2), (3, 1), (0, 2), (0, 1)]),
    case_text([7], [(0, 7)]),
])

suite.add_many("03_boundary", [
    case_text([0], [(0, MAX_KIND)]),
    case_text([MAX_KIND], [(0, 0)]),
    case_text(list(range(1, 101)), [(99, 100), (0, 1), (50, 50)]),
    case_text([MAX_KIND] * 100, [(99, MAX_KIND), (0, MAX_KIND)]),
    case_text([0] * 200, [(199, 1), (0, 1)]),
    case_text([1] * 200000, [(199999, 1)]),
    case_text([MAX_KIND] * 200000, [(0, MAX_KIND)]),
    case_text(list(range(200000)), [(199999, 199999), (0, 0)]),
])

suite.add_many("04_structured", [
    case_text(list(range(1, 101)), [(index, index + 1) for index in range(99, -1, -1)]),
    case_text(list(range(100, 0, -1)), [(99 - index, index + 1) for index in range(100)]),
    case_text([7] * 100, [(index, 7) for index in range(99, -1, -1)]),
    case_text([index % 2 for index in range(100)], [(index, index % 2) for index in range(100)]),
    case_text([index % 10 for index in range(100)], [(99, index % 10) for index in range(100)]),
    case_text([1] * 50 + [2] * 50 + [3] * 50, [(index, 1) for index in range(150)]),
    case_text([index for index in range(200)], [(index, 199 - index) for index in range(200)]),
    case_text([0] * 300, [(index, index % 5) for index in range(300)]),
])

suite.add_many("05_adversarial", [
    case_text([1] * 5000, [(4999, 1) for _ in range(5000)]),
    case_text([index % 2 for index in range(5000)], [(4999, 1) for _ in range(5000)]),
    case_text([index % 2 for index in range(5000)], [(4999, 0) for _ in range(5000)]),
    case_text([1] * 5000, [(index, 1) for index in range(5000)]),
    case_text(list(range(5000)), [(index, index) for index in range(4999, -1, -1)]),
    case_text([MAX_KIND - index for index in range(5000)], [(4999, 0) for _ in range(5000)]),
])


def random_block(rng, per_seed):
    field_length = rng.randint(2, 40)
    kind_range = rng.choice([2, 3, 5, 20, 1000, MAX_KIND])
    plants = [rng.randint(0, kind_range) for _ in range(field_length)]
    queries = [(rng.randrange(field_length), rng.randint(0, kind_range))
               for _ in range(per_seed)]
    return case_text(plants, queries)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_cases():
    for field_length in (1, 2):
        for plants in itertools.product((0, 1), repeat=field_length):
            for position in range(field_length):
                for kind in (0, 1):
                    label = f"n{field_length}_{''.join(map(str, plants))}_{position}{kind}"
                    yield label, case_text(list(plants), [(position, kind)])


suite.exhaustive_cases(exhaustive_cases)

max_plants = [(index * 7919) % (MAX_KIND + 1) for index in range(MAX_FIELD)]
max_queries = [((index * 104729) % MAX_FIELD, (index * 65537) % (MAX_KIND + 1))
               for index in range(MAX_CHANGES)]
suite.add("08_max_input", "max_kind_digits",
          case_text(max_plants, max_queries))

suite.add("09_max_output", "growing_counts",
          case_text([0] * 200000, [(199999, 0)] * 200000))

suite.add_many("10_format", [
    "3 2\r\n1 2 1\r\n2 2\r\n0 1\r\n",
    "  3   2 \n 1 2 1 \n 2 2 \n 0 1 \n",
    "3\t2\n1\t2\t1\n2\t2\n0\t1\n",
    "\n3 2\n\n1 2 1\n\n2 2\n\n0 1\n\n",
    "3 2\n1 2 1\n2 2\n0 1",
])

suite.add_many("11_state", [
    case_text([1, 2, 1, 2], [(2, 1), (2, 2), (2, 1), (2, 2)] * 2),
    case_text([0] * 10, [(position, position % 2) for position in range(10)] * 2),
    case_text([1, 1, 1, 1], [(3, 1), (0, 1), (2, 1), (1, 1)]),
    case_text([MAX_KIND, MAX_KIND, MAX_KIND], [(1, 0), (1, MAX_KIND), (2, 0), (2, MAX_KIND)]),
])

suite.add_many("12_numeric", [
    case_text([MAX_KIND] * 1000, [(999, MAX_KIND)] * 1000),
    case_text([0] * 1000, [(999, 0)] * 1000),
    case_text([index % 2 for index in range(1000)], [(999, 1)] * 1000),
    case_text([MAX_KIND - index for index in range(1000)], [(999, MAX_KIND - 999)]),
    case_text([0, MAX_KIND] * 500, [(999, MAX_KIND), (999, 0)] * 500),
])

suite.add("13_long_run", "single_kind_thousand_queries",
          case_text([1] * 200000, [(199999, 1)] * 200000))

suite.add("14_extreme", "max_field_max_changes",
          case_text([MAX_KIND] * 200000,
                    [((index * 37) % 200000, MAX_KIND if index % 2 else 0)
                     for index in range(200000)]))

suite.add("15_envelope", "no_final_newline", "4 2\n1 2 1 2\n3 2\n1 1", raw=True)
suite.add("15_envelope", "tabs", "4\t2\n1\t2\t1\t2\n3\t2\n1\t1\n", raw=True)
suite.add("15_envelope", "crlf", "4 2\r\n1 2 1 2\r\n3 2\r\n1 1\r\n", raw=True)
suite.add("15_envelope", "leading_zeros", "004 002\n001 002 001 002\n003 002\n001 001\n", raw=True)
suite.add("15_envelope", "blank_separators", "\n4 2\n\n1 2 1 2\n\n3 2\n\n1 1\n\n", raw=True)

suite.add("17_memory", "max_field_arrays",
          case_text([index % MAX_KIND for index in range(200000)],
                    [(200000 - 1 - index, index % MAX_KIND) for index in range(50000)]))
suite.skip("16_recursion", "The counting pass is an iterative Fenwick sweep; the statement defines no recursive structure or depth.")
suite.skip("18_precision", "Plant kinds, positions and counts are integers; the statement has no floating-point quantity.")
suite.skip("19_collision", "The statement supplies plain integer kinds and the program sorts them; no hash family is input-controlled.")
suite.skip("20_heuristic_trap", "Every change is a fixed overwrite with no choice or heuristic; the only trap is event order, covered by 11_state.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
