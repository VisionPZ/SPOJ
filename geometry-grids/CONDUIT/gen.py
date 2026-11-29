#!/usr/bin/env python3
import random
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def line_key(first, second):
    x1, y1 = first
    x2, y2 = second
    coeff_a = y2 - y1
    coeff_b = x1 - x2
    coeff_c = -(coeff_a * x1 + coeff_b * y1)
    pivot = coeff_a if coeff_a != 0 else coeff_b
    return (coeff_a / pivot, coeff_b / pivot, coeff_c / pivot)


def interval(first, second):
    x1, y1 = first
    x2, y2 = second
    if x1 == x2:
        return min(y1, y2), max(y1, y2)
    return min(x1, x2), max(x1, x2)


def oracle(text):
    tokens = text.split()
    cursor = 0
    answers = []
    while cursor < len(tokens):
        segment_count = int(tokens[cursor]); cursor += 1
        if segment_count == 0:
            break
        endpoints = []
        for _ in range(segment_count):
            values = [Fraction(tokens[cursor + offset]) for offset in range(4)]
            cursor += 4
            endpoints.append(((values[0], values[1]), (values[2], values[3])))
        parent = list(range(segment_count))
        def find(node):
            while parent[node] != node:
                parent[node] = parent[parent[node]]
                node = parent[node]
            return node
        def union(first, second):
            first_root = find(first)
            second_root = find(second)
            if first_root != second_root:
                parent[first_root] = second_root
        keys = [line_key(*segment) for segment in endpoints]
        spans = [interval(*segment) for segment in endpoints]
        for first in range(segment_count):
            for second in range(first + 1, segment_count):
                if keys[first] != keys[second]:
                    continue
                if spans[first][0] <= spans[second][1] and spans[second][0] <= spans[first][1]:
                    union(first, second)
        answers.append(str(len({find(index) for index in range(segment_count)})))
    return "\n".join(answers) + "\n"


def sweep_solution(text):
    tokens = text.split()
    cursor = 0
    answers = []
    while cursor < len(tokens):
        segment_count = int(tokens[cursor]); cursor += 1
        if segment_count == 0:
            break
        records = []
        for _ in range(segment_count):
            values = [Fraction(tokens[cursor + offset]) for offset in range(4)]
            cursor += 4
            first = (values[0], values[1])
            second = (values[2], values[3])
            records.append((line_key(first, second),) + interval(first, second))
        records.sort()
        drawn = 0
        previous_key = None
        covered_until = None
        for key, low, high in records:
            if key != previous_key or low > covered_until:
                drawn += 1
                covered_until = high
                previous_key = key
            elif high > covered_until:
                covered_until = high
        answers.append(str(drawn))
    return "\n".join(answers) + "\n"


def render(blocks):
    pieces = []
    for segments in blocks:
        pieces.append(str(len(segments)))
        pieces.extend(" ".join(str(value) for value in segment) for segment in segments)
    return "\n".join(pieces) + "\n0\n"


def write(name, blocks):
    text = render(blocks)
    (ROOT / "in" / f"{name}.txt").write_text(text)
    (ROOT / "out" / f"{name}.out").write_text(oracle(text))


SAMPLE_INPUT = """3
1.0 10.0 3.0 14.0
0.0 0.0 20.0 20.0
10.0 28.0 2.0 12.0
2
0.0 0.0 1.0 1.0
1.0 1.0 2.15 2.15
2
0.0 0.0 1.0 1.0
1.0 1.0 2.15 2.16
0
"""
SAMPLE_OUTPUT = "2\n1\n2\n"

assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
assert sweep_solution(SAMPLE_INPUT) == SAMPLE_OUTPUT
assert oracle(render([[(0, 0, 1, 1)]])) == "1\n"
assert oracle(render([[(0, 0, 1, 0), (1, 0, 2, 0)]])) == "1\n"
assert oracle(render([[(0, 0, 1, 0), (2, 0, 3, 0)]])) == "2\n"
assert oracle(render([[(0, 0, 1, 1), (0, 1, 1, 0)]])) == "2\n"

check_rng = random.Random(2026)
for _ in range(400):
    count = check_rng.randint(1, 8)
    segments = []
    for _ in range(count):
        base = check_rng.randint(0, 20)
        slope = check_rng.randint(0, 3)
        first = check_rng.randint(0, 10)
        second = first + check_rng.randint(1, 6)
        if check_rng.random() < 0.5:
            segments.append((f"{base + first}.00", f"{slope * first}.00",
                             f"{base + second}.00", f"{slope * second}.00"))
        else:
            x_value = check_rng.randint(0, 20)
            segments.append((f"{x_value}.00", f"{first}.00",
                             f"{x_value}.00", f"{second}.00"))
    text = render([segments])
    assert oracle(text) == sweep_solution(text), (text, oracle(text), sweep_solution(text))


def decimal_text(value):
    return f"{value / 100:.2f}"


def random_segments(rng, count):
    result = []
    for _ in range(count):
        x1 = rng.randint(0, 100100)
        y1 = rng.randint(0, 100100)
        x2 = rng.randint(0, 100100)
        y2 = rng.randint(0, 100100)
        if x1 == x2 and y1 == y2:
            x2 = (x2 + 100) % 100101
        result.append((decimal_text(x1), decimal_text(y1), decimal_text(x2), decimal_text(y2)))
    return result


(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)
(ROOT / "in" / "1_sample.txt").write_text(SAMPLE_INPUT)
(ROOT / "out" / "1_sample.out").write_text(SAMPLE_OUTPUT)

write("2_edges", [
    [(decimal_text(0), decimal_text(0), decimal_text(100), decimal_text(100))],
    [(decimal_text(0), decimal_text(0), decimal_text(100), decimal_text(0)),
     (decimal_text(100), decimal_text(0), decimal_text(200), decimal_text(0))],
    [(decimal_text(0), decimal_text(0), decimal_text(100), decimal_text(0)),
     (decimal_text(200), decimal_text(0), decimal_text(300), decimal_text(0))],
    [(decimal_text(0), decimal_text(0), decimal_text(100), decimal_text(100)),
     (decimal_text(0), decimal_text(100), decimal_text(100), decimal_text(0)),
     (decimal_text(50), decimal_text(25), decimal_text(150), decimal_text(125))],
])

wide_rng = random.Random(8765)
chain_blocks = []
for _ in range(6):
    base = wide_rng.randint(0, 900)
    slope = wide_rng.randint(1, 3)
    chain = []
    cursor_value = base
    for index in range(40):
        next_value = cursor_value + wide_rng.randint(1, 10)
        if next_value > 1000:
            break
        if index % 3 == 0:
            next_value = cursor_value
        if next_value == cursor_value:
            next_value += 1
        chain.append((decimal_text(cursor_value * 100), decimal_text(slope * cursor_value * 100),
                      decimal_text(next_value * 100), decimal_text(slope * next_value * 100)))
        cursor_value = next_value
    chain_blocks.append(chain)
for _ in range(6):
    chain_blocks.append(random_segments(wide_rng, 100))
write("3_wide", chain_blocks)

random_rng = random.Random(404040)
write("4_random", [random_segments(random_rng, random_rng.randint(2, 60)) for _ in range(30)])

io_rng = random.Random(777777)
write("5_io", [random_segments(io_rng, 2) for _ in range(30000)])
