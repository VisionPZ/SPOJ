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

CW = 4.19
CI = 2.09
EM = 335.0

SAMPLE = (
    "100 20 50 -10\n"
    "100 22 0  0\n"
    "100 35 25 -10.5\n"
    "10  90 25 -28\n"
    "0 0 0 0\n"
)
SAMPLE_OUT = (
    "0.0 g of ice and 120.0 g of water at 27.5 C\n"
    "22.0 g of ice and 100.0 g of water at 0.0 C\n"
    "6.0 g of ice and 129.0 g of water at 0.0 C\n"
    "100.0 g of ice and 0.0 g of water at -4.2 C\n"
)


def solve(mw, mi, tw, ti):
    total = mw + mi
    energy = mw * CW * tw + mi * (CI * ti - EM)
    if energy >= 0.0:
        ice = 0.0
        water = total
        temp = energy / (total * CW)
    elif energy >= -total * EM:
        ice = -energy / EM
        water = total - ice
        temp = 0.0
    else:
        ice = total
        water = 0.0
        temp = (energy + total * EM) / (total * CI)
    if ice < 0.0:
        ice = 0.0
    if water < 0.0:
        water = 0.0
    if abs(temp) < 1e-9:
        temp = 0.0
    return ice, water, temp


def line(case):
    ice, water, temp = solve(*case)
    return "%.1f g of ice and %.1f g of water at %.1f C" % (ice, water, temp)


def oracle(text):
    tokens = text.split()
    lines = []
    index = 0
    while index + 3 < len(tokens):
        case = tuple(float(token) for token in tokens[index:index + 4])
        index += 4
        if all(value == 0.0 for value in case):
            break
        lines.append(line(case))
    return "".join(entry + "\n" for entry in lines)


assert oracle(SAMPLE) == SAMPLE_OUT


def fmt(value):
    if value == 0:
        return "0"
    if value == int(value) and abs(value) < 1e16:
        return str(int(value))
    return repr(value)


def document(cases, sentinel=True, sep="\n", tail="\n"):
    rows = [sep.join(fmt(value) for value in case) for case in cases]
    if sentinel:
        rows.append(sep.join(("0", "0", "0", "0")))
    return sep.join(rows) + tail


def random_case(rng):
    style = rng.random()
    if style < 0.1:
        mw = 0.0
    elif style < 0.2:
        mw = rng.uniform(0.0, 1e-3)
    elif style < 0.45:
        mw = float(rng.randint(0, 1000))
    elif style < 0.7:
        mw = rng.uniform(0.0, 1000.0)
    else:
        mw = 10.0 ** rng.uniform(-6.0, 9.0)
    style = rng.random()
    if style < 0.1:
        mi = 0.0
    elif style < 0.2:
        mi = rng.uniform(0.0, 1e-3)
    elif style < 0.45:
        mi = float(rng.randint(0, 1000))
    elif style < 0.7:
        mi = rng.uniform(0.0, 1000.0)
    else:
        mi = 10.0 ** rng.uniform(-6.0, 9.0)
    if mw == 0.0 and mi == 0.0:
        mw = 1.0
    style = rng.random()
    if style < 0.15:
        tw = 0.0
    elif style < 0.3:
        tw = 99.999999
    else:
        tw = rng.uniform(0.0, 99.999999)
    style = rng.random()
    if style < 0.15:
        ti = 0.0
    elif style < 0.3:
        ti = -29.999999
    else:
        ti = rng.uniform(-29.999999, 0.0)
    if rng.random() < 0.3:
        mw = round(mw, 1)
        mi = round(mi, 1)
        tw = round(tw, 1)
        ti = round(ti, 1)
        if mw == 0.0 and mi == 0.0:
            mi = 0.1
        tw = min(tw, 99.9)
        ti = max(min(ti, 0.0), -29.9)
    return (mw, mi, tw, ti)


def structured_cases():
    base = [(100.0, 20.0, 50.0, -10.0), (100.0, 22.0, 0.0, 0.0),
            (100.0, 35.0, 25.0, -10.5), (10.0, 90.0, 25.0, -28.0),
            (1.0, 1.0, 0.0, 0.0), (0.0, 50.0, 10.0, -5.0)]
    yield "ascending", document(
        [(float(i), float(i), float(i), -float(i)) for i in range(1, 21)])
    yield "descending", document(
        [(float(i), float(i), float(i), -float(i)) for i in range(20, 0, -1)])
    yield "all_equal", document(base[:2] * 10)
    yield "duplicates", document(base * 4)
    yield "alternating", document([base[2 + i % 2] for i in range(20)])
    yield "reversed_temps", document(
        [(float(i), float(i), 100.0 - float(i), -float(i)) for i in range(1, 21)])


def boundary_cases():
    cases = []
    cases.append((1.0, 1.0, 0.0, 0.0))
    cases.append((0.5, 2.0, 0.0, 0.0))
    cases.append((3.0, 7.0, 0.0, 0.0))
    for mw, mi, tw in ((1.0, 10.0, 0.0), (2.0, 9.0, 5.0), (0.5, 4.0, 20.0)):
        ti = (-EM * mw - mw * CW * tw) / (CI * mi)
        if -30.0 < ti <= 0.0:
            cases.append((mw, mi, tw, ti))
            cases.append((mw, mi, tw, ti * (1.0 - 1e-12)))
            cases.append((mw, mi, tw, ti * (1.0 + 1e-12)))
    for mw, mi, ti in ((100.0, 10.0, -10.0), (50.0, 20.0, -20.0), (7.0, 3.0, -1.0)):
        tw = (mi * (EM - CI * ti)) / (mw * CW)
        if 0.0 <= tw < 100.0:
            cases.append((mw, mi, tw, ti))
            cases.append((mw, mi, tw * (1.0 + 1e-12), ti))
            cases.append((mw, mi, tw * (1.0 - 1e-12), ti))
    return document(cases)


def precision_cases():
    found = []
    rng = random.Random(424242)
    attempts = 0
    while len(found) < 30 and attempts < 2000000:
        attempts += 1
        mw = rng.randint(1, 500)
        mi = rng.randint(1, 500)
        tw = rng.randint(0, 999) / 10.0
        ti = -rng.randint(0, 299) / 10.0
        ice, water, temp = solve(float(mw), float(mi), tw, ti)
        if temp <= 0.0:
            continue
        scaled = temp * 10.0
        if abs(scaled - round(scaled) - 0.5) < 1e-9 or abs(scaled - round(scaled) + 0.5) < 1e-9:
            found.append((mw, mi, tw, ti))
    cases = [(0.0, 100.0, 0.0, 0.0), (0.0, 1.0, 0.0, 0.0), (100.0, 0.0, 0.0, 0.0)]
    cases += [(float(a), float(b), c, d) for a, b, c, d in found]
    return document(cases)


def numeric_cases():
    return [
        document([(1e9, 1e9, 99.999, -29.999)]),
        document([(1e-300, 1e-300, 0.0, 0.0)]),
        document([(1e-300, 1e9, 99.999, -29.999)]),
        document([(1e9, 1e-300, 0.0, 0.0)]),
        document([(0.1, 0.2, 0.3, -0.1)]),
        document([(123456789.123456, 987654321.987654, 54.321, -12.345)]),
        document([(1.0, 1.0, 99.999999999, -29.999999999)]),
    ]


def state_cases():
    first = (100.0, 20.0, 50.0, -10.0)
    second = (10.0, 90.0, 25.0, -28.0)
    return [
        document([first, first, first, first]),
        document([first, second, first, second, first, second]),
        document([second, second, second, second]),
        document([first, second, second, first]),
    ]


def format_cases():
    return [
        "\n100 20 50 -10\n\n\n10 90 25 -28\n\n0 0 0 0\n\n",
        "100\t20\t50\t-10\n10\t90\t25\t-28\n0\t0\t0\t0\n",
        "100 20 50 -10\r\n10 90 25 -28\r\n0 0 0 0\r\n",
        "+100 020 050 -010\n0 0 0 0\n",
        "1e2 2e1 5e1 -1e1\n0 0 0 0\n",
        ".5 1. 2.5 -.5\n0 0 0 0\n",
        "100 20 50 -10   \n10 90 25 -28   \n0 0 0 0\n",
        "0.5 0.5 0.0 -0.0\n0 0 0 0\n",
    ]


def heuristic_cases():
    return [
        document([(10.0, 90.0, 25.0, -28.0)]),
        document([(0.0, 100.0, 0.0, -29.0)]),
        document([(1.0, 1000.0, 0.0, -1.0)]),
        document([(1000.0, 1.0, 99.9, -1.0)]),
        document([(100.0, 1.0, 0.0, -20.0)]),
        document([(5.0, 500.0, 50.0, -25.0)]),
        document([(100.0, 100.0, 0.0, 0.0)]),
        document([(1.0, 1.0, 99.9, -29.9)]),
    ]


def exhaustive_blocks():
    cases = []
    for mw in (0.0, 0.5, 1.0):
        for mi in (0.0, 0.5, 1.0):
            if mw + mi == 0.0:
                continue
            for tw in (0.0, 50.0):
                for ti in (-20.0, 0.0):
                    cases.append((mw, mi, tw, ti))
    for index in range(0, len(cases), 5):
        yield f"g{index:03d}", document(cases[index:index + 5])


def long_numbers(rng):
    return (
        rng.uniform(0.0, 1e9),
        rng.uniform(0.0, 1e9),
        rng.uniform(0.0, 99.999999),
        rng.uniform(-29.999999, 0.0),
    )


rng = random.Random(20261214)
MAX_INPUT_CASES = [long_numbers(rng) for _ in range(60000)]
MAX_INPUT = document(MAX_INPUT_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_CASES = [(999999999.9, 999999999.9, 99.9, -29.9)] * 100000
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
LONG_RUN = document([(123456.789, 987654.321, 45.678, -12.345)] * 50000)
LONG_RUN_EXPECTED = oracle(LONG_RUN)

suite = Suite("DRINK", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(0.1, 0.1, 0.0, 0.0)]),
    document([(0.0, 0.001, 0.0, 0.0)]),
    document([(0.001, 0.0, 0.0, 0.0)]),
    document([(0.5, 0.5, 0.1, -0.1)]),
    document([(1.0, 1.0, 1.0, -1.0)]),
])
suite.add_many("03_boundary", [
    document([(0.0, 100.0, 0.0, 0.0)]),
    document([(100.0, 0.0, 0.0, 0.0)]),
    document([(1.0, 0.0, 99.999, 0.0)]),
    document([(0.0, 1.0, 0.0, -29.999)]),
    document([(100.0, 100.0, 99.999, -29.999)]),
    document([(0.000001, 0.000001, 0.0, 0.0)]),
])
for label, text in structured_cases():
    suite.add("04_structured", label, text)
suite.add("05_adversarial", "energy_boundaries", boundary_cases())
suite.random_cases(lambda rng, count: document(
    [random_case(rng) for _ in range(count)]), seeds=32, per_seed=25)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "wide_precision", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "huge_masses", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", format_cases())
suite.add_many("11_state", state_cases())
suite.add_many("12_numeric", numeric_cases())
suite.add("13_long_run", "repeated_mix", LONG_RUN, expected=LONG_RUN_EXPECTED)
suite.add("14_extreme", "combined_maxima", document([
    (1e9, 1e9, 99.999, -29.999),
    (1e9, 0.0, 99.999, 0.0),
    (0.0, 1e9, 0.0, -29.999),
    (1e9, 1e9, 0.0, 0.0),
    (1.0, 1e9, 99.999, -29.999),
]))
suite.add_many("15_envelope", [
    document([(100.0, 20.0, 50.0, -10.0)], sentinel=False, tail=""),
    document([(100.0, 20.0, 50.0, -10.0)], sep="\r\n", tail="\r\n"),
    document([(100.0, 20.0, 50.0, -10.0)], sep="\t"),
    "000100 000020 000050 -000010\n0 0 0 0\n",
    "100 20 50 -10 \n0 0 0 0 \n",
])
suite.skip("16_recursion", "the answer is a closed formula with no recursion or search")
suite.skip("17_memory", "each case keeps a handful of doubles, constant memory")
suite.add("18_precision", "rounding_boundaries", precision_cases())
suite.skip("19_collision", "no hashing or keyed lookup is used anywhere in the arithmetic")
suite.add_many("20_heuristic_trap", heuristic_cases())

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
