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

MAX_KEY = 2 ** 31 - 1


class TreapOracle:
    def __init__(self):
        self.keys = [0]
        self.weights = [0]
        self.left = [0]
        self.right = [0]
        self.parent = [0]
        self.lookup = {}
        self.root = 0

    def rotate_right(self, node):
        upper = self.left[node]
        self.left[node] = self.right[upper]
        if self.right[upper]:
            self.parent[self.right[upper]] = node
        self.parent[upper] = self.parent[node]
        if self.parent[node] == 0:
            self.root = upper
        elif self.left[self.parent[node]] == node:
            self.left[self.parent[node]] = upper
        else:
            self.right[self.parent[node]] = upper
        self.right[upper] = node
        self.parent[node] = upper

    def rotate_left(self, node):
        upper = self.right[node]
        self.right[node] = self.left[upper]
        if self.left[upper]:
            self.parent[self.left[upper]] = node
        self.parent[upper] = self.parent[node]
        if self.parent[node] == 0:
            self.root = upper
        elif self.left[self.parent[node]] == node:
            self.left[self.parent[node]] = upper
        else:
            self.right[self.parent[node]] = upper
        self.left[upper] = node
        self.parent[node] = upper

    def insert(self, key, weight):
        self.keys.append(key)
        self.weights.append(weight)
        self.left.append(0)
        self.right.append(0)
        self.parent.append(0)
        node = len(self.keys) - 1
        self.lookup[key] = node
        if self.root == 0:
            self.root = node
            return
        walk = self.root
        while True:
            if key < self.keys[walk]:
                if self.left[walk] == 0:
                    self.left[walk] = node
                    self.parent[node] = walk
                    break
                walk = self.left[walk]
            else:
                if self.right[walk] == 0:
                    self.right[walk] = node
                    self.parent[node] = walk
                    break
                walk = self.right[walk]
        while self.parent[node] != 0 and self.weights[node] > self.weights[self.parent[node]]:
            upper = self.parent[node]
            if self.left[upper] == node:
                self.rotate_right(upper)
            else:
                self.rotate_left(upper)

    def delete(self, key):
        node = self.lookup.pop(key)
        while self.left[node] != 0 or self.right[node] != 0:
            if self.right[node] == 0:
                self.rotate_right(node)
            elif self.left[node] == 0:
                self.rotate_left(node)
            elif self.weights[self.left[node]] > self.weights[self.right[node]]:
                self.rotate_right(node)
            else:
                self.rotate_left(node)
        upper = self.parent[node]
        if upper == 0:
            self.root = 0
        elif self.left[upper] == node:
            self.left[upper] = 0
        else:
            self.right[upper] = 0

    def depth(self, node):
        depth = 0
        while self.parent[node] != 0:
            depth += 1
            node = self.parent[node]
        return depth

    def distance(self, first_key, second_key):
        first = self.lookup[first_key]
        second = self.lookup[second_key]
        total = self.depth(first) + self.depth(second)
        first_depth = self.depth(first)
        second_depth = self.depth(second)
        while first_depth > second_depth:
            first = self.parent[first]
            first_depth -= 1
        while second_depth > first_depth:
            second = self.parent[second]
            second_depth -= 1
        while first != second:
            first = self.parent[first]
            second = self.parent[second]
            first_depth -= 1
        return total - 2 * first_depth


def oracle(text):
    tokens = [int(value) for value in text.split()]
    operation_total = tokens[0]
    treap = TreapOracle()
    answers = []
    cursor = 1
    for _ in range(operation_total):
        code = tokens[cursor]
        cursor += 1
        if code == 0:
            treap.insert(tokens[cursor], tokens[cursor + 1])
            cursor += 2
        elif code == 1:
            treap.delete(tokens[cursor])
            cursor += 1
        else:
            answers.append(str(treap.distance(tokens[cursor], tokens[cursor + 1])))
            cursor += 2
    return "\n".join(answers) + "\n" if answers else ""


SAMPLE = """12
0 4 17535
0 10 38964
0 2 21626
0 1 61321
2 1 10
2 10 4
1 10
1 1
0 8 42634
2 8 4
2 8 2
2 4 2
"""
SAMPLE_OUT = "1\n2\n2\n1\n1\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("3\n0 5 10\n0 2 20\n2 5 2\n") == "1\n"
assert oracle("5\n0 1 1\n0 2 2\n0 3 3\n2 1 3\n2 1 2\n") == "2\n1\n"
assert oracle("2\n0 7 9\n2 7 7\n") == "0\n"


def operation_text(operations):
    return str(len(operations)) + "\n" + "".join(
        " ".join(str(value) for value in operation) + "\n" for operation in operations)


def chain_case(count):
    operations = [(0, key, key) for key in range(1, count + 1)]
    queries = []
    step = 997
    for index in range(count):
        first = 1 + (index * step) % count
        second = 1 + (index * step * 7 + 12345) % count
        queries.append((2, first, second))
    operations.extend(queries)
    text = operation_text(operations)
    expected = "\n".join(str(abs(first - second)) for _, first, second in queries) + "\n"
    return text, expected


def random_operations(rng, count):
    keys = rng.sample(range(1, MAX_KEY + 1), count)
    weights = rng.sample(range(1, MAX_KEY + 1), count)
    live = []
    operations = []
    cursor = 0
    for _ in range(count):
        choices = []
        if cursor < count - 5:
            choices.extend([0, 0, 0])
        if live:
            choices.append(1)
        if len(live) >= 2:
            choices.append(2)
        code = rng.choice(choices)
        if code == 0:
            operations.append((0, keys[cursor], weights[cursor]))
            live.append(keys[cursor])
            cursor += 1
        elif code == 1:
            key = live.pop(rng.randrange(len(live)))
            operations.append((1, key))
        else:
            first, second = rng.sample(live, 2)
            operations.append((2, first, second))
    return operation_text(operations)


def build_random_block(rng, count):
    return random_operations(rng, count)


def exhaustive_blocks():
    keys = [11, 23, 37, 41]
    pairs = list(itertools.combinations(keys, 2))
    for index, weights in enumerate(itertools.permutations([101, 211, 307, 401])):
        operations = [(0, key, weight) for key, weight in zip(keys, weights)]
        operations.extend((2, first, second) for first, second in pairs)
        yield f"p{index:02d}", operation_text(operations)


def main():
    cases = []

    def add(cls, label, text, expected=None, seed="", raw=False):
        cases.append((cls, label, text, expected, seed, raw))

    add("01_sample", "sample", SAMPLE, SAMPLE_OUT, raw=True)

    add("02_tiny", "single", operation_text([(0, 1, 1), (2, 1, 1)]))
    add("02_tiny", "two", operation_text([(0, 1, 5), (0, 2, 9), (2, 1, 2), (1, 2), (2, 1, 1)]))
    add("02_tiny", "minmax", operation_text([(0, 1, MAX_KEY), (0, MAX_KEY, 1),
                                             (2, 1, MAX_KEY), (1, 1), (2, MAX_KEY, MAX_KEY)]))
    add("02_tiny", "delete_root", operation_text([(0, 5, 10), (0, 3, 20), (1, 3), (2, 5, 5)]))

    add("03_boundary", "max_keys", operation_text([(0, 1, 1), (0, MAX_KEY, MAX_KEY),
                                                   (2, 1, MAX_KEY)]))
    add("03_boundary", "max_weights", operation_text([(0, 1, MAX_KEY - 1), (0, MAX_KEY, MAX_KEY),
                                                      (2, 1, MAX_KEY), (1, 1), (2, MAX_KEY, MAX_KEY)]))
    add("03_boundary", "adjacent", operation_text([(0, 100, 1), (0, 101, 2), (0, 102, 3),
                                                   (2, 100, 102), (2, 102, 101)]))
    add("03_boundary", "one_below", operation_text([(0, MAX_KEY - 1, MAX_KEY - 2),
                                                    (0, MAX_KEY, MAX_KEY - 1),
                                                    (2, MAX_KEY - 1, MAX_KEY)]))

    add("04_structured", "increasing", operation_text(
        [(0, key, key) for key in range(1, 65)] + [(2, 1, 64), (2, 2, 63), (2, 32, 33)]))
    add("04_structured", "decreasing", operation_text(
        [(0, key, 65 - key) for key in range(1, 65)] + [(2, 1, 64), (2, 2, 63)]))
    add("04_structured", "flat_weights", operation_text(
        [(0, key, 5000 + key) for key in range(1, 33)] + [(2, 1, 32)]))
    add("04_structured", "zigzag", operation_text(
        [(0, key, 10000 + ((key * 37) % 64)) for key in range(1, 65)] +
        [(2, 1, 64), (2, 2, 63)]))
    add("04_structured", "delete_middle", operation_text(
        [(0, 10, 100), (0, 20, 200), (0, 30, 300), (1, 20),
         (2, 10, 30), (1, 10), (2, 30, 30)]))

    chain_text, chain_expected = chain_case(100000)
    add("05_adversarial", "chain", chain_text, chain_expected)
    add("05_adversarial", "reverse_queries", operation_text(
        [(0, key, key) for key in range(1, 2001)] + [(2, 1, 2000), (2, 2000, 1), (2, 1000, 1001)]))

    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        add("06_random", f"s{seed:02d}", build_random_block(rng, 200), seed=seed)

    for label, text in exhaustive_blocks():
        add("07_exhaustive", label, text)

    big_keys = random.Random(99).sample(range(1, MAX_KEY + 1), 200000)
    big_weights = random.Random(100).sample(range(1, MAX_KEY + 1), 200000)
    big_operations = [(0, big_keys[index], big_weights[index]) for index in range(100000)]
    big_operations.extend((2, big_keys[index % 100000], big_keys[(index * 7 + 1) % 100000])
                          for index in range(100000))
    add("08_max_input", "full", operation_text(big_operations))

    output_operations = [(0, big_keys[index], big_weights[index]) for index in range(100000)]
    output_operations.extend((2, big_keys[index], big_keys[(index + 1) % 100000])
                             for index in range(100000))
    add("09_max_output", "queries", operation_text(output_operations))

    add("10_format", "blank_lines", "\n".join(
        ["4", "0 1 7", "", "0 2 9", "2 1 2", "", "1 2", "2 1 1"]) + "\n", raw=True)
    add("10_format", "crlf", "4\r\n0 1 7\r\n0 2 9\r\n2 1 2\r\n2 2 1\r\n", raw=True)
    add("10_format", "spaces", "3\n  0   1   7 \n 0 2 9\n2 1 2\n", raw=True)
    add("11_state", "repeat", operation_text(
        [(0, 7, 70), (2, 7, 7), (1, 7), (0, 7, 70), (2, 7, 7)] * 100))
    mixed_ops = []
    for block in range(100):
        base = block * 10
        mixed_ops.extend((0, base + offset + 1, (base + offset + 1) * 7 + 3)
                         for offset in range(5))
        mixed_ops.append((2, base + 1, base + 5))
        mixed_ops.extend((1, base + offset + 1) for offset in range(5))
    add("11_state", "mixed", operation_text(mixed_ops))
    add("12_numeric", "wide", operation_text(
        [(0, 1, 1), (0, 2, MAX_KEY), (0, 3, 2), (2, 1, 3), (2, 2, 3), (1, 2), (2, 1, 3)]))
    add("12_numeric", "extreme_pair", operation_text(
        [(0, MAX_KEY - 2, MAX_KEY - 3), (0, MAX_KEY - 1, MAX_KEY - 1),
         (0, MAX_KEY, MAX_KEY - 2), (2, MAX_KEY - 2, MAX_KEY)]))

    long_ops = [(0, big_keys[index], big_weights[index]) for index in range(100000)]
    long_ops.extend((2, big_keys[(index * 7919) % 100000], big_keys[(index * 104729) % 100000])
                    for index in range(100000))
    add("13_long_run", "many_queries", operation_text(long_ops))

    extreme_keys = random.Random(123).sample(range(MAX_KEY - 400000, MAX_KEY + 1), 200000)
    extreme_weights = random.Random(456).sample(range(MAX_KEY - 400000, MAX_KEY + 1), 200000)
    extreme_ops = [(0, extreme_keys[index], extreme_weights[index]) for index in range(100000)]
    extreme_ops.extend((2, extreme_keys[index], extreme_keys[99999 - index])
                       for index in range(100000))
    add("14_extreme", "combined", operation_text(extreme_ops))

    add("15_envelope", "no_newline", "3\n0 1 7\n0 2 9\n2 1 2", raw=True)
    add("15_envelope", "tabs", "3\n0\t1\t7\n0\t2\t9\n2\t1\t2\n", raw=True)
    add("15_envelope", "leading_zeros", "4\n0 0001 0007\n0 0002 0009\n2 0001 0002\n1 0002\n", raw=True)
    add("15_envelope", "crlf", "3\r\n0 5 7\r\n0 9 3\r\n2 5 9\r\n", raw=True)

    memory_weights = random.Random(777).sample(range(1, MAX_KEY + 1), 200000)
    add("17_memory", "max_nodes", operation_text(
        [(0, key, memory_weights[key - 1]) for key in range(1, 200001)] +
        [(2, 1, 200000), (2, 100000, 100001)]))

    expected_outputs = []
    for cls, label, text, expected, seed, raw in cases:
        if expected is None:
            expected = oracle(text)
        expected_outputs.append(expected)
    max_input = max(len(text.encode("utf-8")) for (cls, _, text, _, _, _), value in zip(cases, expected_outputs) if cls == "08_max_input")
    max_output = max(len(value.encode("utf-8")) for (cls, _, _, _, _, _), value in zip(cases, expected_outputs) if cls == "09_max_output")

    suite = Suite("COT5", oracle, ROOT, level=2,
                  max_input_bytes=max_input, max_output_bytes=max_output)
    for (cls, label, text, expected, seed, raw), computed in zip(cases, expected_outputs):
        suite.add(cls, label, text, seed=seed,
                  expected=expected if expected is not None else computed, raw=raw)
    suite.skip("16_recursion", "The treap operations are iterative; the statement has no recursive input shape.")
    suite.skip("18_precision", "All keys, weights and answers are exact integers; the statement has no floating point.")
    suite.skip("19_collision", "The treap stores each key once in an ordered tree; it uses no hash container.")
    suite.skip("20_heuristic_trap", "The distance answer is exact from the treap shape; there is no heuristic choice.")

    report = suite.write()
    print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")


if __name__ == "__main__":
    main()
