#!/usr/bin/env python3
import random
import string
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

ALLOWED = "BDEFGHJKLNOQRSTUVWXYZ"
OLD_TOTAL = 26 ** 3 * 10000
NEW_TOTAL = 21 ** 5 * 100
TOTAL = OLD_TOTAL + NEW_TOTAL

SAMPLE = """ABC1234 ABC1240 6
ABC1234 ABC1234 6
ACM5932 ADM5933 260000
BBBBB23 BBBBC23 100
BBBBB23 BBBBD00 77
ZZZ9997 ZZZ9999 1
ZZZ9998 BBBBB01 3
ZZZZZ95 ZZZZZ99 10
BBBBB23 BBBBB22 5
* * 0
"""
SAMPLE_OUTPUT = "Y\nN\nN\nN\nY\nN\nY\nY\nN\n"


def old_index(plate):
    value = 0
    for ch in plate[:3]:
        value = value * 26 + ord(ch) - ord("A")
    return value * 10000 + int(plate[3:])


def new_index(plate):
    value = 0
    for ch in plate[:5]:
        value = value * 21 + ALLOWED.index(ch)
    return OLD_TOTAL + value * 100 + int(plate[5:])


def legal(plate):
    if plate[3:].isdigit():
        return True
    if all(ch in ALLOWED for ch in plate[:5]):
        return plate[5:].isdigit()
    return False


def plate_index(plate):
    if plate[3].isdigit():
        return old_index(plate)
    return new_index(plate)


def plate_from_index(index):
    if index < OLD_TOTAL:
        letters = index // 10000
        digits = index % 10000
        return (chr(ord("A") + letters // 676)
                + chr(ord("A") + letters // 26 % 26)
                + chr(ord("A") + letters % 26)
                + f"{digits:04d}")
    rest = index - OLD_TOTAL
    value = rest // 100
    digits = rest % 100
    letters = []
    for _ in range(5):
        letters.append(ALLOWED[value % 21])
        value //= 21
    return "".join(reversed(letters)) + f"{digits:02d}"


def verdict(martin, isa, confidence):
    if not legal(isa):
        return "N"
    difference = plate_index(isa) - plate_index(martin)
    return "Y" if 0 < difference <= confidence else "N"


def oracle(text):
    tokens = text.split()
    lines = []
    position = 0
    while position + 2 < len(tokens):
        martin = tokens[position]
        isa = tokens[position + 1]
        confidence = int(tokens[position + 2])
        position += 3
        if martin == "*":
            break
        lines.append(verdict(martin, isa, confidence))
    return "\n".join(lines) + ("\n" if lines else "")


def document(cases, terminate=True):
    text = "".join(f"{martin} {isa} {confidence}\n"
                   for martin, isa, confidence in cases)
    if terminate:
        text += "* * 0\n"
    return text


assert oracle(SAMPLE) == SAMPLE_OUTPUT
assert plate_index("AAA0000") == 0
assert plate_index("ZZZ9999") == OLD_TOTAL - 1
assert plate_index("BBBBB00") == OLD_TOTAL
assert plate_index("ZZZZZ99") == TOTAL - 1
assert legal("ABC1234") and legal("BBBBD00") and legal("AAA0000")
assert not legal("BBBBC00") and not legal("BBB1B00") and not legal("BBB0B00")


def old_successor(plate):
    letters = list(plate[:3])
    digits = int(plate[3:]) + 1
    if digits == 10000:
        digits = 0
        position = 2
        while position >= 0:
            if letters[position] == "Z":
                letters[position] = "A"
                position -= 1
            else:
                letters[position] = chr(ord(letters[position]) + 1)
                break
    return "".join(letters) + f"{digits:04d}"


def new_successor(plate):
    ranks = [ALLOWED.index(ch) for ch in plate[:5]]
    digits = int(plate[5:]) + 1
    if digits == 100:
        digits = 0
        position = 4
        while position >= 0:
            if ranks[position] == len(ALLOWED) - 1:
                ranks[position] = 0
                position -= 1
            else:
                ranks[position] += 1
                break
    return "".join(ALLOWED[rank] for rank in ranks) + f"{digits:02d}"


checker = random.Random(20261214)
for _ in range(20000):
    index = checker.randrange(TOTAL)
    plate = plate_from_index(index)
    assert plate_index(plate) == index, (index, plate)
    assert legal(plate), plate
for _ in range(5000):
    if checker.random() < 0.5:
        plate = ("".join(checker.choice(string.ascii_uppercase) for _ in range(3))
                 + f"{checker.randrange(10000):04d}")
        expected = OLD_TOTAL if plate == "ZZZ9999" else plate_index(plate) + 1
        following = "BBBBB00" if plate == "ZZZ9999" else old_successor(plate)
        assert plate_index(following) == expected, plate
    else:
        plate = ("".join(checker.choice(ALLOWED) for _ in range(5))
                 + f"{checker.randrange(100):02d}")
        if plate == "ZZZZZ99":
            assert plate_index(plate) == TOTAL - 1
        else:
            assert plate_index(new_successor(plate)) == plate_index(plate) + 1, plate
for _ in range(5000):
    candidate = ("".join(checker.choice(string.ascii_uppercase) for _ in range(3))
                 + "".join(checker.choice(string.ascii_uppercase + string.digits)
                           for _ in range(2))
                 + f"{checker.randrange(100):02d}")
    if legal(candidate):
        index = plate_index(candidate)
        assert 0 <= index < TOTAL
        assert (index < OLD_TOTAL) == candidate[3:].isdigit()


def random_old(rng):
    return ("".join(rng.choice(string.ascii_uppercase) for _ in range(3))
            + f"{rng.randrange(10000):04d}")


def random_new(rng):
    return ("".join(rng.choice(ALLOWED) for _ in range(5))
            + f"{rng.randrange(100):02d}")


def random_legal(rng):
    return random_old(rng) if rng.random() < 0.5 else random_new(rng)


def random_isa(rng):
    return ("".join(rng.choice(string.ascii_uppercase) for _ in range(3))
            + "".join(rng.choice(string.ascii_uppercase + string.digits)
                      for _ in range(2))
            + f"{rng.randrange(100):02d}")


def random_block(rng, count):
    cases = []
    for _ in range(count):
        martin = random_legal(rng)
        mode = rng.randrange(5)
        if mode == 0:
            isa = random_isa(rng)
            confidence = rng.choice([1, 2, 5, 100, 1000, 1000000000])
        elif mode == 1:
            offset = rng.randint(1, 500)
            isa = plate_from_index(min(plate_index(martin) + offset, TOTAL - 1))
            difference = plate_index(isa) - plate_index(martin)
            confidence = rng.choice([max(1, difference - 1), max(1, difference),
                                     difference + 1, 1000000000])
        elif mode == 2:
            isa = martin
            confidence = rng.choice([1, 1000000000])
        elif mode == 3:
            isa = plate_from_index(rng.randrange(TOTAL))
            confidence = rng.choice([1, 1000, 1000000000])
        else:
            isa = random_isa(rng)
            confidence = 1
        assert 1 <= confidence <= 1000000000
        cases.append((martin, isa, confidence))
    return document(cases)


MAX_LINES = 250000
generator = random.Random(20261214)
MAX_INPUT = document([(random_legal(generator), random_isa(generator), 1000000000)
                      for _ in range(MAX_LINES)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_INPUT = document([("AAA0000", "AAA0000", 1)] * MAX_LINES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT_INPUT)
assert len(MAX_INPUT_EXPECTED) == 2 * MAX_LINES
assert len(MAX_OUTPUT_EXPECTED) == 2 * MAX_LINES

LONG_RUN_INPUT = document([("ZZZ9999", "BBBBB00", 1)] * 100000)
LONG_RUN_INPUT_2 = document([("BBBBB00", "AAA0000", 1000000000)] * 60000)

EXTREMES = [
    ("ZZZZZ99", "ZZZZZ99", 1000000000),
    ("AAA0000", "ZZZZZ99", 1000000000),
    ("ZZZ9999", "BBBBB00", 1000000000),
    ("BBBBB00", "ZZZ9999", 1000000000),
    ("AAA0000", "AAA0000", 1000000000),
    ("ZZZZZ99", "AAA0000", 1000000000),
]
EXTREME_INPUT = document([EXTREMES[index % len(EXTREMES)] for index in range(150000)])

suite = Suite("CPC", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "* * 0\n",
    document([("AAA0000", "AAA0000", 1)]),
    document([("AAA0000", "AAA0001", 1)]),
    document([("ZZZ9999", "BBBBB00", 1)]),
    document([("ZZZZZ99", "ZZZZZ99", 1)]),
    "AAA0000 AAA0001 1\n",
])
suite.add_many("03_boundary", [
    document([("AAA0000", "AAA0002", 1)]),
    document([("ZZZ9999", "BBBBB01", 1)]),
    document([("AAA0000", "ZZZZZ99", 1000000000)]),
    document([("AAA0000", "ZZZZZ99", 584170098)]),
    document([("AAA0000", "ZZZZZ99", 584170099)]),
    document([("ZZZZZ99", "ZZZZZ99", 1000000000)]),
    document([("ZZZZY99", "ZZZZZ00", 2)]),
])
suite.add_many("04_structured", [
    document([(f"AAA{index:04d}", f"AAA{index + 1:04d}", 1) for index in range(10)]),
    document([(f"BBBBB{index:02d}", f"BBBBB{index + 1:02d}", 1) for index in range(10)]),
    document([("AAA0000", "AAA0001", 1000000000)] * 3
             + [("ZZZ9999", "BBBBB00", 1)] * 3),
    document([("ABC1234", "ABC1235", 1), ("ABC1234", "ABC1235", 1)]),
    document([(plate, plate, 1000000000) for plate in
              ["AAA0000", "ZZZ9999", "BBBBB00", "ZZZZZ99"]]),
    document([("BBBBD00", "BBBBE00", 100), ("BBBBE00", "BBBBD00", 100)]),
])
suite.add_many("05_adversarial", [
    document([("BBBBB23", "BBBBC23", 1000000000)]),
    document([("BBBBB23", "BBBB123", 1000000000)]),
    document([("BBBBB23", "BBB1B23", 1000000000)]),
    document([("ZZZ9999", "BBBBB00", 1), ("BBBBB00", "ZZZ9999", 1000000000)]),
    document([("AAA0000", "AAA9999", 9999)]),
    document([("AAA0000", "BBB0000", 1757599)]),
    document([("AAA0000", "BBB0000", 1757600)]),
    document([("ABC1234", "ABC1234", 1000000000), ("ABC1234", "ABC1235", 0 + 1)]),
])
suite.random_cases(random_block, seeds=32, per_seed=30)


def exhaustive_blocks():
    martins = ["AAA0000", "ZZZ9999", "BBBBB00", "BBBBD00", "ZZZZZ99", "ZZZZY00"]
    isas = ["AAA0000", "AAA0009", "ZZZ9999", "BBBBB00", "BBBBD00", "ZZZZZ99",
            "BBBBC00", "BBBB000"]
    combos = [(martin, isa, confidence)
              for martin in martins for isa in isas for confidence in (1, 100)]
    for start in range(0, len(combos), 20):
        yield f"g{start:03d}", document(combos[start:start + 20])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "all_max_length", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_short_lines", MAX_OUTPUT_INPUT,
          expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "  ABC1234   ABC1240   6  \n* * 0\n",
    "ABC1234\tABC1240\t6\n*\t*\t0\n",
    "\n\nABC1234 ABC1240 6\n\n* * 0\n\n",
    "ABC1234 ABC1240 6\n*   *   0\n",
    "ABC1234 ABC1240 6\nABC1234 ABC1233 6\n* * 0\n",
])
suite.add_many("11_state", [
    "ABC1234 ABC1240 6\nABC1234 ABC1240 6\n* * 0\n",
    "ZZZ9999 BBBBB00 1\nBBBBB00 ZZZ9999 1\nZZZ9999 BBBBB00 1\n* * 0\n",
    "AAA0000 ZZZZZ99 1000000000\nZZZZZ99 AAA0000 1000000000\n"
    "AAA0000 ZZZZZ99 1000000000\n* * 0\n",
    "BBBBB23 BBBBD00 77\nBBBBB23 BBBBD00 76\n* * 0\n",
])
suite.add_many("12_numeric", [
    document([("AAA0000", "ZZZZZ99", 999999999)]),
    document([("ZZZ9999", "BBBBB00", 1000000000)]),
    document([("BBBBB00", "ZZZ9999", 1000000000)]),
    document([("AAA9999", "AAB0000", 1)]),
    document([("ZZZZY00", "ZZZZZ99", 1000000000)]),
])
suite.add("13_long_run", "boundary_every_line", LONG_RUN_INPUT)
suite.add("13_long_run", "illegal_span", LONG_RUN_INPUT_2)
suite.add("14_extreme", "combined_maxima", EXTREME_INPUT)
suite.add("15_envelope", "no_final_newline", "ABC1234 ABC1240 6\n* * 0", raw=True)
suite.add("15_envelope", "trailing_spaces", "ABC1234 ABC1240 6   \n* * 0   \n")
suite.add("15_envelope", "terminator_omitted", document([("ABC1234", "ABC1240", 6)],
                                                       terminate=False))
suite.add("15_envelope", "crlf", "ABC1234 ABC1240 6\r\n* * 0\r\n", raw=True)
suite.add("15_envelope", "padded_confidence", "ABC1234 ABC1240 0000000006\n* * 0\n")
suite.skip("16_recursion", "there is no recursion or nested structure in this problem")
suite.skip("17_memory", "the solution keeps a handful of scalars and allocates nothing")
suite.skip("18_precision", "every plate index is an exact integer below 2^31, no rounding")
suite.skip("19_collision", "no hashing or keyed container is used, only direct arithmetic")
suite.skip("20_heuristic_trap", "the rank comparison is exact, so no greedy or heuristic exists")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
