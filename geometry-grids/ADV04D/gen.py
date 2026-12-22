#!/usr/bin/env python3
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

CODE = "ADV04D"
SAMPLE = "1\n0 0 8 0 4 0 1 1\n"
TWO_PI = 2.0 * math.pi
if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)


def path_length(xA, yA, xB, yB, xC, yC, r, R):
    danger = float(r + R)
    ax, ay = xA - xC, yA - yC
    bx, by = xB - xC, yB - yC
    straight = math.hypot(xB - xA, yB - yA)
    if danger <= 0.0:
        return straight
    distA = math.hypot(ax, ay)
    distB = math.hypot(bx, by)
    vx, vy = bx - ax, by - ay
    quadA = vx * vx + vy * vy
    quadB = 2.0 * (ax * vx + ay * vy)
    quadC = ax * ax + ay * ay - danger * danger
    touches = False
    if quadA > 0.0:
        disc = quadB * quadB - 4.0 * quadA * quadC
        if disc >= 0.0:
            root = math.sqrt(disc)
            tLow = (-quadB - root) / (2.0 * quadA)
            tHigh = (-quadB + root) / (2.0 * quadA)
            if tLow <= 1.0 and tHigh >= 0.0:
                touches = True
    if not touches:
        return straight
    thetaA = math.atan2(ay, ax)
    thetaB = math.atan2(by, bx)
    alphaA = math.acos(min(1.0, danger / distA))
    alphaB = math.acos(min(1.0, danger / distB))
    tangentA = math.sqrt(max(0.0, distA * distA - danger * danger))
    tangentB = math.sqrt(max(0.0, distB * distB - danger * danger))
    best = None
    for sideA in (1.0, -1.0):
        angleA = thetaA + sideA * alphaA
        for sideB in (1.0, -1.0):
            angleB = thetaB + sideB * alphaB
            delta = (angleB - angleA) % TWO_PI
            arc = min(delta, TWO_PI - delta)
            total = tangentA + tangentB + danger * arc
            if best is None or total < best:
                best = total
    return best


def oracle(text):
    tokens = text.split()
    cursor = 0
    caseCount = int(tokens[cursor])
    cursor += 1
    lines = []
    for _ in range(caseCount):
        values = [int(tokens[cursor + index]) for index in range(8)]
        cursor += 8
        lines.append(f"{path_length(*values):.2f}")
    return "\n".join(lines) + "\n"


def block(rows):
    return str(len(rows)) + "\n" + "".join(
        " ".join(str(value) for value in row) + "\n" for row in rows)


def random_case(rng):
    while True:
        xC = rng.randint(-1000, 1000)
        yC = rng.randint(-1000, 1000)
        xA = rng.randint(-1000, 1000)
        yA = rng.randint(-1000, 1000)
        xB = rng.randint(-1000, 1000)
        yB = rng.randint(-1000, 1000)
        distA = math.hypot(xA - xC, yA - yC)
        distB = math.hypot(xB - xC, yB - yC)
        cap = min(distA, distB)
        if cap > 1.0:
            break
    mode = rng.random()
    if mode < 0.25:
        danger = rng.uniform(0.0, min(cap * 0.98, 2000.0))
    elif mode < 0.75:
        danger = rng.uniform(0.0, cap * 0.98)
    else:
        danger = cap * rng.uniform(0.90, 0.98)
    danger = min(danger, 2000.0)
    whole = int(danger)
    low = max(0, whole - 1000)
    high = min(1000, whole)
    r = rng.randint(low, high) if high >= low else 0
    R = whole - r
    if rng.random() < 0.15:
        r, R = 0, 0
    return [xA, yA, xB, yB, xC, yC, r, R]


def random_block(rng, count):
    return block([random_case(rng) for _ in range(count)])


def exhaustive_inputs():
    rows = []
    for xA in (-2, 0, 2):
        for yA in (-2, 0, 2):
            for xB in (-2, 0, 2):
                for yB in (-2, 0, 2):
                    for xC in (-2, 0, 2):
                        for yC in (-2, 0, 2):
                            for r in (0, 1):
                                for R in (0, 1):
                                    danger = r + R
                                    distA = math.hypot(xA - xC, yA - yC)
                                    distB = math.hypot(xB - xC, yB - yC)
                                    if distA > danger and distB > danger:
                                        rows.append([xA, yA, xB, yB, xC, yC, r, R])
    chunks = [rows[start:start + 500] for start in range(0, len(rows), 500)]
    return [(f"grid_{index:02d}", block(chunk)) for index, chunk in enumerate(chunks)]


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=42000, max_output_bytes=8000)

    assert oracle(SAMPLE) == "9.02\n"
    assert oracle("1\n0 0 3 4 100 100 0 0\n") == "5.00\n"
    assert oracle("1\n0 5 10 5 5 0 5 0\n") == "10.00\n"
    assert oracle("1\n-10 0 10 0 0 0 0 5\n") == "22.56\n"

    suite.sample(SAMPLE)

    suite.add_many("02_tiny", [
        "1\n5 5 5 5 0 0 0 0\n",
        "1\n0 0 3 4 0 0 0 0\n",
        "1\n3 4 3 -4 0 0 2 2\n",
        "1\n7 7 9 9 5 5 0 1\n",
        "2\n0 0 5 0 0 0 0 0\n5 0 0 0 0 0 0 0\n",
    ])

    suite.add_many("03_boundary", [
        "1\n-1000 -1000 1000 1000 -1000 1000 0 0\n",
        "1\n-1000 1000 1000 -1000 1000 1000 1000 1000\n",
        "1\n0 1000 0 -1000 0 0 500 499\n",
        "1\n3 4 4 -3 0 0 2 2\n",
        "1\n3 4 -3 -4 0 0 1 3\n",
        "2\n-1000 0 1000 0 0 0 499 500\n0 -1000 0 1000 0 0 500 0\n",
    ])

    suite.add_many("04_structured", [
        "1\n-500 0 500 0 0 0 250 249\n",
        "1\n0 0 0 0 0 0 0 0\n",
        "4\n0 0 8 0 4 0 1 1\n8 0 0 0 4 0 1 1\n0 0 8 0 4 0 1 1\n8 0 0 0 4 0 1 1\n",
        "3\n-100 -100 100 100 0 0 50 50\n100 100 -100 -100 0 0 50 50\n100 -100 -100 100 0 0 50 50\n",
        "3\n10 10 20 10 15 10 3 3\n10 10 20 10 15 10 3 1\n10 10 20 10 15 10 1 3\n",
        "3\n500 500 501 501 500 501 0 0\n-500 -500 -499 -499 -500 -499 0 0\n0 0 1 1 1 0 0 0\n",
    ])

    suite.add_many("05_adversarial", [
        "1\n-1000 0 1000 0 0 0 999 0\n",
        "1\n-1000 -1000 1000 1000 -1000 1000 1000 999\n",
        "1\n3 4 -3 4 0 0 2 2\n",
        "1\n1000 1000 1000 -1000 0 0 500 500\n",
        "1\n0 0 1000 0 500 -1 1 0\n",
        "1\n-999 1 999 1 0 0 999 0\n",
    ])

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    max_input_row = [-1000, -100, -100, -1000, -1000, -1000, 400, 400]
    suite.add("08_max_input", "thousand_full_lines", block([max_input_row] * 1000))

    max_output_row = [-1000, 0, 1000, 0, 0, 0, 500, 499]
    suite.add("09_max_output", "thousand_long_answers", block([max_output_row] * 1000))

    suite.add_many("10_format", [
        "1\n\n0 0 8 0 4 0 1 1\n",
        "1\n  0   0  8  0  4  0  1  1  \n",
        "2\n0 0 8 0 4 0 1 1\n\n5 5 9 9 7 7 2 2\n",
        "1\r\n0 0 8 0 4 0 1 1\r\n",
        "3\n0 0 8 0 4 0 1 1\n0 0 8 0 4 0 1 1\n0 0 8 0 4 0 1 1\n",
    ])

    suite.add_many("11_state", [
        block([[0, 0, 8, 0, 4, 0, 1, 1]] * 2),
        block([[0, 0, 8, 0, 4, 0, 1, 1], [5, 5, 9, 9, 7, 7, 2, 2],
               [0, 0, 8, 0, 4, 0, 1, 1], [5, 5, 9, 9, 7, 7, 2, 2]]),
        block([[-700, 300, 700, -300, 0, 0, 450, 250]] * 500),
    ])

    suite.add_many("12_numeric", [
        "1\n-1000 -1000 1000 1000 0 0 0 0\n",
        "1\n-1000 -1000 1000 1000 -1000 1000 999 1000\n",
        "1\n4 3 4 -3 0 0 2 2\n",
        "2\n-1000 0 1000 0 0 0 999 0\n0 -1000 0 1000 0 0 0 999\n",
        "1\n-1 -1 1 1 0 0 0 0\n",
    ])

    suite.add("13_long_run", "thousand_heavy_cases",
              block([[-1000, -1000, 1000, 1000, 0, 0, 700, 713]] * 1000))

    suite.add("14_extreme", "combined_maxima",
              block([[-1000, -1000, 1000, 1000, -1000, 1000, 1000, 999]] * 1000))

    suite.add("15_envelope", "no_trailing_newline", "1\n0 0 8 0 4 0 1 1", raw=True)
    suite.add("15_envelope", "leading_zeros", "1\n000 000 0008 000 0004 000 001 001\n")
    suite.add("15_envelope", "tabs", "1\n0\t0\t8\t0\t4\t0\t1\t1\n")
    suite.add("15_envelope", "carriage_returns", "2\r\n0 0 8 0 4 0 1 1\r\n5 5 9 9 7 7 2 2\r\n")
    suite.add("15_envelope", "trailing_spaces", "1\n0 0 8 0 4 0 1 1   \n")
    suite.add("15_envelope", "blank_separators", "\n\n1\n\n0 0 8 0 4 0 1 1\n\n")
    suite.add("15_envelope", "huge_token", "1\n" + "0" * 30000 + " 0 8 0 4 0 1 1\n")

    precision_rng = random.Random(4242)
    suite.add_many("18_precision", [
        "1\n0 0 3 4 100 100 0 0\n",
        "1\n0 5 10 5 5 0 5 0\n",
        "1\n0 0 6 8 0 0 0 0\n",
        "1\n-10 0 10 0 0 0 0 5\n",
        "1\n0 0 100 0 50 30 10 20\n",
        "1\n0 0 100 0 50 1 0 1\n",
        block([random_case(precision_rng) for _ in range(400)]),
    ])

    suite.skip("16_recursion",
               "The statement has one flat list of T test cases; the program is a single loop with no recursion.")
    suite.skip("17_memory",
               "The statement bounds only T and coordinates; the program keeps one input buffer of about 42 KB and a few scalars.")
    suite.skip("19_collision",
               "The program reads integers into scalars and keeps no hash container, so collisions cannot occur.")
    suite.skip("20_heuristic_trap",
               "The geometry is solved exactly in closed form; there is no greedy or approximate choice to trap.")

    report = suite.write()
    print(f"generated {report['case_count']} cases "
          f"with {report['random_seed_count']} seeds "
          f"({report['total_input_bytes']}B in, {report['total_output_bytes']}B out)")


if __name__ == "__main__":
    main()
