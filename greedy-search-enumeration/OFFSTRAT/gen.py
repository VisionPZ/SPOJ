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

MAX_INPUT_BYTES = 16000000
MAX_OUTPUT_BYTES = 80
MAX_PASSES = 999999
MAX_CASES = 20
SITE_BASE = 101 * 101
EVEN_SIZES = [2, 4, 6, 10, 20, 50, 100]


class IntegerScanner:
    __slots__ = ("data", "index", "length")

    def __init__(self, text):
        self.data = text.encode()
        self.index = 0
        self.length = len(self.data)

    def next_integer(self):
        data = self.data
        length = self.length
        index = self.index
        while index < length:
            symbol = data[index]
            if 48 <= symbol <= 57 or symbol == 45:
                break
            index += 1
        sign = 1
        if data[index] == 45:
            sign = -1
            index += 1
        value = 0
        while index < length:
            digit = data[index] - 48
            if digit < 0 or digit > 9:
                break
            value = value * 10 + digit
            index += 1
        self.index = index
        return sign * value


def oracle(text):
    scanner = IntegerScanner(text)
    case_count = scanner.next_integer()
    answers = []
    for case_number in range(case_count):
        width = scanner.next_integer()
        height = scanner.next_integer()
        pass_count = scanner.next_integer()
        row_length = height + 1
        goal_site = width * row_length + height // 2
        monotone = True
        edge_keys = set()
        for _ in range(pass_count):
            start_x = scanner.next_integer()
            start_y = scanner.next_integer()
            end_x = scanner.next_integer()
            end_y = scanner.next_integer()
            if end_x < start_x:
                monotone = False
                if case_number == case_count - 1:
                    answers.append("No")
                    return "".join(answer + "\n" for answer in answers)
                continue
            if monotone:
                start_site = start_x * row_length + start_y
                end_site = end_x * row_length + end_y
                edge_keys.add(start_site * SITE_BASE + end_site)
        if not monotone:
            answers.append("No")
            continue
        buckets = [[] for _ in range(width + 1)]
        for key in edge_keys:
            start_site, end_site = divmod(key, SITE_BASE)
            start_x, start_y = divmod(start_site, row_length)
            end_x, end_y = divmod(end_site, row_length)
            buckets[start_x].append((start_y, end_x, end_y))
        reachable = [set() for _ in range(width + 1)]
        reachable[width].add(height // 2)
        for x in range(width, -1, -1):
            changed = True
            while changed:
                changed = False
                current = reachable[x]
                for start_y, end_x, end_y in buckets[x]:
                    if end_y in reachable[end_x] and start_y not in current:
                        current.add(start_y)
                        changed = True
        strong = True
        for x in range(width + 1):
            current = reachable[x]
            for start_y, end_x, end_y in buckets[x]:
                if start_y not in current or end_y not in reachable[end_x]:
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
        positions = set()
        monotone = True
        for _ in range(pass_count):
            start = (numbers[position], numbers[position + 1])
            end = (numbers[position + 2], numbers[position + 3])
            position += 4
            if end[0] < start[0]:
                monotone = False
            forward.setdefault(start, []).append(end)
            positions.add(start)
            positions.add(end)
        if not monotone:
            answers.append("No")
            continue
        strong = True
        for origin in positions:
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
    parts = [str(len(cases))]
    for width, height, passes in cases:
        parts.append(f"{width} {height} {len(passes)}")
        for start_x, start_y, end_x, end_y in passes:
            parts.append(f"{start_x} {start_y} {end_x} {end_y}")
    return "\n".join(parts) + "\n"


def render_repeated(width, height, passes, padding, padding_count):
    lines = ["1", f"{width} {height} {len(passes) + padding_count}"]
    for start_x, start_y, end_x, end_y in passes:
        lines.append(f"{start_x} {start_y} {end_x} {end_y}")
    line = f"{padding[0]} {padding[1]} {padding[2]} {padding[3]}\n"
    return "\n".join(lines) + "\n" + line * padding_count


def random_block(rng, case_count):
    cases = []
    for _ in range(case_count):
        width = rng.choice(EVEN_SIZES)
        height = rng.choice(EVEN_SIZES)
        goal_y = height // 2
        mode = rng.random()
        passes = []
        if mode < 0.30:
            for _ in range(rng.randint(1, 40)):
                start_x = rng.randint(0, width)
                start_y = rng.randint(0, height)
                if rng.random() < 0.40:
                    end_x = rng.randint(0, start_x)
                else:
                    end_x = rng.randint(start_x, width)
                end_y = rng.randint(0, height)
                passes.append((start_x, start_y, end_x, end_y))
        elif mode < 0.55:
            for _ in range(rng.randint(1, 30)):
                start_x = rng.randint(0, width)
                start_y = rng.randint(0, height)
                end_x = rng.randint(start_x, width)
                if rng.random() < 0.40:
                    end_y = goal_y
                else:
                    end_y = rng.randint(0, height)
                passes.append((start_x, start_y, end_x, end_y))
        else:
            for _ in range(rng.randint(1, 30)):
                start_x = rng.randint(0, width)
                start_y = rng.randint(0, height)
                if rng.random() < 0.50:
                    passes.append((start_x, start_y, width, goal_y))
                else:
                    middle_x = rng.randint(start_x, width)
                    passes.append((start_x, start_y, middle_x, goal_y))
                    passes.append((middle_x, goal_y, width, goal_y))
            passes.append((width, goal_y, width, goal_y))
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
assert brute(SAMPLE) == oracle(SAMPLE)
assert oracle("1\n2 2 1\n0 1 2 2\n") == "No\n"
assert oracle("1\n2 2 1\n0 1 2 1\n") == "Yes\n"
assert oracle("1\n2 2 1\n100 1 2 1\n") == "No\n"
assert oracle("1\n2 2 1\n2 1 2 1\n") == "Yes\n"
assert oracle("1\n2 2 2\n0 0 2 1\n0 0 1 0\n") == "No\n"
assert oracle("1\n100 100 1\n0 50 100 50\n") == "Yes\n"
assert brute("1\n2 2 2\n0 0 2 1\n0 0 1 0\n") == "No\n"
for cross_seed in range(40):
    cross_rng = random.Random(93000 + cross_seed)
    cross_text = random_block(cross_rng, 6)
    assert brute(cross_text) == oracle(cross_text)

suite = Suite(
    "OFFSTRAT",
    oracle,
    ROOT,
    level=2,
    max_input_bytes=MAX_INPUT_BYTES,
    max_output_bytes=MAX_OUTPUT_BYTES,
)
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
    render([(100, 100, [(x, 50, x + 1, 50) for x in range(100)] +
                      [(100, 50, 100, 50)])]),
    render([(100, 100, [(x, 50, x + 2, 50) for x in range(0, 100, 2)] +
                      [(100, 50, 100, 50)])]),
    render([(100, 100, [(x, y, x + 1, 50) for x in range(100)
                        for y in (0, 50, 100)] +
                      [(100, 50, 100, 50)])]),
    render([(100, 100, [(0, y, 100, 50) for y in range(101)])]),
    render([(100, 100, [(100, 50, 100, y) for y in range(101) if y != 50])]),
    render([(100, 100, [(0, 50, 100, 50)] * 40)]),
    render([(100, 100, [(x, y, x, y) for x in range(0, 101, 10)
                        for y in range(0, 101, 10)])]),
    render([(100, 100, [(0, 50, 100, 50)] +
                      [(x, 0, 100, 0) for x in range(101)])]),
])

suite.add_many("05_adversarial", [
    render_repeated(100, 100, [(0, 50, 100, 50)], (0, 50, 100, 50), 20000),
    render([(2, 2, [(0, 0, 2, 1), (0, 0, 1, 0)])]),
    render([(100, 100, [(x, 50, x + 1, 50) for x in range(100)] +
                      [(100, 50, 100, 50)] +
                      [(100, 100, 100, 100)] * 10000)]),
    render([(100, 100, [(0, 0, 100, 50)] +
                      [(x, y, x + 1, y) for x in range(100)
                       for y in range(0, 101, 10)])]),
    render([(100, 100, [(100, 50, 0, 50)])]),
])

suite.random_cases(random_block, seeds=32, per_seed=20)
suite.exhaustive_cases(exhaustive_blocks)

max_input_text = "1\n100 100 999999\n100 50 99 50\n" + "100 100 100 100\n" * (MAX_PASSES - 1)
assert len(max_input_text.encode()) >= MAX_INPUT_BYTES * 9 // 10
suite.add("08_max_input", "single", max_input_text, expected="No\n")

max_output_cases = []
for index in range(20):
    width = 2 + 2 * (index % 50)
    height = 2 + 2 * ((index * 7) % 50)
    max_output_cases.append((width, height, [(0, height // 2, width, height // 2)]))
max_output_text = render(max_output_cases)
assert len(oracle(max_output_text).encode()) == MAX_OUTPUT_BYTES
suite.add("09_max_output", "twenty", max_output_text)

format_cases = [
    "2\r\n\r\n2 2 1\r\n0 1 2 1\r\n\r\n2 2 4\r\n0 1 2 1\r\n0 0 1 1\r\n0 2 1 1\r\n1 1 2 1\r\n",
    "3\n\n\n2 2 1\n0 1 2 1\n\n\n2 2 2\n0 1 2 1\n1 1 2 1\n\n\n100 100 1\n0 50 100 50\n",
    "1\n\n  2 2 1\n  0 1 2 1  \n",
    "1\n4 4 1\n0 2 4 2",
    "2\n2 2 1\n0 1 2 1\n\n2 4 2\n0 2 2 2\n0 1 2 1\n",
]
suite.add_many("10_format", format_cases)
for format_text in format_cases:
    assert brute(format_text) == oracle(format_text)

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

long_run_cases = []
for index in range(20):
    chain = [(x, 50, x + 1, 50) for x in range(100)]
    if index % 2 == 0:
        long_run_cases.append((100, 100, chain + [(100, 50, 100, 50)] * 900))
    else:
        long_run_cases.append((100, 100, chain + [(100, 100, 100, 100)] * 900))
suite.add("13_long_run", "twenty", render(long_run_cases),
          expected="".join("Yes\n" if index % 2 == 0 else "No\n" for index in range(20)))

extreme_cases = []
extreme_answers = []
for index in range(20):
    if index == 19:
        extreme_cases.append((100, 100, [(100, 50, 100, 50)] * 20000))
        extreme_answers.append("Yes")
        continue
    if index % 2 == 0:
        width = 2
        height = 100
    else:
        width = 100
        height = 2
    goal_y = height // 2
    passes = [(0, goal_y, width, goal_y)]
    if index % 3 == 0:
        passes.append((width, goal_y, 0, goal_y))
    passes.extend([(width, goal_y, width, goal_y)] * 1000)
    extreme_cases.append((width, height, passes))
    extreme_answers.append("No" if index % 3 == 0 else "Yes")
suite.add("14_extreme", "mixed", render(extreme_cases),
          expected="".join(answer + "\n" for answer in extreme_answers))

envelope_cases = []
for index in range(20):
    height = 2 + 2 * (index % 50)
    goal_y = height // 2
    passes = [(x, goal_y, x + 1, goal_y) for x in range(100)]
    passes.append((100, goal_y, 100, goal_y))
    for x in range(100):
        passes.append((x, 0, x + 1, goal_y))
        passes.append((x, height, x + 1, goal_y))
    passes.extend([(100, goal_y, 100, goal_y)] * (2000 - len(passes)))
    envelope_cases.append((100, height, passes))
suite.add("15_envelope", "twenty", render(envelope_cases),
          expected="".join("Yes\n" for _ in range(20)))

suite.skip("16_recursion", "OFFSTRAT has no recursive call; every pass chain advances x and width is at most 100.")

memory_cases = []
for index in range(20):
    height = 100
    goal_y = height // 2
    if index % 2 == 0:
        passes = [(0, y, 100, goal_y) for y in range(101)]
        padding = (100, goal_y, 100, goal_y)
    else:
        passes = [(0, y, 100, goal_y) for y in range(0, 101, 2)]
        padding = (100, 100, 100, 100)
    passes.extend([padding] * (2000 - len(passes)))
    memory_cases.append((100, height, passes))
suite.add("17_memory", "twenty", render(memory_cases),
          expected="".join("Yes\n" if index % 2 == 0 else "No\n" for index in range(20)))

suite.skip("18_precision", "OFFSTRAT stores only coordinates up to 100 and pass counts below one million, so 32-bit integers are exact.")

suite.add_many("19_collision", [
    render_repeated(100, 100, [(0, 50, 100, 50)], (0, 50, 100, 50), 5000),
    render_repeated(100, 100, [(100, 50, 100, 50)], (100, 50, 100, 50), 5000),
    render_repeated(2, 2, [(0, 1, 2, 1)], (0, 1, 2, 1), 5000),
    render([(2, 2, [(0, 0, 2, 1), (0, 0, 2, 1), (0, 0, 1, 0),
                    (0, 0, 1, 0)])]),
])

suite.add_many("20_heuristic_trap", [
    render([(2, 2, [(0, 1, 2, 1), (0, 1, 1, 1)])]),
    render([(100, 100, [(0, 50, 100, 50), (0, 50, 99, 50)])]),
    render([(100, 100, [(0, 50, 100, 50), (100, 50, 100, 0)])]),
    render([(2, 100, [(2, 50, 2, 50)])]),
    render([(100, 100, [(x, 50, x + 1, 50) for x in range(100)] +
                      [(100, 50, 100, 50), (99, 50, 0, 50)])]),
])

report = suite.write()
print(f"{report['case_count']} cases across {len({case['class'] for case in report['cases']})} classes")
