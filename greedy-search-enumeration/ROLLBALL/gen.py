#!/usr/bin/env python3
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = next(
    parent for parent in (ROOT, *ROOT.parents)
    if (parent / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists()
    or (parent / "bin" / "spoj_hardcases.py").exists())
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

MAX_LINES = 200000
MAX_CENTER = 1000000
MAX_BALL = 1000


def contact_radius(center_radius, ball_radius, degrees):
    angle = math.radians(degrees)
    sine = math.sin(angle)
    cosine = math.cos(angle)
    radial_component = 2.5 * center_radius * sine * cosine
    axial_component = -center_radius * (1.0 + 2.5 * sine * sine) - cosine
    cosine_theta = (radial_component * cosine - axial_component * sine) / math.hypot(
        radial_component, axial_component)
    sine_theta = math.sqrt(max(0.0, 1.0 - cosine_theta * cosine_theta))
    return ball_radius * sine_theta


def oracle(text):
    answers = []
    for line in text.splitlines():
        parts = line.split()
        if len(parts) != 3:
            continue
        center_radius, ball_radius, degrees = map(int, parts)
        answers.append(str(math.floor(contact_radius(center_radius, ball_radius, degrees) + 0.5)))
    return "\n".join(answers) + "\n"


def write_triples(triples):
    return "\n".join(" ".join(map(str, triple)) for triple in triples) + "\n"


assert oracle("220000 100 29\n") == "46\n"
assert oracle("1001 1000 45\n") == "275\n"
assert oracle("1001 1000 30\n") == "444\n"
assert oracle("1000000 1 89\n") == "0\n"
assert oracle("200 100 30\n") == "44\n"


def random_block(rng, count):
    triples = []
    for _ in range(count):
        ball_radius = rng.randint(1, MAX_BALL)
        if rng.random() < 0.55:
            center_radius = rng.randint(ball_radius + 1, MAX_CENTER)
        else:
            upper = min(MAX_CENTER, ball_radius + rng.randint(1, 5000))
            center_radius = rng.randint(ball_radius + 1, upper)
        degrees = rng.randint(1, 89)
        triples.append((center_radius, ball_radius, degrees))
    return write_triples(triples)


def adversarial_block(ball_radius):
    triples = []
    for multiplier in (1.001, 1.01, 1.1, 2.0, 5.0, 10.0, 100.0, 1000.0, 1000000.0):
        center_radius = int(round(ball_radius * multiplier))
        center_radius = max(ball_radius + 1, min(MAX_CENTER, center_radius))
        for degrees in (1, 20, 30, 45, 60, 80, 89):
            triples.append((center_radius, ball_radius, degrees))
    return write_triples(triples)


def exhaustive_blocks():
    for ball_radius in range(1, 5):
        for offset in range(1, 6):
            triples = [(ball_radius + offset, ball_radius, degrees) for degrees in range(1, 90)]
            yield f"r{ball_radius}_o{offset}", write_triples(triples)


def max_output_block():
    triples = []
    for index in range(MAX_LINES):
        center_radius = 1001 + (index % 998999)
        degrees = 1 + (index % 2)
        triples.append((center_radius, MAX_BALL, degrees))
    return write_triples(triples)


def rounding_edge(center_radius, ball_radius):
    return min(range(1, 90), key=lambda degrees: abs((contact_radius(center_radius, ball_radius, degrees) % 1.0) - 0.5))


def numeric_edges():
    triples = []
    seen = set()
    for ball_radius in (1, 2, 7, 100, 999, 1000):
        for center_radius in (ball_radius + 1, min(MAX_CENTER, ball_radius * 2), min(MAX_CENTER, ball_radius * 1000), MAX_CENTER):
            triple = (center_radius, ball_radius, rounding_edge(center_radius, ball_radius))
            if triple not in seen:
                seen.add(triple)
                triples.append(triple)
    return triples


suite = Suite("ROLLBALL", oracle, ROOT, level=2,
              max_input_bytes=2600000, max_output_bytes=800000)
suite.sample("220000 100 29\n")
suite.add_many("02_tiny", [
    write_triples([(2, 1, 1)]),
    write_triples([(2, 1, 89)]),
    write_triples([(3, 2, 1)]),
    write_triples([(3, 2, 89)]),
    write_triples([(2, 1, 45), (3, 2, 45), (4, 3, 45)]),
])
suite.add_many("03_boundary", [
    write_triples([(MAX_CENTER, 1, 1)]),
    write_triples([(MAX_CENTER, 1, 89)]),
    write_triples([(MAX_CENTER, MAX_BALL, 1)]),
    write_triples([(MAX_CENTER, MAX_BALL, 89)]),
    write_triples([(2, 1, 1), (1001, 1000, 1), (1001, 1000, 89)]),
    write_triples([(999999, 1000, 45), (1000000, 999, 45)]),
])
suite.add_many("04_structured", [
    write_triples([(MAX_CENTER, 1, 89)] * 40),
    write_triples([(MAX_CENTER - index * 997, 1000, 45) for index in range(40)]),
    write_triples([(1001 + index * 997, 1000, 45) for index in range(40)]),
    write_triples([(500000, 500, 1 + (index % 89)) for index in range(89)]),
    write_triples([(MAX_CENTER, 1 + (index % 1000), 60) for index in range(50)]),
    write_triples([(MAX_CENTER, 1, 1), (MAX_CENTER, MAX_BALL, 89), (2, 1, 1), (1001, 1000, 89)] * 10),
])
suite.add_many("05_adversarial", [
    adversarial_block(1),
    adversarial_block(2),
    adversarial_block(500),
    adversarial_block(999),
    adversarial_block(1000),
])
suite.random_cases(random_block, seeds=32, per_seed=60)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "lines", random_block(random.Random(8801), MAX_LINES))
suite.add("09_max_output", "lines", max_output_block())
suite.add_many("10_format", [
    "220000 100 29\r\n1000000 1 89\r\n",
    "  220000   100   29  \n\n1000000 1 1\n",
    "1001 1000 45\n\n\n2000 1000 45\n",
])
suite.add_many("11_state", [
    write_triples([(1001, 1000, 45), (2000, 1000, 45), (1000000, 1000, 89), (220000, 100, 29)] * 25),
    write_triples(([(1001, 1000, 45), (2000, 1000, 45), (1000000, 1000, 89), (220000, 100, 29)] + [(2, 1, 1), (1000000, 1, 1), (500000, 500, 60), (999999, 999, 45)]) * 12),
    write_triples([(1001, 1000, 45), (2000, 1000, 45)] * 30 + [(2, 1, 1), (1000000, 1, 1)] * 30),
    write_triples([(999999, 999, 45), (500000, 500, 60)] * 40),
])
suite.add_many("12_numeric", [
    write_triples([(MAX_CENTER, 1, degrees) for degrees in range(1, 90)]),
    write_triples([(MAX_CENTER, MAX_BALL, degrees) for degrees in range(1, 90)]),
    write_triples([(ball_radius + 1, ball_radius, 45) for ball_radius in range(1, 1001)]),
])
suite.add("13_long_run", "two_hundred_thousand_lines",
          write_triples([(1001 + (index % 998999), MAX_BALL, 1 + (index % 89))
                         for index in range(MAX_LINES)]))
suite.add("14_extreme", "two_hundred_thousand_extremes",
          write_triples([((MAX_CENTER, MAX_BALL, 89) if index % 2 == 0 else (1001, 1000, 1))
                         for index in range(MAX_LINES)]))
suite.add("15_envelope", "no_newline", "220000 100 29\n1001 1000 45", raw=True)
suite.add("15_envelope", "tabs", "220000\t100\t29\n1001\t1000\t45\n", raw=True)
suite.add("15_envelope", "crlf", "2 1 1\r\n3 2 45\r\n", raw=True)
suite.add("15_envelope", "spaces", "  220000   100   29  \n\n 1001  1000  45 \n", raw=True)
suite.add("18_precision", "rounding_edges", write_triples(numeric_edges()))
suite.add("18_precision", "all_angles", write_triples([(999999, 1000, degrees) for degrees in range(1, 90)]))
suite.add("18_precision", "tight_offsets", write_triples([(1001 + offset, 1000, degrees) for offset in range(1, 20) for degrees in range(1, 90)]))
suite.skip("16_recursion", "The solution evaluates one closed-form formula per line; the statement has no nested structure.")
suite.skip("17_memory", "The formula uses constant memory; the largest allocation is the input buffer, exercised by 13_long_run.")
suite.skip("19_collision", "Values are read into scalars and no hash container is used, so collisions cannot occur.")
suite.skip("20_heuristic_trap", "The closed form gives the exact limit directly; there is no heuristic choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
