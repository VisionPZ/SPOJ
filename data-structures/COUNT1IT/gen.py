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

sys.setrecursionlimit(1000000)

MAX_VALUE = 10 ** 9 - 2 * 10 ** 5

SAMPLE = (
    "10 20\n"
    "7 35 44 25 15 10 21 42 12 33\n"
    "1 6\n1 39\n2 47\n2 96\n1 29\n2 40\n3 27\n3 5\n1 22\n1 44\n3 32\n"
    "1 28\n3 2\n2 39\n3 23\n2 31\n1 13\n1 50\n3 38\n2 26\n"
)

_priorities = random.Random(987654321)


class Node:
    __slots__ = ("key", "count", "priority", "left", "right", "size")

    def __init__(self, key):
        self.key = key
        self.count = 1
        self.priority = _priorities.getrandbits(30)
        self.left = None
        self.right = None
        self.size = 1


def subtree_size(node):
    return node.size if node else 0


def refresh(node):
    node.size = subtree_size(node.left) + subtree_size(node.right) + node.count


def rotate_right(node):
    pivot = node.left
    node.left = pivot.right
    pivot.right = node
    refresh(node)
    refresh(pivot)
    return pivot


def rotate_left(node):
    pivot = node.right
    node.right = pivot.left
    pivot.left = node
    refresh(node)
    refresh(pivot)
    return pivot


def insert(node, key):
    if node is None:
        return Node(key)
    if key == node.key:
        node.count += 1
        node.size += 1
        return node
    if key < node.key:
        node.left = insert(node.left, key)
        if node.left.priority < node.priority:
            return rotate_right(node)
    else:
        node.right = insert(node.right, key)
        if node.right.priority < node.priority:
            return rotate_left(node)
    refresh(node)
    return node


def count_leq(node, key):
    total = 0
    while node:
        if key < node.key:
            node = node.left
        else:
            total += subtree_size(node.left) + node.count
            node = node.right
    return total


def kth(node, rank):
    while node:
        left = subtree_size(node.left)
        if rank <= left:
            node = node.left
        elif rank <= left + node.count:
            return node.key
        else:
            rank -= left + node.count
            node = node.right
    return None


def simulate(initial, queries):
    root = None
    for value in initial:
        root = insert(root, value)
    lines = []
    for kind, argument in queries:
        if kind == 1:
            added = count_leq(root, argument)
            root = insert(root, argument + added)
        elif kind == 2:
            lines.append(str(count_leq(root, argument)))
        else:
            if argument > subtree_size(root):
                lines.append("invalid")
            else:
                lines.append(str(kth(root, argument)))
    return "\n".join(lines) + ("\n" if lines else "")


def naive(initial, queries):
    values = sorted(initial)
    lines = []
    for kind, argument in queries:
        if kind == 1:
            added = bisect.bisect_right(values, argument)
            bisect.insort(values, argument + added)
        elif kind == 2:
            lines.append(str(bisect.bisect_right(values, argument)))
        else:
            if argument > len(values):
                lines.append("invalid")
            else:
                lines.append(str(values[argument - 1]))
    return "\n".join(lines) + ("\n" if lines else "")


def document(initial, queries):
    text = f"{len(initial)} {len(queries)}\n"
    text += " ".join(map(str, initial)) + "\n"
    for kind, argument in queries:
        text += f"{kind} {argument}\n"
    return text


def oracle(text):
    tokens = text.split()
    position = 0
    count = int(tokens[position])
    position += 1
    query_count = int(tokens[position])
    position += 1
    initial = [int(tokens[position + offset]) for offset in range(count)]
    position += count
    queries = []
    for _ in range(query_count):
        kind = int(tokens[position])
        argument = int(tokens[position + 1])
        position += 2
        queries.append((kind, argument))
    return simulate(initial, queries)


for trial in range(300):
    generator = random.Random(4242 + trial)
    small_initial = [generator.randint(1, 8) for _ in range(generator.randint(1, 4))]
    small_queries = []
    for _ in range(generator.randint(1, 8)):
        kind = generator.choice([1, 2, 3])
        if kind == 1:
            argument = generator.randint(1, 8)
        elif kind == 2:
            argument = generator.randint(1, 12)
        else:
            argument = generator.randint(1, 10)
        small_queries.append((kind, argument))
    small_text = document(small_initial, small_queries)
    assert oracle(small_text) == naive(small_initial, small_queries), small_text

assert oracle(SAMPLE) == (
    "11\n12\n10\ninvalid\n15\ninvalid\n7\n12\ninvalid\n8\ninvalid\n8\n"
)

max_queries = []
for index in range(100000):
    if index % 3 == 0:
        max_queries.append((1, 1))
    elif index % 3 == 1:
        max_queries.append((2, 9))
    else:
        max_queries.append((3, 9))
MAX_INPUT = document([1] * 100000, max_queries)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT = document(
    [MAX_VALUE], [(1, MAX_VALUE)] + [(3, 2)] * 99999)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

long_run = document([1] * 100000, [(2, 1)] * 100000)

extreme_queries = []
for index in range(40000):
    if index % 4 == 0:
        extreme_queries.append((1, MAX_VALUE))
    elif index % 4 == 1:
        extreme_queries.append((3, 100000))
    elif index % 4 == 2:
        extreme_queries.append((2, 10 ** 9))
    else:
        extreme_queries.append((3, 200000))
extreme = document([MAX_VALUE] * 10000, extreme_queries)

memory = document([1] * 100000, [(1, 1)] * 100000)

precision_queries = [(1, MAX_VALUE)] * 39997 + [(2, 10 ** 9), (3, 40000), (3, 10 ** 5)]
precision = document([1] * 1000, precision_queries)

cases = []
cases.append(("01_sample", "sample", SAMPLE, False))
for text in (
    document([1], [(2, 1)]),
    document([1], [(3, 1)]),
    document([1], [(3, 2)]),
    document([1], [(1, 1)]),
):
    cases.append(("02_tiny", "", text, False))
for text in (
    document([MAX_VALUE], [(2, MAX_VALUE), (3, 1), (3, 2)]),
    document([1], [(2, 10 ** 9), (3, 10 ** 9)]),
    document([MAX_VALUE], [(1, MAX_VALUE)]),
    document([2], [(1, 1)]),
):
    cases.append(("03_boundary", "", text, False))
structured = [
    document(list(range(1, 1001)), [(2, 500), (3, 500), (1, 500)]),
    document(list(range(1000, 0, -1)), [(2, 500), (3, 500), (1, 500)]),
    document([7] * 1000, [(2, 7), (3, 999), (1, 7)]),
    document([5, 5, 6, 6, 6, 7], [(2, 6), (3, 5), (1, 6)]),
    document([1, 2] * 500, [(2, 2), (3, 1000), (1, 1)]),
]
for text in structured:
    cases.append(("04_structured", "", text, False))
adversarial = [
    document([1], [(1, MAX_VALUE)] * 50 + [(3, 51), (2, 10 ** 9)]),
    document([10], [(1, 10), (3, 1), (1, 10), (3, 2), (1, 10), (3, 3)]),
    document([1, 2, 3], [(1, 3), (3, 4), (2, 4), (1, 3), (3, 6)]),
]
for text in adversarial:
    cases.append(("05_adversarial", "", text, False))


def random_block(rng, count):
    n = rng.randint(1, 30)
    initial = [rng.randint(1, 50) for _ in range(n)]
    q = rng.randint(1, count * 6)
    queries = []
    for _ in range(q):
        kind = rng.choice([1, 1, 2, 3])
        if kind == 1:
            argument = rng.randint(1, 60)
        elif kind == 2:
            argument = rng.randint(1, 80)
        else:
            argument = rng.randint(1, n + q)
        queries.append((kind, argument))
    return document(initial, queries)

alphabet = [(2, 1), (2, 2), (3, 1), (3, 2), (3, 3), (1, 1), (1, 2), (1, 3)]
pairs = [(first, second) for first in alphabet for second in alphabet]
for index in range(0, len(pairs), 10):
    block = pairs[index:index + 10]
    queries = [query for pair in block for query in pair]
    cases.append(("07_exhaustive", f"g{index:03d}", document([1], queries), False))

cases.append(("08_max_input", "mixed_max", MAX_INPUT, False))
cases.append(("09_max_output", "all_kth", MAX_OUTPUT, False))
format_cases = [
    " 1  3 \n 5 \n 1  2 \n 2 4 \n 3 1 \n",
    "1 3\r\n5\r\n1 2\r\n2 4\r\n3 1\r\n",
    "1\t3\n5\n1\t2\n2\t4\n3\t1\n",
    "001 002\n0005\n0002 0009\n0001 0002\n",
    "1 2\n\n5\n\n2 9\n\n3 1\n",
]
for text in format_cases:
    cases.append(("10_format", "", text, False))
state_cases = [
    document([2, 2], [(3, 1), (3, 2), (3, 3), (3, 4)]),
    document([2, 2], [(1, 2), (3, 3), (2, 2)]),
    document([1, 1], [(2, 1), (1, 1), (2, 2), (1, 2), (2, 4)]),
]
for text in state_cases:
    cases.append(("11_state", "", text, False))
numeric_cases = [
    document([MAX_VALUE] * 3, [(2, 10 ** 9), (3, 3), (1, MAX_VALUE), (2, 10 ** 9), (3, 4)]),
    document([1], [(1, MAX_VALUE), (2, 10 ** 9), (3, 2)]),
    document([MAX_VALUE], [(1, MAX_VALUE), (1, MAX_VALUE), (2, 10 ** 9), (3, 1)]),
]
for text in numeric_cases:
    cases.append(("12_numeric", "", text, False))
cases.append(("13_long_run", "repeated_query", long_run, False))
cases.append(("14_extreme", "combined_maxima", extreme, False))
envelope_cases = [
    ("no_final_newline", "1 3\n5\n1 2\n2 4\n3 1", True),
    ("tabs", "2\t2\n3 4\n2\t5\n3\t1\n", False),
    ("trailing_spaces", "1 3 \n5 \n1 2 \n2 4 \n3 1 \n", False),
    ("leading_zeros", "001 003\n0005\n0001 0002\n0002 0004\n0003 0001\n", False),
]
for label, text, raw in envelope_cases:
    cases.append(("15_envelope", label, text, raw))
cases.append(("17_memory", "max_elements", memory, False))
cases.append(("18_precision", "long_chain", precision, False))
collision = document([123456789] * 1000, [
    (1, 123456789), (2, 123456789), (3, 1001), (3, 1002),
    (1, 123456789), (2, 123456789), (3, 2003), (2, 123456789),
] * 125)
cases.append(("19_collision", "clustered", collision, False))
trap_cases = [
    document([100], [(1, 5), (3, 1), (3, 2)]),
    document([1, 1000], [(1, 500), (3, 2), (3, 3)]),
    document([5, 5], [(1, 5), (3, 2), (3, 3)]),
]
for text in trap_cases:
    cases.append(("20_heuristic_trap", "", text, False))

max_input_bytes = max(len(text.encode("utf-8")) for _, _, text, _ in cases)
cases = [(cls, label, text, raw, oracle(text)) for cls, label, text, raw in cases]
max_output_bytes = max(len(expected.encode("utf-8")) for *_, expected in cases)

suite = Suite("COUNT1IT", oracle, ROOT, level=2,
              max_input_bytes=max_input_bytes,
              max_output_bytes=max_output_bytes)
class_counters = {}
for cls, label, text, raw, expected in cases:
    if cls == "01_sample":
        suite.sample(text)
        continue
    if not label:
        index = class_counters.get(cls, 0)
        class_counters[cls] = index + 1
        label = f"c{index:03d}"
    suite.add(cls, label, text, raw=raw, expected=expected)
suite.random_cases(random_block, seeds=32, per_seed=10)
suite.skip("16_recursion", "the balanced search tree is traversed by loops, not recursion")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
