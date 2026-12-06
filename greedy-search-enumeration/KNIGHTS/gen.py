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


def brute(n, hates):
    friends = [[j for j in range(n)
                if j != i and (min(i, j), max(i, j)) not in hates]
               for i in range(n)]
    can = [False] * n
    for start in range(n):
        stack = [(start, [start], 1 << start)]
        while stack:
            vertex, path, mask = stack.pop()
            for neighbor in friends[vertex]:
                if neighbor == start and len(path) % 2 == 1 and len(path) >= 3:
                    for member in path:
                        can[member] = True
                elif not (mask >> neighbor) & 1:
                    stack.append((neighbor, path + [neighbor], mask | (1 << neighbor)))
    return n - sum(can)


def tarjan_oracle(n, hates):
    friends = [[] for _ in range(n)]
    for first in range(n):
        for second in range(first + 1, n):
            if (first, second) not in hates:
                friends[first].append(second)
                friends[second].append(first)
    discovery = [-1] * n
    low = [0] * n
    color = [-1] * n
    can_sit = [False] * n
    edge_stack = []
    timer = 0
    component_mark = [0] * n
    component_id = 0

    def examine(vertices):
        nonlocal component_id
        component_id += 1
        for vertex in vertices:
            component_mark[vertex] = component_id
        queue = [vertices[0]]
        color[vertices[0]] = 0
        head = 0
        odd = False
        while head < len(queue) and not odd:
            current = queue[head]
            head += 1
            for neighbor in friends[current]:
                if component_mark[neighbor] != component_id:
                    continue
                if color[neighbor] == -1:
                    color[neighbor] = 1 - color[current]
                    queue.append(neighbor)
                elif color[neighbor] == color[current]:
                    odd = True
                    break
        if odd:
            for vertex in vertices:
                can_sit[vertex] = True
        for vertex in vertices:
            color[vertex] = -1

    sys.setrecursionlimit(10000)

    def visit(start):
        nonlocal timer
        discovery[start] = timer
        low[start] = timer
        timer += 1
        for neighbor in friends[start]:
            if discovery[neighbor] == -1:
                edge_stack.append((start, neighbor))
                visit(neighbor)
                low[start] = min(low[start], low[neighbor])
                if low[neighbor] >= discovery[start]:
                    vertices = []
                    while True:
                        first, second = edge_stack.pop()
                        if first not in vertices:
                            vertices.append(first)
                        if second not in vertices:
                            vertices.append(second)
                        if first == start and second == neighbor:
                            break
                    examine(vertices)
            elif neighbor != start and discovery[neighbor] < discovery[start]:
                edge_stack.append((start, neighbor))
                low[start] = min(low[start], discovery[neighbor])

    for vertex in range(n):
        if discovery[vertex] == -1:
            visit(vertex)
            edge_stack.clear()
    return n - sum(can_sit)


def oracle(text):
    tokens = [int(value) for value in text.split()]
    cursor = 0
    answers = []
    while True:
        n = tokens[cursor]
        m = tokens[cursor + 1]
        cursor += 2
        if n == 0 and m == 0:
            break
        hates = set()
        for _ in range(m):
            first = tokens[cursor] - 1
            second = tokens[cursor + 1] - 1
            cursor += 2
            hates.add((min(first, second), max(first, second)))
        answers.append(str(tarjan_oracle(n, hates)))
    return "\n".join(answers) + ("\n" if answers else "")


SAMPLE = """5 5
1 4
1 5
2 5
3 4
4 5
0 0
"""
SAMPLE_OUT = "2\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert brute(5, {(0, 3), (0, 4), (1, 4), (2, 3), (3, 4)}) == 2
assert oracle("2 1\n1 2\n0 0\n") == "2\n"
assert oracle("3 1\n1 2\n0 0\n") == "3\n"
assert oracle("4 1\n1 2\n0 0\n") == "0\n"
assert oracle("3 0\n0 0\n") == "0\n"
check_rng = random.Random(111)
for _ in range(150):
    size = check_rng.randint(1, 8)
    all_pairs = [(first, second) for first in range(size)
                 for second in range(first + 1, size)]
    chosen = {pair for pair in all_pairs if check_rng.random() < 0.5}
    assert oracle(f"{size} {len(chosen)}\n" +
                  "".join(f"{first + 1} {second + 1}\n" for first, second in chosen) +
                  "0 0\n") == f"{brute(size, chosen)}\n"


def complete_hate(size):
    pairs = [(first, second) for first in range(1, size + 1)
             for second in range(first + 1, size + 1)]
    return pairs


def cycle_hate(size):
    hated = set()
    for first in range(size):
        for second in range(first + 1, size):
            if not (second == first + 1 or (first == 0 and second == size - 1)):
                hated.add((first + 1, second + 1))
    return sorted(hated)


def render(cases):
    lines = []
    for size, pairs in cases:
        lines.append(f"{size} {len(pairs)}")
        lines.extend(f"{first} {second}" for first, second in pairs)
    lines.append("0 0")
    return "\n".join(lines) + "\n"


def add_named(cls, items):
    for item in items:
        if len(item) == 2:
            suite.add(cls, item[0], item[1])
        else:
            suite.add(cls, item[0], item[1], expected=item[2])


suite = Suite("KNIGHTS", oracle, ROOT, level=2,
              max_input_bytes=1, max_output_bytes=1,
              max_total_bytes=112 * 1024 * 1024)
suite.sample(SAMPLE)

add_named("02_tiny", [
    ("two_cases", render([(1, []), (2, [(1, 2)])])),
    ("three_cases", render([(3, [(1, 2)]), (4, [(1, 2)]), (5, [(1, 2)])])),
    ("triangle_pair", render([(6, []), (7, [(1, 2)])])),
])

add_named("03_boundary", [
    ("max_single", render([(997, [(1, 2)])]), "0\n"),
    ("max_complete", render([(998, complete_hate(998))]), "998\n"),
    ("max_cycle_odd", render([(999, cycle_hate(999))]), "0\n"),
    ("max_cycle_even", render([(1000, cycle_hate(1000))]), "1000\n"),
])

add_named("04_structured", [
    ("complete_friendship_odd", render([(995, [])]), "0\n"),
    ("complete_friendship_even", render([(996, [])]), "0\n"),
    ("star_friendship", render([(20, [(first, second)
                                      for first in range(2, 21)
                                      for second in range(first + 1, 21)])]), "20\n"),
    ("two_triangles", render([(8, [(1, 2), (1, 3), (2, 3), (4, 5), (4, 6), (5, 6)])])),
    ("cycle_five", render([(5, cycle_hate(5))]), "0\n"),
    ("cycle_six", render([(6, cycle_hate(6))]), "6\n"),
])

adversarial_rng = random.Random(121)
adversarial = []
adversarial.append(render([(100, [])]))
adversarial.append(render([(100, complete_hate(100))]))
adversarial.append(render([(100, [(index, index + 1) for index in range(1, 100)])]))
adversarial.append(render([(100, [(1, value) for value in range(2, 101)])]))
adversarial.append(render([(100, [(index, index + 1) for index in range(1, 100, 2)])]))
random_pairs = sorted({(adversarial_rng.randint(1, 100),
                        adversarial_rng.randint(1, 100)) for _ in range(3000)})
random_pairs = [(min(first, second), max(first, second))
                for first, second in random_pairs if first != second]
adversarial.append(render([(100, random_pairs)]))
add_named("05_adversarial", [(f"a{index:02d}", text)
                             for index, text in enumerate(adversarial)])

random_rng = random.Random(20261204)
for seed in range(32):
    block_rng = random.Random(800000 + seed * 7919)
    size = 11 + seed
    pairs = []
    for first in range(1, size + 1):
        for second in range(first + 1, size + 1):
            if block_rng.random() < 0.4:
                pairs.append((first, second))
    suite.add("06_random", f"s{seed:02d}", render([(size, pairs)]), seed=seed)


def exhaustive_blocks():
    for size in range(2, 5):
        all_pairs = [(first, second) for first in range(1, size + 1)
                     for second in range(first + 1, size + 1)]
        for mask in range(1 << len(all_pairs)):
            pairs = [all_pairs[index] for index in range(len(all_pairs))
                     if (mask >> index) & 1]
            yield f"n{size}m{mask:02d}", render([(size, pairs)])


suite.exhaustive_cases(exhaustive_blocks)

max_input_text = render([(1000, complete_hate(1000))])
suite.add("08_max_input", "complete_hate", max_input_text, expected="1000\n")

output_cases = [(3, [(1, 2)]) for _ in range(1000)]
max_output_text = "".join(f"3 1\n1 2\n" for _ in range(1000)) + "0 0\n"
max_output_expected = "3\n" * 1000
suite.add("09_max_output", "thousand_cases", max_output_text, expected=max_output_expected)

format_base = "5 5\n1 4\n1 5\n2 5\n3 4\n4 5\n0 0\n"
suite.add("10_format", "crlf", format_base.replace("\n", "\r\n"), raw=True)
suite.add("10_format", "tabs", format_base.replace(" ", "\t"), raw=True)
suite.add("10_format", "no_final_newline", format_base.rstrip("\n"), raw=True)
suite.add("10_format", "blank_runs", "\n\n5 5\n\n1 4\n1 5\n\n2 5\n3 4\n4 5\n\n0 0\n\n", raw=True)
suite.add("10_format", "leading_zeros",
          "0005 0005\n0001 0004\n0001 0005\n0002 0005\n0003 0004\n0004 0005\n0000 0000\n",
          raw=True)

suite.add("11_state", "repeat_case", render([(5, [(1, 4), (1, 5), (2, 5), (3, 4), (4, 5)])] * 20))
suite.add("11_state", "mixed", render([(5, [(1, 4), (1, 5), (2, 5), (3, 4), (4, 5)]),
                                       (3, [(1, 2)]), (4, [(1, 2)]), (5, [])] * 5))
suite.add("11_state", "same_cycle", render([(10, cycle_hate(10))] * 20))

add_named("12_numeric", [
    ("max_complete", render([(994, complete_hate(994))]), "994\n"),
    ("max_sparse", render([(993, [(1, 2)])]), "0\n"),
    ("max_cycle", render([(992, cycle_hate(992))]), "992\n"),
])

long_cases = [(1000, [(1, 2)]) for _ in range(200)]
long_text = render(long_cases)
suite.add("13_long_run", "two_hundred_dense", long_text, expected="0\n" * 200)
extreme_text = render([(1000, complete_hate(1000)) for _ in range(3)])
suite.add("14_extreme", "three_complete", extreme_text, expected="1000\n" * 3)

suite.add("15_envelope", "crlf_no_newline",
          "5 5\r\n1 4\r\n1 5\r\n2 5\r\n3 4\r\n4 5\r\n0 0", raw=True)
suite.add("15_envelope", "leading_zeros",
          "0006 0001\n0001 0002\n0000 0000\n",
          raw=True)
suite.add("15_envelope", "tabs_and_blank_lines",
          "\n\n5 5\n\t1 4\n\t1 5\n2 5\n\n3 4\n4 5\n\n0 0\n", raw=True)

suite.add("16_recursion", "deep_path",
          render([(1000, [(first, second) for first in range(1, 1001)
                          for second in range(first + 1, 1001)
                          if second != first + 1])]), "1000\n")
suite.add("17_memory", "complete_friendship", render([(1000, [])]), "0\n")
suite.skip("18_precision", "The statement counts knights in an unweighted graph; every decision is a boolean and no floating-point value appears.")
suite.skip("19_collision", "The solution builds a dense complement matrix and adjacency lists; there is no hash container whose keys could be made to collide.")
suite.skip("20_heuristic_trap", "Odd-cycle membership is decided exactly by biconnected-component coloring; no greedy or approximate choice is made.")

suite.max_input_bytes = len(max_input_text.encode("utf-8"))
suite.max_output_bytes = len(max_output_expected.encode("utf-8"))
report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
