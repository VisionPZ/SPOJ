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


def oracle_case(overlap, separator, max_steps, pieces):
    step_width = overlap + 1
    ranked = []
    for height, width in pieces:
        step_count = width // step_width
        if step_count:
            ranked.append((height + separator, step_count))
    ranked.sort(reverse=True)
    remaining = max_steps
    total = 0
    for step_value, step_count in ranked:
        if remaining == 0:
            break
        taken = step_count if step_count < remaining else remaining
        total += step_value * taken
        remaining -= taken
    return total


def brute_case(overlap, separator, max_steps, pieces):
    step_width = overlap + 1
    values = []
    for height, width in pieces:
        values.extend([height + separator] * (width // step_width))
    values.sort(reverse=True)
    return sum(values[:max_steps])


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    cursor = 1
    lines = []
    for case_index in range(1, case_count + 1):
        piece_count = int(tokens[cursor])
        overlap = int(tokens[cursor + 1])
        separator = int(tokens[cursor + 2])
        max_steps = int(tokens[cursor + 3])
        cursor += 4
        pieces = []
        for _ in range(piece_count):
            pieces.append((int(tokens[cursor]), int(tokens[cursor + 1])))
            cursor += 2
        answer = oracle_case(overlap, separator, max_steps, pieces)
        lines.append(f"Scenario #{case_index}: {answer}")
    return "\n".join(lines) + "\n"


SAMPLE = """3
5 1 1 3
6 2
5 10
4 20
3 15
1 1
3 1 0 5
3 15
2 20
1 60
2 1 1 25
15 10
12 10
"""
SAMPLE_OUT = """Scenario #1: 19
Scenario #2: 15
Scenario #3: 145
"""
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\n1 1 0 1\n3 4\n") == "Scenario #1: 3\n"
assert oracle("1\n1 1 1 100\n5 7\n") == "Scenario #1: 18\n"
assert oracle("1\n2 5 0 1\n3 8\n7 9\n") == "Scenario #1: 7\n"
assert all(
    oracle_case(1, 0, 10, [(height, width)]) == brute_case(1, 0, 10, [(height, width)])
    for height in range(1, 6)
    for width in range(1, 10)
)
for seed in range(8):
    rng = random.Random(900 + seed)
    for _ in range(20):
        sample_pieces = [(rng.randint(1, 6), rng.randint(1, 8)) for _ in range(rng.randint(1, 4))]
        overlap = rng.randint(1, 5)
        separator = rng.randint(0, 5)
        steps = rng.randint(1, 12)
        assert oracle_case(overlap, separator, steps, sample_pieces) == brute_case(
            overlap, separator, steps, sample_pieces)


def case_lines(piece_count, overlap, separator, max_steps, piece_pattern):
    lines = [f"{piece_count} {overlap} {separator} {max_steps}"]
    full_copies = piece_count // len(piece_pattern)
    remainder = piece_count % len(piece_pattern)
    for height, width in piece_pattern * full_copies + piece_pattern[:remainder]:
        lines.append(f"{height} {width}")
    return lines


def block(cases):
    lines = [str(len(cases))]
    for piece_count, overlap, separator, max_steps, piece_pattern in cases:
        lines.extend(case_lines(piece_count, overlap, separator, max_steps, piece_pattern))
    return "\n".join(lines) + "\n"


def uniform_block(piece_count, overlap, separator, max_steps, piece_pattern, case_count):
    body = "".join(f"{height} {width}\n" for height, width in piece_pattern)
    full_copies = piece_count // len(piece_pattern)
    remainder = piece_count % len(piece_pattern)
    head = f"{piece_count} {overlap} {separator} {max_steps}\n"
    rest = "".join(f"{height} {width}\n" for height, width in piece_pattern[:remainder])
    return f"{case_count}\n" + (head + body * full_copies + rest) * case_count


def small_random_block(rng, count):
    cases = []
    for _ in range(count):
        piece_count = rng.randint(1, 100)
        overlap = rng.randint(1, 100)
        separator = rng.randint(0, 100)
        max_steps = rng.randint(1, 100)
        pieces = [(rng.randint(1, 100), rng.randint(1, 100)) for _ in range(piece_count)]
        cases.append((piece_count, overlap, separator, max_steps, pieces))
    return block(cases)


def large_random_block(rng, count):
    cases = []
    for _ in range(count):
        piece_count = rng.randint(1, 1000)
        overlap = rng.randint(1, 1000)
        separator = rng.randint(0, 100000)
        max_steps = rng.randint(1, 10000)
        pieces = [(rng.randint(1, 1000), rng.randint(1, 1000)) for _ in range(piece_count)]
        cases.append((piece_count, overlap, separator, max_steps, pieces))
    return block(cases)


def exhaustive_blocks():
    single = []
    for overlap in (1, 2):
        for separator in (0, 1):
            for max_steps in (1, 2, 3):
                for height in (1, 2):
                    for width in (1, 2, 3, 4):
                        single.append((1, overlap, separator, max_steps, [(height, width)]))
    yield "single", block(single)
    pairs = []
    for first in ((1, 1), (1, 2), (2, 1), (2, 2)):
        for second in ((1, 1), (1, 2), (2, 1), (2, 2)):
            for overlap in (1, 2):
                for separator in (0, 1):
                    for max_steps in (1, 3):
                        pairs.append((2, overlap, separator, max_steps, [first, second]))
    for start in range(0, len(pairs), 128):
        yield f"pairs{start // 128:02d}", block(pairs[start:start + 128])


suite = Suite("RPLK", oracle, ROOT)

suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    block([(1, 1000, 100000, 1, [(1, 1)])]),
    block([(1, 1, 0, 1, [(1, 1)])]),
    block([(1, 1, 1, 1, [(1, 2)])]),
    block([(1, 1, 0, 1, [(1, 1000)])]),
    block([(1, 1, 100000, 10000, [(1000, 1000)])]),
    block([(2, 1, 0, 1, [(1, 2), (2, 2)])]),
    block([(3, 1, 5, 100, [(1, 1), (2, 1), (3, 1)])]),
    block([(1, 1000, 0, 10000, [(1000, 1000)])]),
])

suite.add_many("03_boundary", [
    uniform_block(100000, 1000, 100000, 10000, [(1, 1)], 1),
    block([(1, 999, 0, 1, [(1000, 1000)])]),
    block([(1, 1000, 100000, 10000, [(1000, 1000)])]),
    uniform_block(100000, 1, 0, 10000, [(1000, 1000)], 1),
    block([(1, 1, 100000, 1, [(1, 1000)])]),
    block([(1, 1, 0, 999, [(1, 1000)])]),
])

suite.add_many("04_structured", [
    block([(1000, 1, 0, 10000, [(height, 1000) for height in range(1, 1001)])]),
    block([(1000, 1, 0, 10000, [(height, 1000) for height in range(1000, 0, -1)])]),
    block([(1000, 3, 500, 10000, [(500, width) for width in range(1, 1001)])]),
    block([(1000, 7, 5000, 10000, [(1 + (index * 37) % 1000, 1 + (index * 53) % 1000)
                                  for index in range(1000)])]),
    block([(1000, 1, 1000, 10000, [(1000 if index % 2 == 0 else 1, 1000) for index in range(1000)])]),
    block([(1000, 5, 100, 10000, [(900 + index % 101, 500 + index % 501) for index in range(1000)])]),
    block([(1000, 1, 0, 10000, [(1 + index % 10, 1000) for index in range(1000)])]),
])

suite.add("05_adversarial", "max_shape",
          uniform_block(100000, 1000, 100000, 10000,
                        [(1000, 1000), (999, 1000)], 10))
suite.add_many("05_adversarial", [
    uniform_block(100000, 1, 100000, 1, [(1000, 1000)], 1),
    uniform_block(100000, 999, 100000, 10000, [(1, 1000), (1000, 999)], 10),
])

random_seeds = 16
for seed in range(random_seeds):
    suite.add("06_random", f"s{seed:02d}_small",
              small_random_block(random.Random(20260000 + seed * 7919), 60), seed=seed)
    suite.add("06_random", f"l{seed:02d}_large",
              large_random_block(random.Random(20265000 + seed * 7919), 10), seed=seed)

suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "max_bytes",
          uniform_block(100000, 1, 100000, 10000, [(1000, 1000)], 10))

suite.add("09_max_output", "max_lines",
          block([(100, 1, 100, 100, [(100 - index % 2, 100)]) for index in range(200)]))

suite.add_many("10_format", [
    "1\r\n1 1 0 1\r\n3 4\r\n",
    "1\n1    1  0   1\n3    4\n",
    "3\n\n1 1 0 1\n3 4\n\n1 1 1 2\n5 6\n\n1 1 0 1\n7 8\n\n",
    "  2\t\n1 1 1 3\n5 6\n1 2 3 4\n9 10\n",
])

suite.add_many("11_state", [
    block([(1, 1, 100, 1, [(100, 100)])] * 200),
    block([(1, 1, 0, 1, [(1, 100)]), (1, 1, 100, 1, [(100, 100)])] * 100),
    block([(2, 1, 100000, 10000, [(1000, 1000), (1, 1)]),
           (2, 1000, 0, 1, [(1, 1000), (1000, 1)])] * 5),
    block([(3, 1, 50000, 10000, [(1000, 1000), (500, 1000), (1, 1000)])] * 10),
])

suite.add_many("12_numeric", [
    block([(20, 1, 100000, 10000, [(1000, 1000)])]),
    block([(1, 1, 100000, 10000, [(1, 1000)])]),
    block([(1, 1, 100000, 10000, [(1, 1)])]),
    block([(21, 1, 100000, 10000, [(1000, 1000), (1, 1000)])]),
    block([(100000, 1000, 100000, 10000, [(1000, 1000)])]),
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
