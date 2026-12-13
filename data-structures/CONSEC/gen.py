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

SAMPLE = "2\nAABBBCCCC\n5\n1 0\n2 1\n1 0\n2 2\n1 3\nXXYYY\n3\n1 3\n2 3\n1 2\n"


def oracle(text):
    tokens = text.split()
    position = 0
    test_count = int(tokens[position])
    position += 1
    lines = []
    for case in range(1, test_count + 1):
        s = tokens[position]
        position += 1
        n = len(s)
        q = int(tokens[position])
        position += 1
        types = [0] * q
        indexes = [0] * q
        for k in range(q):
            types[k] = int(tokens[position])
            indexes[k] = int(tokens[position + 1])
            position += 2
        active = [True] * n
        for k in range(q):
            if types[k] == 2:
                active[indexes[k]] = False
        parent = list(range(n))
        size = [1] * n
        for i in range(n - 1):
            if active[i] and active[i + 1] and s[i] == s[i + 1]:
                ra = i
                while parent[ra] != ra:
                    parent[ra] = parent[parent[ra]]
                    ra = parent[ra]
                rb = i + 1
                while parent[rb] != rb:
                    parent[rb] = parent[parent[rb]]
                    rb = parent[rb]
                if ra != rb:
                    if size[ra] < size[rb]:
                        ra, rb = rb, ra
                    parent[rb] = ra
                    size[ra] += size[rb]
        answers = [0] * q
        for k in range(q - 1, -1, -1):
            i = indexes[k]
            if types[k] == 2:
                active[i] = True
                if i > 0 and active[i - 1] and s[i - 1] == s[i]:
                    ra = i
                    while parent[ra] != ra:
                        parent[ra] = parent[parent[ra]]
                        ra = parent[ra]
                    rb = i - 1
                    while parent[rb] != rb:
                        parent[rb] = parent[parent[rb]]
                        rb = parent[rb]
                    if ra != rb:
                        if size[ra] < size[rb]:
                            ra, rb = rb, ra
                        parent[rb] = ra
                        size[ra] += size[rb]
                if i + 1 < n and active[i + 1] and s[i + 1] == s[i]:
                    ra = i
                    while parent[ra] != ra:
                        parent[ra] = parent[parent[ra]]
                        ra = parent[ra]
                    rb = i + 1
                    while parent[rb] != rb:
                        parent[rb] = parent[parent[rb]]
                        rb = parent[rb]
                    if ra != rb:
                        if size[ra] < size[rb]:
                            ra, rb = rb, ra
                        parent[rb] = ra
                        size[ra] += size[rb]
            else:
                root = i
                while parent[root] != root:
                    parent[root] = parent[parent[root]]
                    root = parent[root]
                answers[k] = size[root]
        lines.append(f"Case {case}:")
        for k in range(q):
            if types[k] == 1:
                lines.append(str(answers[k]))
    return "\n".join(lines) + "\n"


def document(cases):
    parts = [f"{len(cases)}\n"]
    for s, queries in cases:
        parts.append(s + "\n")
        parts.append(f"{len(queries)}\n")
        for kind, index in queries:
            parts.append(f"{kind} {index}\n")
    return "".join(parts)


assert oracle(SAMPLE) == "Case 1:\n2\n1\n2\nCase 2:\n3\n1\n"

MAX_INPUT_CASES = []
for case in range(15):
    s = "".join(chr(65 + (case * 7 + j) % 26) for j in range(200000))
    queries = [(2, 100000 + j) for j in range(100000)]
    MAX_INPUT_CASES.append((s, queries))
MAX_INPUT = document(MAX_INPUT_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT_CASES = [("A" * 200000, [(1, 0)] * 100000) for _ in range(15)]
MAX_OUTPUT_INPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT_INPUT)

suite = Suite("CONSEC", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([("A", [(1, 0)])]),
    document([("AB", [(1, 0), (1, 1)])]),
    document([("A", [(2, 0)])]),
    document([("AA", [(2, 0), (1, 1)])]),
    document([("AB", [(2, 0), (2, 1)])]),
    document([("Z", [(1, 0), (1, 0), (1, 0)])]),
])
suite.add_many("03_boundary", [
    document([("A" * 200000, [(1, 0), (2, 0), (1, 1), (1, 199999), (2, 199999),
                              (1, 199998), (1, 0)])]),
    document([("AB" * 100000, [(1, 0), (1, 1), (2, 0), (1, 1), (1, 199999),
                               (2, 199999), (1, 199998)])]),
    document([("A", [(1, 0), (2, 0)])]),
    document([("AB", [(1, 0), (2, 0), (1, 1), (2, 1)])]),
])
suite.add_many("04_structured", [
    document([("".join(chr(65 + i // 40) for i in range(1000)),
               [(1, 0), (1, 500), (1, 999), (2, 500), (1, 500), (1, 499), (1, 501)])]),
    document([("".join(chr(90 - i // 40) for i in range(1000)),
               [(1, 0), (1, 500), (1, 999), (2, 0), (2, 999), (1, 1), (1, 998)])]),
    document([("Q" * 1000, [(1, 0), (1, 999), (2, 500), (1, 499), (1, 501)])]),
    document([("AB" * 500, [(1, 0), (1, 1), (2, 1), (2, 3), (1, 0), (1, 2), (1, 4)])]),
    document([("AABBCCDD" * 125, [(1, 3), (1, 4), (2, 4), (1, 3), (1, 5), (2, 0), (1, 1)])]),
])
adversarial = []
for i in range(0, 200000, 2):
    if len(adversarial) >= 100000:
        break
    adversarial.append((2, i))
    adversarial.append((1, i + 1 if i + 1 < 200000 else i - 1))
alternating_updates = [pair for i in range(50000) for pair in ((2, 2 * i), (1, 2 * i + 1))]
suite.add_many("05_adversarial", [
    document([("A" * 200000, adversarial)]),
    document([("AB" * 100000, alternating_updates)]),
    document([("A" * 100000 + "B" * 100000,
               [(1, 99999), (1, 100000), (2, 100000), (1, 99999), (1, 100001), (2, 99999),
                (1, 99998), (1, 100001)])]),
])


def random_block(rng, count):
    cases = []
    for _ in range(count):
        n = rng.randint(1, 120)
        alphabet = rng.choice(["AB", "ABC", "A", "ABCDE"])
        s = "".join(rng.choice(alphabet) for _ in range(n))
        active = list(range(n))
        queries = []
        for _ in range(rng.randint(1, 120)):
            if not active:
                break
            spot = rng.randrange(len(active))
            position = active[spot]
            if rng.random() < 0.45:
                queries.append((2, position))
                active.pop(spot)
            else:
                queries.append((1, position))
        cases.append((s, queries))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def legal_sequence(s, sequence):
    chars = list(s)
    for kind, index in sequence:
        if chars[index] == "#":
            return False
        if kind == 2:
            chars[index] = "#"
    return True


def exhaustive_blocks():
    cases = []
    for n in range(1, 4):
        for bits in range(1 << n):
            s = "".join("AB"[(bits >> i) & 1] for i in range(n))
            options = [(kind, i) for kind in (1, 2) for i in range(n)]
            for first in options:
                for second in options:
                    sequence = [first, second]
                    if legal_sequence(s, sequence):
                        cases.append((s, sequence))
    for bits in range(16):
        s = "".join("AB"[(bits >> i) & 1] for i in range(4))
        for kind in (1, 2):
            for i in range(4):
                if legal_sequence(s, [(kind, i)]):
                    cases.append((s, [(kind, i)]))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "fifteen_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_equal_queries", MAX_OUTPUT_INPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add("10_format", "spare_spaces", " 2 \n A \n 1 \n 1 0 \n\n AB \n 2 \n 1 0 \n 1 1 \n")
suite.add("10_format", "crlf", "1\r\nABB\r\n3\r\n1 0\r\n2 1\r\n1 2\r\n")
suite.add("10_format", "tabs", "1\nABB\n3\n1\t0\n2\t1\n1\t2\n")
suite.add_many("11_state", [
    document([("AB", [(1, 0)]), ("AB", [(1, 0)])]),
    document([("AB", [(1, 0)]), ("BA", [(1, 0)])]),
    document([("AAAA", [(2, 1), (1, 0)]), ("AAAA", [(1, 0), (2, 1)])]),
])
numeric_case = document([
    ("A" * 200000, [(1, 199999), (1, 199999), (2, 199999), (1, 199998)]),
])
suite.add("12_numeric", "largest_index", numeric_case)
long_run_case = document([
    ("A" * 200000, [(1, 0), (1, 100000), (1, 199999), (2, 100000), (1, 100001), (1, 99999)]),
])
suite.add("13_long_run", "single_run", long_run_case)
extreme_cases = []
for case in range(15):
    s = "".join(chr(65 + (case * 11 + j) % 26) for j in range(200000))
    queries = []
    for k in range(500):
        queries.append((2, 100000 + k))
        queries.append((1, 199999 - k))
    extreme_cases.append((s, queries))
suite.add("14_extreme", "combined_maxima", document(extreme_cases))
suite.add("15_envelope", "no_final_newline", "1\nAAA\n2\n1 0\n1 2", raw=True)
suite.add("15_envelope", "trailing_spaces", "1 \nAAA \n2 \n1 0 \n1 2 \n", raw=True)
suite.add("15_envelope", "tabs", "1\nAAA\n2\n1\t0\n1\t2\n", raw=True)
suite.add("20_heuristic_trap", "split_run", document([
    ("ABBBBA", [(1, 2), (2, 2), (1, 1), (1, 3), (2, 4), (1, 3)])]))
suite.skip("16_recursion", "union-find runs iteratively with path halving, so there is no recursion depth")
suite.skip("17_memory", "fixed arrays of a few megabytes sit far below the 1536 MB judge limit")
suite.skip("18_precision", "all counts are exact integers at most 200000, with no floating point")
suite.skip("19_collision", "no hashing is used anywhere; positions index plain arrays and union-find")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
