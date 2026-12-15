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

MOD = 10007
SAMPLE = "10 2\n0 0 9 1 0 0\n1 0 3 \n"


def naive(text):
    tokens = list(map(int, text.split()))
    n, m = tokens[0], tokens[1]
    pos = 2
    heights = [0] * n
    out = []
    for _ in range(m):
        kind = tokens[pos]
        pos += 1
        if kind == 0:
            x0, x1, a, b, c = tokens[pos:pos + 5]
            pos += 5
            for i in range(x0, x1 + 1):
                heights[i] = (heights[i] + a * i * i + b * i + c) % MOD
        else:
            x0, x1 = tokens[pos:pos + 2]
            pos += 2
            out.append(str(sum(heights[x0:x1 + 1]) % MOD))
    return "\n".join(out) + ("\n" if out else "")


class SegTree:
    def __init__(self, n):
        size = 4 * n + 5
        self.total = [0] * size
        self.lazy_a = [0] * size
        self.lazy_b = [0] * size
        self.lazy_c = [0] * size
        self.pref_i = [0] * (n + 1)
        self.pref_sq = [0] * (n + 1)
        for i in range(n):
            self.pref_i[i + 1] = (self.pref_i[i] + i) % MOD
            self.pref_sq[i + 1] = (self.pref_sq[i] + i * i) % MOD

    def apply(self, node, left, right, a, b, c):
        s1 = (self.pref_i[right + 1] - self.pref_i[left]) % MOD
        s2 = (self.pref_sq[right + 1] - self.pref_sq[left]) % MOD
        self.total[node] = (self.total[node] + a * s2 + b * s1 + c * (right - left + 1)) % MOD
        self.lazy_a[node] = (self.lazy_a[node] + a) % MOD
        self.lazy_b[node] = (self.lazy_b[node] + b) % MOD
        self.lazy_c[node] = (self.lazy_c[node] + c) % MOD

    def push(self, node, left, right):
        a, b, c = self.lazy_a[node], self.lazy_b[node], self.lazy_c[node]
        if a == 0 and b == 0 and c == 0:
            return
        mid = (left + right) // 2
        self.apply(node * 2, left, mid, a, b, c)
        self.apply(node * 2 + 1, mid + 1, right, a, b, c)
        self.lazy_a[node] = 0
        self.lazy_b[node] = 0
        self.lazy_c[node] = 0

    def update(self, node, left, right, ql, qr, a, b, c):
        if ql <= left and right <= qr:
            self.apply(node, left, right, a, b, c)
            return
        self.push(node, left, right)
        mid = (left + right) // 2
        if ql <= mid:
            self.update(node * 2, left, mid, ql, qr, a, b, c)
        if qr > mid:
            self.update(node * 2 + 1, mid + 1, right, ql, qr, a, b, c)
        self.total[node] = (self.total[node * 2] + self.total[node * 2 + 1]) % MOD

    def query(self, node, left, right, ql, qr):
        if ql <= left and right <= qr:
            return self.total[node]
        self.push(node, left, right)
        mid = (left + right) // 2
        value = 0
        if ql <= mid:
            value += self.query(node * 2, left, mid, ql, qr)
        if qr > mid:
            value += self.query(node * 2 + 1, mid + 1, right, ql, qr)
        return value % MOD


def oracle(text):
    tokens = list(map(int, text.split()))
    n, m = tokens[0], tokens[1]
    tree = SegTree(n)
    pos = 2
    out = []
    for _ in range(m):
        kind = tokens[pos]
        pos += 1
        if kind == 0:
            x0, x1, a, b, c = tokens[pos:pos + 5]
            pos += 5
            tree.update(1, 0, n - 1, x0, x1, a % MOD, b % MOD, c % MOD)
        else:
            x0, x1 = tokens[pos:pos + 2]
            pos += 2
            out.append(str(tree.query(1, 0, n - 1, x0, x1)))
    return "\n".join(out) + ("\n" if out else "")


assert oracle(SAMPLE) == "14\n"
assert naive(SAMPLE) == "14\n"

for trial in range(300):
    generator = random.Random(9000 + trial)
    n = generator.randint(1, 8)
    m = generator.randint(1, 10)
    lines = [f"{n} {m}"]
    for _ in range(m):
        x0 = generator.randint(0, n - 1)
        x1 = generator.randint(x0, n - 1)
        if generator.random() < 0.6:
            lines.append(
                f"0 {x0} {x1} {generator.randint(0, 10006)} "
                f"{generator.randint(0, 10006)} {generator.randint(0, 10006)}")
        else:
            lines.append(f"1 {x0} {x1}")
    document_text = "\n".join(lines) + "\n"
    assert oracle(document_text) == naive(document_text), document_text

for trial in range(20):
    generator = random.Random(50000 + trial)
    n = generator.randint(20, 60)
    m = generator.randint(20, 60)
    lines = [f"{n} {m}"]
    for _ in range(m):
        x0 = generator.randint(0, n - 1)
        x1 = generator.randint(x0, n - 1)
        if generator.random() < 0.5:
            lines.append(
                f"0 {x0} {x1} {generator.randint(0, 10006)} "
                f"{generator.randint(0, 10006)} {generator.randint(0, 10006)}")
        else:
            lines.append(f"1 {x0} {x1}")
    document_text = "\n".join(lines) + "\n"
    assert oracle(document_text) == naive(document_text), document_text


def document(n, queries):
    return f"{n} {len(queries)}\n" + "\n".join(queries) + "\n"


MAX_INPUT = document(100000, ["0 0 99999 10006 10006 10006"] * 100000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT = None
MAX_OUTPUT_EXPECTED = None
for a, b, c in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 1),
               (10006, 10006, 10006), (3, 5, 7)):
    candidate = document(100000, [f"0 0 99999 {a} {b} {c}"] + ["1 0 99999"] * 99999)
    candidate_expected = oracle(candidate)
    if MAX_OUTPUT is None or len(candidate_expected) > len(MAX_OUTPUT_EXPECTED):
        MAX_OUTPUT = candidate
        MAX_OUTPUT_EXPECTED = candidate_expected

suite = Suite("RPAR", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(1, ["0 0 0 0 0 0"]),
    document(1, ["0 0 0 10006 10006 10006"]),
    document(1, ["1 0 0"]),
    document(2, ["0 0 1 1 1 1", "1 0 1"]),
    document(2, ["0 0 0 0 0 5", "0 1 1 0 0 7", "1 0 1"]),
])
suite.add_many("03_boundary", [
    document(100000, ["0 0 0 10006 10006 10006", "1 0 0"]),
    document(100000, ["0 99999 99999 10006 10006 10006", "1 99999 99999"]),
    document(100000, ["0 0 99999 10006 10006 10006", "1 0 99999"]),
    document(2, ["0 0 1 0 0 0", "0 0 0 0 0 0", "1 0 0"]),
    document(99999, ["0 0 99998 7 11 13", "1 0 99998"]),
])
suite.add_many("04_structured", [
    document(1000, [f"0 {i} {i} 1 1 1" for i in range(1000)] + ["1 0 999"]),
    document(1000, [f"0 {i} {i} 1 1 1" for i in range(999, -1, -1)] + ["1 0 999"]),
    document(1000, ["0 0 999 1 1 1"] * 10 + ["1 0 999"] * 10),
    document(1000, [f"0 0 {i} 1 1 1" if i % 2 == 0 else f"1 0 {i}" for i in range(1000)]),
])
suite.add_many("05_adversarial", [
    document(100000, ["0 0 99999 10006 10006 10006", "1 50000 50000",
                      "0 0 99999 10006 10006 10006", "1 0 99999"]),
    document(100000, ["0 0 99999 1 2 3", "0 1 99998 4 5 6", "0 2 99997 7 8 9",
                      "1 0 99999"]),
    document(100000, ["0 50000 50000 10006 10006 10006"] * 100
                      + ["1 50000 50000"] * 100),
])


def random_block(rng, count):
    n = rng.randint(1, 500)
    queries = []
    for _ in range(rng.randint(1, count)):
        x0 = rng.randint(0, n - 1)
        x1 = rng.randint(x0, n - 1)
        if rng.random() < 0.5:
            queries.append(f"0 {x0} {x1} {rng.randint(0, 10006)} "
                           f"{rng.randint(0, 10006)} {rng.randint(0, 10006)}")
        else:
            queries.append(f"1 {x0} {x1}")
    return document(n, queries)


suite.random_cases(random_block, seeds=32, per_seed=60)


def exhaustive_blocks():
    intervals = [(x0, x1) for x0 in range(4) for x1 in range(x0, 4)]
    queries = [f"0 {x0} {x1} 1 1 1" for x0, x1 in intervals]
    queries += [f"1 {x0} {x1}" for x0, x1 in intervals]
    yield "all_intervals_n4", document(4, queries)
    coeffs = [(a, b, c) for a in (0, 1, 10006) for b in (0, 1, 10006)
              for c in (0, 1, 10006)]
    queries = [f"0 1 2 {a} {b} {c}" for a, b, c in coeffs]
    queries += ["1 0 3"] * len(coeffs)
    yield "all_coefficients_n4", document(4, queries)
    variants = ["0 0 0 1 0 0", "0 1 1 0 1 0", "0 0 1 0 0 1",
                "1 0 0", "1 1 1", "1 0 1"]
    queries = []
    for first in variants:
        for second in variants:
            queries.extend([first, second, "1 0 1"])
    yield "all_pairs_n2", document(2, queries)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_updates", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "max_queries", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 10 2 \n 0 0 9 1 0 0 \n 1 0 3 \n",
    "10 2\r\n0 0 9 1 0 0\r\n1 0 3\r\n",
    "10\t2\n0\t0\t9\t1\t0\t0\n1\t0\t3\n",
    "10 2\n\n0 0 9 1 0 0\n\n1 0 3\n",
])
suite.add_many("11_state", [
    document(5, ["0 1 3 1 2 3", "0 1 3 1 2 3", "1 1 3"]),
    document(5, ["0 1 3 1 2 3", "1 1 3", "0 1 3 10006 10006 10006", "1 1 3"]),
    document(5, ["1 0 4", "1 0 4", "0 0 4 0 0 0", "1 0 4"]),
])
suite.add_many("12_numeric", [
    document(100000, ["0 99999 99999 10006 0 10006", "1 99999 99999"]),
    document(1000, ["0 0 999 10006 10006 10006"] * 100 + ["1 0 999"]),
    document(2, ["0 0 1 10006 10006 10006", "0 0 1 10006 10006 10006", "1 0 1"]),
])
long_queries = []
for i in range(0, 100000, 2):
    long_queries.append(f"0 {i} {i} 1 1 1")
for i in range(1, 100000, 2):
    long_queries.append(f"1 {i} {i}")
suite.add("13_long_run", "alternating_points", document(100000, long_queries))
extreme_queries = []
for i in range(50000):
    extreme_queries.append(
        f"0 0 99999 {i % 10007} {10006 - i % 10007} {i % 10007}")
    extreme_queries.append("1 0 99999")
suite.add("14_extreme", "full_range_mix", document(100000, extreme_queries))
suite.add("15_envelope", "no_final_newline",
          "10 2\n0 0 9 1 0 0\n1 0 3", raw=True)
suite.add_many("15_envelope", [
    "0010 0002\n0 000 0009 0001 0000 0000\n1 0000 0003\n",
    "10 2\n0 0 9 1 0 0   \n1 0 3\t\n",
])
suite.add("17_memory", "max_n_min_queries", document(100000, ["1 0 99999"]))
suite.add("18_precision", "modulo_wrap",
          document(100000, ["0 0 99999 10006 10006 10006"] * 1000
                   + ["1 0 99999", "1 12345 67890"]))
suite.skip("16_recursion", "the segment tree is at most 18 levels deep for N=100000")
suite.skip("19_collision", "the solution uses no hashing, only direct tree indices")
suite.skip("20_heuristic_trap", "lazy quadratic composition is exact arithmetic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
