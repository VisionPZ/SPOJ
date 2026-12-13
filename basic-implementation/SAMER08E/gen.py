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

FIRST = datetime.date(1900, 1, 1)
LAST = datetime.date(2100, 12, 31)
SPAN = (LAST - FIRST).days
MAX_CONSUMPTION = 1000000
MAX_READINGS = 1000

SAMPLE = """5
9 9 1979 440
29 10 1979 458
30 10 1979 470
1 11 1979 480
2 11 1979 483
3
5 5 2000 6780
6 5 2001 7795
7 5 2002 8201
8
28 2 1978 112
1 3 1978 113
28 2 1980 220
1 3 1980 221
5 11 1980 500
14 11 2008 600
15 11 2008 790
16 12 2008 810
0
"""


def oracle(text):
    tokens = text.split()
    position = 0
    lines = []
    while position < len(tokens):
        count = int(tokens[position])
        position += 1
        if count == 0:
            break
        determined = 0
        total = 0
        previous = None
        for _ in range(count):
            day = int(tokens[position])
            month = int(tokens[position + 1])
            year = int(tokens[position + 2])
            consumption = int(tokens[position + 3])
            position += 4
            current = (datetime.date(year, month, day), consumption)
            if previous is not None and (current[0] - previous[0]).days == 1:
                determined += 1
                total += current[1] - previous[1]
            previous = current
        lines.append(f"{determined} {total}")
    return "\n".join(lines) + ("\n" if lines else "")


assert oracle(SAMPLE) == "2 15\n0 0\n2 191\n"


def document(cases):
    text = ""
    for entries in cases:
        text += f"{len(entries)}\n"
        for date, consumption in entries:
            text += f"{date.day} {date.month} {date.year} {consumption}\n"
    return text + "0\n"


def consecutive_case(count, start):
    dates = [start + datetime.timedelta(days=offset) for offset in range(count)]
    step = MAX_CONSUMPTION // count
    return list(zip(dates, [offset * step for offset in range(count)]))


MAX_INPUT = document([consecutive_case(MAX_READINGS, datetime.date(2097, 1, 1))
                      for _ in range(20)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([[(datetime.date(2100, 1, 1), 0),
                        (datetime.date(2100, 1, 2), MAX_CONSUMPTION)]
                       for _ in range(4000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("SAMER08E", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document([[(datetime.date(2000, 1, 1), 0),
               (datetime.date(2000, 1, 2), MAX_CONSUMPTION)]]),
    document([[(datetime.date(2000, 1, 1), 0),
               (datetime.date(2000, 1, 3), MAX_CONSUMPTION)]]),
    document([[(datetime.date(1900, 1, 1), 5), (datetime.date(1900, 1, 2), 6)]]),
    document([[(datetime.date(2100, 12, 30), 7), (datetime.date(2100, 12, 31), 8)]]),
])

suite.add_many("03_boundary", [
    document([[(datetime.date(1900, 2, 28), 0),
               (datetime.date(1900, 3, 1), 1)]]),
    document([[(datetime.date(2000, 2, 28), 0),
               (datetime.date(2000, 2, 29), 1)]]),
    document([[(datetime.date(2000, 2, 29), 0),
               (datetime.date(2000, 3, 1), 1)]]),
    document([[(datetime.date(2000, 2, 28), 0),
               (datetime.date(2000, 3, 1), 1)]]),
    document([[(datetime.date(2100, 2, 28), 0),
               (datetime.date(2100, 3, 1), 1)]]),
    document([[(datetime.date(1900, 1, 1), 0),
               (datetime.date(2100, 12, 31), MAX_CONSUMPTION)]]),
    document([[(datetime.date(1950, 1, 31), 0),
               (datetime.date(1950, 2, 1), MAX_CONSUMPTION)]]),
    document([[(datetime.date(1950, 4, 30), 0),
               (datetime.date(1950, 5, 1), MAX_CONSUMPTION)]]),
])

suite.add_many("04_structured", [
    document([consecutive_case(100, datetime.date(1970, 1, 1))]),
    document([[(datetime.date(1970, 1, 1) + datetime.timedelta(days=2 * offset),
                offset * 1000) for offset in range(100)]]),
    document([[(datetime.date(1970, 1, 1) + datetime.timedelta(days=offset + offset // 2),
                offset * 1000) for offset in range(100)]]),
    document([consecutive_case(60, datetime.date(1999, 12, 15))]),
    document([consecutive_case(60, datetime.date(2000, 2, 1))]),
])

suite.add_many("05_adversarial", [
    document([[(datetime.date(1900, 2, 28), 0),
               (datetime.date(1900, 3, 1), 10),
               (datetime.date(2000, 2, 28), 20),
               (datetime.date(2000, 3, 1), 30)]]),
    document([[(datetime.date(1999, 12, 31), 100),
               (datetime.date(2000, 1, 1), 200),
               (datetime.date(2000, 1, 3), 300)]]),
    document([[(datetime.date(2000, 1, 1) + datetime.timedelta(days=2 * offset),
                offset * MAX_CONSUMPTION // 50) for offset in range(50)]]),
    document([[(datetime.date(2000, 1, 31), 0),
               (datetime.date(2000, 2, 1), MAX_CONSUMPTION)]]),
    document([[(datetime.date(2000, 12, 31), 0),
               (datetime.date(2001, 1, 1), MAX_CONSUMPTION)]]),
    document([[(datetime.date(2000, 1, 1) + datetime.timedelta(days=offset + offset // 3),
                1000 * offset) for offset in range(100)]]),
])


def random_case(rng):
    count = rng.choice([2, 3, rng.randint(2, 6), rng.randint(2, 40),
                        rng.randint(2, 200)])
    mode = rng.random()
    if mode < 0.4:
        start = rng.randint(0, SPAN - count - 2)
        dates = [FIRST + datetime.timedelta(days=start + offset)
                 for offset in range(count)]
    elif mode < 0.7:
        window = min(SPAN, count * 3)
        start = rng.randint(0, SPAN - window)
        offsets = sorted(rng.sample(range(start, start + window + 1), count))
        dates = [FIRST + datetime.timedelta(days=offset) for offset in offsets]
    else:
        offsets = sorted(rng.sample(range(SPAN + 1), count))
        dates = [FIRST + datetime.timedelta(days=offset) for offset in offsets]
    consumptions = sorted(rng.sample(range(MAX_CONSUMPTION + 1), count))
    return list(zip(dates, consumptions))


def random_block(rng, count):
    return document([random_case(rng) for _ in range(rng.randint(1, 3))])


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    anchors = [
        datetime.date(1900, 1, 31), datetime.date(1900, 2, 27),
        datetime.date(1900, 2, 28), datetime.date(1900, 3, 1),
        datetime.date(1900, 4, 30), datetime.date(1900, 12, 31),
        datetime.date(1999, 12, 31), datetime.date(2000, 1, 1),
        datetime.date(2000, 2, 27), datetime.date(2000, 2, 28),
        datetime.date(2000, 2, 29), datetime.date(2000, 3, 1),
        datetime.date(2000, 4, 30), datetime.date(2000, 12, 31),
        datetime.date(2100, 2, 27), datetime.date(2100, 2, 28),
        datetime.date(2100, 3, 1), datetime.date(2100, 12, 30),
        datetime.date(2100, 12, 31),
    ]
    cases = []
    for anchor in anchors:
        for gap in (1, 2, 3):
            second = anchor + datetime.timedelta(days=gap)
            if second <= LAST:
                cases.append([(anchor, 250000), (second, 750000)])
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "twenty_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "thousands_of_cases", MAX_OUTPUT,
          expected=MAX_OUTPUT_EXPECTED)

suite.add_many("10_format", [
    " 5 \n 9  9 1979 440 \n29 10 1979 458\n30 10 1979 470\n"
    "1 11 1979 480\n2 11 1979 483\n 0 \n",
    "5\r\n9 9 1979 440\r\n29 10 1979 458\r\n30 10 1979 470\r\n"
    "1 11 1979 480\r\n2 11 1979 483\r\n0\r\n",
    "5\t9\t9\t1979\t440\n29\t10\t1979\t458\n30\t10\t1979\t470\n"
    "1\t11\t1979\t480\n2\t11\t1979\t483\n0\n",
    "5\n09 09 1979 0440\n29 10 1979 0458\n30 10 1979 0470\n"
    "01 11 1979 0480\n02 11 1979 0483\n0\n",
    "5\n\n9 9 1979 440\n\n29 10 1979 458\n30 10 1979 470\n"
    "1 11 1979 480\n\n2 11 1979 483\n\n0\n\n",
])

suite.add_many("11_state", [
    document([[(datetime.date(2000, 1, 1), 100), (datetime.date(2000, 1, 2), 200)],
              [(datetime.date(2000, 1, 1), 100), (datetime.date(2000, 1, 2), 200)]]),
    document([[(datetime.date(1999, 12, 30), 100),
               (datetime.date(1999, 12, 31), 200)],
              [(datetime.date(2000, 1, 1), 300),
               (datetime.date(2000, 1, 2), 400)]]),
    document([[(datetime.date(2100, 12, 30), 0),
               (datetime.date(2100, 12, 31), MAX_CONSUMPTION)],
              [(datetime.date(1900, 1, 1), 5), (datetime.date(1900, 1, 2), 6)],
              [(datetime.date(2100, 12, 30), 0),
               (datetime.date(2100, 12, 31), MAX_CONSUMPTION)]]),
])

suite.add_many("12_numeric", [
    document([consecutive_case(MAX_READINGS, datetime.date(2050, 6, 1))]),
    document([[(datetime.date(1900, 1, 1), 0),
               (datetime.date(1900, 1, 2), MAX_CONSUMPTION // 2),
               (datetime.date(1900, 1, 3), MAX_CONSUMPTION)]]),
    document([[(datetime.date(2100, 12, 29), MAX_CONSUMPTION - 2),
               (datetime.date(2100, 12, 30), MAX_CONSUMPTION - 1),
               (datetime.date(2100, 12, 31), MAX_CONSUMPTION)]]),
])

suite.add("13_long_run", "fifty_max_cases",
          document([consecutive_case(MAX_READINGS, datetime.date(2050, 1, 1))
                    for _ in range(50)]))


def extreme_case():
    dates = [FIRST + datetime.timedelta(days=offset) for offset in range(500)]
    dates += [LAST - datetime.timedelta(days=offset) for offset in range(499, -1, -1)]
    return list(zip(dates, [offset * 1000 for offset in range(MAX_READINGS)]))


suite.add("14_extreme", "combined_maxima", document([extreme_case()]))

suite.add("15_envelope", "no_final_newline",
          document([[(datetime.date(2000, 1, 1), 0),
                     (datetime.date(2000, 1, 2), 500)]])[:-1], raw=True)
suite.add("15_envelope", "tabs", "2\n1\t1\t2000\t0\n2\t1\t2000\t1000000\n0\n")
suite.add("15_envelope", "crlf",
          "2\r\n1 1 2000 0\r\n2 1 2000 1000000\r\n0\r\n")
suite.add("15_envelope", "trailing_spaces",
          "2 \n1 1 2000 0 \n2 1 2000 1000000 \n0 \n")
suite.add("15_envelope", "eof_without_terminator",
          document([[(datetime.date(2000, 1, 1), 0),
                     (datetime.date(2000, 1, 2), 500)]])[:-2], raw=True)

suite.skip("16_recursion",
           "the day serial is a short loop over months, with no recursion at all")
suite.skip("17_memory",
           "constant memory: two readings, a counter and one 64-bit sum")
suite.skip("18_precision",
           "all arithmetic is exact integer day counts and 64-bit sums, no rounding")
suite.skip("19_collision",
           "no hashing or containers: readings are compared only with their neighbour")

suite.add_many("20_heuristic_trap", [
    document([[(datetime.date(2000, 2, 28), 0),
               (datetime.date(2000, 3, 1), 500)]]),
    document([[(datetime.date(1900, 2, 28), 0),
               (datetime.date(1900, 3, 1), 500)]]),
    document([[(datetime.date(2000, 1, 31), 0),
               (datetime.date(2000, 2, 1), 500),
               (datetime.date(2000, 2, 2), 900)]]),
    document([[(datetime.date(1999, 12, 31), 0),
               (datetime.date(2000, 1, 1), 500),
               (datetime.date(2000, 1, 2), 900)]]),
    document([[(datetime.date(2000, 2, 28), 0),
               (datetime.date(2000, 2, 29), 250),
               (datetime.date(2000, 3, 1), 500)]]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
