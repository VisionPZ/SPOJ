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

MAX_N = 100000
MAX_VALUE = 10 ** 9
sys.setrecursionlimit(1000000)


class TreapNode:
    __slots__ = ("key", "priority", "left", "right", "lazy", "token")

    def __init__(self, key, priority, token):
        self.key = key
        self.priority = priority
        self.left = None
        self.right = None
        self.lazy = 0
        self.token = token


def apply_add(node, delta):
    if node is not None:
        node.key += delta
        node.lazy += delta


def push(node):
    delta = node.lazy
    if delta:
        apply_add(node.left, delta)
        apply_add(node.right, delta)
        node.lazy = 0


def split_tree(root, key):
    if root is None:
        return None, None
    push(root)
    if root.key < key:
        left_part, right_part = split_tree(root.right, key)
        root.right = left_part
        return root, right_part
    left_part, right_part = split_tree(root.left, key)
    root.left = right_part
    return left_part, root


def merge_trees(left_root, right_root):
    if left_root is None:
        return right_root
    if right_root is None:
        return left_root
    if left_root.priority < right_root.priority:
        push(left_root)
        left_root.right = merge_trees(left_root.right, right_root)
        return left_root
    push(right_root)
    right_root.left = merge_trees(left_root, right_root.left)
    return right_root


def treap_oracle(values):
    rng = random.Random(987654321)
    root = None
    for token, value in enumerate(values):
        node = TreapNode(value, rng.getrandbits(30), token)
        left_part, right_part = split_tree(root, value)
        apply_add(right_part, 1)
        root = merge_trees(merge_trees(left_part, node), right_part)
    answer = [0] * len(values)
    stack = []
    current = root
    while stack or current is not None:
        while current is not None:
            push(current)
            stack.append(current)
            current = current.left
        current = stack.pop()
        answer[current.token] = current.key
        current = current.right
    return answer


def brute_oracle(values):
    array = list(values)
    for position in range(len(array)):
        threshold = array[position]
        for earlier in range(position):
            if array[earlier] >= threshold:
                array[earlier] += 1
    return array


def oracle(text):
    tokens = text.split()
    size = int(tokens[0])
    values = [int(value) for value in tokens[1:1 + size]]
    if size <= 512:
        result = brute_oracle(values)
    else:
        result = treap_oracle(values)
    return " ".join(str(value) for value in result) + "\n"


SAMPLE = """4
4 2 1 3
"""
SAMPLE_OUT = """7 4 1 3
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n5\n") == "5\n"
assert oracle("2\n1 1\n") == "2 1\n"
assert brute_oracle([4, 2, 1]) == [6, 3, 1]
assert oracle("3\n4 2 1\n") == "6 3 1\n"
for trial in range(60):
    probe = [1 + (trial * index + index * index) % 9 for index in range(trial + 1)]
    assert treap_oracle(probe) == brute_oracle(probe)
for trial in range(20):
    seed_rng = random.Random(4000 + trial)
    probe = [seed_rng.randint(1, 40) for _ in range(300)]
    assert treap_oracle(probe) == brute_oracle(probe)


def array_case(values):
    return str(len(values)) + "\n" + " ".join(str(value) for value in values) + "\n"


def random_block(rng, count):
    if rng.random() < 0.5:
        return array_case([rng.randint(1, MAX_VALUE) for _ in range(count)])
    return array_case([rng.randint(1, 6) for _ in range(count)])


def exhaustive_cases():
    values = (2, 3, 4)
    for size in range(1, 4):
        total = len(values) ** size
        for mask in range(total):
            chosen = []
            remainder = mask
            for _ in range(size):
                chosen.append(values[remainder % len(values)])
                remainder //= len(values)
            yield f"n{size}_{mask:03d}", array_case(chosen)


small_rng = random.Random(20261204)

suite = Suite("PERMTGEN", oracle, ROOT, level=2,
              max_input_bytes=1100000, max_output_bytes=1000000)
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    array_case([1]),
    array_case([MAX_VALUE]),
    array_case([1, 1]),
    array_case([2, 1]),
    array_case([1, 2]),
    array_case([1, 1, 1]),
    array_case([3, 2, 1]),
    array_case([MAX_VALUE, 1, MAX_VALUE]),
])
suite.add_many("03_boundary", [
    array_case([1, 1, 1, 1, 1]),
    array_case([1, MAX_VALUE]),
    array_case([MAX_VALUE, 1]),
    array_case([MAX_VALUE, MAX_VALUE]),
    array_case(list(range(1, MAX_N + 1))),
    array_case([1] * MAX_N),
])
suite.add_many("04_structured", [
    array_case(list(range(1, 65))),
    array_case(list(range(64, 0, -1))),
    array_case([7] * 64),
    array_case([1, 2] * 32),
    array_case([2, 1] * 32),
    array_case([1, 1, 2, 3, 3, 3, 2, 1] * 8),
])
suite.add_many("05_adversarial", [
    array_case(list(range(5000, 0, -1))),
    array_case(list(range(1, 5001))),
    array_case([MAX_VALUE] * 5000),
    array_case([MAX_VALUE, 1] * 2500),
    array_case([500000001] * 5000),
])
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_cases)
suite.add("08_max_input", "wide", array_case(
    [small_rng.randint(100000000, MAX_VALUE) for _ in range(MAX_N)]))
suite.add("09_max_output", "wide", array_case(
    [small_rng.randint(1, MAX_VALUE) for _ in range(MAX_N)]))
suite.add_many("10_format", [
    "4\n\n4 2 1 3\n",
    "4\n  4   2 1   3  \n",
    "4\r\n4 2 1 3\r\n",
    "1\n\n\n5\n\n",
    "0004\n0004 0002 0001 0003\n",
    "4\t\n4\t2\t1\t3\n",
])
suite.add_many("11_state", [
    array_case([5] * 3000),
    array_case([1, 2] * 1500),
    array_case([7, 7, 7, 3, 3, 3] * 500),
    array_case([9, 8, 9, 8, 1, 9, 8] * 400),
])
suite.add_many("12_numeric", [
    array_case([MAX_VALUE] * 3000),
    array_case([MAX_VALUE - 1] * 3000),
    array_case([MAX_VALUE, MAX_VALUE - 1] * 1500),
    array_case([1, MAX_VALUE] * 1500),
])
suite.add("13_long_run", "descending", array_case(list(range(MAX_N, 0, -1))))
suite.add("14_extreme", "maxval", array_case([MAX_VALUE] * MAX_N))
suite.add_many("15_envelope", [
    "4\r\n4\t2 1 3",
    "1\r\n1000000000",
    "0003\n0001 0002 0003",
    "4  \n4 2 1 3   ",
    "2\n\n\n1 1\r\n",
])
suite.add("17_memory", "maxmem", array_case([MAX_VALUE - 1] * MAX_N))
suite.skip("16_recursion",
            "the input is one flat integer array, so the statement defines no nested or chain-shaped recursion")
suite.skip("18_precision",
            "every value is an integer and the statement uses no floating-point arithmetic or rounding")
suite.skip("19_collision",
            "the statement has no hash container or string keys, only an ordered set of integer values")
suite.skip("20_heuristic_trap",
            "the required answer is exact and the statement offers no greedy or approximate choice")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
