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

INF = 10 ** 18


def reference_dp(n, A, B, w):
    pref = [0] * (n + 1)
    for i in range(n):
        pref[i + 1] = pref[i] + w[i]
    states = {(0, 0, la): 0 for la in range(w[0] + 1)}
    states[(0, -1, w[0])] = 0
    states[(-1, 0, 0)] = 0
    for f in range(1, n):
        before = pref[f]
        now = pref[f + 1]
        here = w[f]
        nxt = {}
        best_both = INF
        for (last_a, last_b, load_a), cost in states.items():
            active_a = last_a >= 0
            active_b = last_b >= 0
            load_b = (before - load_a) if active_b else 0
            stop_a_options = (0, 1) if active_a else (0,)
            stop_b_options = (0, 1) if active_b else (0,)
            for stop_a in stop_a_options:
                for stop_b in stop_b_options:
                    if not stop_a and not stop_b:
                        continue
                    c = cost
                    if stop_a:
                        c += A[last_a] ^ A[f] ^ load_a
                    if stop_b:
                        c += B[last_b] ^ B[f] ^ load_b
                    fixed_a = load_a if (active_a and not stop_a) else 0
                    fixed_b = load_b if (active_b and not stop_b) else 0
                    pool = here
                    if stop_a:
                        pool += load_a
                    if stop_b:
                        pool += load_b
                    if stop_a and stop_b:
                        if c < best_both:
                            best_both = c
                    elif stop_a:
                        key = (f, last_b, fixed_a + pool)
                        if key not in nxt or c < nxt[key]:
                            nxt[key] = c
                    else:
                        key = (last_a, f, fixed_a)
                        if key not in nxt or c < nxt[key]:
                            nxt[key] = c
        for la in range(now + 1):
            nxt[(f, f, la)] = best_both
        for key in ((f, -1, now), (-1, f, 0)):
            if best_both < nxt.get(key, INF):
                nxt[key] = best_both
        states = nxt
    answer = INF
    total = pref[n]
    for (last_a, last_b, load_a), cost in states.items():
        c = cost
        if last_a >= 0:
            c += A[last_a] ^ A[n] ^ load_a
        if last_b >= 0:
            c += B[last_b] ^ B[n] ^ (total - load_a)
        if c < answer:
            answer = c
    return answer


def routes(n):
    result = [[0]]
    for final in range(1, n + 1):
        middle = list(range(1, final))
        for mask in range(1 << len(middle)):
            stops = [0] + [middle[i] for i in range(len(middle)) if mask >> i & 1] + [final]
            result.append(stops)
    return result


def route_flow(n, A, B, w, route_a, route_b):
    final_a = route_a[-1]
    final_b = route_b[-1]
    stop_a = set(route_a)
    stop_b = set(route_b)
    for f in range(n):
        if f not in stop_a and f not in stop_b:
            return INF
    states = {(la, w[0] - la): 0 for la in range(w[0] + 1)}
    last_a = 0
    last_b = 0
    for f in range(1, n + 1):
        here = w[f] if f < n else 0
        alive_a = f <= final_a
        alive_b = f <= final_b
        sa = alive_a and f in stop_a
        sb = alive_b and f in stop_b
        ends_a = f == final_a and f < n
        ends_b = f == final_b and f < n
        nxt = {}
        for (la, lb), cost in states.items():
            if not alive_a and la:
                continue
            if not alive_b and lb:
                continue
            c = cost
            if sa:
                c += A[last_a] ^ A[f] ^ la
            if sb:
                c += B[last_b] ^ B[f] ^ lb
            pool = here + (la if sa else 0) + (lb if sb else 0)
            base_a = 0 if sa else la
            base_b = 0 if sb else lb
            if ends_a:
                base_a = 0
            if ends_b:
                base_b = 0
            share_a = sa and not ends_a
            share_b = sb and not ends_b
            if not share_a and not share_b:
                if pool:
                    continue
                key = (base_a, base_b)
                if key not in nxt or c < nxt[key]:
                    nxt[key] = c
                continue
            if share_a and share_b:
                for extra in range(pool + 1):
                    key = (base_a + extra, base_b + pool - extra)
                    if key not in nxt or c < nxt[key]:
                        nxt[key] = c
            elif share_a:
                key = (base_a + pool, base_b)
                if key not in nxt or c < nxt[key]:
                    nxt[key] = c
            else:
                key = (base_a, base_b + pool)
                if key not in nxt or c < nxt[key]:
                    nxt[key] = c
        states = nxt
        if sa:
            last_a = f
        if sb:
            last_b = f
    if not states:
        return INF
    return min(states.values())


def brute(n, A, B, w):
    best = INF
    for route_a in routes(n):
        for route_b in routes(n):
            c = route_flow(n, A, B, w, route_a, route_b)
            if c < best:
                best = c
    return best


def solve_case(n, A, B, w):
    if n <= 4 and sum(w) <= 9:
        return brute(n, A, B, w)
    return reference_dp(n, A, B, w)


def parse_cases(text):
    tokens = [int(value) for value in text.split()]
    cursor = 0
    case_count = tokens[cursor]
    cursor += 1
    cases = []
    for _ in range(case_count):
        n = tokens[cursor]
        cursor += 1
        values_a = tokens[cursor:cursor + n + 1]
        cursor += n + 1
        values_b = tokens[cursor:cursor + n + 1]
        cursor += n + 1
        people = tokens[cursor:cursor + n]
        cursor += n
        cases.append((n, values_a, values_b, people))
    return cases


def oracle(text):
    answers = []
    for n, A, B, w in parse_cases(text):
        answers.append(str(solve_case(n, A, B, w)))
    return "\n".join(answers) + "\n"


def block(cases):
    parts = [str(len(cases))]
    for n, A, B, w in cases:
        parts.append(str(n))
        parts.append(" ".join(map(str, A)))
        parts.append(" ".join(map(str, B)))
        parts.append(" ".join(map(str, w)))
    return "\n".join(parts) + "\n"


SAMPLE = """2
2
0 1 3
0 1 5
2 1
4
1 3 5 7 9
2 4 6 8 10
1 2 3 4
"""
SAMPLE_OUT = """1
16
"""

assert oracle(SAMPLE) == SAMPLE_OUT
assert solve_case(1, [1, 4], [2, 8], [3]) == 6
assert solve_case(1, [0, 0], [0, 0], [1]) == 1
assert solve_case(2, [1, 7, 0], [6, 6, 0], [3, 2]) == 4
assert solve_case(2, [0, 5, 3], [0, 5, 3], [1, 1]) == 8

check_rng = random.Random(918273)
for _ in range(150):
    check_n = check_rng.randint(1, 4)
    check_a = [check_rng.randint(0, 9) for _ in range(check_n + 1)]
    check_b = [check_rng.randint(0, 9) for _ in range(check_n + 1)]
    check_w = [check_rng.randint(1, 3) for _ in range(check_n)]
    assert brute(check_n, check_a, check_b, check_w) == reference_dp(check_n, check_a, check_b, check_w)

suite = Suite("PARTYTIM", oracle, ROOT)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    block([(1, [0, 0], [0, 0], [1])]),
    block([(1, [0, 1], [1, 0], [1])]),
    block([(1, [0, 1000], [1000, 0], [1])]),
    block([(1, [1000, 1000], [1000, 1000], [1])]),
    block([(2, [0, 0, 0], [0, 0, 0], [1, 1])]),
    block([(2, [1000, 0, 1000], [0, 1000, 0], [1, 1])]),
    block([(3, [0, 1, 2, 3], [3, 2, 1, 0], [1, 1, 1])]),
])

suite.add_many("03_boundary", [
    block([(30, [0] * 31, [0] * 31, [1] * 30)]),
    block([(30, [1000] * 31, [1000] * 31, [1] * 30)]),
    block([(1, [0, 1000], [1000, 0], [1000])]),
    block([(30, [0] * 31, [1000] * 31, [971] + [1] * 29)]),
    block([(30, [1000, 0] * 15 + [1000], [0, 1000] * 15 + [0], [1] * 30)]),
    block([(2, [1000, 0, 1000], [0, 1000, 0], [999, 1])]),
    block([(30, [1000] * 31, [1000] * 31, [971] + [1] * 29)]),
])

suite.add_many("04_structured", [
    block([(8, list(range(9)), list(range(8, -1, -1)), [1] * 8)]),
    block([(8, [5] * 9, [5] * 9, [1] * 8)]),
    block([(6, [0, 1, 0, 1, 0, 1, 0], [1, 0, 1, 0, 1, 0, 1], [1, 2, 1, 2, 1, 2])]),
    block([(5, [1000, 0, 1000, 0, 1000, 0], [0, 1000, 0, 1000, 0, 1000], [3, 1, 4, 1, 5])]),
    block([(10, [4, 4, 7, 7, 4, 4, 7, 7, 4, 4, 7], [7, 7, 4, 4, 7, 7, 4, 4, 7, 7, 4], [1] * 10)]),
    block([(3, [0, 1000, 0, 1000], [1000, 0, 1000, 0], [10, 1, 10])]),
    block([(7, [1000, 1000, 0, 0, 1000, 1000, 0, 0], [0, 0, 1000, 1000, 0, 0, 1000, 1000], [1, 1, 1, 100, 1, 1, 1])]),
])

adversarial_rng = random.Random(555)
adversarial_max = []
for _ in range(10):
    adv_n = 30
    adv_a = [adversarial_rng.randint(0, 1000) for _ in range(adv_n + 1)]
    adv_b = [adversarial_rng.randint(0, 1000) for _ in range(adv_n + 1)]
    adv_w = [1] * adv_n
    for _ in range(1000 - adv_n):
        adv_w[adversarial_rng.randrange(adv_n)] += 1
    adversarial_max.append((adv_n, adv_a, adv_b, adv_w))

suite.add_many("05_adversarial", [
    block([(2, [1, 7, 0], [6, 6, 0], [3, 2])]),
    block([(2, [3, 7, 4], [0, 6, 1], [1, 3])]),
    block([(3, [1, 5, 6, 3], [4, 4, 7, 6], [3, 1, 2])]),
    block([(4, [0, 4, 2, 3, 0], [4, 1, 1, 4, 4], [3, 1, 2, 3])]),
    block([(30, [0, 1000] * 15 + [0], [0, 1000] * 15 + [0], [1] * 30)]),
    block([(30, [1000, 0] * 15 + [1000], [1000, 0] * 15 + [1000], [1] * 30)]),
    block([(30, [0, 999] * 15 + [0], [999, 0] * 15 + [999], [1] * 30)]),
    ("maxload", block(adversarial_max), 0),
])

random_blocks = []
for seed in range(16):
    rng = random.Random(20260000 + seed * 7919)
    for part in range(3):
        cases = []
        for _ in range(10):
            n = rng.randint(1, 8)
            A = [rng.randint(0, 1000) for _ in range(n + 1)]
            B = [rng.randint(0, 1000) for _ in range(n + 1)]
            w = [1] * n
            for _ in range(rng.randint(0, 12)):
                w[rng.randrange(n)] += rng.randint(1, 4)
            cases.append((n, A, B, w))
        random_blocks.append((f"s{seed:02d}{part}", block(cases), seed))
suite.add_many("06_random", random_blocks)

exhaustive_blocks = []
exhaustive_cases = []
for a_low in range(2):
    for a_high in range(2):
        for b_low in range(2):
            for b_high in range(2):
                for people in (1, 2):
                    exhaustive_cases.append((1, [a_low, a_high], [b_low, b_high], [people]))
for index in range(0, len(exhaustive_cases), 8):
    exhaustive_blocks.append((f"n1_{index // 8:02d}", block(exhaustive_cases[index:index + 8]), 0))
two_floor_cases = []
for a_mask in range(8):
    for b_mask in range(8):
        A = [(a_mask >> i) & 1 for i in range(3)]
        B = [(b_mask >> i) & 1 for i in range(3)]
        two_floor_cases.append((2, A, B, [1, 1]))
for index in range(0, len(two_floor_cases), 10):
    exhaustive_blocks.append((f"n2_{index // 10:02d}", block(two_floor_cases[index:index + 10]), 0))
suite.add_many("07_exhaustive", exhaustive_blocks)

max_input_cases = []
for _ in range(10):
    max_input_cases.append((30, [1000] * 31, [1000] * 31, [100] * 7 + [80] + [10] * 22))
suite.add("08_max_input", "ten", block(max_input_cases))

max_output_cases = []
for _ in range(10):
    max_output_cases.append((30, [0, 1000] * 15 + [0], [1000, 0] * 15 + [1000], [100] * 5 + [20] * 25))
suite.add("09_max_output", "ten", block(max_output_cases))

suite.add_many("10_format", [
    "1\n1\n0 1\n0 1\n1\n",
    "1\r\n1\r\n0 1\r\n0 1\r\n1\r\n",
    "\n\n1\n\n1\n0 1\n0 1\n1\n\n",
    " 1\n1\n 0  1 \n0 1\n1\n",
    "2\n1\n0 1\n0 1\n1\n1\n1000 0\n0 1000\n2\n",
    "1\n1\n0\t1\n0 1\n1\n",
    "3\n1\n0 1\n0 1\n1\n2\n1 0 1\n0 1 0\n1 1\n1\n1000 1000\n1000 1000\n1\n",
    "  2  \n\n1\n0   1\n0  1\n  1\n\n1\n1000\t1000\n1000 1000\n1\n",
])

state_base = (3, [7, 1, 9, 4], [2, 8, 3, 6], [2, 3, 1])
suite.add_many("11_state", [
    block([state_base] * 10),
    block([(1, [5, 5], [5, 5], [1]), (2, [0, 1, 2], [2, 1, 0], [1, 1])] * 5),
    block([(30, [0] * 31, [0] * 31, [1] * 30), (1, [0, 0], [0, 0], [1])] * 5),
])

suite.add_many("12_numeric", [
    block([(1, [1000, 0], [0, 1000], [1000])]),
    block([(30, [1000] * 31, [0] * 31, [971] + [1] * 29)]),
    block([(30, [0] * 31, [1000] * 31, [969] + [3] + [1] * 28)]),
    block([(2, [999, 1000, 0], [0, 1000, 999], [999, 1])]),
    block([(30, [0, 1000] * 15 + [0], [1000, 0] * 15 + [1000], [500] + [17] * 29)]),
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
