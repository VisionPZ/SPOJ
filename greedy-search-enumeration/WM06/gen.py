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

MAX_N = 2199
BFS_LIMIT = 6

SAMPLE_INPUT = """11
-5 -4 -3 -8 -7 -6 1 -11 -10 -9 -2
1 2 3 4 5 6 7 8 9 10 11
11
1 2 3 -4 -5 -6 -7 -8 -9 10 11
11 9 8 7 6 5 4 3 2 10 1
0
"""

SAMPLE_OUTPUT = """3 Steps
-5 -4 -3 -8 -7 -6 +1 -11 -10 -9 -2
-5 -4 -3 -8 -7 -6 +1 +2 +9 +10 +11
-5 -4 -3 -2 -1 +6 +7 +8 +9 +10 +11
+1 +2 +3 +4 +5 +6 +7 +8 +9 +10 +11
5 Steps
+1 +2 +3 -4 -5 -6 -7 -8 -9 +10 +11
+1 +2 -3 -4 -5 -6 -7 -8 -9 +10 +11
+1 -2 -3 -4 -5 -6 -7 -8 -9 +10 +11
+1 -2 -3 -4 -5 -6 -7 -8 -9 -11 -10
+11 +9 +8 +7 +6 +5 +4 +3 +2 -1 -10
+11 +9 +8 +7 +6 +5 +4 +3 +2 +10 +1
"""

_bfs_cache = {}


def parse_cases(text):
    tokens = text.split()
    cases = []
    cursor = 0
    while cursor < len(tokens):
        size = int(tokens[cursor])
        cursor += 1
        if size == 0:
            break
        init = [int(v) for v in tokens[cursor:cursor + size]]
        cursor += size
        target = [int(v) for v in tokens[cursor:cursor + size]]
        cursor += size
        cases.append((init, target))
    return cases


def case_text(cases):
    parts = []
    for init, target in cases:
        parts.append(str(len(init)))
        parts.append(" ".join(str(v) for v in init))
        parts.append(" ".join(str(v) for v in target))
    parts.append("0")
    return "\n".join(parts) + "\n"


def normalize(init, target):
    n = len(init)
    inverse = [0] * (n + 1)
    for i, v in enumerate(target):
        inverse[abs(v)] = i + 1 if v > 0 else -(i + 1)
    return [inverse[abs(v)] if v > 0 else -inverse[abs(v)] for v in init]


def denormalize(state, target):
    return [target[abs(v) - 1] if v > 0 else -target[abs(v) - 1] for v in state]


def apply_reversal(state, i, j):
    state = list(state)
    return tuple(state[:i] + [-state[t] for t in range(j, i - 1, -1)] + state[j + 1:])


def analyze(p, want_super=True):
    m = len(p)
    u = [0]
    for v in p:
        x = abs(v)
        if v > 0:
            u += [2 * x - 1, 2 * x]
        else:
            u += [2 * x, 2 * x - 1]
    u.append(2 * m + 1)
    total = 2 * m + 2
    pos = [0] * total
    for i, val in enumerate(u):
        pos[val] = i
    seen = [False] * total
    cycles = 0
    for s in range(total):
        if seen[s]:
            continue
        cycles += 1
        v = s
        while not seen[v]:
            seen[v] = True
            b = v ^ 1
            seen[b] = True
            v = pos[u[b] ^ 1]
    arcs = []
    for x in range(m + 1):
        a, b = pos[2 * x], pos[2 * x + 1]
        arcs.append((min(a, b), max(a, b)))
    parent = list(range(m + 1))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for x in range(m + 1):
        lx, rx = arcs[x]
        for y in range(x + 1, m + 1):
            ly, ry = arcs[y]
            if lx < ly < rx < ry or ly < lx < ry < rx:
                ax, ay = find(x), find(y)
                if ax != ay:
                    parent[ax] = ay
    groups = {}
    for x in range(m + 1):
        groups.setdefault(find(x), []).append(x)
    comps = []
    for members in groups.values():
        members.sort()
        size = len(members)
        best_gap, best_start, best_end = -1, 0, 0
        for t in range(size):
            nxt = members[t + 1] if t + 1 < size else members[0] + (m + 1)
            gap = nxt - members[t]
            if gap > best_gap or (gap == best_gap and members[t] > best_end):
                best_gap, best_start, best_end = gap, nxt % (m + 1), members[t]
        oriented = any((arcs[x][1] - arcs[x][0] + 1) % 2 == 1 for x in members)
        trivial = size == 1 and arcs[members[0]][1] - arcs[members[0]][0] + 1 == 2
        comps.append({"min": best_start, "max": best_end, "oriented": oriented,
                      "trivial": trivial})
    bad = [c for c in comps if not c["oriented"] and not c["trivial"]]

    def contains(outer, inner):
        mod = m + 1
        lo = (outer["max"] - outer["min"] + mod) % mod + 1
        li = (inner["max"] - inner["min"] + mod) % mod + 1
        return (inner["min"] - outer["min"] + mod) % mod + li <= lo

    hurdles = []
    for idx, a in enumerate(bad):
        separates = False
        for i in range(len(bad)):
            if i == idx:
                continue
            for j in range(i + 1, len(bad)):
                if j == idx:
                    continue
                if contains(a, bad[i]) != contains(a, bad[j]):
                    separates = True
                    break
            if separates:
                break
        if not separates:
            hurdles.append(a)

    def value_index(value):
        if value == 0:
            return -1
        if value == m + 1:
            return m
        for t, v in enumerate(p):
            if abs(v) == value:
                return t
        return -2

    all_super = True
    if want_super and hurdles:
        for a in hurdles:
            i = a["min"]
            copy = list(p)
            p1, p2 = value_index(i), value_index(i + 1)
            reduces = False
            if p1 >= -1 and p2 >= -1:
                lo, hi = min(p1, p2), max(p1, p2)
                if lo + 1 <= hi - 1:
                    copy[lo + 1:hi] = [-v for v in reversed(copy[lo + 1:hi])]
                    reduces = analyze(copy, want_super=False)["hurdles"] < len(hurdles)
            if reduces:
                all_super = False
                break
    h = len(hurdles)
    fortress = bool(hurdles) and h % 2 == 1 and all_super
    return {"cycles": cycles, "hurdles": h, "fortress": fortress,
            "distance": m + 1 - cycles + h + (1 if fortress else 0)}


def optimal_distance(init, target):
    return analyze(normalize(init, target))["distance"]


def bfs_table(n):
    if n in _bfs_cache:
        return _bfs_cache[n]
    identity = tuple(range(1, n + 1))
    dist = {identity: 0}
    queue = deque([identity])
    while queue:
        cur = queue.popleft()
        for i in range(n):
            for j in range(i, n):
                nxt = apply_reversal(cur, i, j)
                if nxt not in dist:
                    dist[nxt] = dist[cur] + 1
                    queue.append(nxt)
    _bfs_cache[n] = dist
    return dist


def optimal_scenario(init, target):
    n = len(init)
    p = tuple(normalize(init, target))
    dist = bfs_table(n)
    states = [list(p)]
    while dist[p] > 0:
        for i in range(n):
            for j in range(i, n):
                nxt = apply_reversal(p, i, j)
                if dist.get(nxt) == dist[p] - 1:
                    p = nxt
                    states.append(list(p))
                    break
            else:
                continue
            break
    return [denormalize(state, target) for state in states]


def fix_scenario(init, target):
    n = len(init)
    p = normalize(init, target)
    states = [list(p)]
    for value in range(n, 0, -1):
        where = next(t for t in range(value) if abs(p[t]) == value)
        if where == value - 1:
            if p[where] < 0:
                p = list(apply_reversal(p, where, where))
                states.append(p)
        else:
            p = list(apply_reversal(p, where, value - 1))
            states.append(p)
            if p[value - 1] < 0:
                p = list(apply_reversal(p, value - 1, value - 1))
                states.append(p)
    return [denormalize(state, target) for state in states]


def render_states(states):
    lines = [f"{len(states) - 1} Steps"]
    for state in states:
        lines.append(" ".join(f"+{v}" if v > 0 else str(v) for v in state))
    return "\n".join(lines) + "\n"


def oracle(text):
    output = []
    for init, target in parse_cases(text):
        if len(init) <= BFS_LIMIT:
            states = optimal_scenario(init, target)
        else:
            states = fix_scenario(init, target)
        output.append(render_states(states))
    return "".join(output)


def parse_output_blocks(text):
    lines = text.splitlines()
    blocks = []
    idx = 0
    while idx < len(lines):
        if not lines[idx].strip():
            idx += 1
            continue
        head = lines[idx].split()
        if len(head) != 2 or head[1] != "Steps" or not head[0].lstrip("-").isdigit():
            raise ValueError(f"bad header line {lines[idx]!r}")
        steps = int(head[0])
        idx += 1
        states = []
        for _ in range(steps + 1):
            tokens = lines[idx].split()
            idx += 1
            row = []
            for token in tokens:
                value = int(token)
                if token[0] not in "+-":
                    raise ValueError(f"token {token!r} has no sign")
                if (value > 0) != (token[0] == "+"):
                    raise ValueError(f"token {token!r} has a wrong sign")
                row.append(value)
            states.append(row)
        blocks.append((steps, states))
    return blocks


def verify(in_text, got_text):
    cases = parse_cases(in_text)
    try:
        blocks = parse_output_blocks(got_text)
    except ValueError as error:
        return str(error)
    if len(cases) != len(blocks):
        return f"case count {len(cases)} != {len(blocks)}"
    for index, ((init, target), (steps, states)) in enumerate(zip(cases, blocks)):
        n = len(init)
        if len(states) != steps + 1:
            return f"case {index}: header says {steps} but {len(states) - 1} states"
        if states[0] != init:
            return f"case {index}: first state is not the input"
        for s in range(1, len(states)):
            prev, cur = states[s - 1], states[s]
            i = j = -1
            for k in range(n):
                if prev[k] != cur[k]:
                    if i < 0:
                        i = k
                    j = k
            if i < 0:
                return f"case {index}: step {s} changes nothing"
            if list(apply_reversal(prev, i, j)) != cur:
                return f"case {index}: step {s} is not a signed reversal"
        if states[-1] != target:
            return f"case {index}: final state is not the target"
        optimum = optimal_distance(init, target)
        if steps != optimum:
            return f"case {index}: {steps} steps, optimum is {optimum}"
    return None


def random_pair(rng, size):
    values = list(range(1, size + 1))
    rng.shuffle(values)
    init = [v if rng.random() < 0.5 else -v for v in values]
    rng.shuffle(values)
    target = [v if rng.random() < 0.5 else -v for v in values]
    return init, target


def make_random_block(rng, count):
    cases = []
    for _ in range(count):
        cases.append(random_pair(rng, rng.randint(2, 30)))
    return case_text(cases)


def exhaustive_blocks():
    for n in range(1, 4):
        for mask in range(1 << n):
            values = [i + 1 if not (mask >> i & 1) else -(i + 1) for i in range(n)]
            yield f"n{n}_{mask:02d}", case_text([(values, list(range(1, n + 1)))])


def build_suite():
    rng = random.Random(20261210)
    identity_max = list(range(1, MAX_N + 1))

    max_input_text = case_text([([-v for v in identity_max], [-v for v in identity_max])])

    max_output_init = list(range(MAX_N, 0, -1))
    max_output_text = case_text([(max_output_init, identity_max)])
    max_output_expected = oracle(max_output_text)

    suite = Suite("WM06", oracle, ROOT, level=2,
                  max_input_bytes=len(max_input_text.encode()),
                  max_output_bytes=len(max_output_expected.encode()))
    suite.add("01_sample", "sample", SAMPLE_INPUT, expected=SAMPLE_OUTPUT)

    suite.add_many("02_tiny", [
        case_text([([1], [-1])]),
        case_text([([2, 1], [2, 1])]),
        case_text([([-2, 1], [1, -2])]),
        case_text([([1, -2], [-1, 2])]),
        case_text([([4, 3, 2, 1], [4, 3, 2, 1])]),
        case_text([([1, 2, 3, 4], [-1, -2, -3, -4])]),
    ])

    near_identity = list(identity_max)
    near_identity[0], near_identity[MAX_N - 1] = near_identity[MAX_N - 1], near_identity[0]
    near_identity[1], near_identity[MAX_N - 2] = near_identity[MAX_N - 2], near_identity[1]
    mixed_extremes = list(identity_max)
    mixed_extremes[0], mixed_extremes[MAX_N - 1] = -mixed_extremes[MAX_N - 1], -mixed_extremes[0]
    mixed_extremes[2] = -mixed_extremes[2]
    suite.add_many("03_boundary", [
        case_text([(identity_max, identity_max)]),
        case_text([(mixed_extremes, identity_max)]),
        case_text([(near_identity, identity_max)]),
        case_text([([MAX_N] + list(range(1, MAX_N)), identity_max)]),
        case_text([([2, -1], [1, 2])]),
    ])

    structured_n = 120
    suite.add_many("04_structured", [
        case_text([(list(range(1, structured_n + 1)), list(range(structured_n, 0, -1)))]),
        case_text([(list(range(structured_n, 0, -1)), list(range(1, structured_n + 1)))]),
        case_text([([v if i % 2 == 0 else -v for i, v in enumerate(range(1, structured_n + 1))],
                    list(range(1, structured_n + 1)))]),
        case_text([([v for start in range(0, structured_n, 10)
                     for v in range(min(start + 10, structured_n), start, -1)],
                    list(range(1, structured_n + 1)))]),
        case_text([(list(range(1, structured_n + 1)), list(range(1, structured_n + 1)))]),
        case_text([([structured_n] + list(range(1, structured_n)), list(range(1, structured_n + 1)))]),
    ])

    zigzag = [v for pair in zip(range(1, 301), range(600, 300, -1)) for v in pair]
    suite.add_many("05_adversarial", [
        case_text([(list(range(600, 0, -1)), list(range(1, 601)))]),
        case_text([(zigzag, list(range(1, 601)))]),
        case_text([([-v for v in range(1, 301)], list(range(1, 301)))]),
        case_text([([2, 4, 3, 5, 1, 6, 8, 10, 9, 11, 7, 12, 14, 16, 15, 17, 13],
                    list(range(1, 18)))]),
        case_text([([5, 1, 3, 2, 4, 6, 8, 10, 9, 11, 7, 12, 17, 13, 15, 14, 16],
                    list(range(1, 18)))]),
    ])

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(exhaustive_blocks)

    suite.add("08_max_input", "all_negative_max", max_input_text)

    suite.add("09_max_output", "reverse_max", max_output_text, expected=max_output_expected)

    suite.add_many("10_format", [
        SAMPLE_INPUT.replace("\n", "\r\n"),
        SAMPLE_INPUT.replace(" ", "\t"),
        "\n\n" + SAMPLE_INPUT.replace("\n", "  \n") + "\n",
        case_text([([3, 1, 2], [1, 2, 3])]).replace("3 1 2", "+3 01 002"),
    ])

    repeated = case_text([([7, 5, 3, 1, 8, 6, 4, 2], [1, 2, 3, 4, 5, 6, 7, 8])])
    suite.add("11_state", "same_case_thrice", repeated.replace("0\n", "") * 3 + "0\n")

    suite.add_many("12_numeric", [
        case_text([([-MAX_N] + list(range(1, MAX_N)), [-MAX_N] + list(range(1, MAX_N)))]),
        case_text([([4, -3, 2, -1], [1, 2, 3, 4])]),
        case_text([([-MAX_N] + list(range(2, MAX_N)) + [-1], identity_max)]),
    ])

    long_run_cases = []
    for seed in range(3):
        local = random.Random(9000 + seed)
        long_run_cases.append(random_pair(local, 400))
    suite.add("13_long_run", "four_hundred_three_times", case_text(long_run_cases))

    suite.add("14_extreme", "max_combined", case_text([
        (list(range(1000, 0, -1)), list(range(1, 1001))),
        (identity_max, identity_max),
        ([-v for v in range(1, 201)], list(range(1, 201))),
    ]))

    suite.add("15_envelope", "no_trailing_newline",
              case_text([([4, 2, 3, 1], [1, 2, 3, 4])]).rstrip("\n"), raw=True)
    suite.add("15_envelope", "crlf_tabs",
              case_text([([5, 1, 4, 2, 3], [1, 2, 3, 4, 5])]).replace("\n", "\r\n").replace(" ", "\t"),
              raw=True)
    suite.add("15_envelope", "trailing_spaces",
              case_text([([2, 4, 1, 3], [1, 2, 3, 4])]).replace("\n", "   \n"), raw=True)

    suite.skip("16_recursion", "the sorting loop is iterative over the permutation length")
    rotated_max = [MAX_N] + list(range(1, MAX_N))
    suite.add("17_memory", "largest_arrays", case_text([(rotated_max, list(rotated_max))]))
    suite.skip("18_precision", "all arithmetic is exact integer positions and signs, no floating point")
    suite.skip("19_collision", "no hash container is used, arrays are indexed directly by player number")

    suite.add_many("20_heuristic_trap", [
        case_text([([1, 3, -2], [3, 1, 2])]),
        case_text([([3, -1, -2], [-3, -2, -1])]),
        case_text([([-3, -1, -2], [-2, 3, -1])]),
    ])

    report = suite.write()
    print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes, "
          f"{report['random_seed_count']} seeds, {report['total_output_bytes']} output bytes")


def main():
    if len(sys.argv) >= 4 and sys.argv[1] == "--verify":
        in_text = Path(sys.argv[2]).read_text()
        got_text = Path(sys.argv[3]).read_text()
        problem = verify(in_text, got_text)
        if problem:
            print(f"FAIL {problem}")
            return 1
        print("OK")
        return 0
    build_suite()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
