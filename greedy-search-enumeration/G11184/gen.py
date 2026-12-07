#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for ancestor in ROOT.parents:
    for candidate in (ancestor / "skills" / "spoj" / "tools", ancestor / "bin"):
        if (candidate / "spoj_hardcases.py").exists():
            sys.path.insert(0, str(candidate))
            break
    else:
        continue
    break
from spoj_hardcases import Suite

MAX_INPUT_BYTES = 8 * 1024 * 1024
MAX_OUTPUT_BYTES = 4 * 1024 * 1024
LOWEST_VALUE = -9223372036854775808
HIGHEST_VALUE = 9223372036854775807

SAMPLE_INPUT = "4 1 4 2 3\n5 1 4 2 -1 6\n0\n"
SAMPLE_OUTPUT = "Jolly\nNot jolly\n"


def oracle(text):
    tokens = text.split()
    verdicts = []
    position = 0
    while position < len(tokens):
        header = int(tokens[position])
        position += 1
        if header <= 0:
            break
        values = tokens[position:position + header]
        position += header
        if len(values) < header:
            break
        gaps = {abs(int(values[index + 1]) - int(values[index]))
                for index in range(header - 1)}
        verdicts.append("Jolly" if gaps == set(range(1, header))
                        else "Not jolly")
    return "\n".join(verdicts) + ("\n" if verdicts else "")


def marker_verdict(values):
    length = len(values)
    if length <= 1:
        return "Jolly"
    marks = [False] * length
    for index in range(length - 1):
        gap = abs(values[index + 1] - values[index])
        if gap == 0 or gap >= length or marks[gap]:
            return "Not jolly"
        marks[gap] = True
    return "Jolly"


def marker_oracle(text):
    tokens = text.split()
    verdicts = []
    position = 0
    while position < len(tokens):
        header = int(tokens[position])
        position += 1
        if header <= 0:
            break
        values = [int(token) for token in tokens[position:position + header]]
        position += header
        if len(values) < header:
            break
        verdicts.append(marker_verdict(values))
    return "\n".join(verdicts) + ("\n" if verdicts else "")


def zigzag_values(length):
    values = []
    for step in range(length):
        if step % 2 == 0:
            values.append(-(step // 2))
        else:
            values.append((step + 1) // 2)
    return values


def triangular_values(length):
    return [step * (step + 1) // 2 for step in range(length)]


def shifted(zigzag, offset):
    return [value + offset for value in zigzag]


def duplicate_value(values, position):
    mutated = list(values)
    if position == 0:
        mutated[0] = mutated[1] if len(mutated) > 1 else mutated[0] + 1
    else:
        mutated[position] = mutated[position - 1]
    return mutated


def case_line(values):
    return str(len(values)) + " " + " ".join(str(value) for value in values) + "\n"


def case_stream(cases):
    return "".join(case_line(values) for values in cases) + "0\n"


def extreme_case_line(length):
    values = []
    for step in range(length):
        if step % 2 == 0:
            values.append(HIGHEST_VALUE - step * 8191)
        else:
            values.append(LOWEST_VALUE + step * 8191)
    return case_line(values)


def random_stream(rng, case_total):
    pieces = []
    for _ in range(case_total):
        mode = rng.random()
        length = rng.randint(1, 40)
        if mode < 0.4:
            offset = rng.choice([0, 10 ** 9, -10 ** 9, 10 ** 17, -10 ** 17])
            values = shifted(zigzag_values(length), offset)
        elif mode < 0.6:
            values = triangular_values(length)
        elif mode < 0.8:
            values = [rng.randint(-1000, 1000) for _ in range(length)]
        else:
            values = duplicate_value(zigzag_values(length),
                                     rng.randrange(length))
        pieces.append(str(len(values)))
        serialized = [str(value) for value in values]
        while serialized:
            chunk = rng.randint(1, len(serialized))
            pieces.append(" " + " ".join(serialized[:chunk]))
            serialized = serialized[chunk:]
            if serialized and rng.random() < 0.5:
                pieces.append("\n")
        pieces.append("\n")
    pieces.append("0\n")
    return "".join(pieces)


def exhaustive_streams():
    for length in range(1, 6):
        cases = []
        for code in range(3 ** length):
            current = code
            values = []
            for _ in range(length):
                values.append(current % 3)
                current //= 3
            cases.append(values)
        yield "digits_%d" % length, case_stream(cases)
    shifted_cases = []
    for code in range(3 ** 4):
        current = code
        values = []
        for _ in range(4):
            values.append(current % 3 - 1)
            current //= 3
        shifted_cases.append(values)
    yield "signed_4", case_stream(shifted_cases)


assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
assert oracle("1 7\n0\n") == "Jolly\n"
assert oracle("2 5 6\n2 5 5\n0\n") == "Jolly\nNot jolly\n"
assert oracle("4 1\n4 2 3\n0\n") == "Jolly\n"
assert oracle("2 0 1 2 0 0 0\n") == "Jolly\nNot jolly\n"
assert oracle("") == ""
for probe_length in range(1, 6):
    for probe_code in range(3 ** probe_length):
        probe_current = probe_code
        probe_values = []
        for _ in range(probe_length):
            probe_values.append(probe_current % 3)
            probe_current //= 3
        probe_text = case_line(probe_values)
        assert oracle(probe_text) == marker_oracle(probe_text)

if "--trace" in sys.argv:
    for trace_text in ("4 1 4 2 3\n", "5 1 4 2 -1 6\n", "3 5\n7 6\n",
                       "4 1 4\n2 2\n"):
        trace_tokens = trace_text.split()
        trace_header = int(trace_tokens[0])
        trace_values = [int(token) for token in trace_tokens[1:1 + trace_header]]
        trace_gaps = [abs(trace_values[index + 1] - trace_values[index])
                      for index in range(len(trace_values) - 1)]
        print("values %s gaps %s verdict %s" % (
            trace_values, trace_gaps, oracle(trace_text).strip()))
    raise SystemExit(0)

suite = Suite("G11184", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES,
              max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE_INPUT)

suite.add_many("02_tiny", [
    "0\n",
    "1 42\n0\n",
    "1 -5\n0\n",
    "1 0\n1 7\n1 -7\n0\n",
    "2 0 1\n0\n",
    "2 0 0\n0\n",
    "2 -1 0\n0\n",
    "2 -1 -1\n0\n",
    "3 0 1 2\n0\n",
    "3 0 2 1\n0\n",
    "3 5 6 8\n0\n",
    "3 5 8 6\n0\n",
    "4 1 4 2 3\n0\n",
    "4 1 4 2 2\n0\n",
    "5 1 4 2 -1 6\n0\n",
    "6 1 2 3 4 5 6\n0\n",
    "5 0 1 2 3 4\n0\n",
    "4 1\n4 2 3\n0\n",
    "3 0 2\n1 0\n0\n",
    "2 0 1 2 0 0 0\n",
    "1 7 1 8 1 9 0\n",
    "4 10 7 9 8 0\n",
])

suite.add_many("03_boundary", [
    "1 9223372036854775807\n0\n",
    "1 -9223372036854775808\n0\n",
    "2 9223372036854775807 -9223372036854775808\n0\n",
    "2 -9223372036854775808 9223372036854775807\n0\n",
    "2 -9223372036854775808 -9223372036854775807\n0\n",
    "2 9223372036854775806 9223372036854775807\n0\n",
    "2 -1 9223372036854775807\n0\n",
    "2 0 -9223372036854775808\n0\n",
    case_stream([zigzag_values(2999)]),
    case_stream([zigzag_values(2998)]),
    case_stream([zigzag_values(2), zigzag_values(1), zigzag_values(2999)]),
    case_stream([[0] * 2999]),
    case_stream([list(range(2998, -1, -1))]),
    case_stream([[0, 2999] + zigzag_values(2997)]),
    case_stream([[HIGHEST_VALUE] * 2999]),
    case_stream([list(range(0, 2999, 2))]),
    case_stream([zigzag_values(2999)[:-1],
                 [LOWEST_VALUE, LOWEST_VALUE],
                 zigzag_values(3)]),
])

suite.add_many("04_structured", [
    case_stream([list(range(10))]),
    case_stream([list(reversed(range(10)))]),
    case_stream([[5] * 10]),
    case_stream([[0, 10, 1, 9, 2, 8, 3, 7, 4, 6]]),
    case_stream([zigzag_values(12)]),
    case_stream([zigzag_values(13)]),
    case_stream([triangular_values(12)]),
    case_stream([[value - 10 ** 9 for value in triangular_values(12)]]),
    case_stream([[value * 2 for value in triangular_values(12)]]),
    case_stream([duplicate_value(zigzag_values(8), 4)]),
    case_stream([duplicate_value(zigzag_values(8), 0)]),
    case_stream([duplicate_value(zigzag_values(8), 7)]),
    case_stream([sorted(random.Random(41).sample(range(-500, 500), 20))]),
    case_stream([zigzag_values(9), triangular_values(9), list(range(9)),
                 [3] * 9]),
    case_stream([shifted(zigzag_values(60), HIGHEST_VALUE - 10000)]),
    case_stream([shifted(zigzag_values(60), LOWEST_VALUE + 10000)]),
    case_stream([list(range(0, 120, 2))]),
    case_stream([zigzag_values(31), zigzag_values(30), zigzag_values(29)]),
])

suite.add_many("05_adversarial", [
    case_stream([zigzag_values(length) for length in range(1, 31)]),
    case_stream([triangular_values(length) for length in range(2, 25)]),
    case_stream([duplicate_value(zigzag_values(length), 1)
                 for length in range(3, 25)]),
    case_stream([duplicate_value(zigzag_values(10), position)
                 for position in range(10)]),
    case_stream([[0, 2]]),
    case_stream([[0, 4, 1, 2]]),
    case_stream([[0, 3, 1, 2]]),
    case_stream([zigzag_values(2999), [0, 0], zigzag_values(1)]),
    case_stream([[0, 0], zigzag_values(2999), [4, 4]]),
    case_stream([zigzag_values(2998), [5, 5]]),
    case_stream([list(range(2999))]),
    case_stream([[HIGHEST_VALUE, HIGHEST_VALUE]]),
    case_stream([[HIGHEST_VALUE - 2, HIGHEST_VALUE]]),
    case_stream([[7], duplicate_value(zigzag_values(2), 0), [1, 2, 3]]),
])

suite.random_cases(random_stream, seeds=32, per_seed=4)

suite.exhaustive_cases(exhaustive_streams)

max_input_parts = []
max_input_total = 0
max_input_goal = MAX_INPUT_BYTES * 97 // 100
while max_input_total < max_input_goal:
    part = extreme_case_line(2999)
    max_input_parts.append(part)
    max_input_total += len(part)
suite.add("08_max_input", "extreme_cases", "".join(max_input_parts) + "0\n")

suite.add("09_max_output", "short_cases", "2 0 0\n" * 420000 + "0\n")

suite.add_many("10_format", [
    "4 1 4 2 3\r\n5 1 4 2 -1 6\r\n0\r\n",
    "4\t1\t4\t2\t3\n5\t1\t4\t2\t-1\t6\n0\n",
    " 4  1 4 2 3 \n5   1 4 2 -1 6\n0 \n",
    "\n\n4 1 4 2 3\n\n5 1 4 2 -1 6\n\n0\n\n",
    "+4 +1 +4 +2 +3\n+5 +1 +4 +2 -1 +6\n0\n",
    "0004 0001 0004 0002 0003\n04 0001 0004 0002 0003\n0\n",
    "4 1 4 2 3\n0 999\n",
    "   \t  4   1  4  2  3  \t \n\t0\t\n",
])

suite.add("10_format", "no_trailing_newline",
           "4 1 4 2 3\n5 1 4 2 -1 6\n0", raw=True)
suite.add("10_format", "eof_without_terminator",
           "4 1 4 2 3\n5 1 4 2 -1 6", raw=True)

suite.add_many("11_state", [
    case_stream([zigzag_values(2999), [5, 5], zigzag_values(2), [0, 0]] * 12),
    case_stream([zigzag_values(3), [7, 7], zigzag_values(2999), [1, 1]] * 8),
    case_stream([[0, 1], [0, 0]] * 300),
    case_stream([zigzag_values(120), [3, 3], zigzag_values(119),
                 [2, 2]] * 30),
    case_stream([[HIGHEST_VALUE, LOWEST_VALUE], zigzag_values(2999)] * 10),
])

suite.add_many("12_numeric", [
    "3 0 -9223372036854775808 9223372036854775807\n0\n",
    "2 0 9223372036854775807\n0\n",
    "3 -9223372036854775808 -9223372036854775807 -9223372036854775806\n0\n",
    "3 -9223372036854775808 -9223372036854775807 -9223372036854775805\n0\n",
    case_stream([shifted(zigzag_values(10), HIGHEST_VALUE - 10000)]),
    case_stream([shifted(zigzag_values(10), LOWEST_VALUE + 10000)]),
    case_stream([[HIGHEST_VALUE - index for index in range(2999)]]),
    case_stream([[LOWEST_VALUE + index for index in range(2999)]]),
    case_stream([[HIGHEST_VALUE - 500, LOWEST_VALUE + 500]]),
    case_stream([shifted(zigzag_values(100), HIGHEST_VALUE - 500000)]),
    case_stream([shifted(zigzag_values(100), LOWEST_VALUE + 500000)]),
])

suite.add("13_long_run", "many_medium_cases",
           case_stream([zigzag_values(20) if index % 3 else
                        duplicate_value(zigzag_values(20), 5)
                        for index in range(20000)]))

suite.add("14_extreme", "combined_maximum",
           case_stream(
               [shifted(zigzag_values(2999), HIGHEST_VALUE - 20000),
                shifted(zigzag_values(2999), LOWEST_VALUE + 20000),
                zigzag_values(2999),
                [HIGHEST_VALUE] * 2999,
                [LOWEST_VALUE] * 2999,
                list(range(2999)),
                zigzag_values(2999)]
               + [shifted(zigzag_values(2999), HIGHEST_VALUE - 20000)
                  if index % 2 else
                  duplicate_value(zigzag_values(2999), 1500)
                  for index in range(40)]))

suite.add_many("15_envelope", [
    "\r\n\r\n0\r\n",
    "0 5 1 4 2 3\n",
    "   \n\n0\n",
    "4 1 4 2 3\n0\n\n\n",
    "0000000000000004 1 4 2 3\n0\n",
    "\n \r\n\t\n4 1 4 2 3\r\n\r\n0   \r\n",
])

suite.add("15_envelope", "terminator_without_newline", "0", raw=True)
suite.add("15_envelope", "value_stream_without_newline",
           "5 1 4 2 -1 6\n4 1 4 2 3\n0", raw=True)
suite.add("15_envelope", "carriage_returns_only",
           "4 1 4 2 3\r\n5 1 4 2 -1 6\r\n0", raw=True)
suite.add("15_envelope", "long_header_padding",
           "\n\n\n" + "0" * 12 + "4 " + "1 4 2 3\n" + "0\n", raw=True)

suite.add_many("20_heuristic_trap", [
    case_stream([[0, 1, 1, 4]]),
    case_stream([[1, 2, 4, 3]]),
    case_stream([[0, 5, 1, 4, 2]]),
    case_stream([[9, 10, 8, 11, 7, 12]]),
    case_stream([[0, 0, 1, 3, 6, 10, 15, 22]]),
    case_stream([list(reversed(zigzag_values(50)))]),
    case_stream([duplicate_value(zigzag_values(12), 11)]),
    case_stream([shifted(zigzag_values(25), 10 ** 18),
                 duplicate_value(zigzag_values(25), 0)]),
])

suite.skip("16_recursion",
           "The statement describes a flat stream of integers with no nested "
           "or recursive structure.")
suite.skip("17_memory",
           "One case holds at most 2999 values, about 24 kilobytes, far below "
           "the 1536 MB statement limit.")
suite.skip("18_precision",
           "Every element and every gap is an exact signed integer, so the "
           "statement has no floating point step.")
suite.skip("19_collision",
           "The check indexes a gap table by gap size, and the statement "
           "defines no hash key or string lookup.")

report = suite.write()
print("%d cases across %d classes" % (
    report["case_count"], len(set(case["class"] for case in report["cases"]))))
