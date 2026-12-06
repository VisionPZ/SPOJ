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

SAMPLE = """2

2 2 1
0 1 2 1

2 2 4
0 1 2 1
0 0 1 1
0 2 1 1
1 1 2 1

"""

EVEN_SIZES = [2, 4, 6, 10, 20, 50, 100]
MAX_PASSES = 999999
MAX_CASES = 20


def oracle(text):
    numbers = [int(token) for token in text.split()]
    position = 0
    answers = []
    case_count = numbers[position]
    position += 1
    for _ in range(case_count):
        width = numbers[position]
        height = numbers[position + 1]
        pass_count = numbers[position + 2]
        position += 3
        buckets = [[] for _ in range(width + 1)]
        monotone = True
        for _ in range(pass_count):
            start_x = numbers[position]
            start_y = numbers[position + 1]
            end_x = numbers[position + 2]
            end_y = numbers[position + 3]
            position += 4
            if end_x < start_x:
                monotone = False
            buckets[start_x].append((start_y, end_x, end_y))
        if not monotone:
            answers.append("No")
            continue
        reachable = [set() for _ in range(width + 1)]
        reachable[width].add(height // 2)
        for x in range(width, -1, -1):
            changed = True
            while changed:
                changed = False
                for start_y, end_x, end_y in buckets[x]:
                    if end_y in reachable[end_x] and start_y not in reachable[x]:
                        reachable[x].add(start_y)
                        changed = True
        strong = True
        for x in range(width + 1):
            for start_y, end_x, end_y in buckets[x]:
                if start_y not in reachable[x] or end_y not in reachable[end_x]:
                    strong = False
                    break
            if not strong:
                break
        answers.append("Yes" if strong else "No")
    return "".join(answer + "\n" for answer in answers)


def brute(text):
    numbers = [int(token) for token in text.split()]
    position = 0
    answers = []
    case_count = numbers[position]
    position += 1
    for _ in range(case_count):
        width = numbers[position]
        height = numbers[position + 1]
        pass_count = numbers[position + 2]
        position += 3
        goal = (width, height // 2)
        forward = {}
        endpoints = []
        monotone = True
        for _ in range(pass_count):
            start = (numbers[position], numbers[position + 1])
            end = (numbers[position + 2], numbers[position + 3])
            position += 4
            if end[0] < start[0]:
                monotone = False
            forward.setdefault(start, []).append(end)
            endpoints.extend((start, end))
        if not monotone:
            answers.append("No")
            continue
        strong = True
        for origin in endpoints:
            seen = {origin}
            stack = [origin]
            found = False
            while stack:
                here = stack.pop()
                if here == goal:
                    found = True
                    break
                for nxt in forward.get(here, ()):
                    if nxt not in seen:
                        seen.add(nxt)
                        stack.append(nxt)
            if not found:
                strong = False
                break
        answers.append("Yes" if strong else "No")
    return "".join(answer + "\n" for answer in answers)


def render(cases):
    lines = [str(len(cases))]
    for width, height, passes in cases:
        lines.append(f"{width} {height} {len(passes)}")
        for start_x, start_y, end_x, end_y in passes:
            lines.append(f"{start_x} {start_y} {end_x} {end_y}")
    return "\n".join(lines) + "\n"


def random_block(rng, case_count):
    cases = []
    for _ in range(case_count):
        width = rng.choice(EVEN_SIZES)
        height = rng.choice(EVEN_SIZES)
        pass_count = rng.randint(1, 60)
        passes = []
        for _ in range(pass_count):
            start_x = rng.randint(0, width)
            start_y = rng.randint(0, height)
            if rng.random() < 0.15:
                end_x = rng.randint(0, width)
            else:
                end_x = rng.randint(start_x, width)
            end_y = rng.randint(0, height)
            passes.append((start_x, start_y, end_x, end_y))
        cases.append((width, height, passes))
    return render(cases)


def exhaustive_blocks():
    small_sites = [(x, y) for x in (0, 1, 2) for y in (0, 1, 2)]
    group = []
    file_index = 0
    for start in small_sites:
        for end in small_sites:
            group.append((2, 2, [(start[0], start[1], end[0], end[1])]))
            if len(group) == MAX_CASES:
                yield f"single2x2_{file_index:02d}", render(group)
                group = []
                file_index += 1
    if group:
        yield f"single2x2_{file_index:02d}", render(group)
    tall_sites = [(x, y) for x in (0, 1, 2) for y in (0, 1, 2, 3, 4)]
    group = []
    file_index = 0
    for start in tall_sites:
        for end in tall_sites:
            group.append((2, 4, [(start[0], start[1], end[0], end[1])]))
            if len(group) == MAX_CASES:
                yield f"single2x4_{file_index:02d}", render(group)
                group = []
                file_index += 1
    if group:
        yield f"single2x4_{file_index:02d}", render(group)
    line_sites = [(0, 1), (1, 1), (2, 1)]
    group = []
    file_index = 0
    for first in line_sites:
        for second in line_sites:
            passes = [
                (first[0], first[1], first[0], first[1]),
                (second[0], second[1], second[0], second[1]),
            ]
            group.append((2, 2, passes))
        if len(group) == MAX_CASES:
            yield f"twin2x2_{file_index:02d}", render(group)
            group = []
            file_index += 1
    if group:
        yield f"twin2x2_{file_index:02d}", render(group)


assert oracle(SAMPLE) == "Yes\nYes\n"
assert oracle("1\n2 2 1\n0 1 2 2\n") == "No\n"
assert oracle("2\n2 2 1\n0 1 0 1\n2 2 1\n0 1 1 1\n") == "No\nNo\n"
assert oracle("1\n100 100 1\n0 50 100 50\n") == "Yes\n"
assert brute(SAMPLE) == oracle(SAMPLE)
assert brute("1\n2 2 1\n0 1 1 1\n") == oracle("1\n2 2 1\n0 1 1 1\n")
for cross_seed in range(40):
    cross_rng = random.Random(90000 + cross_seed)
    cross_text = random_block(cross_rng, 5)
    assert brute(cross_text) == oracle(cross_text)

suite = Suite("OFFSTRAT", oracle, ROOT)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    render([(2, 2, [(0, 1, 2, 1)])]),
    render([(2, 2, [(2, 1, 2, 1)])]),
    render([(2, 2, [(0, 0, 0, 0)])]),
    render([(2, 2, [(0, 1, 0, 1)])]),
    render([(2, 2, [(2, 0, 2, 1)])]),
    render([(2, 2, [(0, 0, 0, 1), (0, 1, 0, 0), (0, 0, 2, 1)])]),
    render([(2, 4, [(0, 2, 2, 2)])]),
    render([(2, 4, [(0, 1, 2, 1)])]),
    render([(4, 2, [(0, 1, 4, 1)])]),
])

suite.add_many("03_boundary", [
    render([(2, 2, [(0, 0, 2, 1)])]),
    render([(100, 100, [(0, 0, 100, 50)])]),
    render([(100, 100, [(0, 100, 100, 50)])]),
    render([(100, 100, [(100, 50, 100, 50)])]),
    render([(100, 100, [(0, 50, 100, 50)])]),
    render([(100, 100, [(100, 0, 100, 50)])]),
    render([(100, 100, [(0, 0, 100, 0)])]),
    render([(2, 100, [(0, 100, 2, 50)])]),
    render([(100, 2, [(0, 1, 100, 1)])]),
    render([(100, 100, [(99, 100, 100, 50)])]),
])

suite.add_many("04_structured", [
    render([(10, 10, [(0, 0, 0, 0)] * 20)]),
    render([(100, 100, [(x, 50, x + 1, 50) for x in range(100)])]),
    render([(100, 100, [(x, 50, x - 1, 50) for x in range(100, 0, -1)])]),
    render([(100, 100, [(x, 50, 100, 50) for x in range(100)])]),
    render([(100, 100, [(0, 50, 100, 50)] * 40)]),
    render([(100, 100, [(0, y, 100, 50) for y in range(101)])]),
    render([(100, 100, [(100, y, 100, 50) for y in range(101)])]),
    render([(100, 100, [(100, y, 100, y + 1) for y in range(50)] +
                      [(100, 50, 100, 50)])]),
])

max_chain = [(x, y, x + 1, y) for x in range(100) for y in range(101)]
max_chain += [(100, y, 100, 50) for y in range(101) if y != 50]
max_passes = max_chain + [(100, 0, 100, 50)] * (MAX_PASSES - len(max_chain))
assert len(max_passes) == MAX_PASSES

suite.add_many("05_adversarial", [
    render([(100, 100, max_passes)]),
    render([(100, 100, [(100, y, 100, y + 1) for y in range(50)] +
                      [(100, 50, 100, 50), (0, 0, 0, 0)])]),
    render([(100, 100, [(0, 50, 100, 0)] * 5000)]),
    render([(100, 100, [(0, 50, 100, 50)] +
                       [(x, 50, x + 1, 50) for x in range(100)] +
                       [(100, 50, 99, 50)])]),
    render([(100, 100, [(x, 0, 100, 0) for x in range(101)])]),
])

for seed in range(16):
    seed_rng = random.Random(20260000 + seed * 7919)
    for part in range(3):
        suite.add("06_random", f"s{seed:02d}p{part}", random_block(seed_rng, 20), seed=seed)
suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "twenty", render([
    (100, 100, [(100, 0, 100, 50)] * 50000) for _ in range(20)
]))
suite.add("09_max_output", "twenty", render([
    (100, 100, [(0, 50, 100, 50)]) for _ in range(20)
]))

suite.add_many("10_format", [
    "2\r\n\r\n2 2 1\r\n0 1 2 1\r\n\r\n2 2 4\r\n0 1 2 1\r\n0 0 1 1\r\n0 2 1 1\r\n1 1 2 1\r\n",
    "3\n\n\n2 2 1\n0 1 2 1\n\n\n2 2 2\n0 1 2 1\n1 1 2 1\n\n\n100 100 1\n0 50 100 50\n",
    "1\n\n  2 2 1\n  0 1 2 1  \n",
    "1\n4 4 1\n0 2 4 2",
    "2\n2 2 1\n0 1 2 1\n\n2 4 2\n0 2 2 2\n0 1 2 1\n",
])

suite.add_many("11_state", [
    render([(2, 2, [(0, 1, 2, 1)])] * 20),
    render([(100, 100, [(0, 50, 100, 50)]), (2, 2, [(0, 0, 0, 0)])] * 10),
    render([(100, 100, [(x, 50, x + 1, 50) for x in range(100)]),
            (2, 2, [(0, 1, 2, 1)]),
            (100, 100, [(0, 50, 100, 0)])] * 6),
    render([(2, 100, [(0, 50, 2, 50)]), (100, 2, [(0, 1, 100, 1)])] * 10),
])

suite.add_many("12_numeric", [
    render([(100, 100, [(0, 0, 100, 100)]),
            (100, 100, [(100, 100, 100, 50)]),
            (2, 2, [(0, 0, 0, 0)])]),
    render([(100, 2, [(0, 2, 100, 1)]), (2, 100, [(0, 100, 2, 50)])]),
    render([(100, 100, [(100, 50, 100, 50)] * 3 +
                        [(0, 100, 100, 50), (0, 0, 100, 50)])]),
    render([(100, 100, [(x, 100, 100, 50) for x in range(0, 101, 10)])]),
])

report = suite.write()
print(f"{report['case_count']} cases across {len({c['class'] for c in report['cases']})} classes")
