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

SAMPLE = """3 2 1
1 2
2 2 2
1 3
4 2
2 1 1
1 3
0 0 0
"""


def solve_case(n1, n2, edges):
    n = n1 + n2
    adj = [[] for _ in range(n)]
    indeg = [0] * n
    for y, x in edges:
        adj[y].append(x)
        indeg[x] += 1
    order = []
    pending = [v for v in range(n) if indeg[v] == 0]
    while pending:
        v = pending.pop()
        order.append(v)
        for u in adj[v]:
            indeg[u] -= 1
            if indeg[u] == 0:
                pending.append(u)
    color = [0 if v < n1 else 1 for v in range(n)]
    best = None
    for start in (0, 1):
        level = [1 if color[v] == start else 2 for v in range(n)]
        for v in order:
            for u in adj[v]:
                candidate = level[v] + (1 if color[v] != color[u] else 0)
                if candidate > level[u]:
                    level[u] = candidate
        high = max(level)
        best = high if best is None else min(best, high)
    return best + 1


def brute_case(n1, n2, edges):
    n = n1 + n2
    color = [0] * n1 + [1] * n2
    best = None
    for perm in itertools.permutations(range(n)):
        position = [0] * n
        for index, vertex in enumerate(perm):
            position[vertex] = index
        if any(position[y] >= position[x] for y, x in edges):
            continue
        runs = 1
        for index in range(1, n):
            if color[perm[index]] != color[perm[index - 1]]:
                runs += 1
        best = runs if best is None else min(best, runs)
    return best + 1


def oracle(text):
    tokens = text.split()
    position = 0
    answers = []
    while True:
        n1 = int(tokens[position])
        n2 = int(tokens[position + 1])
        d = int(tokens[position + 2])
        position += 3
        if n1 == 0 and n2 == 0 and d == 0:
            break
        edges = []
        for _ in range(d):
            x = int(tokens[position])
            y = int(tokens[position + 1])
            position += 2
            edges.append((y - 1, x - 1))
        answers.append(str(solve_case(n1, n2, edges)))
    return "\n".join(answers) + "\n"


def document(cases):
    parts = []
    for n1, n2, edges in cases:
        parts.append(f"{n1} {n2} {len(edges)}\n")
        for x, y in edges:
            parts.append(f"{x} {y}\n")
    parts.append("0 0 0\n")
    return "".join(parts)


assert oracle(SAMPLE) == "3\n4\n3\n"

for trial in range(300):
    checker = random.Random(900 + trial)
    n1 = checker.randint(1, 3)
    n2 = checker.randint(1, 3)
    n = n1 + n2
    topo = list(range(n))
    checker.shuffle(topo)
    edges = []
    for a in range(n):
        for b in range(a + 1, n):
            if checker.random() < 0.3:
                edges.append((topo[a], topo[b]))
    assert solve_case(n1, n2, edges) == brute_case(n1, n2, edges), (n1, n2, edges)


def random_case(rng, n1, n2, d):
    n = n1 + n2
    topo = list(range(1, n + 1))
    rng.shuffle(topo)
    seen = set()
    edges = []
    limit = n * (n - 1) // 2
    d = min(d, limit)
    while len(edges) < d:
        a = rng.randrange(n - 1)
        b = rng.randrange(a + 1, n)
        key = (topo[b], topo[a])
        if key in seen:
            continue
        seen.add(key)
        edges.append(key)
    return (n1, n2, edges)


def chain_case(n1, n2, start=0, rng=None):
    first = list(range(1, n1 + 1))
    second = list(range(n1 + 1, n1 + n2 + 1))
    if rng is not None:
        rng.shuffle(first)
        rng.shuffle(second)
    sequence = []
    color = start
    while len(sequence) < n1 + n2:
        pool = first if color == 0 else second
        if not pool:
            pool = second if color == 0 else first
            color ^= 1
        sequence.append(pool.pop())
        color ^= 1
    edges = [(sequence[i], sequence[i - 1]) for i in range(1, len(sequence))]
    return (n1, n2, edges)


generator = random.Random(20261214)
MAX_CASES = [random_case(generator, 50000, 50000, 100000) for _ in range(5)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([chain_case(50000, 50000, 0)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ALL", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document([(1, 1, [])]),
    document([(1, 1, [(1, 2)])]),
    document([(1, 1, [(2, 1)])]),
    document([(1, 2, [])]),
    document([(2, 1, [])]),
])

suite.add_many("03_boundary", [
    document([(50000, 50000, [])]),
    document([(1, 50000, [])]),
    document([(50000, 1, [])]),
    document([(50000, 50000, [(50000, 50001)])]),
    document([(50000, 50000, [(50001, 50000)])]),
])

same_disc = [(i, i - 1) for i in range(2, 50001)]
star = [(i, 50001) for i in range(1, 50001)]
blocks = ([(i, i - 1) for i in range(2, 1001)]
          + [(50000 + i, 50000 + i - 1) for i in range(2, 1001)]
          + [(99000 + i, 99000 + i - 1) for i in range(2, 1001)]
          + [(50001, 1000), (99001, 51000)])
suite.add_many("04_structured", [
    document([(50000, 50000, same_disc)]),
    document([(50000, 50000, star)]),
    document([(50000, 50000, blocks)]),
    document([(2, 2, [(1, 3)] * 100)]),
])

suite.add_many("05_adversarial", [
    document([(50000, 50000, [(1, 50001), (50001, 2)])]),
    document([(3, 3, [(4, 1), (2, 4), (5, 2), (3, 5), (6, 3)])]),
    document([random_case(random.Random(77), 5000, 5000, 20000)]),
])

suite.random_cases(lambda rng, count: document(
    [random_case(rng, rng.randint(1, 300), rng.randint(1, 300), rng.randint(0, 500))
     for _ in range(10)]),
    seeds=32, per_seed=10)


def exhaustive_blocks():
    batches = []
    for n1, n2 in ((1, 2), (2, 1)):
        n = n1 + n2
        pairs = [(a, b) for a in range(n) for b in range(a + 1, n)]
        cases = []
        for mask in range(1 << len(pairs)):
            edges = [(b + 1, a + 1) for index, (a, b) in enumerate(pairs) if mask >> index & 1]
            cases.append((n1, n2, edges))
        batches.extend(cases)
    for n1, n2 in ((1, 3), (2, 2), (3, 1)):
        n = n1 + n2
        pairs = [(a, b) for a in range(n) for b in range(a + 1, n)]
        for mask in range(1 << len(pairs)):
            edges = [(b + 1, a + 1) for index, (a, b) in enumerate(pairs) if mask >> index & 1]
            batches.append((n1, n2, edges))
    for index in range(0, len(batches), 16):
        yield f"g{index:04d}", document(batches[index:index + 16])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "alternating_chain", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

suite.add_many("10_format", [
    "3 2 1\n\n1 2\n\n2 2 2\n\n1 3\n4 2\n\n2 1 1\n1 3\n\n0 0 0\n",
    "  3   2  1 \n 1  2 \n 2 2 2\n 1 3\n 4 2\n 2 1 1\n 1 3\n 0 0 0 \n",
    "00003 00002 00001\n0001 0002\n2 2 2\n1 3\n4 2\n2 1 1\n1 3\n0 0 0\n",
    "3 2 1\r\n1 2\r\n2 2 2\r\n1 3\r\n4 2\r\n2 1 1\r\n1 3\r\n0 0 0\r\n",
])

state_a = (2, 2, [(1, 3), (4, 2)])
state_b = (1, 2, [(1, 3)])
suite.add_many("11_state", [
    document([state_a, state_a]),
    document([state_a, state_b, state_a]),
    document([state_b, state_a]),
])

suite.add_many("12_numeric", [
    document([(50000, 50000, [(100000, 1)])]),
    document([(50000, 50000, [(1, 100000)])]),
    document([random_case(random.Random(31415), 50000, 50000, 100000)]),
])

suite.add_many("13_long_run", [
    document([chain_case(50000, 50000, 0), chain_case(50000, 50000, 0)]),
    document([(50000, 50000, same_disc), (50000, 50000, star)]),
])

suite.add("14_extreme", "combined_maxima",
           document([random_case(random.Random(999), 50000, 50000, 100000)]))
suite.add("15_envelope", "no_final_newline",
           "3 2 1\n1 2\n2 2 2\n1 3\n4 2\n2 1 1\n1 3\n0 0 0", raw=True)
suite.add_many("15_envelope", [
    "3\t2\t1\n1\t2\n2 2 2\n1 3\n4 2\n2 1 1\n1 3\n0 0 0\n",
    "3  2  1  \n1  2  \n2 2 2 \n1 3 \n4 2 \n2 1 1 \n1 3 \n0 0 0 \n",
])
suite.add("16_recursion", "deep_chain",
           document([chain_case(50000, 50000, 1, random.Random(2718))]))
suite.add("17_memory", "max_allocation",
           document([random_case(random.Random(1618), 50000, 50000, 100000)]))
suite.skip("18_precision", "the answer is a small integer block count, with no rounding arithmetic")
suite.skip("19_collision", "the solution uses no hashing, keyed lookup or string matching")
suite.add_many("20_heuristic_trap", [
    document([(2, 3, [(2, 1), (3, 2), (4, 3), (5, 4)])]),
    document([(2, 5, [(3, 1), (2, 3), (4, 2)])]),
    document([(2, 2, [(1, 3), (4, 2)])]),
    document([(3, 3, [(1, 4), (5, 1), (2, 5), (6, 2), (3, 6)])]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
