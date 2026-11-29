#!/usr/bin/env python3
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def parse_ints(text):
    return [int(token) for token in text.split()]


def oracle(text):
    tokens = parse_ints(text)
    cursor = 0
    route_count = tokens[cursor]
    cursor += 1
    lines = []
    for route_number in range(1, route_count + 1):
        stop_count = tokens[cursor]
        cursor += 1
        prefix = [0]
        for _ in range(stop_count - 1):
            prefix.append(prefix[-1] + tokens[cursor])
            cursor += 1
        best_sum = 0
        best_start = 0
        best_end = 0
        min_prefix = 0
        min_index = 0
        for end in range(1, stop_count):
            candidate = prefix[end] - min_prefix
            length = end - min_index
            best_length = best_end - best_start
            if candidate > best_sum or (candidate == best_sum and candidate > 0 and
                                        (length > best_length or
                                         (length == best_length and min_index < best_start))):
                best_sum = candidate
                best_start = min_index
                best_end = end
            if prefix[end] < min_prefix:
                min_prefix = prefix[end]
                min_index = end
        if best_sum > 0:
            lines.append("The nicest part of route %d is between stops %d and %d" %
                         (route_number, best_start + 1, best_end + 1))
        else:
            lines.append("Route %d has no nice parts" % route_number)
    return "\n".join(lines) + "\n" if lines else ""


def brute(text):
    tokens = parse_ints(text)
    cursor = 0
    route_count = tokens[cursor]
    cursor += 1
    lines = []
    for route_number in range(1, route_count + 1):
        stop_count = tokens[cursor]
        cursor += 1
        prefix = [0]
        for _ in range(stop_count - 1):
            prefix.append(prefix[-1] + tokens[cursor])
            cursor += 1
        best_sum = 0
        best_start = 0
        best_end = 0
        for start in range(stop_count - 1):
            for end in range(start + 1, stop_count):
                candidate = prefix[end] - prefix[start]
                length = end - start
                best_length = best_end - best_start
                if candidate > best_sum or (candidate == best_sum and candidate > 0 and
                                            (length > best_length or
                                             (length == best_length and start < best_start))):
                    best_sum = candidate
                    best_start = start
                    best_end = end
        if best_sum > 0:
            lines.append("The nicest part of route %d is between stops %d and %d" %
                         (route_number, best_start + 1, best_end + 1))
        else:
            lines.append("Route %d has no nice parts" % route_number)
    return "\n".join(lines) + "\n" if lines else ""


def as_input(routes):
    parts = [str(len(routes))]
    for roads in routes:
        parts.append(str(len(roads) + 1))
        parts.extend(str(value) for value in roads)
    return "\n".join(parts) + "\n"


SAMPLE_IN = ("3\n3\n-1\n6\n10\n4\n-5\n4\n-3\n4\n4\n-4\n4\n-5\n4\n-2\n-3\n-4\n")
SAMPLE_OUT = ("The nicest part of route 1 is between stops 2 and 3\n"
              "The nicest part of route 2 is between stops 3 and 9\n"
              "Route 3 has no nice parts\n")

assert oracle(SAMPLE_IN) == SAMPLE_OUT
assert brute(SAMPLE_IN) == SAMPLE_OUT
assert oracle(as_input([[1, 2, 3]])) == "The nicest part of route 1 is between stops 1 and 4\n"
assert oracle(as_input([[1, -1, 1]])) == "The nicest part of route 1 is between stops 1 and 4\n"
assert oracle(as_input([[-2, -3]])) == "Route 1 has no nice parts\n"

rng = random.Random(20261129)
for trial in range(200):
    small = [[rng.randint(-5, 5) for _ in range(rng.randint(1, 7))] for _ in range(3)]
    text = as_input(small)
    assert oracle(text) == brute(text)


def write(name, routes, input_text=None, output_text=None):
    if input_text is None:
        input_text = as_input(routes)
    if output_text is None:
        output_text = oracle(input_text)
    (ROOT / "in" / (name + ".txt")).write_text(input_text)
    (ROOT / "out" / (name + ".out")).write_text(output_text)


(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)

write("1_sample", [], SAMPLE_IN, SAMPLE_OUT)
write("2_edges", [
    [-1], [1], [-1, -2], [1000], [-1000], [0], [5, -5, 5], [-1, 1000, -1],
    [1000, -1000, 1000, -1000, 1000],
])
wide = []
for base in (-1000, 0, 1000):
    wide.append([base] * 99999)
    wide.append([base if index % 2 == 0 else -base for index in range(99999)])
write("3_wide", wide)
write("4_random", [[rng.randint(-1000, 1000) for _ in range(rng.randint(1, 500))]
                   for _ in range(40)])
write("5_io", [[rng.randint(-1000, 1000) for _ in range(30)] for _ in range(20000)])
