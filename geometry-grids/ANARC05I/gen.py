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

MOVES = {"U": (0, 1), "D": (0, -1), "L": (-1, 0), "R": (1, 0)}
SAMPLE = "UURDLLQ\nUURRRDLLLLUURRRDDDQ\nQ\n"


def oracle(text):
    x = 0
    y = 0
    seen = {(0, 0)}
    moves = 0
    answers = []
    for ch in text:
        if ch in MOVES:
            dx, dy = MOVES[ch]
            x += dx
            y += dy
            moves += 1
            seen.add((x, y))
        elif ch == "Q":
            if moves == 0:
                break
            answers.append(str(moves - len(seen) + 1))
            x = 0
            y = 0
            seen = {(0, 0)}
            moves = 0
    return "".join(answer + "\n" for answer in answers)


def brute(sequence):
    edges = set()
    points = {(0, 0)}
    x = 0
    y = 0
    for ch in sequence:
        dx, dy = MOVES[ch]
        nx, ny = x + dx, y + dy
        edges.add((min(x, nx), min(y, ny), max(x, nx), max(y, ny)))
        x, y = nx, ny
        points.add((x, y))
    minx = min(p[0] for p in points) - 1
    maxx = max(p[0] for p in points)
    miny = min(p[1] for p in points) - 1
    maxy = max(p[1] for p in points)
    cells = {(cx, cy): False
             for cx in range(minx, maxx + 1)
             for cy in range(miny, maxy + 1)}

    def neighbours(cx, cy):
        return (
            ((cx + 1, cy), (cx + 1, cy, cx + 1, cy + 1)),
            ((cx - 1, cy), (cx, cy, cx, cy + 1)),
            ((cx, cy + 1), (cx, cy + 1, cx + 1, cy + 1)),
            ((cx, cy - 1), (cx, cy, cx + 1, cy)),
        )

    cells[(minx, miny)] = True
    pending = deque([(minx, miny)])
    while pending:
        cx, cy = pending.popleft()
        for (nx, ny), wall in neighbours(cx, cy):
            if (nx, ny) not in cells or cells[(nx, ny)] or wall in edges:
                continue
            cells[(nx, ny)] = True
            pending.append((nx, ny))
    faces = 0
    for start in list(cells):
        if cells[start]:
            continue
        faces += 1
        cells[start] = True
        pending = deque([start])
        while pending:
            cx, cy = pending.popleft()
            for (nx, ny), wall in neighbours(cx, cy):
                if (nx, ny) not in cells or cells[(nx, ny)] or wall in edges:
                    continue
                cells[(nx, ny)] = True
                pending.append((nx, ny))
    return faces


assert oracle(SAMPLE) == "1\n3\n"
assert brute("UURDLL") == 1
assert brute("UURRRDLLLLUURRRDDD") == 3


def document(sequences):
    return "".join(sequence + "Q\n" for sequence in sequences) + "Q\n"


def trail(rng, limit, minimum=1):
    while True:
        edges = set()
        x = 0
        y = 0
        sequence = []
        while len(sequence) < limit:
            options = []
            for ch, (dx, dy) in MOVES.items():
                nx, ny = x + dx, y + dy
                edge = (min(x, nx), min(y, ny), max(x, nx), max(y, ny))
                if edge not in edges:
                    options.append((ch, nx, ny, edge))
            if not options:
                break
            ch, x, y, edge = rng.choice(options)
            edges.add(edge)
            sequence.append(ch)
        if len(sequence) >= minimum:
            return "".join(sequence)


def spiral(limit):
    edges = set()
    x = 0
    y = 0
    sequence = []
    directions = ["R", "U", "L", "D"]
    run = 1
    index = 0
    while len(sequence) < limit:
        for _ in range(2):
            ch = directions[index % 4]
            for _ in range(run):
                if len(sequence) >= limit:
                    break
                dx, dy = MOVES[ch]
                nx, ny = x + dx, y + dy
                edge = (min(x, nx), min(y, ny), max(x, nx), max(y, ny))
                if edge in edges:
                    return "".join(sequence)
                edges.add(edge)
                x, y = nx, ny
                sequence.append(ch)
            index += 1
        run += 1
    return "".join(sequence)


def dense(limit):
    edges = set()
    x = 0
    y = 0
    sequence = []

    def free(ch):
        dx, dy = MOVES[ch]
        nx, ny = x + dx, y + dy
        return (min(x, nx), min(y, ny), max(x, nx), max(y, ny)) not in edges

    def step(ch):
        nonlocal x, y
        dx, dy = MOVES[ch]
        nx, ny = x + dx, y + dy
        edges.add((min(x, nx), min(y, ny), max(x, nx), max(y, ny)))
        x, y = nx, ny
        sequence.append(ch)

    opposite = {"U": "D", "D": "U", "L": "R", "R": "L"}
    pairs = [("R", "U"), ("U", "L"), ("L", "D"), ("D", "R"),
             ("R", "D"), ("D", "L"), ("L", "U"), ("U", "R")]
    force_step = False
    while len(sequence) < limit:
        drawn = False
        if not force_step and len(sequence) + 4 <= limit:
            for first, second in pairs:
                cx = x
                cy = y
                local = []
                ok = True
                for ch in (first, second, opposite[first], opposite[second]):
                    dx, dy = MOVES[ch]
                    nx, ny = cx + dx, cy + dy
                    edge = (min(cx, nx), min(cy, ny), max(cx, nx), max(cy, ny))
                    if edge in edges or edge in local:
                        ok = False
                        break
                    local.append(edge)
                    cx, cy = nx, ny
                if ok and (cx, cy) == (x, y):
                    for ch in (first, second, opposite[first], opposite[second]):
                        step(ch)
                    drawn = True
                    break
        if drawn:
            force_step = True
            continue
        options = [ch for ch in "UDLR" if free(ch)]
        if not options:
            break
        step(options[0])
        force_step = False
    return "".join(sequence)


straight = "U" * 999
stairs = "UR" * 499 + "U"
stairs_rev = "RU" * 499 + "R"
spiral_walk = spiral(999)
dense_walk = dense(999)
ring3 = "R" * 3 + "U" * 3 + "L" * 3 + "D" * 3
figure = "RULD" + "LDRU"
near_miss4 = "R" * 4 + "U" * 4 + "L" * 4 + "D" * 3
near_miss3 = "R" * 3 + "U" * 3 + "L" * 3 + "D" * 2

def formula(sequence):
    x = 0
    y = 0
    seen = {(0, 0)}
    for ch in sequence:
        dx, dy = MOVES[ch]
        x += dx
        y += dy
        seen.add((x, y))
    return len(sequence) - len(seen) + 1


for shape in (straight, stairs, stairs_rev, spiral_walk, dense_walk, ring3,
              figure, near_miss4, near_miss3):
    assert brute(shape) == formula(shape)

assert len(spiral_walk) == 999
assert len(dense_walk) == 999
assert formula(dense_walk) >= 100
assert formula(ring3) == 1
assert formula(figure) == 2
assert formula(near_miss4) == 0
assert formula(near_miss3) == 0

max_input = document([straight] * 1000)
max_output = document([dense_walk] * 999)
max_input_expected = oracle(max_input)
max_output_expected = oracle(max_output)
assert len(max_output_expected) > len(max_input_expected)

suite = Suite("ANARC05I", oracle, ROOT, level=2,
              max_input_bytes=len(max_input.encode("ascii")),
              max_output_bytes=len(max_output_expected.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(["U"]),
    document(["UR"]),
    document(["URDL"]),
    document(["UULLDD"]),
])
suite.add_many("03_boundary", [
    document(["U" * 999]),
    document(["U" * 998]),
    document(["R" * 999]),
    document(["R" * 997]),
])
suite.add_many("04_structured", [
    document([stairs]),
    document([stairs_rev]),
    document([ring3]),
    document([figure]),
])
suite.add_many("05_adversarial", [
    document([dense_walk]),
    document([spiral_walk[:500]]),
    document([straight[:500] + "R" * 499]),
])
def random_block(rng, count):
    sequences = [trail(rng, rng.randint(20, 200), minimum=20)
                 for _ in range(count)]
    assert brute(sequences[0]) == formula(sequences[0])
    return document(sequences)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    for limit in range(1, 5):
        sequences = []
        for code in range(4 ** limit):
            value = code
            sequence = []
            edges = set()
            x = 0
            y = 0
            ok = True
            for _ in range(limit):
                ch = "UDLR"[value % 4]
                value //= 4
                dx, dy = MOVES[ch]
                nx, ny = x + dx, y + dy
                edge = (min(x, nx), min(y, ny), max(x, nx), max(y, ny))
                if edge in edges:
                    ok = False
                    break
                edges.add(edge)
                x, y = nx, ny
                sequence.append(ch)
            if ok:
                sequences.append("".join(sequence))
        for index in range(0, len(sequences), 8):
            yield f"len{limit}_{index:03d}", document(sequences[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "1000_max_lines", max_input, expected=max_input_expected)
suite.add("09_max_output", "999_dense_cases", max_output, expected=max_output_expected)
suite.add_many("10_format", [
    "UURDLLQ\r\nQ\r\n",
    "  UURDLLQ  \n\tQ\t\n",
    "\n\nUURDLLQ\n\nQ\n\n",
    "UURDLLQ\n UURRRDLLLLUURRRDDDQ \n Q \n",
])
suite.add_many("11_state", [
    document(["URDL", "URDL"]),
    document(["RULD", "U"]),
    document(["UULLDD", "URDL", "RULD"]),
])
suite.add_many("12_numeric", [
    document([dense(700)]),
    document([dense(400)]),
])
suite.add("13_long_run", "twenty_max_lines", document([straight] * 20))
suite.add("14_extreme", "four_hundred_dense", document([dense_walk] * 400))
suite.add_many("15_envelope", [
    "UURDLLQ\nQ",
    "UURDLLQ\tQ\n",
    "UURDLLQ\r\nUURRRDLLLLUURRRDDDQ\r\nQ\r\n",
    "Q\n",
])
suite.add("17_memory", "full_spiral", document([spiral_walk]))
suite.add("19_collision", "clustered_points", document([dense(200), dense(300)]))
suite.add_many("20_heuristic_trap", [
    document([near_miss4]),
    document([near_miss3]),
    document([figure, ring3]),
])
suite.skip("16_recursion", "the walk is processed iteratively with no recursive call at all")
suite.skip("18_precision", "all counting is exact integer arithmetic on coordinates below 1000")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
