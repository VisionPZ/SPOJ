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

sys.setrecursionlimit(1000000)


class Treap:
    def __init__(self, size):
        self.left = [0] * (size + 1)
        self.right = [0] * (size + 1)
        self.size = [0] * (size + 1)
        self.priority = [0] * (size + 1)
        self.reversed = [False] * (size + 1)
        self.parent = [0] * (size + 1)
        generator = random.Random(987654321)
        for index in range(1, size + 1):
            self.priority[index] = generator.getrandbits(30)
        self.root = 0
        for index in range(1, size + 1):
            self.size[index] = 1
            self.root = self.merge(self.root, index)

    def push(self, node):
        if node and self.reversed[node]:
            left = self.left[node]
            right = self.right[node]
            self.left[node] = right
            self.right[node] = left
            if left:
                self.reversed[left] = not self.reversed[left]
            if right:
                self.reversed[right] = not self.reversed[right]
            self.reversed[node] = False

    def pull(self, node):
        if not node:
            return
        left = self.left[node]
        right = self.right[node]
        self.size[node] = 1 + self.size[left] + self.size[right]
        if left:
            self.parent[left] = node
        if right:
            self.parent[right] = node

    def merge(self, first, second):
        if not first:
            if second:
                self.parent[second] = 0
            return second
        if not second:
            self.parent[first] = 0
            return first
        if self.priority[first] > self.priority[second]:
            self.push(first)
            self.right[first] = self.merge(self.right[first], second)
            self.pull(first)
            self.parent[first] = 0
            return first
        self.push(second)
        self.left[second] = self.merge(first, self.left[second])
        self.pull(second)
        self.parent[second] = 0
        return second

    def split(self, node, count):
        if not node:
            return 0, 0
        self.push(node)
        if self.size[self.left[node]] >= count:
            first, second = self.split(self.left[node], count)
            self.left[node] = second
            self.pull(node)
            if first:
                self.parent[first] = 0
            self.parent[node] = 0
            return first, node
        first, second = self.split(self.right[node], count - self.size[self.left[node]] - 1)
        self.right[node] = first
        self.pull(node)
        if second:
            self.parent[second] = 0
        self.parent[node] = 0
        return node, second

    def push_path(self, node):
        path = []
        while node:
            path.append(node)
            node = self.parent[node]
        for position in range(len(path) - 1, -1, -1):
            self.push(path[position])

    def rank(self, node):
        self.push_path(node)
        result = self.size[self.left[node]] + 1
        while self.parent[node]:
            parent = self.parent[node]
            if self.right[parent] == node:
                result += self.size[self.left[parent]] + 1
            node = parent
        return result

    def reverse(self, left_rank, right_rank):
        first, rest = self.split(self.root, left_rank - 1)
        middle, last = self.split(rest, right_rank - left_rank + 1)
        if middle:
            self.reversed[middle] = not self.reversed[middle]
        self.root = self.merge(first, self.merge(middle, last))


def scenario_answer(heights):
    count = len(heights)
    treap = Treap(count)
    order = sorted(range(count), key=lambda index: (heights[index], index))
    answers = []
    for step, target in enumerate(order):
        position = treap.rank(target + 1)
        answers.append(position)
        treap.reverse(step + 1, position)
    return answers


def naive_answer(heights):
    current = list(range(len(heights)))
    order = sorted(range(len(heights)), key=lambda index: (heights[index], index))
    answers = []
    for step, target in enumerate(order):
        position = current.index(target)
        answers.append(position + 1)
        current[step:position + 1] = reversed(current[step:position + 1])
    return answers


def oracle(text):
    tokens = [int(value) for value in text.split()]
    position = 0
    lines = []
    while position < len(tokens):
        count = tokens[position]
        position += 1
        if count == 0:
            break
        heights = tokens[position:position + count]
        position += count
        lines.append(" ".join(str(value) for value in scenario_answer(heights)))
    return "\n".join(lines) + "\n"


SAMPLE = """6
3 4 5 1 6 2
4
3 3 2 1
0
"""
SAMPLE_OUT = """4 6 4 5 6 6
4 2 4 4
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert scenario_answer([1]) == [1]
assert scenario_answer([5, 5, 5, 5]) == [1, 2, 3, 4]
assert scenario_answer([2, 1, 2, 1]) == [2, 4, 4, 4]

rng_check = random.Random(20261203)
for _ in range(200):
    size = rng_check.randint(1, 40)
    heights = [rng_check.randint(1, 5) for _ in range(size)]
    assert scenario_answer(heights) == naive_answer(heights)


def scenario_body(heights):
    return f"{len(heights)}\n" + " ".join(str(value) for value in heights) + "\n"


def scenario_text(heights):
    return scenario_body(heights) + "0\n"


def multi_text(scenarios):
    return "".join(scenario_body(heights) for heights in scenarios) + "0\n"


suite = Suite("CERC07S", oracle, ROOT, level=2,
              max_input_bytes=1050000, max_output_bytes=750000)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    scenario_text([1]),
    scenario_text([2]),
    scenario_text([1, 1]),
    scenario_text([2, 1]),
    scenario_text([1, 2]),
    scenario_text([1, 2, 3]),
    scenario_text([3, 2, 1]),
    scenario_text([5, 5, 5]),
    scenario_text([1, 1, 1, 1]),
    multi_text([[1], [2, 1], [3, 2, 1]]),
])
suite.add_many("03_boundary", [
    scenario_text([1000000000]),
    scenario_text([1, 1000000000]),
    scenario_text([1000000000, 1]),
    scenario_text([1] * 10),
    scenario_text([1000000000] * 10),
    scenario_text(list(range(1, 101))),
    scenario_text(list(range(100, 0, -1))),
    scenario_text([1000000000 - index for index in range(100)]),
])
suite.add_many("04_structured", [
    scenario_text(list(range(1, 201))),
    scenario_text(list(range(200, 0, -1))),
    scenario_text([7] * 200),
    scenario_text([1, 2] * 100),
    scenario_text([2, 1] * 100),
    scenario_text([1] * 100 + [1000000000] * 100),
    scenario_text([1000000000] * 100 + [1] * 100),
    scenario_text([1, 2, 3, 2, 1] * 40),
    multi_text([[3, 2, 1], [1, 2, 3], [2, 2, 2]]),
])
suite.add_many("05_adversarial", [
    scenario_text(list(range(100000, 0, -1))),
    scenario_text([1] * 100000),
    scenario_text([1000000000] * 100000),
    scenario_text([index % 2 + 1 for index in range(100000)]),
])


def random_block(rng, per_seed):
    size = rng.randint(per_seed // 2, per_seed)
    mode = rng.randint(0, 3)
    if mode == 0:
        heights = [rng.randint(1, 5) for _ in range(size)]
    elif mode == 1:
        heights = [rng.randint(1, 1000) for _ in range(size)]
    elif mode == 2:
        heights = [rng.randint(1, 1000000000) for _ in range(size)]
    else:
        heights = [rng.randint(1, 10) if rng.random() < 0.7 else rng.randint(1, 1000000000)
                   for _ in range(size)]
    return scenario_text(heights)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_cases():
    import itertools
    for size in range(1, 5):
        for digits in itertools.product((6, 7, 8), repeat=size):
            label = f"n{size}_" + "".join(str(value) for value in digits)
            yield label, scenario_text(list(digits))


suite.exhaustive_cases(exhaustive_cases)

random.seed(20261203)
max_heights = [random.randint(1, 1000000000) for _ in range(100000)]
suite.add("08_max_input", "max_points", scenario_text(max_heights))
other_heights = [random.randint(1, 1000000000) for _ in range(100000)]
suite.add("09_max_output", "max_answer_line", scenario_text(other_heights))
suite.add_many("10_format", [
    "6\r\n3 4 5 1 6 2\r\n4\r\n3 3 2 1\r\n0\r\n",
    " 6 \n3 4 5 1 6 2\n 4 \n3 3 2 1\n 0 \n",
    "6\n3\t4\t5\t1\t6\t2\n4\n3\t3\t2\t1\n0\n",
    "6\n\n3 4 5 1 6 2\n\n4\n3 3 2 1\n\n0\n",
    "3\n3 4 5\n0",
])
suite.add_many("11_state", [
    multi_text([[3, 4, 5, 1, 6, 2], [6, 2, 1, 5, 4, 3], [1, 2, 3, 4, 5, 6]]),
    multi_text([[5, 5, 5, 5], [5, 5, 5, 5], [5, 5, 5, 5]]),
    multi_text([[3, 2, 1]] * 20),
])
suite.add_many("12_numeric", [
    scenario_text([1000000000] * 1000),
    scenario_text([1000000000 - index for index in range(1000)]),
    scenario_text([1] * 999 + [1000000000]),
    multi_text([[1000000000], [1000000000, 1], [1, 1000000000]]),
])
suite.add("13_long_run", "max_repeated", scenario_text([random.randint(1, 1000000000) for _ in range(100000)]))
suite.add(
    "14_extreme",
    "two_max",
    multi_text([
        [random.randint(1, 1000000000) for _ in range(100000)],
        [1000000000 - index for index in range(100000)],
    ]),
)
suite.add("15_envelope", "no_newline", "3\n3 2 1\n0", raw=True)
suite.add("15_envelope", "tabs", "3\t\n3\t2\t1\t\n0\n", raw=True)
suite.add("15_envelope", "blank_lines", "\n\n3\n\n3 2 1\n\n0\n\n", raw=True)
suite.add("17_memory", "max_tree", scenario_text([random.randint(1, 1000000000) for _ in range(100000)]))
suite.skip("16_recursion", "The splay tree is balanced with depth O(log n); the statement has no deep recursion or chain.")
suite.skip("18_precision", "All heights and positions are integers and the program uses exact comparisons.")
suite.skip("19_collision", "The program stores samples in a splay tree keyed by integer heights; the statement supplies no adversary-chosen hash keys.")
suite.skip("20_heuristic_trap", "The reversal sequence is uniquely defined by the sorted samples, so no greedy or approximate choice exists.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
