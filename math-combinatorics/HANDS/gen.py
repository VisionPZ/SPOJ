#!/usr/bin/env python3
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = (
    "5\n"
    "00:00\n03:00\n\n"
    "00:00\n00:10\n\n"
    "06:00\n12:00\n\n"
    "11:59\n12:01\n\n"
    "00:00\n12:00\n"
)


def fmt(minutes):
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def overlaps(start, end):
    return (11 * end) // 720 - (11 * start) // 720


def brute(start, end):
    count = 0
    for k in range(23):
        if 11 * start < 720 * k <= 11 * end:
            count += 1
    return count


for start in range(0, 1440, 7):
    for end in range(start + 1, 1440, 13):
        assert overlaps(start, end) == brute(start, end), (start, end)
generator = random.Random(20261214)
for _ in range(500):
    start = generator.randint(0, 1438)
    end = generator.randint(start + 1, 1439)
    assert overlaps(start, end) == brute(start, end), (start, end)

TIME = re.compile(r"(\d{1,2}):(\d{2})")


def oracle(text):
    t = int(text.split()[0])
    times = TIME.findall(text)
    lines = []
    for index in range(t):
        start = int(times[2 * index][0]) * 60 + int(times[2 * index][1])
        end = int(times[2 * index + 1][0]) * 60 + int(times[2 * index + 1][1])
        lines.append(str(overlaps(start, end)))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "2\n0\n6\n1\n11\n"


def document(cases):
    text = f"{len(cases)}\n"
    for start, end in cases:
        text += f"{fmt(start)}\n{fmt(end)}\n"
    return text


generator = random.Random(20261214)
MAX_CASES = []
for _ in range(100000):
    start = generator.randint(0, 1438)
    end = generator.randint(start + 1, 1439)
    MAX_CASES.append((start, end))
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(0, 1439)] * 100000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("HANDS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(0, 1)]),
    document([(720, 721)]),
    document([(1438, 1439)]),
    document([(0, 10)]),
])
suite.add_many("03_boundary", [
    document([(0, 1439)]),
    document([(0, 720)]),
    document([(720, 1439)]),
    document([(719, 720)]),
    document([(720, 721), (719, 720)]),
    document([(1438, 1439), (719, 720)]),
])
suite.add_many("04_structured", [
    document([(h * 60, h * 60 + 59) for h in range(24)]),
    document([(h * 60 + 59, h * 60 + 60) for h in range(23)]),
    document([(m, m + 30) for m in range(0, 1410, 30)]),
    document([(m, 1439 - m) for m in range(0, 720, 10)]),
])
suite.add_many("05_adversarial", [
    document([(0, 1), (0, 65), (0, 66), (0, 720)]),
    document([(720, 721), (720, 1080), (720, 1439)]),
    document([(719, 720), (1, 720), (700, 720)]),
    document([(718, 722), (719, 721), (0, 2)]),
])
suite.random_cases(lambda rng, count: document(
    [(lambda s: (s, rng.randint(s + 1, 1439)))(rng.randint(0, 1438))
     for _ in range(rng.randint(1, count))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    special = [0, 1, 65, 66, 359, 360, 719, 720, 1079, 1080, 1438, 1439]
    cases = [(a, b) for a in special for b in special if a < b]
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])
    hourly = [h * 60 for h in range(24)]
    cases = [(a, b) for a in hourly for b in hourly if a < b]
    for index in range(0, len(cases), 25):
        yield f"h{index:03d}", document(cases[index:index + 25])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "random_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "full_range", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "2\n00:00\n03:00\n\n12:00\n12:01\n\n",
    "2\r\n00:00\r\n03:00\r\n\r\n00:00\r\n00:10\r\n\r\n",
    " 2 \n 00:00 \n 03:00 \n\n 11:59 \n 12:01 \n",
    "1\n00:00\t03:00\n",
])
suite.add_many("11_state", [
    document([(0, 720)] * 3),
    document([(720, 1439), (0, 720)]),
    document([(719, 721), (718, 722)]),
])
suite.add_many("12_numeric", [
    document([(0, 1439)] * 3),
    document([(1438, 1439), (0, 1)]),
    document([(0, 720), (720, 1439)]),
])
suite.add("13_long_run", "many_tiny", document([(0, 1)] * 100000))
suite.add("14_extreme", "combined_maxima",
          document([(0, 1439), (1, 1438), (719, 721)] * 33333 + [(0, 1439)]))
suite.add("15_envelope", "no_final_newline", "1\n00:00\n03:00", raw=True)
suite.add("15_envelope", "crlf", "1\r\n00:00\r\n03:00\r\n", raw=True)
suite.add("15_envelope", "tabs", "1\n\t00:00\t03:00\t\n", raw=True)
suite.skip("16_recursion", "there is no recursion: the answer is one integer division difference")
suite.skip("17_memory", "constant memory: four small integers per test case, no allocation")
precision = []
for k in (1, 2, 5, 6, 10, 11, 15, 21):
    low = (720 * k) // 11
    for pair in ((low - 1, low), (low, low + 1)):
        if 0 <= pair[0] < pair[1] <= 1439 and pair not in precision:
            precision.append(pair)
suite.add("18_precision", "overlap_edges", document(precision))
suite.skip("19_collision", "no hashing or keyed containers are used anywhere in this arithmetic")
suite.add("20_heuristic_trap", "float_traps", document([
    (0, 1439), (720, 1439), (1, 720), (360, 1080), (0, 719), (719, 1439),
]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
