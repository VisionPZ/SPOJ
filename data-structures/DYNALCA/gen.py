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
    "5 9\n"
    "lca 1 1\n"
    "link 1 2\n"
    "link 3 2\n"
    "link 4 3\n"
    "lca 1 4\n"
    "lca 3 4\n"
    "cut 4\n"
    "link 5 3\n"
    "lca 1 5\n"
)


class LinkCut:
    __slots__ = ("parent", "child")

    def __init__(self, n):
        self.parent = [0] * (n + 1)
        self.child = [[0, 0] for _ in range(n + 1)]

    def rotate(self, x):
        parent = self.parent
        child = self.child
        y = parent[x]
        z = parent[y]
        direction = 1 if child[y][1] == x else 0
        middle = child[x][direction ^ 1]
        if z and (child[z][0] == y or child[z][1] == y):
            if child[z][0] == y:
                child[z][0] = x
            else:
                child[z][1] = x
        parent[x] = z
        child[x][direction ^ 1] = y
        parent[y] = x
        child[y][direction] = middle
        if middle:
            parent[middle] = y

    def splay(self, x):
        parent = self.parent
        child = self.child
        while True:
            y = parent[x]
            if y == 0 or (child[y][0] != x and child[y][1] != x):
                return
            z = parent[y]
            if z and (child[z][0] == y or child[z][1] == y):
                if (child[y][0] == x) == (child[z][0] == y):
                    self.rotate(y)
                else:
                    self.rotate(x)
            self.rotate(x)

    def access(self, x):
        parent = self.parent
        child = self.child
        last = 0
        while x:
            self.splay(x)
            child[x][1] = last
            last = x
            x = parent[x]
        return last

    def link(self, a, b):
        self.access(a)
        self.parent[a] = b

    def cut(self, a):
        self.access(a)
        self.splay(a)
        left = self.child[a][0]
        self.child[a][0] = 0
        if left:
            self.parent[left] = 0

    def lca(self, a, b):
        self.access(a)
        return self.access(b)


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    n = int(tokens[0])
    m = int(tokens[1])
    tree = LinkCut(n)
    position = 2
    lines = []
    for _ in range(m):
        operation = tokens[position]
        position += 1
        if operation == "link":
            a = int(tokens[position])
            b = int(tokens[position + 1])
            position += 2
            tree.link(a, b)
        elif operation == "cut":
            a = int(tokens[position])
            position += 1
            tree.cut(a)
        else:
            a = int(tokens[position])
            b = int(tokens[position + 1])
            position += 2
            lines.append(str(tree.lca(a, b)))
    return "\n".join(lines) + "\n" if lines else ""


def brute(text):
    tokens = text.split()
    n = int(tokens[0])
    m = int(tokens[1])
    parent = [0] * (n + 1)
    position = 2
    lines = []
    for _ in range(m):
        operation = tokens[position]
        position += 1
        if operation == "link":
            a = int(tokens[position])
            b = int(tokens[position + 1])
            position += 2
            parent[a] = b
        elif operation == "cut":
            a = int(tokens[position])
            position += 1
            parent[a] = 0
        else:
            a = int(tokens[position])
            b = int(tokens[position + 1])
            position += 2
            seen = set()
            while a:
                seen.add(a)
                a = parent[a]
            while b not in seen:
                b = parent[b]
            lines.append(str(b))
    return "\n".join(lines) + "\n" if lines else ""


def document(n, lines):
    return f"{n} {len(lines)}\n" + "".join(line + "\n" for line in lines)


def validate(text):
    tokens = text.split()
    n = int(tokens[0])
    m = int(tokens[1])
    parent = [0] * (n + 1)

    def root_of(v):
        while parent[v]:
            v = parent[v]
        return v

    position = 2
    for _ in range(m):
        operation = tokens[position]
        position += 1
        if operation == "link":
            a = int(tokens[position])
            b = int(tokens[position + 1])
            position += 2
            assert 1 <= a <= n and 1 <= b <= n, text[:200]
            assert parent[a] == 0, ("link source is not a root", a, text[:200])
            assert root_of(a) != root_of(b), ("link joins one tree", a, b, text[:200])
            parent[a] = b
        elif operation == "cut":
            a = int(tokens[position])
            position += 1
            assert 1 <= a <= n, text[:200]
            assert parent[a] != 0, ("cut vertex is a root", a, text[:200])
            parent[a] = 0
        else:
            a = int(tokens[position])
            b = int(tokens[position + 1])
            position += 2
            assert 1 <= a <= n and 1 <= b <= n, text[:200]
            assert root_of(a) == root_of(b), ("lca across trees", a, b, text[:200])


def random_document(rng, n, m):
    parent = [0] * (n + 1)
    roots = list(range(1, n + 1))

    def root_of(v):
        while parent[v]:
            v = parent[v]
        return v

    lines = []
    for _ in range(m):
        roll = rng.random()
        if roll < 0.30 and len(roots) > 1:
            index = rng.randrange(len(roots))
            a = roots[index]
            while True:
                b = rng.randint(1, n)
                if root_of(b) != a:
                    break
            lines.append(f"link {a} {b}")
            parent[a] = b
            roots[index] = roots[-1]
            roots.pop()
        elif roll < 0.50 and len(roots) < n:
            a = rng.randint(1, n)
            while parent[a] == 0:
                a = rng.randint(1, n)
            lines.append(f"cut {a}")
            parent[a] = 0
            roots.append(a)
        else:
            a = rng.randint(1, n)
            component = root_of(a)
            b = a
            for _ in range(40):
                candidate = rng.randint(1, n)
                if root_of(candidate) == component:
                    b = candidate
                    break
            lines.append(f"lca {a} {b}")
    return document(n, lines)


assert oracle(SAMPLE) == "1\n2\n3\n2\n"
assert brute(SAMPLE) == oracle(SAMPLE)

for trial in range(250):
    checker = random.Random(4200 + trial)
    text = random_document(checker, checker.randint(1, 8), checker.randint(1, 40))
    assert oracle(text) == brute(text), text


generator = random.Random(20261214)

MAX_INPUT_LINES = [f"link {i} 100000" for i in range(10000, 100000)]
MAX_INPUT_LINES += ["lca 100000 100000"] * 10000
MAX_INPUT = document(100000, MAX_INPUT_LINES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
assert len(MAX_INPUT.encode("ascii")) == 1800014

MAX_OUTPUT_LINES = ["link 99999 100000"] + ["lca 99999 100000"] * 99999
MAX_OUTPUT = document(100000, MAX_OUTPUT_LINES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_OUTPUT_EXPECTED.encode("ascii")) == 699993

suite = Suite("DYNALCA", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))

_checked_add = suite.add


def add_validated(cls, label, text, seed="", expected=None, raw=False):
    validate(text)
    _checked_add(cls, label, text, seed=seed, expected=expected, raw=raw)


suite.add = add_validated

suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    "1 1\nlca 1 1\n",
    "1 2\nlca 1 1\nlca 1 1\n",
    "2 1\nlca 2 2\n",
    "2 5\nlink 1 2\nlca 1 2\nlca 2 1\ncut 1\nlca 2 2\n",
    "2 4\nlink 1 2\ncut 1\nlca 1 1\nlca 2 2\n",
    "3 4\nlink 1 3\nlink 2 3\nlca 1 2\ncut 1\n",
])

suite.add_many("03_boundary", [
    "100000 1\nlca 100000 100000\n",
    "1 3\nlca 1 1\nlca 1 1\nlca 1 1\n",
    "100000 2\nlink 1 100000\nlca 1 100000\n",
    "100000 2\nlink 100000 1\nlca 100000 1\n",
    "100000 3\nlink 99999 100000\nlca 99999 100000\ncut 99999\n",
    "2 1\nlca 1 1\n",
])

chain = [f"link {i} {i + 1}" for i in range(1, 1000)]
star = [f"link {i} 1" for i in range(2, 1001)]
reverse_chain = [f"link {i + 1} {i}" for i in range(999, 0, -1)]
suite.add_many("04_structured", [
    document(1000, chain + ["lca 1 1000", "lca 500 999", "lca 1000 1000"]),
    document(1000, star + ["lca 2 1000", "lca 500 501"]),
    document(1000, reverse_chain + ["lca 1 1000", "lca 1 2"]),
    document(1000, ["lca 1 1", "lca 1000 1000", "lca 500 500"]),
    document(1000, ["link 1 2", "lca 1 2", "cut 1", "link 1 2", "lca 1 2", "cut 1", "lca 1 1"]),
    document(1000, [f"link {i} {i + 1}" for i in range(1, 500)]
                    + [f"cut {i}" for i in range(1, 250)]
                    + [f"lca {i} {500}" for i in range(250, 500, 10)]),
])

adversarial = []
lines = [f"link {i} {i + 1}" for i in range(1, 2000)]
lines += [f"lca {generator.randint(1, 2000)} {generator.randint(1, 2000)}" for _ in range(2000)]
adversarial.append(document(2000, lines))
lines = []
for _ in range(500):
    lines += ["link 1 2", "lca 1 2", "cut 1", "lca 1 1"]
adversarial.append(document(2, lines))
lines = [f"link {i} {i + 1}" for i in range(1, 1000)]
lines += [f"lca {i} {i + 1}" for i in range(1, 1000)]
adversarial.append(document(1000, lines))
lines = [f"link {2 * i - 1} {2 * i}" for i in range(1, 500)]
lines += [f"link {2 * i} {2 * i + 1}" for i in range(1, 250)]
lines += [f"lca {i} {2 * i + 1}" for i in range(1, 250)]
adversarial.append(document(1000, lines))
lines = ["link 1 2", "link 2 3", "lca 1 3", "cut 1", "lca 1 1", "lca 2 3", "link 1 3",
         "lca 1 2", "cut 2", "lca 1 3", "link 2 1", "lca 2 3"]
adversarial.append(document(3, lines))
suite.add_many("05_adversarial", adversarial)

suite.random_cases(lambda rng, count: random_document(
    rng, rng.randint(1, 500), rng.randint(1, 1000)),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    n = 2
    frontier = [((0, 0), "")]
    counter = 0
    for _ in range(3):
        following = []
        for state, text in frontier:
            parent = list(state)

            def root_of(v):
                while parent[v - 1]:
                    v = parent[v - 1]
                return v

            for a in range(1, n + 1):
                for b in range(1, n + 1):
                    if a != b and parent[a - 1] == 0 and root_of(a) != root_of(b):
                        body = text + f"link {a} {b}\n"
                        after = list(parent)
                        after[a - 1] = b
                        following.append((tuple(after), body))
                    if a != b and root_of(a) == root_of(b):
                        body = text + f"lca {a} {b}\n"
                        following.append((tuple(parent), body))
                if parent[a - 1] != 0:
                    body = text + f"cut {a}\n"
                    after = list(parent)
                    after[a - 1] = 0
                    following.append((tuple(after), body))
        for _, text in following:
            yield f"g{counter:03d}", f"{n} {text.count(chr(10))}\n" + text
            counter += 1
        frontier = following


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "mixed_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_six_digits", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

suite.add_many("10_format", [
    ("spaces", " 5   9 \nlca  1  1 \nlink 1 2\nlink 3 2\nlink 4 3\nlca 1 4\nlca 3 4\n"
               "cut 4\nlink 5 3\nlca 1 5\n", ""),
    ("blank_lines", "5 9\n\nlca 1 1\n\nlink 1 2\nlink 3 2\nlink 4 3\nlca 1 4\n\nlca 3 4\n"
                    "cut 4\nlink 5 3\n\nlca 1 5\n\n", ""),
    ("tabs", SAMPLE.replace(" ", "\t"), ""),
    ("crlf", SAMPLE.replace("\n", "\r\n"), ""),
])

suite.add_many("11_state", [
    document(3, ["link 1 2", "link 2 3", "lca 1 3", "cut 2", "lca 1 2", "link 2 3", "lca 1 3",
                 "cut 1", "cut 2"] * 2),
    document(3, ["link 1 2", "lca 1 2", "cut 1", "link 1 2", "lca 1 2", "cut 1", "lca 2 2"]),
    document(4, ["link 1 4", "link 2 4", "link 3 1", "lca 3 2", "lca 1 2", "cut 3",
                 "lca 3 3", "link 3 2", "lca 3 4"]),
])

suite.add("12_numeric", "largest_values", document(100000, [
    "link 1 100000", "lca 1 100000", "cut 1", "link 100000 1", "lca 100000 1", "cut 100000",
    "link 99999 100000", "lca 99999 100000", "lca 100000 100000",
]))

lines = []
for _ in range(49999):
    lines += ["link 99999 100000", "cut 99999"]
lines += ["link 99999 100000", "lca 99999 100000"]
suite.add("13_long_run", "long_case", document(100000, lines))

suite.add("14_extreme", "combined_maxima", random_document(generator, 100000, 100000))

suite.add("15_envelope", "no_final_newline",
          "5 9\nlca 1 1\nlink 1 2\nlink 3 2\nlink 4 3\nlca 1 4\nlca 3 4\ncut 4\nlink 5 3\nlca 1 5",
          raw=True)
suite.add("15_envelope", "tabs", "3\t5\nlink\t1\t3\nlink\t2\t3\nlca\t1\t2\ncut\t1\nlca\t1\t1\n")
suite.add("15_envelope", "crlf", "3 5\r\nlink 1 3\r\nlink 2 3\r\nlca 1 2\r\ncut 1\r\nlca 1 1\r\n")
suite.add("15_envelope", "trailing_spaces", "5 9 \nlca 1 1   \nlink 1 2 \nlink 3 2\nlink 4 3 \n"
                                           "lca 1 4\nlca 3 4\ncut 4 \nlink 5 3\nlca 1 5\n")
suite.add("15_envelope", "leading_zeros", "0005 0009\nlca 0001 0001\nlink 0001 0002\n"
                                         "link 0003 0002\nlink 0004 0003\nlca 0001 0004\n"
                                         "lca 0003 0004\ncut 0004\nlink 0005 0003\nlca 0001 0005\n")

suite.add("16_recursion", "deep_chain", document(100000,
        [f"link {i} {i + 1}" for i in range(1, 100000)] + ["lca 1 100000"]))

suite.add("17_memory", "full_allocation", document(100000,
        [f"link {i} 100000" for i in range(1, 100000)] + ["lca 1 99999"]))

suite.skip("18_precision", "the only values are vertex indices below 100001, exact in 32-bit integers")
suite.skip("19_collision", "the link-cut tree indexes plain arrays and never hashes a key")
suite.skip("20_heuristic_trap", "the lowest common ancestor is exact from the access order, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
