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

SAMPLE = (
    "10\n"
    "A 1 1\nA 2 2\nQ 1 2\nA 3 1\nA 4 3\n"
    "Q 2 4\nA 5 2\nQ 2 3\nA 6 3\nQ 1 4\n"
)

NEG_INF = -(10 ** 30)


class Fenwick:
    def __init__(self, size, ones=False):
        self.size = size
        self.tree = [0] * (size + 1)
        if ones:
            self.tree = [index & -index for index in range(size + 1)]
        self.top = 1
        while self.top * 2 <= size:
            self.top *= 2

    def add(self, index, delta):
        tree = self.tree
        size = self.size
        while index <= size:
            tree[index] += delta
            index += index & -index

    def kth(self, rank):
        tree = self.tree
        size = self.size
        index = 0
        step = self.top
        while step:
            following = index + step
            if following <= size and tree[following] < rank:
                index = following
                rank -= tree[following]
            step >>= 1
        return index + 1


class MaxTree:
    def __init__(self, size):
        self.base = 1
        while self.base < max(size, 1):
            self.base *= 2
        self.tree = [NEG_INF] * (2 * self.base)

    def set(self, index, value):
        tree = self.tree
        node = self.base + index - 1
        tree[node] = value
        node >>= 1
        while node:
            tree[node] = max(tree[2 * node], tree[2 * node + 1])
            node >>= 1

    def best(self, left, right):
        tree = self.tree
        result = NEG_INF
        left = self.base + left - 1
        right = self.base + right - 1
        while left <= right:
            if left & 1:
                result = max(result, tree[left])
                left += 1
            if not right & 1:
                result = max(result, tree[right])
                right -= 1
            left >>= 1
            right >>= 1
        return result


def parse(text):
    tokens = text.split()
    position = 0
    count = int(tokens[position])
    position += 1
    events = []
    for _ in range(count):
        kind = tokens[position]
        position += 1
        first = int(tokens[position])
        second = int(tokens[position + 1])
        position += 2
        events.append((kind, first, second))
    return events


def oracle(text):
    events = parse(text)
    total = sum(1 for event in events if event[0] == "A")
    if total == 0:
        return ""
    free = Fenwick(total, ones=True)
    final_position = [0] * total
    soldier = total - 1
    for event in reversed(events):
        if event[0] == "A":
            slot = free.kth(event[2])
            final_position[soldier] = slot
            free.add(slot, -1)
            soldier -= 1
    present = Fenwick(total)
    values = MaxTree(total)
    answers = []
    soldier = 0
    for event in events:
        if event[0] == "A":
            slot = final_position[soldier]
            soldier += 1
            present.add(slot, 1)
            values.set(slot, event[1])
        else:
            left = present.kth(event[1])
            right = present.kth(event[2])
            answers.append(str(values.best(left, right)))
    return "".join(answer + "\n" for answer in answers)


def brute(text):
    line = []
    answers = []
    for kind, first, second in parse(text):
        if kind == "A":
            line.insert(second - 1, first)
        else:
            answers.append(str(max(line[first - 1:second])))
    return "".join(answer + "\n" for answer in answers)


for trial in range(300):
    generator = random.Random(6800 + trial)
    events = []
    size = 0
    for _ in range(generator.randint(1, 40)):
        if size == 0 or generator.random() < 0.55:
            events.append(("A", generator.randint(-4, 4), generator.randint(1, size + 1)))
            size += 1
        else:
            left = generator.randint(1, size)
            events.append(("Q", left, generator.randint(left, size)))
    text = f"{len(events)}\n" + "".join(f"{k} {a} {b}\n" for k, a, b in events)
    assert oracle(text) == brute(text), text


def document(events):
    return f"{len(events)}\n" + "".join(f"{kind} {first} {second}\n" for kind, first, second in events)


def random_document(generator, limit):
    events = []
    size = 0
    for _ in range(generator.randint(1, limit)):
        if size == 0 or generator.random() < 0.55:
            events.append(("A", generator.randint(-10 ** 9, 10 ** 9), generator.randint(1, size + 1)))
            size += 1
        else:
            left = generator.randint(1, size)
            events.append(("Q", left, generator.randint(left, size)))
    return document(events)


generator = random.Random(20261214)
max_events = []
max_size = 0
for index in range(100000):
    if index % 20 == 19 and max_size > 0:
        left = generator.randint(1, max_size)
        max_events.append(("Q", left, generator.randint(left, max_size)))
    else:
        cycle = index % 3
        if cycle == 0:
            position = 1
        elif cycle == 1:
            position = max_size + 1
        else:
            position = generator.randint(1, max_size + 1)
        value = -1000000000 if index % 2 == 0 else 1000000000
        max_events.append(("A", value, position))
        max_size += 1
MAX_INPUT = document(max_events)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT = document([("A", -1000000000, 1)] + [("Q", 1, 1)] * 99999)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("QMAX3VN", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([("A", 5, 1), ("Q", 1, 1)]),
    document([("A", -5, 1), ("A", 7, 1), ("Q", 1, 2)]),
    document([("A", 3, 1), ("A", 4, 2), ("A", 5, 3), ("Q", 1, 3), ("Q", 3, 3), ("Q", 2, 2)]),
    document([("A", 0, 1), ("Q", 1, 1), ("A", 0, 2), ("Q", 1, 2), ("Q", 2, 2)]),
    document([("A", -1000000000, 1), ("Q", 1, 1)]),
    document([("A", 1000000000, 1), ("Q", 1, 1)]),
    document([("A", 42, 1)]),
])
suite.add_many("03_boundary", [
    document([("A", 1000000000, 1), ("A", -1000000000, 2), ("Q", 1, 2), ("Q", 1, 1), ("Q", 2, 2)]),
    document([("A", -1000000000, 1), ("A", 1000000000, 1), ("Q", 1, 2), ("Q", 1, 1), ("Q", 2, 2)]),
    document([("A", 1000000000, 1), ("A", 1000000000, 1), ("A", 1000000000, 1), ("Q", 1, 3)]),
    document([("A", -1000000000, 1), ("A", -1000000000, 1), ("Q", 1, 2)]),
    document([("A", 7, 1), ("A", 8, 2), ("A", 9, 2), ("Q", 1, 3), ("Q", 2, 2), ("Q", 1, 1)]),
    document([("A", 1, 1), ("A", 2, 2), ("A", 3, 3), ("A", 4, 4), ("Q", 4, 4), ("Q", 1, 4)]),
])
suite.add_many("04_structured", [
    document([("A", index, index + 1) for index in range(2000)] +
             [("Q", 1, 2000), ("Q", 1, 1), ("Q", 1000, 1001)]),
    document([("A", 2000 - index, 1) for index in range(2000)] +
             [("Q", 1, 2000), ("Q", 2000, 2000), ("Q", 999, 1000)]),
    document([("A", 7, (index * 13) % (index + 1) + 1) for index in range(2000)] +
             [("Q", 1, 2000), ("Q", 500, 500)]),
    document([("A", 1000000000 if index % 2 == 0 else -1000000000, index + 1)
              for index in range(2000)] + [("Q", 1, 2000), ("Q", 2, 2000)]),
    document([("A", index % 5, (index * 7) % (index + 1) + 1) for index in range(2000)] +
             [("Q", 1, 2000), ("Q", 1, 1000), ("Q", 1001, 2000)]),
    document([("A", index % 11 - 5, 1 if index % 2 == 0 else index + 1) for index in range(2000)] +
             [("Q", 1, 2000), ("Q", 1000, 1000)]),
])
front_events = []
front_size = 0
for index in range(5000):
    front_events.append(("A", index % 2001 - 1000, 1))
    front_size += 1
    if index % 500 == 499:
        front_events.append(("Q", 1, front_size))
suite.add("05_adversarial", "front_inserts", document(front_events))
back_events = []
back_size = 0
for index in range(5000):
    back_events.append(("A", index % 2001 - 1000, back_size + 1))
    back_size += 1
    if index % 500 == 499:
        back_events.append(("Q", 1, back_size))
suite.add("05_adversarial", "back_inserts", document(back_events))
middle_events = []
middle_size = 0
for index in range(5000):
    middle_events.append(("A", index % 2001 - 1000, middle_size // 2 + 1))
    middle_size += 1
    if index % 500 == 499:
        middle_events.append(("Q", 1, middle_size))
suite.add("05_adversarial", "middle_inserts", document(middle_events))
sliding = [("A", (index * 37) % 2001 - 1000, (index * 17) % (index + 1) + 1) for index in range(3000)]
sliding += [("Q", (index % 1500) + 1, 1500 + (index % 1501)) for index in range(3000)]
suite.add("05_adversarial", "sliding_ranges", document(sliding))

suite.random_cases(lambda rng, count: random_document(rng, 30), seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    for first in (-2, 0, 2):
        for second in (-2, 0, 2):
            cases.append(document([("A", first, 1), ("A", second, 2),
                                   ("Q", 1, 2), ("Q", 1, 1), ("Q", 2, 2)]))
    for third in (-2, 0, 2):
        cases.append(document([("A", third, 1), ("A", third, 2), ("A", third, 1),
                               ("Q", 1, 3), ("Q", 2, 3), ("Q", 1, 2)]))
    for first in (-2, 0, 2):
        for second in (-2, 0, 2):
            cases.append(document([("A", first, 1), ("A", second, 2), ("A", first, 2),
                                   ("Q", 1, 3), ("Q", 2, 2), ("Q", 3, 3)]))
    for index, text in enumerate(cases):
        yield f"g{index:03d}", text


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "mixed_extremes", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "single_soldier", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

BASE = document([("A", 5, 1), ("A", -3, 1), ("Q", 1, 2), ("A", 9, 3), ("Q", 2, 3)])
suite.add_many("10_format", [
    "".join(" " + line + " \n" for line in BASE.splitlines()),
    BASE.replace("\n", "\r\n"),
    BASE.replace(" ", "\t"),
    "\n\n" + BASE.replace("\n", "\n\n"),
    "00005\nA 0000000005 0001\nA -0003 01\nQ 01 0002\nA 9 3\nQ 2 03\n",
])
suite.add("10_format", "no_final_newline", BASE[:-1], raw=True)
suite.add_many("11_state", [
    document([("A", 5, 1)] + [("Q", 1, 1)] * 50),
    document([("A", index, 1 + index % 2) for index in range(100)] + [("Q", 1, 100)]),
    document([("A", 4, 1), ("A", 8, 2), ("A", 2, 3)] + [("Q", 1, 3)] * 20 +
             [("A", 9, 2)] + [("Q", 1, 4)] * 20),
    document([event for index in range(50)
              for event in (("A", index, 1), ("Q", 1, index + 1))]),
    document([("A", 1, 1), ("A", 2, 1), ("Q", 1, 2), ("A", 3, 2), ("Q", 1, 3), ("Q", 2, 3)] * 10),
])
suite.add_many("12_numeric", [
    document([("A", 1000000000, index + 1) for index in range(30000)] + [("Q", 1, 30000)]),
    document([("A", -1000000000, index + 1) for index in range(30000)] + [("Q", 1, 30000)]),
    document([("A", 1000000000 if index % 2 == 0 else -1000000000, 1)
              for index in range(30000)] + [("Q", 1, 30000), ("Q", 15000, 15001)]),
    document([("A", 999999999, 1), ("A", 1000000000, 1), ("Q", 1, 2), ("Q", 1, 1),
              ("A", -1000000000, 2), ("Q", 1, 3)]),
    document([("A", -999999999, 1), ("A", -1000000000, 1), ("Q", 1, 2), ("Q", 2, 2)]),
])
long_events = [("A", (index * 7919) % 2000000001 - 1000000000, index + 1) for index in range(50000)]
long_events += [("Q", 1, 50000)] * 50000
suite.add("13_long_run", "insert_then_query", document(long_events))
long_front = [("A", (index * 104729) % 2000000001 - 1000000000, 1) for index in range(25000)]
long_front += [("Q", index % 25000 + 1, index % 25000 + 1)] * 75000
suite.add("13_long_run", "front_insert_then_point_query", document(long_front))
extreme_events = []
extreme_size = 0
for index in range(99999):
    position = 1 if index % 2 == 0 else extreme_size + 1
    extreme_events.append(("A", 1000000000 if index % 4 < 2 else -1000000000, position))
    extreme_size += 1
extreme_events.append(("Q", 1, extreme_size))
suite.add("14_extreme", "both_ends", document(extreme_events))
extreme_mixed = [("A", generator.randint(-10 ** 9, 10 ** 9), generator.randint(1, index + 1))
                 for index in range(50000)]
for index in range(50000):
    left = (index * 13) % 50000 + 1
    extreme_mixed.append(("Q", left, min(50000, left + (index * 7) % 1000)))
suite.add("14_extreme", "mixed_full", document(extreme_mixed))
BASE2 = document([("A", -7, 1), ("A", 4, 2), ("Q", 1, 2), ("A", 6, 1), ("Q", 1, 3)])
suite.add_many("15_envelope", [
    BASE2.replace("\n", " \t\n"),
    "".join(line + "\r\n" for line in BASE2.splitlines()),
    "00005\nA -0007 0001\nA 0004 02\nQ 01 2\nA 0006 1\nQ 1 0003\n",
])
suite.add("15_envelope", "no_final_newline", BASE2[:-1], raw=True)
suite.add("15_envelope", "blank_lines", "\n\n" + BASE2.replace("\n", "\n\n"))
suite.add("16_recursion", "hundred_thousand_front",
          document([("A", index % 2001 - 1000, 1) for index in range(99999)] + [("Q", 1, 99999)]))
suite.add("17_memory", "hundred_thousand_back",
          document([("A", index % 2001 - 1000, index + 1) for index in range(99999)] +
                   [("Q", 1, 99999)]))
suite.add_many("18_precision", [
    document([("A", 999999999 if index % 2 == 0 else 1000000000, index + 1)
              for index in range(30000)] + [("Q", 1, 30000), ("Q", 30000, 30000)]),
    document([("A", -1000000000 if index % 2 == 0 else -999999999, index + 1)
              for index in range(30000)] + [("Q", 1, 30000), ("Q", 1, 1)]),
    document([("A", 1000000000, 1), ("A", -1000000000, 2), ("Q", 1, 2), ("A", 999999999, 3),
              ("Q", 1, 3), ("Q", 2, 3)]),
])
suite.skip("19_collision",
           "the implicit treap is ordered by random priorities over an insertion counter, "
           "so no hashing of keys or values exists")
suite.add_many("20_heuristic_trap", [
    document([("A", 1, 1), ("A", 5, 2), ("A", 2, 3), ("Q", 1, 3), ("Q", 2, 2)]),
    document([("A", 1, 1), ("A", 2, 2), ("A", 9, 3), ("Q", 1, 3), ("Q", 1, 2)]),
    document([("A", 9, 1), ("A", 2, 2), ("A", 1, 3), ("Q", 1, 3), ("Q", 2, 3)]),
    document([("A", 100, 1), ("A", 1, 2), ("A", 2, 3), ("Q", 2, 3), ("Q", 1, 1)]),
    document([("A", 5, 1), ("Q", 1, 1), ("A", 9, 1), ("Q", 1, 2), ("Q", 2, 2)]),
    document([("A", -5, 1), ("A", -1, 2), ("A", -9, 3), ("Q", 1, 3), ("Q", 1, 1), ("Q", 3, 3)]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
