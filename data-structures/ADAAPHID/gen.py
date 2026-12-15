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

sys.setrecursionlimit(100000)

LIMIT = 1 << 60
VALUE_LIMIT = 1000
SAMPLE = "7\n1 1\n3 3\n4 0\n3 2\n5 6\n13 13\n19 19\n"
SAMPLE_OUTPUT = "1 1\n2 3\n7 6\n5 7\n2 4\n9 20\n7 18\n"


class Counter:
    def __init__(self):
        self.keys = []
        self.values = []
        self.sums = []
        self.priorities = []
        self.left = []
        self.right = []
        self.root = -1
        self.state = 0x9E3779B9

    def _priority(self):
        state = self.state
        state ^= (state << 13) & 0xFFFFFFFF
        state ^= state >> 17
        state ^= (state << 5) & 0xFFFFFFFF
        self.state = state & 0xFFFFFFFF
        return self.state

    def _sum(self, index):
        return 0 if index < 0 else self.sums[index]

    def _pull(self, index):
        self.sums[index] = (self.values[index] + self._sum(self.left[index]) +
                            self._sum(self.right[index]))

    def _rotate_right(self, root):
        child = self.left[root]
        self.left[root] = self.right[child]
        self.right[child] = root
        self._pull(root)
        self._pull(child)
        return child

    def _rotate_left(self, root):
        child = self.right[root]
        self.right[root] = self.left[child]
        self.left[child] = root
        self._pull(root)
        self._pull(child)
        return child

    def _insert(self, root, node):
        if root < 0:
            return node
        if self.keys[node] == self.keys[root]:
            self.values[root] += self.values[node]
            self._pull(root)
            return root
        if self.keys[node] < self.keys[root]:
            self.left[root] = self._insert(self.left[root], node)
            if self.priorities[self.left[root]] > self.priorities[root]:
                root = self._rotate_right(root)
        else:
            self.right[root] = self._insert(self.right[root], node)
            if self.priorities[self.right[root]] > self.priorities[root]:
                root = self._rotate_left(root)
        self._pull(root)
        return root

    def add(self, key, value):
        index = len(self.keys)
        self.keys.append(key)
        self.values.append(value)
        self.sums.append(value)
        self.priorities.append(self._priority())
        self.left.append(-1)
        self.right.append(-1)
        self.root = self._insert(self.root, index)
        return self.prefix(key)

    def prefix(self, key):
        total = 0
        node = self.root
        while node >= 0:
            if self.keys[node] <= key:
                total += self._sum(self.left[node]) + self.values[node]
                node = self.right[node]
            else:
                node = self.left[node]
        return total


def oracle(text):
    tokens = text.split()
    position = 0
    count = int(tokens[position])
    position += 1
    counter = Counter()
    last = 0
    lines = []
    for _ in range(count):
        encoded_id = int(tokens[position])
        encoded_value = int(tokens[position + 1])
        position += 2
        aphid_id = encoded_id ^ last
        value = encoded_value ^ last
        last = counter.add(aphid_id, value)
        lines.append(f"{aphid_id} {last}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == SAMPLE_OUTPUT


def document_and_expected(pairs):
    counter = Counter()
    last = 0
    lines = []
    outputs = []
    for aphid_id, value in pairs:
        assert 1 <= aphid_id < LIMIT and 1 <= value < VALUE_LIMIT, (aphid_id, value)
        lines.append(f"{aphid_id ^ last} {value ^ last}")
        last = counter.add(aphid_id, value)
        outputs.append(f"{aphid_id} {last}")
    return (f"{len(pairs)}\n" + "\n".join(lines) + "\n",
            "\n".join(outputs) + "\n")


def document(pairs):
    return document_and_expected(pairs)[0]


def big_document(count, id_choice, value_choice):
    counter = Counter()
    last = 0
    lines = []
    outputs = []
    for index in range(count):
        encoded_id = id_choice(index)
        value = value_choice(index)
        aphid_id = encoded_id ^ last
        assert 1 <= aphid_id < LIMIT, aphid_id
        lines.append(f"{encoded_id} {value ^ last}")
        last = counter.add(aphid_id, value)
        outputs.append(f"{aphid_id} {last}")
    return (f"{count}\n" + "\n".join(lines) + "\n",
            "\n".join(outputs) + "\n")


MAX_COUNT = 300000
MAX_INPUT, MAX_INPUT_EXPECTED = big_document(
    MAX_COUNT, lambda index: LIMIT - 1 - index, lambda index: VALUE_LIMIT - 1)
MAX_OUTPUT, MAX_OUTPUT_EXPECTED = big_document(
    MAX_COUNT, lambda index: LIMIT - 1 - (index * 7) % MAX_COUNT,
    lambda index: VALUE_LIMIT - 1)

suite = Suite("ADAAPHID", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 1)]),
    document([(1, 1), (1, 1)]),
    document([(2, 1), (1, 1)]),
    document([(1, VALUE_LIMIT - 1)]),
])
suite.add_many("03_boundary", [
    document([(1, 1), (2, 2)]),
    document([(LIMIT - 1, VALUE_LIMIT - 1)]),
    document([(1, VALUE_LIMIT - 1), (LIMIT - 1, 1)]),
    document([(LIMIT - 2, VALUE_LIMIT - 1), (LIMIT - 1, VALUE_LIMIT - 1),
              (LIMIT - 3, 1)]),
    document([(1, 1), (1, 2), (1, 3)]),
])
suite.add_many("04_structured", [
    document([(index + 1, 1 + index % (VALUE_LIMIT - 1)) for index in range(5000)]),
    document([(5000 - index, 1 + index % (VALUE_LIMIT - 1)) for index in range(5000)]),
    document([(1000, 500)] * 3000),
    document([(index % 2 + 1, 1 + index % (VALUE_LIMIT - 1)) for index in range(3000)]),
])
suite.add_many("05_adversarial", [
    document([(index + 1, VALUE_LIMIT - 1) for index in range(2000)]),
    document([(2000 - index, VALUE_LIMIT - 1) for index in range(2000)]),
    document([(42, 1 + index % (VALUE_LIMIT - 2)) for index in range(5000)]),
    document([(LIMIT - 1 - index if index % 2 else index + 1, VALUE_LIMIT - 1)
              for index in range(2000)]),
])


def random_block(rng, count):
    dense = rng.random() < 0.5
    queries = []
    for _ in range(rng.randint(1, count)):
        if dense:
            aphid_id = rng.randint(1, 40)
        else:
            aphid_id = rng.randrange(1, LIMIT)
        queries.append((aphid_id, rng.randint(1, VALUE_LIMIT - 1)))
    return document(queries)


suite.random_cases(random_block, seeds=32, per_seed=300)


def exhaustive_blocks():
    sequences = []
    for length in (1, 2, 3):
        for keys in itertools.product((1, 2, 3), repeat=length):
            for values in itertools.product((1, 2), repeat=length):
                sequences.append(list(zip(keys, values)))
    for index in range(0, len(sequences), 8):
        block = []
        for sequence in sequences[index:index + 8]:
            block.extend(sequence)
        yield f"g{index:03d}", document(block)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_queries", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "full_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

BASE_FORMAT = document([(3, 7), (1, 5), (3, 2), (2, 9)])


def zero_padded(text):
    tokens = text.split()
    rows = [f"{int(tokens[0]):03d}"]
    for index in range(1, len(tokens), 2):
        rows.append(f"{int(tokens[index]):06d} {int(tokens[index + 1]):06d}")
    return "\n".join(rows) + "\n"


suite.add_many("10_format", [
    "  \n" + BASE_FORMAT.replace(" ", "   ").replace("\n", " \n"),
    BASE_FORMAT.replace("\n", "\n\n"),
    zero_padded(BASE_FORMAT),
])
suite.add_many("11_state", [
    document([(7, 5), (7, 5), (7, 5)]),
    document([(7, 5), (3, 9), (7, 5)]),
    document([(1, 1), (2, 2), (1, 1), (2, 2)]),
])
suite.add_many("12_numeric", [
    document([(LIMIT - 1, VALUE_LIMIT - 1)] * 3),
    document([(1 << 30, VALUE_LIMIT - 1), (1 << 40, VALUE_LIMIT - 1),
              (1 << 59, VALUE_LIMIT - 1)]),
    document([(LIMIT - 1 - index, VALUE_LIMIT - 1) for index in range(100)]),
])
LONG_RUN = document_and_expected(
    [(1, 1 + index % (VALUE_LIMIT - 1)) for index in range(100000)])
suite.add("13_long_run", "same_id", LONG_RUN[0], expected=LONG_RUN[1])
EXTREME = document_and_expected(
    [(LIMIT - 1 - index, VALUE_LIMIT - 1) for index in range(100000)])
suite.add("14_extreme", "combined_maxima", EXTREME[0], expected=EXTREME[1])
BASE_ENVELOPE = document([(5, 6), (2, 3), (9, 1)])
suite.add("15_envelope", "no_final_newline", BASE_ENVELOPE.rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs", BASE_ENVELOPE.replace(" ", "\t"), raw=True)
suite.add("15_envelope", "crlf", BASE_ENVELOPE.replace("\n", "\r\n"), raw=True)
suite.add("15_envelope", "trailing_spaces", BASE_ENVELOPE.replace("\n", "   \n"), raw=True)
suite.skip("16_recursion", "the treap depth is set by random priorities, not by input order")
MEMORY = document_and_expected(
    [(1 + index * 7919, 1 + index % (VALUE_LIMIT - 1)) for index in range(100000)])
suite.add("17_memory", "distinct_nodes", MEMORY[0], expected=MEMORY[1])
suite.skip("18_precision", "every value is an exact integer below 2^60, so no rounding exists")
suite.skip("19_collision", "the treap has no hash function, so there are no buckets to collide")
suite.add_many("20_heuristic_trap", [
    document([(5, 7), (5, 3), (4, 2)]),
    document([(3, 1), (1, 9), (3, 8)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
