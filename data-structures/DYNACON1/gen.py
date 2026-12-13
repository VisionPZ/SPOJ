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
    "5 11\n"
    "conn 1 5\n"
    "add 1 2\n"
    "add 1 3\n"
    "add 3 4\n"
    "add 5 4\n"
    "conn 1 5\n"
    "rem 4 5\n"
    "conn 1 5\n"
    "rem 3 4\n"
    "add 3 5\n"
    "conn 1 5\n"
)


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position < len(tokens):
        n = int(tokens[position])
        m = int(tokens[position + 1])
        position += 2
        adjacency = [set() for _ in range(n + 1)]
        component = list(range(n + 1))
        members = {vertex: [vertex] for vertex in range(1, n + 1)}
        fresh = n + 1
        for _ in range(m):
            operation = tokens[position]
            a = int(tokens[position + 1])
            b = int(tokens[position + 2])
            position += 3
            if operation == "add":
                adjacency[a].add(b)
                adjacency[b].add(a)
                first = component[a]
                second = component[b]
                if first != second:
                    if len(members[first]) < len(members[second]):
                        first, second = second, first
                    for vertex in members[second]:
                        component[vertex] = first
                    members[first].extend(members[second])
                    del members[second]
            elif operation == "rem":
                adjacency[a].discard(b)
                adjacency[b].discard(a)
                seen = {a}
                pending = [a]
                while pending:
                    vertex = pending.pop()
                    for neighbour in adjacency[vertex]:
                        if neighbour not in seen:
                            seen.add(neighbour)
                            pending.append(neighbour)
                old = component[a]
                for vertex in seen:
                    component[vertex] = fresh
                members[fresh] = list(seen)
                rest = [vertex for vertex in members[old] if vertex not in seen]
                if rest:
                    members[old] = rest
                else:
                    del members[old]
                fresh += 1
            else:
                lines.append("YES" if component[a] == component[b] else "NO")
    return "\n".join(lines) + "\n" if lines else ""


def brute(text):
    tokens = text.split()
    position = 0
    lines = []
    while position < len(tokens):
        n = int(tokens[position])
        m = int(tokens[position + 1])
        position += 2
        adjacency = [set() for _ in range(n + 1)]
        for _ in range(m):
            operation = tokens[position]
            a = int(tokens[position + 1])
            b = int(tokens[position + 2])
            position += 3
            if operation == "add":
                adjacency[a].add(b)
                adjacency[b].add(a)
            elif operation == "rem":
                adjacency[a].discard(b)
                adjacency[b].discard(a)
            else:
                seen = {a}
                pending = [a]
                while pending:
                    vertex = pending.pop()
                    for neighbour in adjacency[vertex]:
                        if neighbour not in seen:
                            seen.add(neighbour)
                            pending.append(neighbour)
                lines.append("YES" if b in seen else "NO")
    return "\n".join(lines) + "\n" if lines else ""


assert oracle(SAMPLE) == "NO\nYES\nNO\nYES\n"
assert brute(SAMPLE) == oracle(SAMPLE)


def document(n, lines):
    return f"{n} {len(lines)}\n" + "".join(line + "\n" for line in lines)


def random_document(rng, n, m):
    adjacency = [set() for _ in range(n + 1)]
    edges = []

    def reachable(a, b):
        seen = {a}
        pending = [a]
        while pending:
            vertex = pending.pop()
            if vertex == b:
                return True
            for neighbour in adjacency[vertex]:
                if neighbour not in seen:
                    seen.add(neighbour)
                    pending.append(neighbour)
        return False

    lines = []
    for _ in range(m):
        roll = rng.random()
        if roll < 0.35 and edges:
            index = rng.randrange(len(edges))
            a, b = edges[index]
            edges[index] = edges[-1]
            edges.pop()
            adjacency[a].discard(b)
            adjacency[b].discard(a)
            lines.append(f"rem {a} {b}")
        elif roll < 0.70:
            a = rng.randint(1, n)
            b = rng.randint(1, n)
            while b == a:
                b = rng.randint(1, n)
            lines.append(f"conn {a} {b}")
        else:
            added = False
            for _ in range(20):
                a = rng.randint(1, n)
                b = rng.randint(1, n)
                if a != b and not reachable(a, b):
                    adjacency[a].add(b)
                    adjacency[b].add(a)
                    edges.append((a, b))
                    lines.append(f"add {a} {b}")
                    added = True
                    break
            if not added:
                a = rng.randint(1, n)
                b = rng.randint(1, n)
                while b == a:
                    b = rng.randint(1, n)
                lines.append(f"conn {a} {b}")
    return document(n, lines)


for trial in range(200):
    checker = random.Random(9100 + trial)
    text = random_document(checker, checker.randint(2, 8), checker.randint(1, 40))
    assert oracle(text) == brute(text), text


generator = random.Random(20261213)

max_input_lines = []
for index in range(99999):
    if index % 2:
        max_input_lines.append("conn 100000 99999")
    else:
        max_input_lines.append("conn 99999 100000")
max_input_lines.append("conn 100000 99999")
MAX_INPUT = document(100000, max_input_lines)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
assert len(MAX_INPUT.encode("ascii")) == 1800014

MAX_OUTPUT = document(2, ["add 1 2"] + ["conn 1 2"] * 99999)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_OUTPUT_EXPECTED.encode("ascii")) == 399996

suite = Suite("DYNACON1", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document(2, ["conn 1 2"]),
    document(2, ["add 1 2"]),
    document(2, ["add 1 2", "conn 1 2"]),
    document(2, ["add 1 2", "rem 1 2", "conn 1 2"]),
    document(2, ["add 1 2", "conn 1 2", "rem 1 2", "conn 2 1"]),
])

suite.add_many("03_boundary", [
    document(100000, ["conn 1 100000"]),
    document(100000, ["add 1 100000", "conn 100000 1"]),
    document(100000, ["add 100000 1", "rem 1 100000", "conn 1 100000"]),
    document(100000, ["conn 100000 99999", "conn 99999 100000"]),
    document(2, ["conn 1 2", "add 1 2", "conn 2 1"]),
])

path_lines = [f"add {i} {i + 1}" for i in range(1, 1000)]
star_lines = [f"add 1 {i}" for i in range(2, 1001)]
suite.add_many("04_structured", [
    document(1000, path_lines + ["conn 1 1000"]),
    document(1000, star_lines + ["conn 2 1000"]),
    document(1000, [f"add {i + 1} {i}" for i in range(999, 0, -1)] + ["conn 1 1000"]),
    document(1000, ["add 1 2", "conn 1 2", "conn 1 2", "conn 1 2", "rem 1 2", "conn 1 2"]),
    document(1000, ["add 1 2", "rem 1 2", "add 1 2", "rem 1 2", "add 1 2", "conn 1 2", "rem 1 2", "conn 1 2"]),
])

adversarial = []
lines = path_lines + ["rem 500 501", "conn 1 1000", "add 500 501", "conn 1 1000", "conn 1 500", "conn 500 1000"]
adversarial.append(document(1000, lines))
lines = []
for _ in range(400):
    lines += ["add 1 2", "conn 1 2", "rem 1 2", "conn 1 2"]
adversarial.append(document(2, lines))
lines = [f"add {i} {i + 1}" for i in range(1, 500)] + [f"conn 1 {i}" for i in range(500, 1, -1)]
adversarial.append(document(500, lines))
lines = [f"add {i} {i + 1}" for i in range(1, 500)]
lines += [f"add {i} {500 + i}" for i in range(1, 500)]
lines += [f"conn {500 + i} {i}" for i in range(1, 500)]
adversarial.append(document(1000, lines))
lines = ["add 1 2", "add 2 3", "conn 1 3", "rem 1 2", "conn 1 3", "rem 2 3",
         "conn 1 3", "add 1 3", "conn 1 3", "rem 1 3", "conn 1 3"]
adversarial.append(document(3, lines))
suite.add_many("05_adversarial", adversarial)

suite.random_cases(lambda rng, count: random_document(rng, rng.randint(2, 60), rng.randint(1, 300)),
                   seeds=32, per_seed=20)


def exhaustive_blocks():
    sequences = [("", 0)]
    for _ in range(4):
        following = []
        for text, edge in sequences:
            for operation in ("conn 1 2", "add 1 2", "rem 1 2"):
                if operation.startswith("add") and edge:
                    continue
                if operation.startswith("rem") and not edge:
                    continue
                next_edge = edge
                if operation.startswith("add"):
                    next_edge = 1
                elif operation.startswith("rem"):
                    next_edge = 0
                following.append((text + operation + "\n", next_edge))
        sequences = following
    for index, (text, _) in enumerate(sequences):
        yield f"g{index:03d}", "2 4\n" + text


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "max_size", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_connected", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

suite.add_many("10_format", [
    ("spaces", " 5   11 \nconn 1 5\nadd 1 2\nadd 1 3\nadd 3 4\nadd 5 4\nconn 1 5\nrem 4 5\nconn 1 5\nrem 3 4\nadd 3 5\nconn 1 5\n", ""),
    ("crlf", SAMPLE.replace("\n", "\r\n"), ""),
    ("tabs", SAMPLE.replace(" ", "\t"), ""),
])

suite.add_many("11_state", [
    document(2, ["add 1 2", "conn 1 2", "rem 1 2", "conn 1 2"] * 2),
    document(3, ["add 1 2", "add 2 3", "conn 1 3", "rem 1 2", "conn 1 3", "rem 2 3", "conn 1 3",
                 "add 1 2", "add 2 3", "conn 1 3", "rem 1 2", "conn 1 3"]),
])

suite.add("12_numeric", "largest_values", document(100000, [
    "add 100000 1", "conn 1 100000", "rem 100000 1", "conn 99999 100000",
    "add 1 99999", "conn 1 99999",
]))

lines = []
for _ in range(49999):
    lines += ["add 1 2", "rem 1 2"]
lines += ["add 1 2", "conn 1 2"]
suite.add("13_long_run", "long_case", document(2, lines))

lines = [f"add {i} {i + 1}" for i in range(1, 50001)]
for _ in range(49999):
    a = generator.randint(1, 50001)
    b = generator.randint(1, 50001)
    while b == a:
        b = generator.randint(1, 50001)
    lines.append(f"conn {a} {b}")
lines.append("rem 25000 25001")
suite.add("14_extreme", "combined_maxima", document(100000, lines))

suite.add("15_envelope", "no_final_newline", "2 2\nadd 1 2\nconn 1 2", raw=True)
suite.add("15_envelope", "tabs", "2\t3\nadd\t1\t2\nconn\t1\t2\nrem\t1\t2\n")
suite.add("15_envelope", "crlf", "2 2\r\nadd 1 2\r\nconn 1 2\r\n")
suite.add("15_envelope", "trailing_spaces", "2 1 \nconn 1 2   \n")
suite.add("15_envelope", "leading_zeros", "0002 0001\nconn 0001 0002\n")

suite.add("16_recursion", "deep_path", document(100000,
    [f"add {i} {i + 1}" for i in range(1, 100000)] + ["conn 1 100000"]))

lines = [f"add {i} {i + 1}" for i in range(1, 50001)]
for index in range(50000):
    a = index % 50001 + 1
    b = (index * 7 + 1) % 50001 + 1
    if a == b:
        b = b % 50001 + 1
    lines.append(f"conn {a} {b}")
suite.add("17_memory", "largest_forest", document(100000, lines))

suite.skip("18_precision", "there is no arithmetic beyond vertex indices, which fit exactly in 32-bit integers")
suite.skip("19_collision", "the solution keeps vertices in plain arrays and never hashes anything")
suite.skip("20_heuristic_trap", "connectivity in a forest has an exact answer, so no heuristic choice exists")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
