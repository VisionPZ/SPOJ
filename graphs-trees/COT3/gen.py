#!/usr/bin/env python3
import random
import sys
from array import array
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

BITS = 20

SAMPLE1 = """8
1 1 0 1 0 0 1 0
1 2
1 3
2 6
3 4
3 5
5 7
7 8
"""

SAMPLE2 = """20
1 1 1 0 1 1 1 0 1 0 0 0 1 0 1 0 0 0 0 0
1 2
2 3
2 4
1 5
1 6
5 7
5 8
2 9
8 10
1 11
1 12
9 13
6 14
14 15
7 16
11 17
2 18
7 19
12 20
"""


class Trie:
    def __init__(self):
        self.c0 = array("i", [0])
        self.c1 = array("i", [0])
        self.cnt = array("i", [0])
        self.tag = array("i", [0])

    def new(self):
        self.c0.append(0)
        self.c1.append(0)
        self.cnt.append(0)
        self.tag.append(0)
        return len(self.c0) - 1

    def push(self, root, bit):
        pending = self.tag[root]
        if not pending:
            return
        self.tag[root] = 0
        if (pending >> bit) & 1:
            self.c0[root], self.c1[root] = self.c1[root], self.c0[root]
        low = pending & ((1 << bit) - 1)
        a = self.c0[root]
        if a:
            self.tag[a] ^= low
        b = self.c1[root]
        if b:
            self.tag[b] ^= low

    def merge(self, a, b, bit):
        if not a:
            return b
        if not b:
            return a
        if bit < 0:
            self.cnt[a] = 1
            return a
        self.push(a, bit)
        self.push(b, bit)
        self.c0[a] = self.merge(self.c0[a], self.c0[b], bit - 1)
        self.c1[a] = self.merge(self.c1[a], self.c1[b], bit - 1)
        self.cnt[a] = self.cnt[self.c0[a]] + self.cnt[self.c1[a]]
        return a

    def insert(self, root, value, bit):
        if not root:
            root = self.new()
        if bit < 0:
            self.cnt[root] = 1
            return root
        self.push(root, bit)
        if (value >> bit) & 1:
            self.c1[root] = self.insert(self.c1[root], value, bit - 1)
        else:
            self.c0[root] = self.insert(self.c0[root], value, bit - 1)
        self.cnt[root] = self.cnt[self.c0[root]] + self.cnt[self.c1[root]]
        return root

    def mex(self, root, xor_value):
        result = 0
        bit = BITS - 1
        while bit >= 0 and root:
            self.push(root, bit)
            side = (xor_value >> bit) & 1
            zero = self.c1[root] if side else self.c0[root]
            if zero and self.cnt[zero] == (1 << bit):
                result |= 1 << bit
                root = self.c0[root] if side else self.c1[root]
            else:
                root = zero
            bit -= 1
        return result


def solve(n, colors, edges):
    adj = [[] for _ in range(n + 1)]
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    parent = [0] * (n + 1)
    order = []
    stack = [1]
    parent[1] = -1
    while stack:
        u = stack.pop()
        order.append(u)
        for w in adj[u]:
            if w != parent[u]:
                parent[w] = u
                stack.append(w)
    nearest = [-1] * (n + 1)
    for u in order:
        for w in adj[u]:
            if parent[w] == u:
                nearest[w] = u if colors[u] == 0 else nearest[u]
    trie = Trie()
    roots = [0] * (n + 1)
    grundy = [0] * (n + 1)
    xors = [0] * (n + 1)
    key = [0] * (n + 1)
    total = 0
    for idx in range(n - 1, -1, -1):
        u = order[idx]
        if colors[u] != 0:
            continue
        root = trie.insert(roots[u], 0, BITS - 1)
        grundy[u] = trie.mex(root, xors[u])
        key[u] = xors[u] ^ grundy[u]
        trie.tag[root] ^= key[u]
        roots[u] = root
        up = nearest[u]
        if up == -1:
            total ^= grundy[u]
        else:
            roots[up] = trie.merge(roots[up], root, BITS - 1)
            xors[up] ^= grundy[u]
    if total == 0:
        return [-1]
    path = [0] * (n + 1)
    troot = [0] * (n + 1)
    need = [0] * (n + 1)
    for u in order:
        if colors[u] != 0:
            continue
        up = nearest[u]
        if up == -1:
            path[u] = 0
            troot[u] = u
            need[u] = xors[u] ^ total ^ grundy[u]
        else:
            path[u] = path[up] ^ key[u]
            troot[u] = troot[up]
    answer = [u for u in range(1, n + 1)
              if colors[u] == 0 and path[u] == need[troot[u]]]
    return answer if answer else [-1]


def parse(text):
    tokens = text.split()
    position = 0
    n = int(tokens[position])
    position += 1
    colors = [0] + [int(tokens[position + i]) for i in range(n)]
    position += n
    edges = []
    for _ in range(n - 1):
        edges.append((int(tokens[position]), int(tokens[position + 1])))
        position += 2
    return n, colors, edges


def answers(text):
    n, colors, edges = parse(text)
    return solve(n, colors, edges)


def oracle(text):
    return "\n".join(str(v) for v in answers(text)) + "\n"


def brute(n, colors, edges):
    adj = [[] for _ in range(n + 1)]
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    parent = [0] * (n + 1)
    order = [1]
    parent[1] = -1
    for u in order:
        for w in adj[u]:
            if w != parent[u]:
                parent[w] = u
                order.append(w)
    mask = 0
    for u in range(1, n + 1):
        if colors[u] == 0:
            mask |= 1 << (u - 1)

    @lru_cache(maxsize=None)
    def grundy(state):
        options = set()
        for v in range(1, n + 1):
            if state >> (v - 1) & 1:
                nxt = state
                u = v
                while u != -1:
                    if nxt >> (u - 1) & 1:
                        nxt ^= 1 << (u - 1)
                    u = parent[u]
                options.add(grundy(nxt))
        value = 0
        while value in options:
            value += 1
        return value

    total = grundy(mask)
    if total == 0:
        return [-1]
    winning = []
    for v in range(1, n + 1):
        if mask >> (v - 1) & 1:
            nxt = mask
            u = v
            while u != -1:
                if nxt >> (u - 1) & 1:
                    nxt ^= 1 << (u - 1)
                u = parent[u]
            if grundy(nxt) == 0:
                winning.append(v)
    return winning


def document(n, colors, edges):
    text = f"{n}\n" + " ".join(map(str, colors)) + "\n"
    for a, b in edges:
        text += f"{a} {b}\n"
    return text


for trial in range(120):
    generator = random.Random(9100 + trial)
    count = generator.randint(1, 8)
    edges = [(generator.randint(1, v - 1), v) for v in range(2, count + 1)]
    colors = [0] + [generator.randint(0, 1) for _ in range(count)]
    tiny = document(count, colors[1:], edges)
    assert answers(tiny) == brute(count, colors, edges), tiny

assert oracle(SAMPLE1) == "5\n"
assert oracle(SAMPLE2) == "8\n11\n12\n"


def path_edges(n):
    return [(i, i + 1) for i in range(1, n)]


def star_edges(n):
    return [(1, i) for i in range(2, n + 1)]


def random_tree_edges(rng, n):
    return [(rng.randint(1, v - 1), v) for v in range(2, n + 1)]


def comb_edges(n):
    half = n // 2
    edges = path_edges(half)
    for i in range(1, half + 1):
        if half + i <= n:
            edges.append((i, half + i))
    return edges


def double_chain_edges(first, second):
    edges = [(1, 2)]
    for i in range(first - 1):
        edges.append((2 + i, 3 + i))
    start = 2 + first
    edges.append((1, start))
    for i in range(second - 1):
        edges.append((start + i, start + i + 1))
    return edges


generator = random.Random(20261214)
MAX_INPUT = document(100000,
                     [generator.randint(0, 1) for _ in range(100000)],
                     random_tree_edges(generator, 100000))
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(100000, [0] * 100000, star_edges(100000))
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("COT3", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE1)
suite.add("01_sample", "sample2", SAMPLE2)
suite.add_many("02_tiny", [
    document(1, [1], []),
    document(1, [0], []),
    document(2, [0, 0], [(1, 2)]),
    document(2, [1, 0], [(1, 2)]),
    document(2, [0, 1], [(1, 2)]),
    document(2, [1, 1], [(1, 2)]),
])
suite.add_many("03_boundary", [
    document(100000, [1] * 100000, path_edges(100000)),
    document(3, [0, 0, 0], path_edges(3)),
    document(3, [1, 1, 1], path_edges(3)),
    document(2, [0, 0], [(2, 1)]),
])
suite.add_many("04_structured", [
    document(1000, [0] * 1000, path_edges(1000)),
    document(1000, [0] * 1000, path_edges(1000)[::-1]),
    document(1000, [0] * 1000, star_edges(1000)),
    document(1000, [i % 2 for i in range(1000)], path_edges(1000)),
    document(999, [0] * 999, double_chain_edges(499, 499)),
])
suite.add_many("05_adversarial", [
    document(10000, [0] * 10000, path_edges(10000)),
    document(10000, [0] * 10000, comb_edges(10000)),
    document(10000, [0] * 10000,
             [(1, 2)] + [(2, 2 + i) for i in range(1, 5000)] +
             [(2, 5001 + i) for i in range(5000)]),
    document(10000, [1] + [0] * 9999, path_edges(10000)),
    document(10000, [0] * 5000 + [1] + [0] * 4999, path_edges(10000)),
])


def random_block(rng, _count):
    n = rng.randint(5, 300)
    return document(n, [rng.randint(0, 1) for _ in range(n)],
                    random_tree_edges(rng, n))


suite.random_cases(random_block, seeds=32, per_seed=1)


def exhaustive_blocks():
    path = path_edges(4)
    for mask in range(16):
        colors = [(mask >> i) & 1 for i in range(4)]
        yield f"p{mask:02d}", document(4, colors, path)
    star = star_edges(4)
    for mask in range(8):
        colors = [(mask >> i) & 1 for i in range(4)]
        yield f"s{mask:02d}", document(4, colors, star)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "random_tree", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "white_star", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 8 \n1  1 0 1 0 0 1 0 \n1 2\n1 3\n2 6\n3 4\n3 5\n5 7\n7 8\n",
    "\n\n8\n1 1 0 1 0 0 1 0\n1 2\n1 3\n2 6\n3 4\n3 5\n5 7\n7 8\n",
    "8\n1 1\n0 1 0 0\n1 0\n1 2\n1 3\n2 6\n3 4\n3 5\n5 7\n7 8\n",
])
suite.add_many("11_state", [
    document(99997, [1] + [0] * 99996, double_chain_edges(49998, 49998)),
    document(99998, [1] + [0] * 99997, double_chain_edges(49998, 49999)),
])
suite.add_many("12_numeric", [
    document(65536, [0] * 65536, path_edges(65536)),
    document(100000, [1] + [0] * 99999, path_edges(100000)),
])
suite.add("13_long_run", "white_comb", document(100000, [0] * 100000, comb_edges(100000)))
suite.add("14_extreme", "white_broom",
          document(100000, [0] * 100000,
                   path_edges(50000) + [(50000, 50000 + i) for i in range(1, 50001)]))
envelope = document(8, [1, 1, 0, 1, 0, 0, 1, 0],
                    [(1, 2), (1, 3), (2, 6), (3, 4), (3, 5), (5, 7), (7, 8)])
suite.add("15_envelope", "no_final_newline", envelope.rstrip("\n"), raw=True,
          expected="5\n")
suite.add("15_envelope", "tabs", envelope.replace(" ", "\t"))
suite.add("15_envelope", "leading_zeros",
          "08\n01 1 0 1 0 0 1 0\n01 02\n01 03\n02 06\n03 04\n03 05\n05 07\n07 08\n")
suite.add("16_recursion", "deep_chain",
          document(100000, [i % 2 for i in range(100000)], path_edges(100000)))
suite.add("17_memory", "white_random_tree",
          document(100000, [0] * 100000, random_tree_edges(random.Random(31337), 100000)))
suite.skip("18_precision", "every value is an exact integer below 2^17, so no rounding exists")
suite.skip("19_collision", "the algorithm branches on bits with no hashing or key clustering")
suite.skip("20_heuristic_trap", "the mex and xor computation is exact, with no greedy choice to trap")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
