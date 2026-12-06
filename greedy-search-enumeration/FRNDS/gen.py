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

MODULUS = 1000000007
MAX_PEOPLE = 40
MAX_EDGES = 800


def group_sizes(people, edges):
    parent = list(range(people))

    def find(person):
        while parent[person] != person:
            parent[person] = parent[parent[person]]
            person = parent[person]
        return person

    for first, second in edges:
        first_root = find(first - 1)
        second_root = find(second - 1)
        if first_root != second_root:
            parent[first_root] = second_root
    sizes = {}
    for person in range(people):
        root = find(person)
        sizes[root] = sizes.get(root, 0) + 1
    return sorted(sizes.values())


def brute_good(people, edges):
    component = [0] * people
    parent = list(range(people))

    def find(person):
        while parent[person] != person:
            person = parent[person]
        return person

    for first, second in edges:
        first_root = find(first - 1)
        second_root = find(second - 1)
        if first_root != second_root:
            parent[first_root] = second_root
    for person in range(people):
        component[person] = find(person)
    good = 0
    for arrangement in itertools.permutations(range(people)):
        for index in range(people - 1):
            if component[arrangement[index]] == component[arrangement[index + 1]]:
                good += 1
                break
    return good % MODULUS


def fast_good(people, edges):
    sizes = group_sizes(people, edges)
    factorial = [1] * (people + 1)
    for index in range(1, people + 1):
        factorial[index] = factorial[index - 1] * index % MODULUS
    inverse_factorial = [1] * (people + 1)
    inverse_factorial[people] = pow(factorial[people], MODULUS - 2, MODULUS)
    for index in range(people, 0, -1):
        inverse_factorial[index - 1] = inverse_factorial[index] * index % MODULUS
    possibilities = [0] * (people + 1)
    possibilities[0] = 1
    for size in sizes:
        updated = [0] * (people + 1)
        for used in range(people + 1):
            if possibilities[used] == 0:
                continue
            for parts in range(1, size + 1):
                if used + parts > people:
                    break
                combinations = factorial[size - 1]
                combinations = combinations * inverse_factorial[parts - 1] % MODULUS
                combinations = combinations * inverse_factorial[size - parts] % MODULUS
                contribution = possibilities[used] * combinations % MODULUS
                contribution = contribution * inverse_factorial[parts] % MODULUS
                if (size - parts) % 2 == 1:
                    contribution = (MODULUS - contribution) % MODULUS
                updated[used + parts] = (updated[used + parts] + contribution) % MODULUS
        possibilities = updated
    separators = 0
    for used in range(1, people + 1):
        separators = (separators + possibilities[used] * factorial[used]) % MODULUS
    bad = separators
    for size in sizes:
        bad = bad * factorial[size] % MODULUS
    return (factorial[people] - bad + MODULUS) % MODULUS


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    cursor = 1
    answers = []
    for _ in range(case_count):
        people = int(tokens[cursor])
        edge_count = int(tokens[cursor + 1])
        cursor += 2
        edges = []
        for _ in range(edge_count):
            edges.append((int(tokens[cursor]), int(tokens[cursor + 1])))
            cursor += 2
        if people <= 8:
            answer = brute_good(people, edges)
        else:
            answer = fast_good(people, edges)
        answers.append(f"Case #{len(answers) + 1}: {answer}")
    return "\n".join(answers) + "\n"


def render(cases):
    parts = [str(len(cases))]
    for people, edges in cases:
        parts.append(f"{people} {len(edges)}")
        for first, second in edges:
            parts.append(f"{first} {second}")
    return "\n".join(parts) + "\n"


SAMPLE = """3
2 1
2 1
3 2
2 1
1 3
4 0
"""
SAMPLE_OUT = """Case #1: 2
Case #2: 6
Case #3: 0
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n2 0\n") == "Case #1: 0\n"
assert oracle("1\n3 2\n1 2\n2 3\n") == "Case #1: 6\n"
assert oracle("1\n4 1\n1 2\n") == "Case #1: 12\n"

check = random.Random(4242)
for _ in range(300):
    people = check.randint(1, 8)
    edges = []
    for _ in range(check.randint(0, people * (people - 1) // 2)):
        first = check.randint(1, people)
        second = check.randint(1, people)
        if first != second:
            edges.append((first, second))
    assert fast_good(people, edges) == brute_good(people, edges)
assert fast_good(40, [(first, second) for first in range(1, 41) for second in range(first + 1, 41)]) == 799434881
assert fast_good(40, []) == 0


def complete(people):
    return [(first, second) for first in range(1, people + 1) for second in range(first + 1, people + 1)]


def random_case(rng, max_people=7):
    people = rng.randint(1, max_people)
    edges = []
    for first in range(1, people + 1):
        for second in range(first + 1, people + 1):
            if rng.random() < 0.35:
                edges.append((first, second))
    return people, edges


def random_block(rng, count):
    return render([random_case(rng) for _ in range(count)])


def exhaustive_blocks():
    pairs = [(first, second) for first in range(1, 5) for second in range(first + 1, 5)]
    for mask in range(1 << len(pairs)):
        edges = [pairs[index] for index in range(len(pairs)) if (mask >> index) & 1]
        if mask % 16 == 0:
            group = []
        group.append((4, edges))
        if mask % 16 == 15 or mask == (1 << len(pairs)) - 1:
            yield f"g{mask // 16:02d}", render(group)


suite = Suite("FRNDS", oracle, ROOT, level=2,
              max_input_bytes=2500000, max_output_bytes=12000)

suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    render([(1, [])]),
    render([(2, [])]),
    render([(2, [(1, 2)])]),
    render([(3, [])]),
    render([(3, [(1, 2), (2, 3)])]),
    render([(4, [])]),
    render([(4, [(1, 2)])]),
])
suite.add_many("03_boundary", [
    render([(3, [(1, 2)])]),
    render([(40, [])]),
    render([(40, complete(40))]),
    render([(40, [(1, 2)])]),
    render([(39, complete(39)), (40, complete(40))]),
])
suite.add_many("04_structured", [
    render([(40, [(index, index + 1) for index in range(1, 40)])]),
    render([(40, [(1, index) for index in range(2, 41)])]),
    render([(40, complete(20) + [(first + 20, second + 20) for first, second in complete(20)])]),
    render([(40, [(index, index + 20) for index in range(1, 21)])]),
    render([(10, complete(10)), (20, complete(20)), (30, complete(30)), (40, complete(40))]),
    render([(40, [(index, 1) for index in range(2, 41)])]),
])
suite.add_many("05_adversarial", [
    render([(40, complete(40)[:-1])]),
    render([(40, [(1, 2), (1, 3)])]),
    render([(40, complete(40)[:300])]),
    render([(40, [(index // 2, index) for index in range(2, 41)])]),
    render([(40, [(index, index % 40 + 1) for index in range(1, 41)])]),
])
suite.random_cases(random_block, seeds=32, per_seed=20)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_cases", render([(40, complete(40) + complete(40)[:20]) for _ in range(600)]))
suite.add("09_max_output", "max_lines", render([(40, complete(40)) for _ in range(600)]))
suite.add_many("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    " 3 \n 2 1 \n 2 1 \n 3 2 \n 2 1 \n 1 3 \n 4 0 \n",
    "\n\n3\n2 1\n2 1\n\n3 2\n2 1\n1 3\n\n4 0\n\n",
])
suite.add_many("11_state", [
    render([(40, complete(40)), (3, [(1, 2)]), (40, complete(40)), (4, [])] * 20),
    render([(40, complete(40))] * 50),
    render([(2, []), (2, [(1, 2)]), (2, []), (2, [(1, 2)])] * 100),
])
suite.add_many("12_numeric", [
    render([(40, complete(40)[:700])]),
    render([(39, complete(39))]),
    render([(40, [(1, 2), (1, 3), (1, 4)])]),
    render([(40, [(index, 41 - index) for index in range(1, 21)])]),
    render([(40, complete(40)), (40, []), (40, [(1, 2)])]),
])
suite.add("13_long_run", "six_hundred", render([(40, complete(40)[:100]) for _ in range(600)]))
suite.add("14_extreme", "max_edges", render([(40, complete(40) + complete(40)[:20]) for _ in range(500)]))
suite.add("15_envelope", "no_newline", "1\n2 0", raw=True)
suite.add("15_envelope", "tabs", "1\n3\t2\n1\t2\n2\t3\n", raw=True)
suite.add("15_envelope", "crlf", "1\r\n2 1\r\n1 2\r\n", raw=True)
suite.add("15_envelope", "blank_lines", "\n1\n\n2 0\n\n", raw=True)
suite.add("17_memory", "complete_40", render([(40, complete(40)[:750])]))
suite.skip("16_recursion", "The union-find and group DP are iterative; the statement has no recursion to follow.")
suite.skip("18_precision", "All counts use integer modular arithmetic; the statement has no floating-point values.")
suite.skip("19_collision", "People are union-find indices in arrays, not keys in a hash container, so collisions cannot occur.")
suite.skip("20_heuristic_trap", "The block inclusion-exclusion counts every arrangement exactly; there is no heuristic choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
