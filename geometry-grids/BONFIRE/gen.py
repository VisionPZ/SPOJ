#!/usr/bin/env python3
import random
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CIRCLE = Fraction(360)


def parse(text):
    tokens = text.split()
    cursor = 0
    blocks = []
    while cursor < len(tokens):
        speed = Fraction(tokens[cursor]); cursor += 1
        if speed == -1:
            break
        count = int(tokens[cursor]); cursor += 1
        events = []
        for _ in range(count):
            moment = Fraction(tokens[cursor]); cursor += 1
            location = Fraction(tokens[cursor]); cursor += 1
            events.append((moment, location))
        blocks.append((speed, events))
    return blocks


def arcs(speed, events, moment):
    result = []
    for start, location in events:
        if start <= moment:
            reach = speed * (moment - start)
            left = location - reach
            right = location + reach
            for shift in (-1, 0, 1, 2):
                result.append((left + shift * CIRCLE, right + shift * CIRCLE))
    result.sort()
    return result


def covered(speed, events, moment):
    pointer = Fraction(0)
    for left, right in arcs(speed, events, moment):
        if left > pointer:
            return False
        if right > pointer:
            pointer = right
        if pointer >= CIRCLE:
            return True
    return False


def gaps_at(speed, events, moment):
    result = []
    pointer = Fraction(0)
    for left, right in arcs(speed, events, moment):
        if right <= 0 or left >= CIRCLE:
            continue
        if left > pointer:
            result.append((pointer, min(left, CIRCLE)))
        if right > pointer:
            pointer = right
        if pointer >= CIRCLE:
            break
    if pointer < CIRCLE:
        result.append((pointer, CIRCLE))
    return result


def rounded(value):
    return (value * 1000 + Fraction(1, 2)).__floor__()


def fixed(value):
    sign = "-" if value < 0 else ""
    absolute = abs(value)
    return f"{sign}{absolute // 1000}.{absolute % 1000:03d}"


def oracle(text):
    answers = []
    for speed, events in parse(text):
        low = min(moment for moment, _ in events)
        high = max(moment for moment, _ in events) + CIRCLE / speed + 1
        for _ in range(80):
            middle = (low + high) / 2
            if covered(speed, events, middle):
                high = middle
            else:
                low = middle
        last_moment = high.limit_denominator(10 ** 8)
        if not covered(speed, events, last_moment):
            last_moment = high
        left_ends = set()
        right_ends = []
        for start, location in events:
            if start <= last_moment:
                reach = speed * (last_moment - start)
                left_ends.add((location - reach) % CIRCLE)
                right_ends.append((location + reach) % CIRCLE)
        locations = sorted(point for point in right_ends if point in left_ends)
        locations = [point for point in locations if min(
            start + abs(((point - location + CIRCLE / 2) % CIRCLE) - CIRCLE / 2) / speed
            for start, location in events) == last_moment]
        if not locations:
            just_before = last_moment - Fraction(1, 10 ** 12)
            for first, second in gaps_at(speed, events, just_before):
                locations.append(first % CIRCLE)
                locations.append(second % CIRCLE)
        if not locations:
            locations = [point % CIRCLE for _, point in events]
        chosen = min(locations)
        if chosen > 180:
            chosen -= CIRCLE
        answers.append(f"{fixed(rounded(last_moment))} {fixed(rounded(chosen))}")
    return "\n".join(answers) + "\n"


def brute(text):
    answers = []
    for speed, events in parse(text):
        candidates = []
        for moment, location in events:
            for shift in (-1, 0, 1):
                candidates.append(location + shift * CIRCLE)
                candidates.append(location + shift * CIRCLE + CIRCLE / 2)
        for first_index, (first_moment, first_location) in enumerate(events):
            for second_moment, second_location in events:
                for shift in (-1, 0, 1):
                    candidates.append((first_location + second_location + shift * CIRCLE +
                                       speed * (second_moment - first_moment)) / 2)
        best_moment = Fraction(-1)
        best_point = Fraction(0)
        for point in candidates:
            arrival = min(moment + abs(((point - location + CIRCLE / 2) % CIRCLE) - CIRCLE / 2) / speed
                          for moment, location in events)
            normalized = point % CIRCLE
            if arrival > best_moment or (arrival == best_moment and normalized < best_point):
                best_moment = arrival
                best_point = normalized
        if best_point > 180:
            best_point -= CIRCLE
        answers.append(f"{fixed(rounded(best_moment))} {fixed(rounded(best_point))}")
    return "\n".join(answers) + "\n"


def decimal(value):
    value = Fraction(value)
    hundredths = value * 100
    sign = "-" if hundredths < 0 else ""
    absolute = abs(hundredths)
    assert absolute.denominator == 1, value
    return f"{sign}{absolute.numerator // 100}.{absolute.numerator % 100:02d}"


def render(blocks):
    pieces = []
    for speed, events in blocks:
        pieces.append(decimal(speed))
        pieces.append(str(len(events)))
        pieces.extend(f"{decimal(moment)} {decimal(location)}" for moment, location in events)
        pieces.append("")
    pieces.append("-1")
    return "\n".join(pieces) + "\n"


def write(name, blocks):
    text = render(blocks)
    (ROOT / "in" / f"{name}.txt").write_text(text)
    (ROOT / "out" / f"{name}.out").write_text(oracle(text))


SAMPLE_INPUT = """2
2
1 90
1 -90

10.0
3
1 40
2 45
6 -80

-1
"""
SAMPLE_OUTPUT = "46.000 0.000\n15.500 -175.000\n"

assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
assert oracle(render([(10, [(1, 0)])])) == "19.000 180.000\n"
assert oracle(render([(2, [(1, 90), (1, -90)])])) == "46.000 0.000\n"
assert oracle(render([(5, [(1, 10), (1, 10), (3, 10)])])) == "37.000 -170.000\n"

check_rng = random.Random(8888)
for _ in range(120):
    speed = Fraction(check_rng.randint(1, 20), check_rng.choice([1, 2, 4]))
    events = []
    for _ in range(check_rng.randint(1, 5)):
        moment = Fraction(check_rng.randint(1, 20), check_rng.choice([1, 2, 4]))
        location = Fraction(check_rng.randint(-180, 180), 1)
        events.append((moment, location))
    text = render([(speed, events)])
    assert oracle(text) == brute(text), (text, oracle(text), brute(text))

(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)
(ROOT / "in" / "1_sample.txt").write_text(SAMPLE_INPUT)
(ROOT / "out" / "1_sample.out").write_text(SAMPLE_OUTPUT)

write("2_edges", [
    (10, [(1, 0)]),
    (5, [(1, 10), (1, 10), (3, 10)]),
    (2, [(1, 90), (1, -90)]),
    (3.5, [(0.5, 180), (2.25, -179.5)]),
    (1, [(1, -20), (2, 0), (3, 20), (4, 40)]),
])

wide_rng = random.Random(2468)
wide_events = [(Fraction(wide_rng.randint(1, 100), 10), Fraction(wide_rng.randint(-18000, 18000), 100))
               for _ in range(5000)]
write("3_wide", [(Fraction(2), wide_events), (Fraction(10), wide_events)])

random_rng = random.Random(13579)
write("4_random", [(Fraction(random_rng.randint(1, 1000), 100),
                   [(Fraction(random_rng.randint(1, 1000), 100),
                     Fraction(random_rng.randint(-18000, 18000), 100))
                    for _ in range(random_rng.randint(1, 200))]) for _ in range(20)])

io_rng = random.Random(24680)
write("5_io", [(Fraction(io_rng.randint(1, 100), 10),
               [(Fraction(io_rng.randint(1, 1000), 100),
                 Fraction(io_rng.randint(-18000, 18000), 100))
                for _ in range(5000)]) for _ in range(10)])
