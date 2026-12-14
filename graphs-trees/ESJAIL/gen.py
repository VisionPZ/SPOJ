#!/usr/bin/env python3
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

SAMPLE = (
    "4 1 4\n2 3\n3 4\n2 3\n1 3\n2 4\n"
    "6 2 5\n5 4\n3 2\n2 6\n2 5\n1 4\n1 5\n3 4\n"
    "4 1 1\n3 2\n2 3\n"
    "-1 -1 -1\n"
)


def escape(n, k, pairs, corridors):
    adj = [[] for _ in range(n + 1)]
    for c, d in corridors:
        adj[c].append(d)
        adj[d].append(c)
    door_of = [-1] * (n + 1)
    key_of = [-1] * (n + 1)
    door_chamber = [0] * k
    for index, (a, b) in enumerate(pairs):
        key_of[a] = index
        door_of[b] = index
        door_chamber[index] = b
    have = [False] * k
    pending = [False] * k
    seen = [False] * (n + 1)
    stack = [1]
    seen[1] = True
    while stack:
        v = stack.pop()
        if v == n:
            return True
        key = key_of[v]
        if key >= 0 and not have[key]:
            have[key] = True
            if pending[key] and not seen[door_chamber[key]]:
                seen[door_chamber[key]] = True
                stack.append(door_chamber[key])
        for u in adj[v]:
            if seen[u]:
                continue
            door = door_of[u]
            if door >= 0 and not have[door]:
                pending[door] = True
            else:
                seen[u] = True
                stack.append(u)
    return False


def brute_escape(n, k, pairs, corridors):
    adj = [[] for _ in range(n + 1)]
    for c, d in corridors:
        adj[c].append(d)
        adj[d].append(c)
    door_of = [-1] * (n + 1)
    key_of = [-1] * (n + 1)
    for index, (a, b) in enumerate(pairs):
        key_of[a] = index
        door_of[b] = index
    seen = {(1, 0)}
    queue = deque([(1, 0)])
    while queue:
        v, mask = queue.popleft()
        if v == n:
            return True
        key = key_of[v]
        if key >= 0:
            mask |= 1 << key
        for u in adj[v]:
            door = door_of[u]
            if door >= 0 and not (mask >> door) & 1:
                continue
            state = (u, mask)
            if state not in seen:
                seen.add(state)
                queue.append(state)
    return False


def oracle(text):
    tokens = text.split()
    position = 0
    answers = []
    while True:
        n = int(tokens[position])
        k = int(tokens[position + 1])
        m = int(tokens[position + 2])
        position += 3
        if n == -1 and k == -1 and m == -1:
            break
        pairs = []
        for _ in range(k):
            pairs.append((int(tokens[position]), int(tokens[position + 1])))
            position += 2
        corridors = []
        for _ in range(m):
            corridors.append((int(tokens[position]), int(tokens[position + 1])))
            position += 2
        answers.append("Y" if escape(n, k, pairs, corridors) else "N")
    return "\n".join(answers) + "\n"


assert oracle(SAMPLE) == "N\nY\nN\n"

for trial in range(400):
    generator = random.Random(9100 + trial)
    size = generator.randint(4, 8)
    limit_k = (size - 2) // 2
    count = generator.randint(1, limit_k)
    chambers = generator.sample(range(2, size), 2 * count)
    keys = chambers[:count]
    doors = chambers[count:]
    generator.shuffle(doors)
    trial_pairs = list(zip(keys, doors))
    limit_m = size * (size - 1) // 2
    edge_count = generator.randint(1, min(limit_m, 9))
    edges = set()
    while len(edges) < edge_count:
        c = generator.randint(1, size - 1)
        d = generator.randint(c + 1, size)
        edges.add((c, d))
    trial_edges = sorted(edges)
    assert escape(size, count, trial_pairs, trial_edges) == brute_escape(
        size, count, trial_pairs, trial_edges), (size, trial_pairs, trial_edges)


def make_case(n, pairs, corridors):
    lines = [f"{n} {len(pairs)} {len(corridors)}"]
    for a, b in pairs:
        lines.append(f"{a} {b}")
    for c, d in corridors:
        lines.append(f"{min(c, d)} {max(c, d)}")
    return "\n".join(lines) + "\n"


def document(cases):
    return "".join(make_case(*case) for case in cases) + "-1 -1 -1\n"


def path_edges(n):
    return [(i, i + 1) for i in range(1, n)]


def chain_case(n, doors_first=False):
    count = (n - 2) // 2
    pairs = []
    for index in range(count):
        early = 2 + 2 * index
        late = 3 + 2 * index
        pairs.append((late, early) if doors_first else (early, late))
    return (n, pairs, path_edges(n))


def random_case(generator, size=None):
    if size is None:
        size = generator.randint(4, 40)
    limit_k = (size - 2) // 2
    count = generator.randint(1, limit_k)
    chambers = generator.sample(range(2, size), 2 * count)
    keys = chambers[:count]
    doors = chambers[count:]
    generator.shuffle(doors)
    pairs = list(zip(keys, doors))
    limit_m = size * (size - 1) // 2
    edge_count = generator.randint(1, min(limit_m, 3 * size))
    edges = set()
    while len(edges) < edge_count:
        c = generator.randint(1, size - 1)
        d = generator.randint(c + 1, size)
        edges.add((c, d))
    return (size, pairs, sorted(edges))


def big_case(seed, n=100000, k=49999, m=100000):
    generator = random.Random(seed)
    chambers = list(range(2, n))
    generator.shuffle(chambers)
    keys = chambers[:k]
    doors = chambers[k:2 * k]
    pairs = list(zip(keys, doors))
    edges = set(path_edges(n))
    while len(edges) < m:
        c = generator.randint(1, n - 1)
        d = generator.randint(c + 1, n)
        edges.add((c, d))
    return (n, pairs, sorted(edges))


def pending_chain_case(count):
    n = 2 * count + 3
    pairs = []
    corridors = []
    for index in range(1, count + 1):
        door = 1 + index
        key = count + 1 + index
        pairs.append((key, door))
        corridors.append((1, door))
    for index in range(1, count):
        corridors.append((2 + index, count + 1 + index))
    corridors.append((1, 2 * count + 1))
    corridors.append((2, 2 * count + 2))
    corridors.append((2 * count + 2, n))
    return (n, pairs, sorted(corridors))


MAX_INPUT = document([big_case(11), big_case(12), big_case(13)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

TINY_YES = (4, [(2, 3)], [(1, 4)])
TINY_NO = (4, [(2, 3)], [(1, 2)])
MAX_OUTPUT = document([TINY_YES, TINY_NO] * 500)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("ESJAIL", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([TINY_YES]),
    document([TINY_NO]),
    document([(4, [(3, 2)], [(1, 2), (1, 3), (2, 4)])]),
    document([(4, [(2, 3)], [(1, 2), (2, 3)])]),
])
suite.add_many("03_boundary", [
    document([(4, [(3, 2)], [(1, 4)])]),
    document([(4, [(2, 3)], [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)])]),
    document([(100000, [(2, 3)], [(1, 2)])]),
    document([(100000, [(99999, 99998)], [(1, 99999), (99998, 100000)])]),
])
suite.add_many("04_structured", [
    document([chain_case(100, False)]),
    document([chain_case(101, True)]),
    document([(50, [(2 + i, 27 + i) for i in range(20)],
               [(1, node) for node in range(2, 50)])]),
    document([(60, [(node, node + 1) for node in range(2, 32, 2)],
               [(a, b) for a in range(1, 60) for b in range(a + 1, 60) if (a + b) % 7 == 0])]),
])
suite.add_many("05_adversarial", [
    document([chain_case(1000, True)]),
    document([chain_case(1000, False)]),
    document([pending_chain_case(300)]),
    document([(12, [(3, 2), (7, 6), (9, 8)],
               [(1, 2), (1, 3), (2, 4), (4, 5), (5, 6), (6, 7), (7, 10), (10, 11), (11, 12), (8, 9), (9, 12)])]),
])

suite.random_cases(lambda generator, count: document(
    [random_case(generator) for _ in range(count)]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    all_edges = [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)]
    configs = []
    for key, door in ((2, 3), (3, 2)):
        for mask in range(1, 64):
            edges = [edge for index, edge in enumerate(all_edges)
                     if mask >> index & 1]
            assert escape(4, 1, [(key, door)], edges) == brute_escape(
                4, 1, [(key, door)], edges)
            configs.append((4, [(key, door)], edges))
    for start in range(0, len(configs), 8):
        yield f"g{start:03d}", document(configs[start:start + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "three_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "thousand_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 4  1  4 \n 2  3 \n 3  4 \n 2  3 \n 1  3 \n 2  4 \n -1  -1  -1 \n",
    "4 1 4\r\n2 3\r\n3 4\r\n2 3\r\n1 3\r\n2 4\r\n-1 -1 -1\r\n",
])
suite.add_many("11_state", [
    document([TINY_NO, TINY_NO, TINY_NO]),
    document([TINY_YES, TINY_NO, TINY_YES, TINY_NO]),
    document([chain_case(1000, False), TINY_NO]),
])
suite.add_many("12_numeric", [
    document([(100000, [(99998, 99999)], [(1, 99998), (99999, 100000)])]),
    document([(100000, [(2, 99999)], [(1, 100000)])]),
])
suite.add("13_long_run", "two_max_chains",
          document([chain_case(100000, False), chain_case(100000, True)]))
suite.add("14_extreme", "combined_maxima", document([big_case(21)]))
suite.add_many("15_envelope", [
    "4\t1\t4\n2\t3\n3\t4\n2\t3\n1\t3\n2\t4\n-1\t-1\t-1\n",
    "4 1 4 \n2 3 \n3 4 \n2 3 \n1 3 \n2 4 \n-1 -1 -1 \n",
])
suite.add("15_envelope", "no_final_newline",
          "4 1 4\n2 3\n3 4\n2 3\n1 3\n2 4\n-1 -1 -1", raw=True)
suite.add("16_recursion", "pending_chain", document([pending_chain_case(49998)]))
suite.add("17_memory", "max_adjacency", document([big_case(31, k=1)]))
suite.skip("18_precision", "pure reachability: there is no arithmetic to round")
suite.skip("19_collision", "chambers index plain arrays, so no hashing is involved")
suite.add_many("20_heuristic_trap", [
    document([(8, [(4, 2), (3, 7)],
               [(1, 2), (2, 3), (1, 4), (4, 5), (5, 6), (6, 7), (7, 8)])]),
    document([(9, [(6, 2), (3, 7)],
               [(1, 2), (1, 3), (2, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 9)])]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
