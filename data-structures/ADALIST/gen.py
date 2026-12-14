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

LIMIT_VALUE = 1000000000
MAX_N = 100000
MAX_Q = 499999

SAMPLE = (
    "6 10\n"
    "1 2 4 8 16 32\n"
    "3 4\n"
    "1 1 7\n"
    "3 2\n"
    "2 2\n"
    "2 2\n"
    "3 2\n"
    "1 6 666\n"
    "3 6\n"
    "2 1\n"
    "3 1\n"
)


def case_text(values, ops):
    lines = [f"{len(values)} {len(ops)}", " ".join(map(str, values))]
    for op in ops:
        lines.append(" ".join(map(str, op)))
    return "\n".join(lines) + "\n"


def list_oracle(text):
    tokens = text.split()
    position = 0
    n = int(tokens[position])
    q = int(tokens[position + 1])
    position += 2
    values = [int(tokens[position + offset]) for offset in range(n)]
    position += n
    output = []
    for _ in range(q):
        kind = int(tokens[position])
        position += 1
        if kind == 1:
            k = int(tokens[position])
            x = int(tokens[position + 1])
            position += 2
            values.insert(k - 1, x)
        elif kind == 2:
            k = int(tokens[position])
            position += 1
            del values[k - 1]
        else:
            k = int(tokens[position])
            position += 1
            output.append(str(values[k - 1]))
    return "\n".join(output) + ("\n" if output else "")


def treap_oracle(text):
    tokens = text.split()
    position = 0
    n = int(tokens[position])
    q = int(tokens[position + 1])
    position += 2
    left = [0]
    right = [0]
    size = [0]
    value = [0]
    priority = [0]
    priority_rng = random.Random(987654321)

    def new_node(v):
        left.append(0)
        right.append(0)
        size.append(1)
        value.append(v)
        priority.append(priority_rng.getrandbits(32))
        return len(value) - 1

    def pull(t):
        size[t] = 1 + size[left[t]] + size[right[t]]

    def split(t, k):
        if t == 0:
            return 0, 0
        if size[left[t]] >= k:
            a, b = split(left[t], k)
            left[t] = b
            pull(t)
            return a, t
        a, b = split(right[t], k - size[left[t]] - 1)
        right[t] = a
        pull(t)
        return t, b

    def merge(a, b):
        if a == 0 or b == 0:
            return a or b
        if priority[a] > priority[b]:
            right[a] = merge(right[a], b)
            pull(a)
            return a
        left[b] = merge(a, left[b])
        pull(b)
        return b

    root = 0
    for _ in range(n):
        root = merge(root, new_node(int(tokens[position])))
        position += 1
    output = []
    for _ in range(q):
        kind = int(tokens[position])
        position += 1
        if kind == 1:
            k = int(tokens[position])
            x = int(tokens[position + 1])
            position += 2
            first, second = split(root, k - 1)
            root = merge(merge(first, new_node(x)), second)
        elif kind == 2:
            k = int(tokens[position])
            position += 1
            first, second = split(root, k - 1)
            middle, last = split(second, 1)
            root = merge(first, last)
        else:
            k = int(tokens[position])
            position += 1
            t = root
            while True:
                left_size = size[left[t]]
                if k <= left_size:
                    t = left[t]
                elif k == left_size + 1:
                    break
                else:
                    k -= left_size + 1
                    t = right[t]
            output.append(str(value[t]))
    return "\n".join(output) + ("\n" if output else "")


sys.setrecursionlimit(10000)


def oracle(text):
    tokens = text.split()
    if int(tokens[0]) + int(tokens[1]) <= 2000:
        return list_oracle(text)
    return treap_oracle(text)


def random_document(rng, max_ops, max_n=6):
    n = rng.randint(1, max_n)
    values = [rng.randint(0, 9) for _ in range(n)]
    current = n
    ops = []
    for _ in range(rng.randint(1, max_ops)):
        roll = rng.random()
        if roll < 0.4 or current == 0:
            k = rng.randint(1, current + 1)
            ops.append((1, k, rng.randint(0, 9)))
            current += 1
        elif roll < 0.65:
            k = rng.randint(1, current)
            ops.append((2, k))
            current -= 1
        else:
            ops.append((3, rng.randint(1, current)))
    return case_text(values, ops)


for trial in range(300):
    generator = random.Random(7000 + trial)
    document = random_document(generator, 15)
    assert list_oracle(document) == treap_oracle(document), document


def max_input_document():
    values = [LIMIT_VALUE] * MAX_N
    ops = []
    current = MAX_N
    accesses = 9
    for _ in range(MAX_Q - accesses):
        current += 1
        ops.append((1, current, LIMIT_VALUE))
    for offset in range(accesses):
        ops.append((3, current - offset))
    return case_text(values, ops)


def max_output_document():
    values = [LIMIT_VALUE] * MAX_N
    ops = [(3, (index % MAX_N) + 1) for index in range(MAX_Q)]
    return case_text(values, ops)


MAX_INPUT = max_input_document()
MAX_INPUT_EXPECTED = treap_oracle(MAX_INPUT)
MAX_OUTPUT = max_output_document()
MAX_OUTPUT_EXPECTED = treap_oracle(MAX_OUTPUT)

suite = Suite("ADALIST", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    case_text([0], [(3, 1)]),
    case_text([5], [(1, 1, 7)]),
    case_text([5], [(1, 2, 7)]),
    case_text([5], [(2, 1)]),
    case_text([9], [(2, 1), (1, 1, 4), (3, 1)]),
    case_text([3, 4], [(2, 2), (3, 1)]),
    case_text([0], [(1, 1, LIMIT_VALUE), (3, 2)]),
])
suite.add_many("03_boundary", [
    case_text([LIMIT_VALUE] * MAX_N, [(3, 1), (3, MAX_N), (1, MAX_N + 1, 0), (3, MAX_N + 1), (2, MAX_N + 1), (3, MAX_N)]),
    case_text([1], [(1, 1, 0), (1, 1, LIMIT_VALUE), (3, 1), (3, 3), (2, 3), (3, 2)]),
    case_text([0] * MAX_N, [(2, 1), (2, MAX_N - 1), (3, 1), (3, MAX_N - 2)]),
])
suite.add_many("04_structured", [
    case_text(list(range(1000)), [(3, 1), (3, 1000), (1, 1001, 0), (1, 1, LIMIT_VALUE), (3, 1), (3, 1002)]),
    case_text(list(range(1000, 0, -1)), [(3, 1), (3, 1000), (1, 500, 7), (2, 500), (3, 500)]),
    case_text([7] * 1000, [(3, 500), (1, 500, 7), (2, 500), (3, 500)]),
    case_text([index % 2 * LIMIT_VALUE for index in range(1000)], [(3, 999), (3, 1000), (1, 1000, 5)]),
    case_text(list(range(500)), [(1, 1, index) for index in range(500)] + [(3, 1), (3, 1000)]),
    case_text(list(range(500)), [(1, 500 + index + 1, index) for index in range(500)] + [(3, 1000), (3, 1)]),
])
suite.add_many("05_adversarial", [
    case_text(list(range(1000)), [(1, 1, index) for index in range(2000)] + [(3, 1), (3, 3000)]),
    case_text(list(range(1000)), [(1, 1000 + index + 1, index) for index in range(2000)] + [(3, 3000), (3, 1)]),
    case_text(list(range(1000)), [(1, 500, index) for index in range(1000)] + [(2, 500) for _ in range(1000)] + [(3, 500)]),
    case_text(list(range(1000)), [(2, 1) for _ in range(999)] + [(3, 1)]),
    case_text(list(range(1000)), [(2, 1000 - index) for index in range(999)] + [(3, 1)]),
])
suite.random_cases(lambda rng, count: random_document(rng, count, max_n=60), seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for n in (1, 2):
        for values in itertools.product((1, 6), repeat=n):
            for k in range(1, n + 1):
                cases.append(case_text(list(values), [(3, k)]))
                cases.append(case_text(list(values), [(2, k)]))
            for k in range(1, n + 2):
                cases.append(case_text(list(values), [(1, k, 7)]))
    for first in [(1, 1, 5), (1, 2, 5)]:
        for second in [(3, 1), (3, 2), (2, 1)]:
            cases.append(case_text([0], [first, second]))
    for index, text in enumerate(cases):
        yield f"g{index:03d}", text


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_range", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_accesses", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "3 3\n 5 1 9 \n 3  2 \n1  1   7\n3 3\n",
    "3 3\r\n5 1 9\r\n3 2\r\n1 1 7\r\n3 3\r\n",
    "3\t3\n5\t1\t9\n3\t2\n1\t1\t7\n3\t3\n",
    "\n\n3 3\n5 1 9\n3 2\n1 1 7\n3 3\n",
])


def cycle_document():
    ops = []
    for _ in range(200):
        ops.append((1, 25, 999))
        ops.append((2, 25))
        ops.append((3, 25))
    return case_text(list(range(1, 51)), ops)


def empty_document():
    ops = [(2, 1)]
    for v in range(5):
        ops.append((1, 1, v))
        ops.append((2, 1))
    ops.append((1, 1, 42))
    ops.append((3, 1))
    return case_text([7], ops)


def flip_document():
    ops = []
    for i in range(100):
        ops.append((1, 1, i))
        ops.append((1, 5, i))
        ops.append((2, 1))
        ops.append((2, 4))
    ops.append((3, 1))
    return case_text([1, 2, 3], ops)


suite.add_many("11_state", [cycle_document(), empty_document(), flip_document()])
suite.add_many("12_numeric", [
    case_text([0, LIMIT_VALUE], [(3, 1), (3, 2), (1, 1, LIMIT_VALUE), (1, 4, 0), (3, 4)]),
    case_text([LIMIT_VALUE] * MAX_N, [(3, MAX_N), (1, MAX_N + 1, LIMIT_VALUE), (3, MAX_N + 1), (2, MAX_N + 1), (3, 1)]),
    case_text([0] * MAX_N, [(1, MAX_N + 1, LIMIT_VALUE), (3, MAX_N + 1), (2, 1), (3, MAX_N)]),
])


def long_run_document():
    ops = []
    current = MAX_N
    for index in range(MAX_Q):
        if index % 1000 == 0:
            ops.append((1, current // 2 + 1, index))
            current += 1
        elif index % 1000 == 1:
            ops.append((2, current // 2 + 1))
            current -= 1
        else:
            ops.append((3, (index * 7919) % current + 1))
    return case_text([0] * MAX_N, ops)


def extreme_document():
    generator = random.Random(424242)
    ops = []
    current = MAX_N
    for _ in range(MAX_Q):
        roll = generator.random()
        if roll < 0.2:
            ops.append((1, generator.randint(1, current + 1), LIMIT_VALUE))
            current += 1
        elif roll < 0.35 and current > 1:
            ops.append((2, generator.randint(1, current)))
            current -= 1
        else:
            ops.append((3, generator.randint(1, current)))
    return case_text([LIMIT_VALUE] * MAX_N, ops)


suite.add("13_long_run", "half_million_ops", long_run_document())
suite.add("14_extreme", "combined_maxima", extreme_document())


def chain_back_document():
    ops = [(1, index + 1, index) for index in range(100000)]
    ops.append((3, 100001))
    return case_text([5], ops)


def chain_front_document():
    ops = [(1, 1, index) for index in range(100000)]
    ops.append((3, 1))
    return case_text([5], ops)


def sorted_chain_document():
    ops = [(3, 1), (3, MAX_N), (1, MAX_N + 1, 7), (3, MAX_N + 1)]
    return case_text(list(range(MAX_N)), ops)


suite.add_many("16_recursion", [chain_back_document(), chain_front_document(), sorted_chain_document()])


def memory_document():
    ops = [(1, 1, 3)] * (MAX_Q - 1)
    ops.append((3, 1))
    return case_text([1] * MAX_N, ops)


suite.add("17_memory", "all_nodes_alive", memory_document())
suite.add_many("18_precision", [
    case_text([LIMIT_VALUE], [(1, 2, LIMIT_VALUE), (3, 2), (2, 2), (3, 1)]),
    case_text(list(range(MAX_N)), [(3, MAX_N), (3, 1), (2, MAX_N), (3, MAX_N - 1), (1, MAX_N - 1, LIMIT_VALUE), (3, MAX_N - 1), (3, MAX_N)]),
])
suite.add_many("19_collision", [
    case_text([7] * 1000, [(1, 500, 7)] * 200 + [(3, 700)]),
    case_text([0, 0, 0, 0], [(1, 2, 0), (1, 2, 0), (1, 2, 0), (2, 2), (3, 2)]),
])


def trap_document():
    ops = []
    current = 1000
    for index in range(3000):
        if index % 2 == 0:
            ops.append((1, 1, index))
            current += 1
        else:
            ops.append((2, current))
            current -= 1
    ops.append((3, 1))
    return case_text(list(range(1000)), ops)


suite.add("20_heuristic_trap", "front_insert_back_delete", trap_document())
suite.add("15_envelope", "no_final_newline", "2 2\n1 2\n3 2\n3 1", raw=True)
suite.add_many("15_envelope", [
    "2 2\n1\t2\n3\t2\n3\t1\n",
    "2 2\r\n1 2\r\n3 2\r\n3 1\r\n",
    "2 2  \n1 2 \n3 2 \n3 1 \n",
    "02 02\n01 02\n03 02\n03 01\n",
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
