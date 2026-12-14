#!/usr/bin/env python3
import random
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = """1
1 1 1 2 2 3
19 18 20 70 70
17.33 15 16.66 66 70.66
ab ab ab 0 100
ab ab 10 78 78
17 18.33 19.5 64 87
14 8 ab 60 45
"""


def mark(token):
    try:
        return Fraction(token)
    except (ValueError, ZeroDivisionError):
        return Fraction(0)


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    count = int(tokens[0])
    position = 1
    lines = []
    for _ in range(count):
        credits = [int(tokens[position + i]) for i in range(6)]
        position += 6
        weighted = 0
        credit_sum = 0
        failed = False
        for i in range(6):
            marks = [mark(tokens[position + j]) for j in range(5)]
            position += 5
            best2 = sum(marks[:3]) - min(marks[:3])
            total = best2 * Fraction(45, 40) + marks[3] / 2
            attendance = marks[4]
            if attendance < 51:
                total += 5
            elif attendance < 61:
                total += 4
            elif attendance < 71:
                total += 3
            elif attendance < 81:
                total += 2
            elif attendance < 91:
                total += 1
            if total >= 91:
                points = 10
            elif total >= 81:
                points = 9
            elif total >= 71:
                points = 8
            elif total >= 61:
                points = 7
            elif total > 50:
                points = 6
            elif total == 50:
                points = 5
            else:
                points = 0
            if points == 0:
                failed = True
            weighted += credits[i] * points
            credit_sum += credits[i]
        gpa = weighted / credit_sum if credit_sum else 0.0
        lines.append(f"{'FAILED' if failed else 'PASSED'}, {gpa:.2f}")
    return "\n".join(lines) + ("\n" if lines else "")


assert oracle(SAMPLE) == "FAILED, 6.30\n"


def document(students):
    parts = [str(len(students))]
    for credits, subjects in students:
        parts.append(" ".join(str(c) for c in credits))
        for marks in subjects:
            parts.append(" ".join(str(m) for m in marks))
    return "\n".join(parts) + "\n"


def uniform(credits, assessment, final, attendance):
    return (credits, [(assessment, assessment, assessment, final, attendance)
                      for _ in range(6)])


def at_total(credits, target, attendance=0):
    final = 2 * (target - 45)
    return (credits, [(20, 20, 0, final, attendance) for _ in range(6)])


def random_student(rng):
    credits = [rng.randint(1, 6) for _ in range(6)]
    subjects = []
    for _ in range(6):
        marks = []
        for _ in range(3):
            roll = rng.random()
            if roll < 0.05:
                marks.append("ab")
            elif roll < 0.5:
                marks.append(str(rng.randint(0, 20)))
            else:
                marks.append(f"{rng.uniform(0, 20):.2f}")
        final = rng.choice([str(rng.randint(0, 100)), f"{rng.uniform(0, 100):.2f}"])
        attendance = rng.choice([str(rng.randint(0, 100)), f"{rng.uniform(0, 100):.2f}"])
        subjects.append((marks[0], marks[1], marks[2], final, attendance))
    return (credits, subjects)


def max_document(seed, count):
    rng = random.Random(seed)
    return document([random_student(rng) for _ in range(count)])


MAX_INPUT = max_document(20261214, 20000)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_INPUT = max_document(771113, 20000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT_INPUT)

suite = Suite("GPA1", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document([]),
    document([uniform([1, 1, 1, 1, 1, 1], 0, 0, 0)]),
    document([uniform([1, 1, 1, 1, 1, 1], 20, 100, 100)]),
    document([uniform([1, 1, 1, 1, 1, 1], "ab", 0, 100)]),
])

boundary_totals = [49.5, 50, 50.5, 60.5, 61, 70.5, 71, 80.5, 81, 90.5, 91]
suite.add("03_boundary", "points_ladder",
          document([at_total([1, 1, 1, 1, 1, 1], target) for target in boundary_totals]))

attendance_crossings = []
for threshold, base in ((51, 46), (61, 57), (71, 68), (81, 79), (91, 90)):
    final = 2 * (base - 45)
    for attendance in (threshold - 0.01, threshold):
        attendance_crossings.append(
            ([2, 2, 2, 2, 2, 2],
             [(20, 20, 0, final, f"{attendance:.2f}") for _ in range(6)]))
suite.add("03_boundary", "attendance_crossing", document(attendance_crossings))

ladder = [0, 50.99, 51, 60.99, 61, 70.99, 71, 80.99, 81, 90.99, 91, 100]
suite.add("03_boundary", "attendance_ladder",
          document([([3, 3, 3, 3, 3, 3],
                     [(16, 16, 16, 100, p) for _ in range(6)]) for p in ladder]))

suite.add_many("04_structured", [
    document([uniform([6, 5, 4, 3, 2, 1], 20, 100, 100)]),
    document([uniform([6, 5, 4, 3, 2, 1], 0, 0, 0)]),
    document([([1, 2, 3, 4, 5, 6], [(1, 2, 3, 90, 80)] * 6),
              ([1, 2, 3, 4, 5, 6], [(3, 2, 1, 90, 80)] * 6),
              ([1, 2, 3, 4, 5, 6], [(2, 1, 3, 90, 80)] * 6)]),
    document([uniform([2, 2, 2, 2, 2, 2], 10, 10, 10)]),
    document([([1, 1, 1, 1, 1, 1], [("ab", 20, 20, 100, 100) if i % 2 else
                                   (20, 20, "ab", 100, 0) for i in range(6)])]),
])

suite.add_many("05_adversarial", [
    document([([1, 1, 1, 1, 1, 1], [(20, 0, 20, 100, 100)] * 6)]),
    document([([1, 1, 1, 1, 1, 1], [("ab", 20, 20, 100, 100)] * 6)]),
    document([([1, 1, 1, 1, 1, 1], [(20, 20, "ab", 100, 100)] * 6)]),
    document([([1, 1, 1, 1, 1, 1], [(0, 20, 20, 100, 100)] * 6)]),
    document([([4, 4, 4, 4, 4, 4], [(20, 20, 20, 100, 100)] * 5 +
               [(20, 20, 20, 0, 0)])]),
    document([uniform([5, 5, 5, 5, 5, 5], 20, 0, 100)]),
    document([uniform([3, 1, 4, 1, 5, 9], 18, 40, 50.99)]),
    document([uniform([3, 1, 4, 1, 5, 9], 18, 40, 51)]),
])

suite.random_cases(lambda rng, count: document(
    [random_student(rng) for _ in range(rng.randint(1, 8))]), seeds=32, per_seed=20)

for start in range(0, 101, 10):
    values = list(range(start, min(start + 10, 101)))
    suite.add("07_exhaustive", f"final_{start:03d}", document(
        [uniform([1, 1, 1, 1, 1, 1], 10, value, 100) for value in values]))

for start in range(0, 101, 10):
    values = list(range(start, min(start + 10, 101)))
    suite.add("07_exhaustive", f"attendance_{start:03d}", document(
        [uniform([2, 2, 2, 2, 2, 2], 10, 50, value) for value in values]))

triples = [(a, b, c) for a in (0, 10, 20) for b in (0, 10, 20) for c in (0, 10, 20)]
for start in range(0, len(triples), 9):
    chunk = triples[start:start + 9]
    suite.add("07_exhaustive", f"assessments_{start:03d}", document(
        [([3, 3, 3, 3, 3, 3], [(a, b, c, 50, 100)] * 6) for a, b, c in chunk]))

suite.add("08_max_input", "twenty_thousand", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "twenty_thousand_alt", MAX_OUTPUT_INPUT,
          expected=MAX_OUTPUT_EXPECTED)

format_students = [uniform([1, 1, 1, 1, 1, 1], 20, 100, 100),
                   uniform([2, 3, 4, 5, 6, 7], 10, 50, 70)]
format_document = document(format_students)
suite.add_many("10_format", [
    "\n\n" + format_document + "\n\n",
    format_document.replace(" ", "\t"),
])
suite.add("10_format", "crlf", format_document.replace("\n", "\r\n"), raw=True)
suite.add("10_format", "no_final_newline", format_document[:-1], raw=True)
suite.add("10_format", "trailing_spaces", format_document.replace("\n", "  \n"), raw=True)

repeat_student = uniform([1, 2, 3, 4, 5, 6], 17, 60, 70)
other_student = uniform([6, 5, 4, 3, 2, 1], 5, 90, 80)
suite.add_many("11_state", [
    document([repeat_student, repeat_student]),
    document([repeat_student, other_student, repeat_student]),
    document([uniform([1, 1, 1, 1, 1, 1], "ab", 0, 100),
              uniform([1, 1, 1, 1, 1, 1], 20, 100, 100)]),
])

suite.add_many("12_numeric", [
    document([uniform([1000000000] * 6, 20, 100, 100)]),
    document([uniform([1, 2, 3, 4, 5, 6], "19.99", "99.99", "99.99")]),
    document([uniform([1, 2, 3, 4, 5, 6], "0.01", 0, 0)]),
    document([uniform([0, 0, 0, 0, 0, 1], 20, 100, 100)]),
    document([uniform([1, 1, 1, 1, 1, 1], "19.999999", "99.999999", "90.999999")]),
    document([uniform([1, 1, 1, 1, 1, 1], 20, 100, 0),
              uniform([1, 1, 1, 1, 1, 1], 20, 100, 100)]),
])

long_run = [uniform([1, 2, 3, 4, 5, 6], 18, 70, 70) if i % 2 else
            uniform([6, 5, 4, 3, 2, 1], 12, 80, 80) for i in range(5000)]
suite.add("13_long_run", "five_thousand", document(long_run))

extreme_rng = random.Random(424242)
extreme_students = []
for i in range(20000):
    if i % 3 == 0:
        extreme_students.append(uniform([1000000000] * 6, 20, 100, 100))
    elif i % 3 == 1:
        extreme_students.append(uniform([1] * 6, "ab", 0, 0))
    else:
        extreme_students.append(random_student(extreme_rng))
suite.add("14_extreme", "combined", document(extreme_students))

zeros = "1\n01 01 01 01 01 01\n" + "020 020 020 0100 0100\n" * 6
suite.add_many("15_envelope", [
    zeros,
    "\n\n2\n\n1 1 1 1 1 1\n\n" + "20 20 20 100 100\n" * 6 +
    "\n2 2 2 2 2 2\n" + " 10 10 10 50 50\n" * 6,
    " 1 \n 1  1  1  1  1  1 \n" + " 20  20 20  100 100 \n" * 6,
])

tie_credits = [3, 1, 1, 1, 1, 1]
suite.add("18_precision", "gpa_ties", document([
    (tie_credits, [(20, 20, 20, 100, 100)] * 5 + [(20, 20, 0, 10, 0)]),
    (tie_credits, [(20, 20, 20, 100, 100)] * 5 + [(20, 20, 0, 32, 0)]),
    (tie_credits, [(20, 20, 20, 100, 100)] * 5 + [(20, 20, 0, 72, 0)]),
]))
suite.add_many("18_precision", [
    document([([1, 1, 1, 1, 1, 1], [("15.99", "16.01", 20, 28, 0)] * 6)]),
    document([([1, 1, 1, 1, 1, 1], [("15.98", "16.01", 20, 28, 0)] * 6)]),
    document([uniform([1, 1, 1, 1, 1, 1], "19.99", 100, "90.99")]),
    document([uniform([1, 1, 1, 1, 1, 1], 19, 63, "70.66")]),
])

suite.add_many("20_heuristic_trap", [
    document([([1, 1, 1, 1, 1, 1], [(20, 20, 0, 100, 100)] * 6)]),
    document([([1, 1, 1, 1, 1, 1], [("ab", "ab", "ab", 100, 100)] * 6)]),
    document([([1, 1, 1, 1, 1, 1], [(0, 20, 20, 92, 91)] * 6)]),
])

suite.skip("16_recursion", "the solution is a flat loop over students and subjects, with no recursion")
suite.skip("17_memory", "only one student's six subjects are held at a time, so memory stays constant")
suite.skip("19_collision", "the solution uses no hashing or keyed containers, only fixed arrays")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes "
      f"({report['max_input_bytes']}B in, {report['max_output_bytes']}B out)")
