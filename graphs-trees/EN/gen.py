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

MAX_INPUT_BYTES = 8 * 1024 * 1024
MAX_OUTPUT_BYTES = 20 * len("30011\n")
SUITE_BYTE_CAP = 128 * 1024 * 1024

SAMPLE_INPUT = (
    "2\n"
    "3 2\n"
    "1 3\n"
    "3 2\n"
    "4 4\n"
    "1 3\n"
    "3 4\n"
    "1 2\n"
    "2 4\n"
)


def reachable_from_one(n, edges):
    adjacency = [[] for _ in range(n + 1)]
    for from_planet, to_planet in edges:
        adjacency[from_planet].append(to_planet)
    seen = [False] * (n + 1)
    seen[1] = True
    stack = [1]
    while stack:
        planet = stack.pop()
        for next_planet in adjacency[planet]:
            if not seen[next_planet]:
                seen[next_planet] = True
                stack.append(next_planet)
    return seen


def answer_for(n, edges):
    forward = [[] for _ in range(n + 1)]
    predecessor = [[] for _ in range(n + 1)]
    for from_planet, to_planet in edges:
        forward[from_planet].append(to_planet)
        predecessor[to_planet].append(from_planet)
    reached = reachable_from_one(n, edges)
    if not reached[n]:
        return n
    post_order = []
    visited = [False] * (n + 1)
    visited[1] = True
    stack = [(1, 0)]
    while stack:
        planet, edge_index = stack[-1]
        if edge_index < len(forward[planet]):
            next_planet = forward[planet][edge_index]
            stack[-1] = (planet, edge_index + 1)
            if not visited[next_planet]:
                visited[next_planet] = True
                stack.append((next_planet, 0))
        else:
            post_order.append(planet)
            stack.pop()
    reverse_post_order = post_order[::-1]
    universe = {planet for planet in range(1, n + 1) if visited[planet]}
    dominators = [set() for _ in range(n + 1)]
    dominators[1] = {1}
    for planet in reverse_post_order[1:]:
        dominators[planet] = set(universe)
    changed = True
    while changed:
        changed = False
        for planet in reverse_post_order[1:]:
            intersection = None
            for previous in predecessor[planet]:
                if not visited[previous]:
                    continue
                if intersection is None:
                    intersection = set(dominators[previous])
                else:
                    intersection &= dominators[previous]
            if intersection is None:
                intersection = set()
            intersection.add(planet)
            if intersection != dominators[planet]:
                dominators[planet] = intersection
                changed = True
    for dominator in dominators[n]:
        if dominator != 1 and dominators[dominator] == {1, dominator}:
            return dominator
    return n


def brute_answer(n, edges):
    adjacency = [[] for _ in range(n + 1)]
    for from_planet, to_planet in edges:
        adjacency[from_planet].append(to_planet)
    paths = []

    def walk(planet, path):
        if planet == n:
            paths.append(path)
            return
        for next_planet in adjacency[planet]:
            if next_planet not in path:
                walk(next_planet, path + [next_planet])

    walk(1, [1])
    if not paths:
        return n
    common = set(paths[0][1:])
    for path in paths[1:]:
        common &= set(path[1:])
    if not common:
        return n
    first_path = paths[0]
    return min(common, key=lambda planet: first_path.index(planet))


def oracle(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor])
    cursor += 1
    answers = []
    for _ in range(case_count):
        planet_count = int(tokens[cursor])
        connection_count = int(tokens[cursor + 1])
        cursor += 2
        edges = []
        for _ in range(connection_count):
            edges.append((int(tokens[cursor]), int(tokens[cursor + 1])))
            cursor += 2
        answers.append(str(answer_for(planet_count, edges)))
    return "\n".join(answers) + "\n"


def case_text(n, edges):
    return f"{n} {len(edges)}\n" + "".join(f"{u} {v}\n" for u, v in edges)


def file_text(cases):
    return f"{len(cases)}\n" + "".join(case_text(n, edges) for n, edges in cases)


def format_answers(answers):
    return "\n".join(str(answer) for answer in answers) + "\n"


def chain_case(n):
    return n, [(planet, planet + 1) for planet in range(1, n)]


def expected_for(n, edges):
    if n <= 200:
        return answer_for(n, edges)
    if (1, n) in set(edges):
        return n
    if [to_planet for from_planet, to_planet in edges if from_planet == 1] == [2]:
        return 2
    if edges == [(planet, planet + 1) for planet in range(1, n)]:
        return 2
    raise ValueError(f"no expected answer rule for n={n}")


def answer_n_case(n, m, rng, shape):
    edge_set = {(1, n)}
    if shape == "chain":
        for planet in range(1, n):
            edge_set.add((planet, planet + 1))
    elif shape == "star":
        for planet in range(2, n):
            edge_set.add((1, planet))
            edge_set.add((planet, n))
    elif shape == "layered":
        width = 100
        for start in range(2, n, width):
            for planet in range(start, min(start + width, n)):
                edge_set.add((start - 1, planet))
                edge_set.add((planet, n))
    while len(edge_set) < m:
        u = rng.randint(1, n)
        v = rng.randint(1, n)
        if u != v:
            edge_set.add((u, v))
    ordered = [(1, n)] + [edge for edge in edge_set if edge != (1, n)]
    return n, ordered[:m]


def byte_max_case(n, m, rng):
    edge_set = {(1, n)}
    low = max(2, n - 20011)
    while len(edge_set) < m:
        u = rng.randint(low, n)
        v = rng.randint(low, n)
        if u != v:
            edge_set.add((u, v))
    ordered = [(1, n)] + [edge for edge in edge_set if edge != (1, n)]
    return n, ordered[:m]


def random_case(rng, n, m):
    edge_set = set()
    order = list(range(2, n))
    rng.shuffle(order)
    previous = 1
    for planet in order + [n]:
        edge_set.add((previous, planet))
        previous = planet
    while len(edge_set) < m:
        u = rng.randint(1, n)
        v = rng.randint(1, n)
        if u != v:
            edge_set.add((u, v))
    return n, list(edge_set)


def has_path(n, edges):
    return reachable_from_one(n, edges)[n]


def chunks(items, size):
    for start in range(0, len(items), size):
        yield items[start:start + size]


def add_file(cls, cases, label="", seed=""):
    expected = [expected_for(n, edges) for n, edges in cases]
    suite.add(cls, label, file_text(cases), seed=seed, expected=format_answers(expected))


def add_raw(cls, label, text):
    suite.add(cls, label, text, raw=True)


assert oracle(SAMPLE_INPUT) == "3\n4\n"
assert answer_for(3, [(1, 3), (3, 2)]) == 3
assert answer_for(4, [(1, 3), (3, 4), (1, 2), (2, 4)]) == 4
assert answer_for(4, [(1, 2), (2, 4), (1, 3), (3, 4)]) == 4
for _ in range(300):
    _rng = random.Random(9000 + _)
    _n = _rng.randint(2, 6)
    _m = _rng.randint(1, _n * (_n - 1))
    _case = random_case(_rng, _n, _m)
    assert answer_for(*_case) == brute_answer(*_case), _case

suite = Suite("EN", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES,
              max_total_bytes=SUITE_BYTE_CAP)

rng = random.Random(20261210)

suite.sample(SAMPLE_INPUT)

add_file("02_tiny", [
    (2, [(1, 2)]),
    (3, [(1, 2), (2, 3)]),
    (3, [(1, 3), (3, 2)]),
    (4, [(1, 3), (3, 4), (1, 2), (2, 4)]),
    (5, [(1, 2), (2, 3), (3, 4), (4, 5), (1, 5)]),
])

complete_three = [(u, v) for u in range(1, 4) for v in range(1, 4) if u != v]
add_file("03_boundary", [
    (2, [(1, 2)]),
    (3, complete_three),
    chain_case(30011),
    (30011, [(1, 30011)]),
    (30011, [(1, 30011), (30011, 1)]),
])

add_file("04_structured", [
    chain_case(60),
    (60, [(1, 60)] + [(planet, 60) for planet in range(2, 60)]),
    (60, [(1, planet) for planet in range(2, 61)] + [(planet, 60) for planet in range(2, 60)]),
    (50, [(1, 2)] + [(2, planet) for planet in range(3, 51)] + [(planet, 50) for planet in range(3, 50)]),
    (40, [(1, 40)] + [(planet, planet + 1) for planet in range(1, 40)]),
])

add_file("05_adversarial", [
    chain_case(30011),
    answer_n_case(30011, 100011, rng, "star"),
    answer_n_case(30011, 100011, rng, "chain"),
    (120, [(u, v) for u in range(1, 121) for v in range(1, 121) if u != v]),
    (100, [(1, 100)] + [(planet, 100) for planet in range(2, 100)] + [(1, planet) for planet in range(2, 100)]),
    (100, [(1, 2)] + [(planet, planet + 1) for planet in range(2, 100)] + [(planet, 100) for planet in range(2, 100)]),
])

for seed in range(32):
    seed_rng = random.Random(20260000 + seed * 7919)
    for file_index in range(10):
        cases = []
        for item_index in range(20):
            if item_index % 5 == 0:
                n = seed_rng.randint(2, 8)
            else:
                n = seed_rng.randint(2, 60)
            m = seed_rng.randint(n - 1, min(n * (n - 1), 3 * n))
            cases.append(random_case(seed_rng, n, m))
        add_file("06_random", cases, label=f"s{seed:02d}_{file_index:02d}", seed=seed)

exhaustive_cases = []
for n in range(2, 5):
    possible = [(u, v) for u in range(1, n + 1) for v in range(1, n + 1) if u != v]
    for mask in range(1 << len(possible)):
        edges = [possible[index] for index in range(len(possible)) if mask >> index & 1]
        if has_path(n, edges):
            exhaustive_cases.append((n, edges))
for chunk_index, chunk in enumerate(chunks(exhaustive_cases, 20)):
    add_file("07_exhaustive", chunk, label=f"c{chunk_index:03d}")

add_file("08_max_input", [answer_n_case(30011, 35000, rng, "random") for _ in range(20)])

add_file("09_max_output", [(30011, [(1, 30011)]) for _ in range(20)])

format_base = "2\n3 2\n1 3\n3 2\n4 4\n1 3\n3 4\n1 2\n2 4\n"
add_raw("10_format", "spare_spaces", " 2 \n 3  2 \n 1  3 \n 3  2 \n 4  4 \n 1  3 \n 3  4 \n 1  2 \n 2  4 \n")
add_raw("10_format", "blank_lines", "\n2\n\n3 2\n1 3\n\n3 2\n\n4 4\n1 3\n3 4\n1 2\n2 4\n\n")
add_raw("10_format", "tabs", format_base.replace(" ", "\t"))
add_raw("10_format", "crlf", format_base.replace("\n", "\r\n"))
add_raw("10_format", "leading_zeros", "0002\n0003 0002\n0001 0003\n0003 0002\n0004 0004\n0001 0003\n0003 0004\n0001 0002\n0002 0004\n")
add_raw("10_format", "no_trailing_newline", format_base[:-1])

state_big = answer_n_case(30011, 15000, rng, "star")
state_big_two = answer_n_case(30011, 15000, rng, "layered")
state_small = (4, [(1, 3), (3, 4), (1, 2), (2, 4)])
state_small_two = (5, [(1, 2), (2, 3), (3, 4), (4, 5), (1, 5)])
add_file("11_state", [state_big, state_small, state_big_two, state_small_two] * 5)

add_file("12_numeric", [
    (30011, [(1, 30011)]),
    (30011, [(1, 30011), (30011, 1)]),
    (2, [(1, 2)]),
    (300, [(u, v) for u in range(1, 301) for v in range(1, 301) if u != v]),
] + [(30011, [(1, 30011)]) for _ in range(16)])

add_file("13_long_run", [answer_n_case(30011, 35000, rng, "chain") for _ in range(20)])
add_file("14_extreme", [answer_n_case(30011, 40000, rng, "star") for _ in range(20)])

add_raw("15_envelope", "no_trailing_newline", "1\n3 2\n1 3\n3 2")
add_raw("15_envelope", "tabs", "1\n3\t2\n1\t3\n3\t2\n")
add_raw("15_envelope", "leading_zeros", "1\n00003 00002\n00001 00003\n00003 00002\n")
add_raw("15_envelope", "crlf", "1\r\n3 2\r\n1 3\r\n3 2\r\n")
add_raw("15_envelope", "trailing_spaces", "1\n3 2   \n1 3   \n3 2   \n")
add_raw("15_envelope", "blank_separators", "1\n\n3 2\n\n1 3\n\n3 2\n")
add_raw("15_envelope", "huge_token", "1\n" + "0" * 1000 + "3 2\n1 3\n3 2\n")

add_file("16_recursion", [
    chain_case(30011),
    (30011, [(planet, planet + 1) for planet in range(1, 20001)] + [(20001, planet) for planet in range(20002, 30011)] + [(planet, 30011) for planet in range(20002, 30011)]),
])

add_file("17_memory", [byte_max_case(30011, 100011, rng)])

suite.skip("18_precision", "Every value is an integer planet index and the answer is exact; the statement has no floating-point arithmetic.")
suite.skip("19_collision", "The solution uses arrays indexed by vertex number and no hash container, so key collisions cannot occur.")

add_file("20_heuristic_trap", [
    (6, [(1, 2), (2, 3), (3, 6), (1, 4), (4, 3), (4, 5), (5, 6)]),
    (7, [(1, 2), (2, 3), (3, 7), (1, 4), (4, 5), (5, 7), (4, 3), (2, 6), (6, 7)]),
    (8, [(1, 2), (2, 8), (1, 3), (3, 4), (4, 8), (3, 5), (5, 6), (6, 8), (5, 7), (7, 8)]),
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
