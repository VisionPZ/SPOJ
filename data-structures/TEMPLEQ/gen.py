#!/usr/bin/env python3
import itertools
import random
import sys
from bisect import bisect_left, insort
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "5 6\n20 30 10 50 40\n2 31\n1 2\n2 31\n3 11\n2 20\n2 50\n"


def oracle(text):
    tokens = text.split()
    pos = 0
    out = []
    total = len(tokens)
    while pos < total:
        n = int(tokens[pos])
        q = int(tokens[pos + 1])
        pos += 2
        vals = [int(tokens[pos + i]) for i in range(n)]
        pos += n
        arr = sorted(vals)
        for _ in range(q):
            kind = int(tokens[pos])
            x = int(tokens[pos + 1])
            pos += 2
            if kind == 1:
                v = vals[x - 1]
                arr.pop(bisect_left(arr, v))
                insort(arr, v + 1)
                vals[x - 1] = v + 1
            elif kind == 2:
                out.append(str(n - bisect_left(arr, x)))
            else:
                i = bisect_left(arr, x)
                if i < n:
                    arr[i:] = [v - 1 for v in arr[i:]]
                    for j in range(n):
                        if vals[j] >= x:
                            vals[j] -= 1
    return "\n".join(out) + ("\n" if out else "")


def brute(text):
    tokens = text.split()
    pos = 0
    out = []
    total = len(tokens)
    while pos < total:
        n = int(tokens[pos])
        q = int(tokens[pos + 1])
        pos += 2
        vals = [int(tokens[pos + i]) for i in range(n)]
        pos += n
        for _ in range(q):
            kind = int(tokens[pos])
            x = int(tokens[pos + 1])
            pos += 2
            if kind == 1:
                vals[x - 1] += 1
            elif kind == 2:
                out.append(str(sum(1 for v in vals if v >= x)))
            else:
                for i in range(n):
                    if vals[i] >= x:
                        vals[i] -= 1
    return "\n".join(out) + ("\n" if out else "")


for trial in range(200):
    generator = random.Random(6800 + trial)
    n = generator.randint(1, 3)
    q = generator.randint(0, 6)
    lines = [f"{n} {q}", " ".join(str(generator.randint(0, 4)) for _ in range(n))]
    for _ in range(q):
        kind = generator.randint(1, 3)
        if kind == 1:
            lines.append(f"1 {generator.randint(1, n)}")
        elif kind == 2:
            lines.append(f"2 {generator.randint(0, 5)}")
        else:
            lines.append(f"3 {generator.randint(1, 5)}")
    text = "\n".join(lines) + "\n"
    assert oracle(text) == brute(text), text

assert oracle(SAMPLE) == "2\n3\n3\n0\n"


def document(n, vals, queries):
    lines = [f"{n} {len(queries)}", " ".join(map(str, vals))]
    for kind, x in queries:
        lines.append(f"{kind} {x}")
    return "\n".join(lines) + "\n"


generator = random.Random(20261214)
MAX_INPUT = document(100000,
                     [generator.randint(0, 100000000) for _ in range(100000)],
                     [(2, generator.randint(0, 1000000000)) for _ in range(500000)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(100000, [0] * 100000, [(2, 0)] * 500000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("TEMPLEQ", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document(1, [0], []),
    document(4, [3, 3, 3, 3], [(2, 0)]),
    document(1, [0], [(3, 1), (3, 1)]),
    document(1, [5], [(1, 1)]),
    document(2, [0, 0], [(2, 1), (3, 1), (2, 0)]),
    document(1, [100000000], [(2, 1000000000), (3, 1000000000)]),
])

suite.add_many("03_boundary", [
    document(100000, [0] * 100000, [(3, 1), (2, 0), (2, 1)]),
    document(100000, [100000000] * 100000, [(2, 100000000), (2, 100000001), (3, 1)]),
    document(100000, [100000000] * 100000, [(3, 100000000), (2, 100000000)]),
    document(2, [0, 100000000], [(2, 0), (2, 100000000), (2, 100000001)]),
    document(1, [0], [(2, 1000000000), (3, 1000000000)]),
])

suite.add_many("04_structured", [
    document(1000, list(range(1000)), [(3, 500), (2, 500), (1, 1)]),
    document(1000, list(range(999, -1, -1)), [(3, 500), (2, 500), (2, 0)]),
    document(1000, [7] * 1000, [(3, 7), (2, 7), (3, 7), (2, 6)]),
    document(1000, [i % 2 for i in range(1000)], [(3, 1), (2, 1), (3, 2)]),
    document(1000, [i % 10 for i in range(1000)], [(2, 5), (3, 9), (2, 9), (2, 8)]),
])

suite.add_many("05_adversarial", [
    document(2000, [5] * 2000, [(3, 5)] * 500),
    document(2000, [5] * 2000, [(3, 6)] * 500),
    document(2000, [0, 1] * 1000, [(3, 1)] * 500),
    document(2000, [1, 2] * 1000, [(3, 2), (1, 1)] * 500),
    document(2000, [100000000] * 2000, [(3, 100000000), (1, 1)] * 500),
])


def random_document(rng, count):
    n = rng.randint(1, 40)
    vals = [rng.randint(0, 12) for _ in range(n)]
    queries = []
    for _ in range(rng.randint(0, 40)):
        kind = rng.choice((1, 2, 3))
        if kind == 1:
            queries.append((1, rng.randint(1, n)))
        elif kind == 2:
            queries.append((2, rng.randint(0, 15)))
        else:
            queries.append((3, rng.randint(1, 15)))
    return document(n, vals, queries)


suite.random_cases(random_document, seeds=32, per_seed=20)


def exhaustive_blocks():
    for n in (1, 2):
        for vals in itertools.product(range(3), repeat=n):
            for seq in ([(1, 1)], [(2, 0)], [(2, 3)], [(3, 1)], [(3, 2)],
                        [(1, 1), (3, 1), (2, 0)], [(3, 2), (1, 1), (2, 1)]):
                queries = [(kind, min(x, n) if kind == 1 else x) for kind, x in seq]
                yield document(n, list(vals), queries)


suite.exhaustive_cases(lambda: ((f"g{index:03d}", text)
                                for index, text in enumerate(exhaustive_blocks())))

long_run_queries = [(3, 1000000000)] * 250000 + [(2, 50000000)] * 250000
suite.add("13_long_run", "mixed_max_queries",
          document(100000, [generator.randint(0, 100000000) for _ in range(100000)],
                   long_run_queries))

extreme_queries = []
for index in range(500000):
    slot = index % 5000
    if slot < 3:
        extreme_queries.append((1, generator.randint(1, 100000)))
    elif slot < 4:
        extreme_queries.append((3, 1))
    elif slot < 1000:
        extreme_queries.append((2, generator.choice([0, 50000000, 100000000, 1000000000])))
    elif slot < 2000:
        extreme_queries.append((3, generator.choice([1000000000, 100000001])))
    else:
        extreme_queries.append((2, generator.randint(0, 1000000000)))
suite.add("14_extreme", "combined_maxima",
          document(100000, [100000000] * 100000, extreme_queries))

suite.add("08_max_input", "random_counts", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_zero_counts", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

suite.add_many("10_format", [
    " 5  6 \n 20 30 10 50 40 \n 2 31 \n 1 2 \n 2 31 \n 3 11 \n 2 20 \n 2 50 \n",
    "5 6\r\n20 30 10 50 40\r\n2 31\r\n1 2\r\n2 31\r\n3 11\r\n2 20\r\n2 50\r\n",
    "5\t6\n20\t30\t10\t50\t40\n2\t31\n1\t2\n2\t31\n3\t11\n2\t20\n2\t50\n",
    "1 1\n\n\n5\n\n2\n0\n\n",
])

suite.add_many("11_state", [
    document(3, [1, 2, 3], [(2, 2), (3, 2), (2, 2)])
    + document(3, [1, 2, 3], [(2, 2), (3, 2), (2, 2)]),
    document(3, [5, 5, 5], [(3, 5), (2, 5)]) + document(3, [5, 5, 5], [(3, 5), (2, 5)]),
    document(2, [0, 0], [(1, 1), (2, 1)]) + document(2, [7, 7], [(3, 7), (2, 7)]),
])

suite.add_many("12_numeric", [
    document(3, [100000000, 100000000, 100000000],
             [(1, 1)] * 100 + [(2, 100000000), (3, 100000000), (2, 1000000000)]),
    document(3, [0, 100000000, 0], [(2, 0), (2, 1000000000), (3, 1), (2, 100000000)]),
    document(2, [1, 100000000], [(3, 100000000), (2, 100000000), (1, 2)]),
])

suite.add("17_memory", "full_queue_array",
          document(100000, [generator.randint(0, 100000000) for _ in range(100000)], []))

suite.add_many("18_precision", [
    document(4, [99999999, 100000000, 100000000, 0],
             [(1, 1), (2, 100000000), (3, 100000000), (2, 100000000)]),
    document(2, [100000000, 100000000],
             [(1, 1)] * 50 + [(2, 100000000), (3, 100000000)]),
])

suite.add_many("15_envelope", [
    document(3, [1, 2, 3], [(2, 2), (3, 2)]).rstrip("\n"),
    "1\t3\n1\n2\t0\n3\t1\n2\t1\n",
    "0001 0002\n0007\n0002 0007\n0003 0008\n",
])

suite.add_many("20_heuristic_trap", [
    document(3, [1, 1, 2], [(3, 2), (2, 1), (2, 2)]),
    document(4, [0, 2, 2, 3], [(3, 2), (2, 2), (3, 3), (2, 1)]),
    document(5, [4, 4, 5, 5, 6], [(3, 5), (2, 5), (2, 4), (3, 4), (2, 4)]),
])

suite.skip("16_recursion", "the splay tree iterates and its only recursion is the balanced build")
suite.skip("19_collision", "no hashing is used anywhere; the tree is ordered by value")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
