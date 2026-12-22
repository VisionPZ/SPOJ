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

CODE = "CHEFJUN"
SAMPLE = "8\n0 0\n1 0\n1 1\n0 1\n3 3\n-3 -3\n-1 2\n0 -3\n"
SAMPLE_OUTPUT = "1\n1\n0\n0\n1\n1\n2\n2\n"
MAX_COORD = 2000000
SMALL_PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
WITNESSES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)


def number_at(x, y):
    ring = max(abs(x), abs(y))
    if ring == 0:
        return 0
    side_squared = 4 * ring * ring
    if x == ring and y != -ring:
        return (2 * ring - 1) * (2 * ring - 1) + (y + ring - 1)
    if y == ring:
        return side_squared - ring - x
    if x == -ring:
        return side_squared + (ring - y)
    return side_squared + 3 * ring + x


def is_prime(value):
    if value < 2:
        return False
    for prime in SMALL_PRIMES:
        if value % prime == 0:
            return value == prime
    odd_part = value - 1
    power_of_two = 0
    while odd_part % 2 == 0:
        odd_part //= 2
        power_of_two += 1
    for witness in WITNESSES:
        if witness % value == 0:
            continue
        residue = pow(witness, odd_part, value)
        if residue == 1 or residue == value - 1:
            continue
        for _ in range(power_of_two - 1):
            residue = residue * residue % value
            if residue == value - 1:
                break
        else:
            return False
    return True


def nearest_black_distance(x, y):
    best = None
    radius = 4
    while True:
        for dx in range(-radius, radius + 1):
            for dy in range(-radius, radius + 1):
                distance = abs(dx) + abs(dy)
                if best is not None and distance >= best:
                    continue
                if is_prime(number_at(x + dx, y + dy)):
                    best = distance
        if best is not None and radius >= best:
            return best
        radius *= 2


def oracle(text):
    tokens = text.split()
    cursor = 0
    count = int(tokens[cursor])
    cursor += 1
    answers = []
    for _ in range(count):
        x = int(tokens[cursor])
        y = int(tokens[cursor + 1])
        cursor += 2
        answers.append(str(nearest_black_distance(x, y)))
    return "\n".join(answers) + "\n"


def block(pairs):
    return str(len(pairs)) + "\n" + "".join(f"{x} {y}\n" for x, y in pairs)


def simulated_numbers(ring_limit):
    positions = {(0, 0): 0}
    x = 0
    y = 0
    value = 0
    segment = 1
    directions = ((1, 0), (0, 1), (-1, 0), (0, -1))
    direction_index = 0
    while segment <= ring_limit:
        for _ in range(2):
            dx, dy = directions[direction_index % 4]
            for _ in range(segment):
                x += dx
                y += dy
                value += 1
                positions[(x, y)] = value
            direction_index += 1
        segment += 1
    return positions


def brute_nearest(x, y):
    distance = 0
    while True:
        for dx in range(-distance, distance + 1):
            remainder = distance - abs(dx)
            offsets = {remainder, -remainder}
            for dy in offsets:
                if is_prime(number_at(x + dx, y + dy)):
                    return distance
        distance += 1


def random_block(rng, per_seed):
    pairs = []
    for index in range(per_seed):
        mode = index % 4
        if mode == 0:
            pairs.append((rng.randint(-MAX_COORD, MAX_COORD), rng.randint(-MAX_COORD, MAX_COORD)))
        elif mode == 1:
            pairs.append((rng.randint(-10, 10), rng.randint(-10, 10)))
        elif mode == 2:
            pairs.append((rng.choice([-MAX_COORD, MAX_COORD, 0]), rng.randint(-MAX_COORD, MAX_COORD)))
        else:
            pairs.append((rng.randint(-100000, 100000), rng.randint(-100000, 100000)))
    return block(pairs)


def exhaustive_inputs():
    pairs = [(x, y) for x in range(-3, 4) for y in range(-3, 4)]
    return [("small_box", block(pairs))]


DESERT_POINTS = [
    (-1757362, -1579452), (1372561, 961593), (611839, -419056),
    (-1568178, 1888845), (1114370, 1453565), (-89067, -1700239),
    (798139, 418975), (-564510, -1929350), (-304672, 1603232),
    (1922396, 829340), (1276740, 768870), (963102, 1428809),
    (-1634775, -1115335),
]

MAX_INPUT_PAIRS = [
    (MAX_COORD if index % 2 == 0 else -MAX_COORD,
     MAX_COORD if (index // 2) % 2 == 0 else -MAX_COORD)
    for index in range(500)
]
MAX_INPUT_TEXT = block(MAX_INPUT_PAIRS)

desert_rng = random.Random(4242)
MAX_OUTPUT_PAIRS = [
    (DESERT_POINTS[index % len(DESERT_POINTS)][0] + desert_rng.randint(-3, 3),
     DESERT_POINTS[index % len(DESERT_POINTS)][1] + desert_rng.randint(-3, 3))
    for index in range(500)
]
MAX_OUTPUT_TEXT = block(MAX_OUTPUT_PAIRS)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT_TEXT)

LONG_RUN_PAIRS = [
    ((123456, -654321), (-999999, 888888), (2000000, 0), (-1, 2000000), (54321, 987654))[index % 5]
    for index in range(500)
]

EXTREME_PAIRS = [
    (MAX_COORD - (index * 37) % 1000 if index % 2 == 0 else -MAX_COORD + (index * 37) % 1000,
     -MAX_COORD + (index * 53) % 1000 if index % 3 else MAX_COORD - (index * 53) % 1000)
    for index in range(500)
]

assert oracle(SAMPLE) == SAMPLE_OUTPUT
for position, value in simulated_numbers(6).items():
    assert number_at(*position) == value, position
sieve_limit = 200000
sieve = [True] * sieve_limit
sieve[0] = sieve[1] = False
for start in range(2, int(sieve_limit ** 0.5) + 1):
    if sieve[start]:
        for multiple in range(start * start, sieve_limit, start):
            sieve[multiple] = False
for value in range(sieve_limit):
    assert is_prime(value) == sieve[value], value
for x in range(-4, 5):
    for y in range(-4, 5):
        assert nearest_black_distance(x, y) == brute_nearest(x, y), (x, y)

suite = Suite(CODE, oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT_TEXT.encode()),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode()))

suite.sample(SAMPLE)

suite.add("02_tiny", "single_origin", block([(0, 0)]))
suite.add("02_tiny", "single_east", block([(1, 0)]))
suite.add("02_tiny", "neighbour_pair", block([(0, 1), (1, 1)]))
suite.add("02_tiny", "negative_one", block([(-1, -1)]))

suite.add("03_boundary", "max_corner", block([(MAX_COORD, MAX_COORD)]))
suite.add("03_boundary", "min_corner", block([(-MAX_COORD, -MAX_COORD)]))
suite.add("03_boundary", "mixed_corners", block([(MAX_COORD, -MAX_COORD), (-MAX_COORD, MAX_COORD)]))
suite.add("03_boundary", "axis_edges", block([(MAX_COORD, 0), (-MAX_COORD, 0), (0, MAX_COORD), (0, -MAX_COORD)]))

suite.add("04_structured", "axis_walk", block([(value, 0) for value in range(-8, 9)]))
suite.add("04_structured", "diagonal_walk", block([(value, value) for value in range(-8, 9)]))
suite.add("04_structured", "anti_diagonal", block([(value, -value) for value in range(-8, 9)]))
suite.add("04_structured", "same_ring", block(
    [(5, y) for y in range(-5, 6)] + [(x, 5) for x in range(-5, 5)] +
    [(-5, y) for y in range(4, -6, -1)] + [(x, -5) for x in range(-4, 5)]))
suite.add("04_structured", "alternating", block(
    [(30 if index % 2 else -30, -30 if index % 2 else 30) for index in range(20)]))

suite.add("05_adversarial", "prime_desert", block(DESERT_POINTS))
suite.add("05_adversarial", "desert_repeated", block(DESERT_POINTS * 2))
suite.add("05_adversarial", "desert_near_corner", block(
    [(px, py) for px, py in DESERT_POINTS[:6]] + [(MAX_COORD, MAX_COORD), (-MAX_COORD, -MAX_COORD)]))

suite.random_cases(random_block, seeds=32, per_seed=200)

suite.exhaustive_cases(exhaustive_inputs)

suite.add("08_max_input", "five_hundred_extremes", MAX_INPUT_TEXT)
suite.add("09_max_output", "five_hundred_desert", MAX_OUTPUT_TEXT, expected=MAX_OUTPUT_EXPECTED)

suite.add("10_format", "extra_spaces", " 3 \n 0  0 \n 1 0 \n -3  3 \n")
suite.add("10_format", "tabs", "3\n0\t0\n1\t0\n-3\t3\n")
suite.add("10_format", "carriage_returns", "3\r\n0 0\r\n1 0\r\n-3 3\r\n")
suite.add("10_format", "blank_lines", "\n3\n\n0 0\n\n1 0\n-3 3\n\n")
suite.add("10_format", "leading_zeros", "2\n000 000\n-0007 0005\n")

suite.add("11_state", "repeat_same", block([(7, -3)] * 5))
suite.add("11_state", "mixed_blocks", block([(7, -3), (-2, 4), (7, -3), (-2, 4), (7, -3)]))
suite.add("11_state", "long_repeat", block([(100, 200)] * 50))

suite.add("12_numeric", "extreme_corners", block(
    [(MAX_COORD, -MAX_COORD), (-MAX_COORD, MAX_COORD),
     (MAX_COORD, MAX_COORD), (-MAX_COORD, -MAX_COORD)]))
suite.add("12_numeric", "large_ring_mix", block(
    [(MAX_COORD, value) for value in (-MAX_COORD, -1, 0, 1, MAX_COORD)] +
    [(value, MAX_COORD) for value in (-MAX_COORD, -1, 0, 1)]))
suite.add("12_numeric", "near_zero_signs", block(
    [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)]))

suite.add("13_long_run", "five_cycle_repeated", block(LONG_RUN_PAIRS))
suite.add("14_extreme", "combined_maxima", block(EXTREME_PAIRS))

suite.add("15_envelope", "no_trailing_newline", "1\n5 5", raw=True)
suite.add("15_envelope", "carriage_returns", "2\r\n5 5\r\n-5 -5\r\n")
suite.add("15_envelope", "tabs", "2\t5\t5\t-5\t-5\n")
suite.add("15_envelope", "leading_zeros", "2\n0000000005 0005\n-000000 0010\n")
suite.add("15_envelope", "trailing_spaces", "1\n5 5   \n")
suite.add("15_envelope", "huge_token", "1\n" + "0" * 200 + "5 5\n")

suite.skip("16_recursion",
           "the spiral walk and the Miller-Rabin test run in flat loops; the statement defines no recursive structure")
suite.skip("17_memory",
           "the program keeps one input buffer and no per-case tables; the statement's 1536 MB bound is never approached")
suite.skip("18_precision",
           "all arithmetic is exact 64-bit integer work; the statement has no floating point")
suite.skip("19_collision",
           "the program uses no hash container; a coordinate maps to its number through a closed-form expression")
suite.skip("20_heuristic_trap",
           "the nearest-square search is exact and exhaustive by distance; there is no greedy choice to trap")

report = suite.write()
print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")
