#!/usr/bin/env python3
import itertools
import math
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

INFINITY = 1e30


def dp_case(segments):
    count = len(segments)
    endpoint_count = count * 2
    distance = [[0.0] * endpoint_count for _ in range(endpoint_count)]
    for first in range(endpoint_count):
        for second in range(endpoint_count):
            first_x, first_y = segments[first // 2][first % 2]
            second_x, second_y = segments[second // 2][second % 2]
            distance[first][second] = math.hypot(first_x - second_x, first_y - second_y)
    original = sum(distance[2 * index][2 * index + 1] for index in range(count))
    mask_count = 1 << count
    state = [INFINITY] * (mask_count * endpoint_count * 2)
    for index in range(count):
        base = ((1 << index) * endpoint_count + index) * 2
        state[base] = 0.0
        state[base + 1] = 0.0
    full_mask = mask_count - 1
    for mask in range(1, mask_count):
        for last in range(count):
            if not (mask >> last) & 1:
                continue
            base = (mask * endpoint_count + last) * 2
            for free_end in (0, 1):
                current = state[base + free_end]
                if current >= INFINITY:
                    continue
                free_endpoint = last * 2 + free_end
                for following in range(count):
                    bit = 1 << following
                    if mask & bit:
                        continue
                    next_base = ((mask | bit) * endpoint_count + following) * 2
                    candidate = current + distance[free_endpoint][following * 2]
                    if candidate < state[next_base + 1]:
                        state[next_base + 1] = candidate
                    candidate = current + distance[free_endpoint][following * 2 + 1]
                    if candidate < state[next_base]:
                        state[next_base] = candidate
    best = min(state[(full_mask * endpoint_count + last) * 2 + free_end]
               for last in range(count) for free_end in (0, 1))
    return original + best


def permutation_case(segments):
    count = len(segments)
    original = sum(math.hypot(first[0] - second[0], first[1] - second[1])
                   for first, second in segments)
    best = INFINITY
    for order in itertools.permutations(range(count)):
        costs = [0.0, 0.0]
        for position in range(count - 1):
            current = order[position]
            following = order[position + 1]
            updated = [INFINITY, INFINITY]
            for free_end in range(2):
                for joining_end in range(2):
                    candidate = costs[free_end] + math.hypot(
                        segments[current][free_end][0] - segments[following][joining_end][0],
                        segments[current][free_end][1] - segments[following][joining_end][1])
                    other_end = 1 - joining_end
                    if candidate < updated[other_end]:
                        updated[other_end] = candidate
            costs = updated
        best = min(best, original + min(costs))
    return best


def oracle(text):
    tokens = text.split()
    position = 0
    answers = []
    case_number = 0
    while position < len(tokens):
        count = int(tokens[position])
        position += 1
        if count == 0:
            break
        case_number += 1
        segments = []
        for _ in range(count):
            first = (float(tokens[position]), float(tokens[position + 1]))
            second = (float(tokens[position + 2]), float(tokens[position + 3]))
            position += 4
            segments.append((first, second))
        value = permutation_case(segments) if count <= 6 else dp_case(segments)
        answers.append(f"Case {case_number}: {value:.5f}")
    return "".join(answer + "\n" for answer in answers)


SAMPLE_IN = """4
0 1 0 9
10 1 10 9
1 0 9 0
1 10 9 10
2
1.2 3.4 5.6 7.8
5.6 3.4 1.2 7.8
0
"""
SAMPLE_OUT = """Case 1: 36.24264
Case 2: 16.84508
"""
assert oracle(SAMPLE_IN) == SAMPLE_OUT
assert oracle("2\n0 0 1 0\n0 1 1 1\n0\n") == "Case 1: 3.00000\n"
assert oracle("2\n0 0 2 0\n0 2 2 2\n0\n") == "Case 1: 6.00000\n"
assert abs(permutation_case([((0.0, 0.0), (1.0, 0.0)), ((0.0, 1.0), (1.0, 1.0))]) - dp_case([((0.0, 0.0), (1.0, 0.0)), ((0.0, 1.0), (1.0, 1.0))])) < 1e-9


def case_text(cases):
    lines = []
    for segments in cases:
        lines.append(str(len(segments)))
        for first, second in segments:
            lines.append(f"{first[0]} {first[1]} {second[0]} {second[1]}")
    lines.append("0")
    return "\n".join(lines) + "\n"


def random_segments(rng, count, limit=100, fraction=False):
    segments = []
    for _ in range(count):
        values = []
        for _ in range(4):
            value = rng.randint(-limit, limit)
            if fraction:
                value += rng.choice([0.0, 0.25, 0.5, 0.75])
            values.append(value)
        segments.append(((values[0], values[1]), (values[2], values[3])))
    return segments


def main():
    cases = []

    def add(cls, label, text, expected=None, seed="", raw=False):
        cases.append((cls, label, text, expected, seed, raw))

    add("01_sample", "sample", SAMPLE_IN, SAMPLE_OUT, raw=True)
    add("02_tiny", "two_bars", case_text([random_segments(random.Random(1), 2)]))
    add("02_tiny", "three_bars", case_text([random_segments(random.Random(2), 3)]))
    add("02_tiny", "cross", case_text([ [((0.0, 0.0), (2.0, 0.0)), ((1.0, -1.0), (1.0, 1.0))] ]))
    add("02_tiny", "touch", case_text([ [((0.0, 0.0), (1.0, 0.0)), ((1.0, 0.0), (2.0, 0.0))] ]))

    add("03_boundary", "corners", case_text([ [((-100.0, -100.0), (100.0, 100.0)),
                                               ((-100.0, 100.0), (100.0, -100.0))] ]))
    add("03_boundary", "max_coords", case_text([ [((100.0, 100.0), (100.0, 100.0)),
                                                  ((-100.0, -100.0), (-100.0, -100.0))] ]))
    add("03_boundary", "zero_length", case_text([ [((0.0, 0.0), (0.0, 0.0)), ((3.0, 4.0), (3.0, 4.0))] ]))
    add("03_boundary", "fourteen", case_text([random_segments(random.Random(3), 14, 100, True)]))

    add("04_structured", "parallel", case_text([ [((float(index), 0.0), (float(index), 10.0)) for index in range(5)] ]))
    add("04_structured", "grid", case_text([ [((float(column * 10), float(row * 10)), (float(column * 10 + 5), float(row * 10 + 5)))
                                               for row in range(3) for column in range(3)] ]))
    add("04_structured", "repeated", case_text([ [((0.0, 0.0), (1.0, 1.0))] * 6 ]))
    add("04_structured", "zigzag", case_text([ [((float(index), 0.0), (float(index + 1), 1.0 if index % 2 else -1.0)) for index in range(8)] ]))
    add("04_structured", "nested", case_text([ [((float(index), float(index)), (float(10 - index), float(10 - index))) for index in range(1, 8)] ]))

    add("05_adversarial", "far_apart", case_text([ [((float(-100 + index * 25), -100.0), (float(-100 + index * 25 + 10), 100.0)) for index in range(8)] ]))
    add("05_adversarial", "many_short", case_text([ [((float(index * 2), 0.0), (float(index * 2 + 1), 0.0)) for index in range(14)] ]))
    add("05_adversarial", "fourteen", case_text([random_segments(random.Random(4), 14)]))
    add("05_adversarial", "star", case_text([ [((0.0, 0.0), (100.0 * math.cos(2 * math.pi * index / 14), 100.0 * math.sin(2 * math.pi * index / 14))) for index in range(14)] ]))

    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        block = [random_segments(rng, rng.randint(2, 8), 100, True) for _ in range(200)]
        add("06_random", f"s{seed:02d}", case_text(block), seed=seed)

    exhaustive = []
    for values in itertools.product([0.0, 1.0], repeat=4):
        exhaustive.append(([((values[0], values[1]), (values[2], values[3]))]))
    for chunk in range(0, len(exhaustive), 64):
        add("07_exhaustive", f"pairs{chunk:02d}", case_text(exhaustive[chunk:chunk + 64]))

    add("08_max_input", "many_small", case_text([random_segments(random.Random(5), 3, 100, True) for _ in range(2000)]))
    add("09_max_output", "many_lines", case_text([random_segments(random.Random(6), 3, 100, True) for _ in range(2000)]))
    add("10_format", "blank_lines", "\n2\n0 0 1 0\n1 1 2 1\n\n3\n0 0 1 1\n2 2 3 3\n4 4 5 5\n0\n", raw=True)
    add("10_format", "spaces", "2\n 0 0 1 0 \n 1 1 2 1\n3\n 0 0 1 1\n 2 2 3 3\n 4 4 5 5\n0\n", raw=True)
    add("10_format", "crlf", "2\r\n0 0 1 0\r\n1 1 2 1\r\n3\r\n0 0 1 1\r\n2 2 3 3\r\n4 4 5 5\r\n0\r\n", raw=True)
    add("11_state", "repeat", case_text([random_segments(random.Random(7), 5)] * 20))
    add("11_state", "mixed", case_text([random_segments(random.Random(8), 3), random_segments(random.Random(9), 6)] * 10))
    add("12_numeric", "fractions", case_text([ [((0.1, 0.2), (0.3, 0.4)), ((0.5, 0.6), (0.7, 0.8))] ]))
    add("12_numeric", "thin", case_text([ [((0.0, 0.0), (0.00001, 0.0)), ((100.0, 100.0), (100.00001, 100.0))] ]))
    add("13_long_run", "thirty_fourteen", case_text([random_segments(random.Random(10 + index), 14) for index in range(30)]))
    add("14_extreme", "thirty_fourteen", case_text([random_segments(random.Random(100 + index), 14, 100, True) for index in range(30)]))
    add("15_envelope", "no_newline", "2\n0 0 1 0\n1 1 2 1", raw=True)
    add("15_envelope", "tabs", "2\n0\t0\t1\t0\n1\t1\t2\t1\n0\n", raw=True)
    add("15_envelope", "leading_zeros", "2\n00.0 00.0 01.0 00.0\n01.0 01.0 02.0 01.0\n0\n", raw=True)
    add("15_envelope", "scientific", "2\n0e0 0e0 1e0 0e0\n1e0 1e0 2e0 1e0\n0\n", raw=True)
    add("17_memory", "max_fourteen", case_text([random_segments(random.Random(11), 14)]))
    add("18_precision", "rounding", case_text([ [((0.0, 0.0), (0.33333, 0.0)), ((0.33333, 0.0), (0.66666, 0.0))] ]))
    add("18_precision", "long_chain", case_text([ [((float(index) * 0.1, 0.0), (float(index + 1) * 0.1, 0.0)) for index in range(14)] ]))
    add("20_heuristic_trap", "greedy_fails", case_text([ [((0.0, 0.0), (1.0, 0.0)), ((0.0, 10.0), (1.0, 10.0)), ((100.0, 0.0), (101.0, 0.0))] ]))

    expected_outputs = []
    for cls, label, text, expected, seed, raw in cases:
        if expected is None:
            expected = oracle(text)
        expected_outputs.append(expected)
    max_input = max(len(text.encode("utf-8")) for (cls, _, text, _, _, _), value in zip(cases, expected_outputs) if cls == "08_max_input")
    max_output = max(len(value.encode("utf-8")) for (cls, _, _, _, _, _), value in zip(cases, expected_outputs) if cls == "09_max_output")

    suite = Suite("LINE", oracle, ROOT, level=2,
                  max_input_bytes=max_input, max_output_bytes=max_output)
    for (cls, label, text, expected, seed, raw), computed in zip(cases, expected_outputs):
        suite.add(cls, label, text, seed=seed,
                  expected=expected if expected is not None else computed, raw=raw)
    suite.skip("16_recursion", "The subset dynamic program is iterative; the statement exposes no recursive structure.")
    suite.skip("19_collision", "The solution uses flat arrays and no hash container.")

    report = suite.write()
    print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")


if __name__ == "__main__":
    main()
