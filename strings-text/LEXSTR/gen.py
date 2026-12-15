#!/usr/bin/env python3
import itertools
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "1\nlmaf\n3\n0 1\n1 2\n2 3\n"


def document(cases):
    parts = [f"{len(cases)}\n"]
    for text, pairs in cases:
        parts.append(f"{text}\n{len(pairs)}\n")
        parts.extend(f"{first} {second}\n" for first, second in pairs)
    return "".join(parts)


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        source = tokens[position]
        position += 1
        pair_count = int(tokens[position])
        position += 1
        parent = list(range(len(source)))

        def find(node):
            while parent[node] != node:
                parent[node] = parent[parent[node]]
                node = parent[node]
            return node

        for _ in range(pair_count):
            first = int(tokens[position])
            second = int(tokens[position + 1])
            position += 2
            root_first = find(first)
            root_second = find(second)
            if root_first != root_second:
                parent[root_first] = root_second
        buckets = {}
        for index in range(len(source)):
            buckets.setdefault(find(index), []).append(index)
        result = list(source)
        for positions in buckets.values():
            chars = sorted(source[index] for index in positions)
            for index, char in zip(positions, chars):
                result[index] = char
        lines.append("".join(result))
    return "\n".join(lines) + "\n"


def brute(source, pairs):
    seen = {source}
    pending = deque([source])
    best = source
    while pending:
        current = pending.popleft()
        best = min(best, current)
        for first, second in pairs:
            if current[first] == current[second]:
                continue
            following = list(current)
            following[first], following[second] = following[second], following[first]
            following = "".join(following)
            if following not in seen:
                seen.add(following)
                pending.append(following)
    return best


for trial in range(200):
    generator = random.Random(7300 + trial)
    length = generator.randint(1, 6)
    source = "".join(generator.choice("abcd") for _ in range(length))
    pair_count = generator.randint(0, 8)
    pairs = [(generator.randrange(length), generator.randrange(length))
             for _ in range(pair_count)]
    assert oracle(document([(source, pairs)])) == brute(source, pairs) + "\n", (source, pairs)

assert oracle(SAMPLE) == "aflm\n"


def max_input_text():
    generator = random.Random(20261215)
    parts = ["10\n"]
    for _ in range(10):
        source = "".join(generator.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(100000))
        parts.append(f"{source}\n100000\n")
        parts.extend(f"{generator.randrange(100000)} {generator.randrange(100000)}\n"
                     for _ in range(100000))
    return "".join(parts)


def extreme_text():
    generator = random.Random(99123)
    parts = ["10\n"]
    for _ in range(10):
        source = "".join(generator.choice("mnopqrstuvwxyz") for _ in range(100000))
        parts.append(f"{source}\n100000\n")
        parts.extend(f"0 {index}\n" for index in range(1, 100000))
        parts.append("0 0\n")
    return "".join(parts)


MAX_INPUT = max_input_text()
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([("z" * 100000, [(0, 0)]) for _ in range(10)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("LEXSTR", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([("a", [(0, 0)])]),
    document([("ba", [(0, 1)])]),
    document([("ab", [(0, 1)])]),
    document([("ab", [(0, 0)])]),
])

ASCENDING = "".join(chr(ord("a") + index % 26) for index in range(300))
DESCENDING = ASCENDING[::-1]
LONG = "".join(chr(ord("a") + index % 26) for index in range(100000))

suite.add_many("03_boundary", [
    document([("z", [(0, 0)])]),
    document([(LONG, [(0, 99999)])]),
    document([("cb", [(0, 1)])]),
])
suite.add_many("04_structured", [
    document([(ASCENDING, [(index, index + 1) for index in range(299)])]),
    document([(DESCENDING, [(index, index + 1) for index in range(299)])]),
    document([("a" * 300, [(index, index + 1) for index in range(299)])]),
    document([("ab" * 150, [(index, (index + 1) % 300) for index in range(300)])]),
])
LONG_DESCENDING = (DESCENDING * 334)[:100000]
suite.add_many("05_adversarial", [
    document([(LONG_DESCENDING, [(index, index + 1) for index in range(99999)])]),
    document([(LONG_DESCENDING, [(0, index) for index in range(1, 100000)])]),
    document([("ba" * 50000, [(index, index) for index in range(100000)])]),
])


def random_block(generator, count):
    cases = []
    for _ in range(count):
        length = generator.randint(1, 40)
        source = "".join(generator.choice("abcdefgh") for _ in range(length))
        pair_count = generator.randint(1, 60)
        pairs = [(generator.randrange(length), generator.randrange(length))
                 for _ in range(pair_count)]
        cases.append((source, pairs))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=5)


def exhaustive_blocks():
    cases = []
    for length in range(1, 3):
        for chars in itertools.product("ab", repeat=length):
            source = "".join(chars)
            edges = [(first, second) for first in range(length) for second in range(first, length)]
            for mask in range(1 << len(edges)):
                pairs = [edges[index] for index in range(len(edges)) if mask >> index & 1]
                cases.append((source, pairs))
    for chars in itertools.product("ab", repeat=3):
        source = "".join(chars)
        for pairs in ([(0, 2)], [(0, 1), (1, 2)], [(0, 1), (0, 2), (1, 2)]):
            cases.append((source, pairs))
    for offset in range(0, len(cases), 10):
        yield f"g{offset:03d}", document(cases[offset:offset + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "ten_random_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "ten_equal_max", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n lmaf \n 3 \n 0  1 \n 1 2 \n 2  3 \n",
    "1\r\nlmaf\r\n3\r\n0 1\r\n1 2\r\n2 3\r\n",
    "\n1\n\nlmaf\n\n3\n\n0 1\n1 2\n2 3\n",
])
suite.add_many("11_state", [
    document([("ba", [(0, 1)]), ("ba", [(0, 1)])]),
    document([("ba", [(0, 1)]), ("ba", [(0, 0)])]),
    document([("abcd", [(0, 1)]), ("abcd", [(2, 3)]), ("abcd", [(0, 3)])]),
])
suite.add_many("12_numeric", [
    document([("zyxwv", [(0, 4), (4, 0), (0, 4)])]),
    document([("q", [(0, 0), (0, 0), (0, 0)])]),
    document([(LONG, [(99999, 0), (0, 99999), (99999, 99999)])]),
])
suite.add("13_long_run", "full_chain", document([(LONG, [(index, index + 1) for index in range(99999)])]))
suite.add("14_extreme", "ten_star_max", extreme_text())
suite.add("15_envelope", "no_final_newline", "1\nlmaf\n3\n0 1\n1 2\n2 3", raw=True)
suite.add("15_envelope", "tabs", "1\nlmaf\n3\n0\t1\n1\t2\n2\t3\n")
suite.add("15_envelope", "trailing_spaces", "1 \nlmaf \n3 \n0 1 \n1 2 \n2 3 \n")
suite.add("16_recursion", "deep_chain", document([("z" * 100000, [(index, index + 1) for index in range(99999)])]))
suite.add("17_memory", "ten_wide", document([("a" * 100000, [(0, 0)]) for _ in range(10)]))
suite.skip("18_precision", "there is no arithmetic besides integer indices, so no rounding boundary exists")
suite.skip("19_collision", "no hashing or keyed lookup is used; characters are grouped by union-find roots")
suite.add_many("20_heuristic_trap", [
    document([("cba", [(0, 1), (1, 2)])]),
    document([("dcba", [(0, 1), (1, 2), (2, 3)])]),
    document([("zzaz", [(0, 2), (2, 3)])]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
