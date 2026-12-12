#!/usr/bin/env python3
import datetime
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

SAMPLE = "3\n11 1 2012\n12 1 2012\n13 1 2012\n"

NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
FIRST = datetime.date(2012, 1, 11)
LAST = datetime.date(3000, 12, 31)


def day_name(day, month, year):
    return NAMES[datetime.date(year, month, day).weekday()]


def zeller(day, month, year):
    if month < 3:
        month += 12
        year -= 1
    weekday = (day + 13 * (month + 1) // 5 + year % 100
               + year % 100 // 4 + year // 400 + 5 * (year // 100)) % 7
    return ["Saturday", "Sunday", "Monday", "Tuesday", "Wednesday",
            "Thursday", "Friday"][weekday]


current = FIRST
while current <= datetime.date(2013, 1, 10):
    assert day_name(current.day, current.month, current.year) == zeller(
        current.day, current.month, current.year), current
    current += datetime.timedelta(days=1)

assert day_name(11, 1, 2012) == "Wednesday"


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        day = int(tokens[position])
        month = int(tokens[position + 1])
        year = int(tokens[position + 2])
        position += 3
        lines.append(day_name(day, month, year))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Wednesday\nThursday\nFriday\n"


def document(cases):
    text = f"{len(cases)}\n"
    for day, month, year in cases:
        text += f"{day} {month} {year}\n"
    return text


def random_date(rng):
    span = (LAST - FIRST).days
    chosen = FIRST + datetime.timedelta(days=rng.randint(0, span))
    return (chosen.day, chosen.month, chosen.year)


def random_document(rng, count=None):
    total = rng.randint(1, 100) if count is None else rng.randint(1, count)
    return document([random_date(rng) for _ in range(total)])


MAX_INPUT = document([(31, 12, 3000)] * 100)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([(11, 1, 2012)] * 100)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_OUTPUT_EXPECTED.encode("ascii")) == 1000

suite = Suite("CODEIT03", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(11, 1, 2012)]),
    document([(12, 1, 2012)]),
    document([(29, 2, 2012)]),
    document([(31, 12, 3000)]),
])
suite.add_many("03_boundary", [
    document([(11, 1, 2012), (31, 12, 3000)]),
    document([(28, 2, 2012), (29, 2, 2012), (1, 3, 2012)]),
    document([(28, 2, 2100), (1, 3, 2100)]),
    document([(29, 2, 2400), (1, 3, 2400)]),
    document([(31, 1, 2012), (1, 2, 2012)]),
    document([(30, 4, 2012), (1, 5, 2012)]),
    document([(1, 1, 2013), (31, 12, 2012)]),
])
suite.add_many("04_structured", [
    document([(11 + index, 1, 2012) for index in range(0, 8)]),
    document([(11 + index, 1, 2012) for index in range(7, -1, -1)]),
    document([(11, 1, 2012)] * 6),
    document([(11, 1, 2012), (11, 1, 2012), (12, 1, 2012), (12, 1, 2012)]),
    document([(11, 1, 2012), (31, 12, 3000)] * 4),
    document([(day, 6, 2015) for day in range(1, 13)]),
])
suite.add_many("05_adversarial", [
    document([(31, 12, 2012), (1, 1, 2013)]),
    document([(29, 2, 2012), (28, 2, 2012)]),
    document([(31, 12, 3000), (1, 1, 3000)]),
    document([(31, 12, 2099), (1, 1, 2100)]),
    document([(30, 12, 2012), (31, 12, 2012)]),
    document([(13, 1, 2012), (14, 1, 2012), (15, 1, 2012)]),
])

suite.random_cases(lambda rng, count: random_document(rng), seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = []
    day = datetime.date(2012, 1, 11)
    while day.year == 2012:
        cases.append((day.day, day.month, day.year))
        day += datetime.timedelta(days=1)
    for index in range(0, len(cases), 10):
        yield f"y2012_{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_max_dates", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "hundred_wednesdays", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 2 \n 11  1  2012 \n 12 1 2012 \n",
    "2\r\n11 1 2012\r\n12 1 2012\r\n",
    "2\n11\t1\t2012\n12\t1\t2012\n",
    "\n\n2\n\n11 1 2012\n\n12 1 2012\n\n",
    "1\n11 1 2012   \n",
])
suite.add_many("11_state", [
    document([(11, 1, 2012)] * 3),
    document([(11, 1, 2012), (31, 12, 3000)] * 5),
    document([(31, 12, 3000), (11, 1, 2012)] * 5),
    document([(11, 1, 2012)] * 50 + [(31, 12, 3000)] * 50),
])
suite.add_many("12_numeric", [
    document([(29, 2, 2400), (28, 2, 2400)]),
    document([(28, 2, 2100), (28, 2, 2400)]),
    document([(31, 12, 3000), (31, 1, 3000), (31, 3, 2999)]),
    document([(31, 12, 2999), (31, 12, 3000)]),
])
suite.add("13_long_run", "same_date_hundred", document([(15, 8, 2500)] * 100))
suite.add("14_extreme", "alternating_limits",
          document([(31, 12, 3000) if index % 2 else (11, 1, 2012)
                    for index in range(100)]))
suite.add("15_envelope", "no_final_newline", "1\n11 1 2012", raw=True)
suite.add("15_envelope", "leading_zeros", "2\n011 01 2012\n012 1 2012\n")
suite.add("15_envelope", "tabs_and_crlf", "1\r\n11\t1\t2012\r\n")
suite.skip("16_recursion", "there is no recursion or chain: each date is one arithmetic pass")
suite.skip("17_memory", "the whole state is three integers, so nothing large is allocated")
suite.skip("18_precision", "calendar arithmetic uses small integers far below 32-bit limits")
suite.skip("19_collision", "no hashing, map or set is used, only array indexing by weekday")
suite.skip("20_heuristic_trap", "the calendar formula is exact for every valid date, with no greedy step")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
