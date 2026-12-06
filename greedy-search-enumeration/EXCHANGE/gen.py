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

MAX_DAYS = 100000
MAX_CASES = 5
ANSWER_LIMIT = 1e9
SAMPLE = "1\n3 100\n1 1 1\n1 2 2\n2 2 3\n"


def brute_case(day_count, capital, mone_rates, luck_rates, share_rates):
    best_capital = [capital] * (day_count + 1)
    for day_index in range(1, day_count + 1):
        mone_rate = mone_rates[day_index - 1]
        luck_rate = luck_rates[day_index - 1]
        best = best_capital[day_index - 1]
        for earlier in range(1, day_index):
            denominator = mone_rates[earlier - 1] * share_rates[earlier - 1] + luck_rates[earlier - 1]
            if denominator <= 0.0:
                continue
            factor = (share_rates[earlier - 1] * mone_rate + luck_rate) / denominator
            candidate = best_capital[earlier] * factor
            if candidate > best:
                best = candidate
        best_capital[day_index] = best
    return best_capital[day_count]


def fast_case(day_count, capital, mone_rates, luck_rates, share_rates):
    best_capital = [capital] * (day_count + 1)
    denominators = [mone_rates[i] * share_rates[i] + luck_rates[i] for i in range(day_count)]

    def divide(left, right):
        if left >= right:
            if left > 0 and best_capital[left - 1] > best_capital[left]:
                best_capital[left] = best_capital[left - 1]
            return
        middle = (left + right) // 2
        divide(left, middle)
        lines = []
        for earlier in range(left, middle + 1):
            denominator = denominators[earlier - 1]
            if denominator <= 0.0 or best_capital[earlier] <= 0.0:
                continue
            lines.append((best_capital[earlier] * share_rates[earlier - 1] / denominator,
                          best_capital[earlier] / denominator))
        if lines:
            lines.sort()
            hull = []
            for slope, intercept in lines:
                if hull and slope == hull[-1][0]:
                    if intercept <= hull[-1][1]:
                        continue
                    hull.pop()
                while len(hull) >= 2:
                    first_slope, first_intercept = hull[-2]
                    second_slope, second_intercept = hull[-1]
                    if ((first_intercept - second_intercept) * (slope - second_slope)
                            >= (second_intercept - intercept) * (second_slope - first_slope)):
                        hull.pop()
                    else:
                        break
                hull.append((slope, intercept))
            queries = []
            infinite_queries = []
            for day_index in range(middle + 1, right + 1):
                if luck_rates[day_index - 1] > 0.0:
                    queries.append((mone_rates[day_index - 1] / luck_rates[day_index - 1], day_index))
                elif mone_rates[day_index - 1] > 0.0:
                    infinite_queries.append(day_index)
            queries.sort()
            pointer = 0
            for coordinate, day_index in queries:
                while pointer + 1 < len(hull):
                    current = hull[pointer][0] * coordinate + hull[pointer][1]
                    following = hull[pointer + 1][0] * coordinate + hull[pointer + 1][1]
                    if following >= current:
                        pointer += 1
                    else:
                        break
                candidate = (hull[pointer][0] * coordinate + hull[pointer][1]) * luck_rates[day_index - 1]
                if candidate > best_capital[day_index]:
                    best_capital[day_index] = candidate
            if infinite_queries:
                best_slope = hull[-1][0]
                for day_index in infinite_queries:
                    candidate = best_slope * mone_rates[day_index - 1]
                    if candidate > best_capital[day_index]:
                        best_capital[day_index] = candidate
        divide(middle + 1, right)

    divide(1, day_count)
    return best_capital[day_count]


def solve_case(day_count, capital, mone_rates, luck_rates, share_rates):
    if day_count <= 350:
        return brute_case(day_count, capital, mone_rates, luck_rates, share_rates)
    return fast_case(day_count, capital, mone_rates, luck_rates, share_rates)


def oracle(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor])
    cursor += 1
    answers = []
    for _ in range(case_count):
        day_count = int(tokens[cursor])
        cursor += 1
        capital = float(tokens[cursor])
        cursor += 1
        mone_rates = [0.0] * day_count
        luck_rates = [0.0] * day_count
        share_rates = [0.0] * day_count
        for day_index in range(day_count):
            mone_rates[day_index] = float(tokens[cursor])
            luck_rates[day_index] = float(tokens[cursor + 1])
            share_rates[day_index] = float(tokens[cursor + 2])
            cursor += 3
        answers.append(f"{solve_case(day_count, capital, mone_rates, luck_rates, share_rates):.3f}")
    return "\n".join(answers) + "\n"


def fmt(value):
    if abs(value) < 1e-12:
        return "0"
    if abs(value - round(value)) < 1e-9:
        return str(int(round(value)))
    text = f"{value:.6f}".rstrip("0").rstrip(".")
    return text if text else "0"


def render(cases):
    pieces = [str(len(cases))]
    for day_count, capital, rows in cases:
        pieces.append(f"{day_count} {fmt(capital)}")
        for mone_rate, luck_rate, share_rate in rows:
            pieces.append(f"{fmt(mone_rate)} {fmt(luck_rate)} {fmt(share_rate)}")
    return "\n".join(pieces) + "\n"


def add_case(suite, case_class, label, text, expected=None):
    normalized = text if text.endswith("\n") else text + "\n"
    answer_text = expected if expected is not None else oracle(normalized)
    answers = answer_text.split()
    assert len(answers) == int(normalized.split()[0])
    for answer in answers:
        assert float(answer) < ANSWER_LIMIT, f"{case_class}_{label}: answer {answer} is not below the stated bound"
    suite.add(case_class, label, normalized, expected=answer_text)


def add_cases(suite, case_class, label, cases):
    add_case(suite, case_class, label, render(cases))


def simple_case(day_count, capital, mone_rate, luck_rate, share_rate):
    return day_count, capital, [(mone_rate, luck_rate, share_rate)] * day_count


def make_tiny():
    return [
        render([simple_case(1, 100, 1, 1, 1)]),
        render([simple_case(1, 100, 0, 0, 0)]),
        render([simple_case(1, 0, 10, 10, 100)]),
        render([simple_case(1, 1, 10, 0, 100)]),
        render([simple_case(1, 1, 0, 10, 100)]),
        render([simple_case(2, 10, 1, 1, 1)]),
        render([(2, 10, [(1, 1, 1), (2, 2, 1)])]),
        render([(2, 100, [(1, 0, 100), (10, 0, 0)])]),
        render([(2, 100, [(0, 10, 100), (0, 0, 0)])]),
        render([(3, 1, [(1, 1, 1), (10, 10, 100), (0, 0, 0)])]),
    ]


def make_boundary():
    return [
        render([
            (1, 999999999, [(0, 0, 0)]),
            (1, 999999999, [(10, 10, 100)]),
            (1, 1, [(0, 10, 0)]),
            (1, 1, [(10, 0, 0)]),
            (1, 1, [(10, 10, 0)]),
        ]),
        render([
            (2, 1, [(0.000001, 10, 100), (10, 0.000001, 100)]),
            (2, 1, [(10, 0.000001, 0), (0.000001, 10, 100)]),
            (2, 999999999, [(1, 1, 1), (1, 1, 1)]),
            (2, 1, [(0, 10, 100), (10, 10, 100)]),
            (2, 1, [(10, 0, 100), (10, 10, 0)]),
        ]),
        render([(1000, 1, [(10.0 - 9.0 * i / 999, 10.0 - 5.0 * i / 999, 100.0) for i in range(1000)])]),
        render([(1000, 999999999, [(10.0 - 9.0 * i / 999, 10.0 - 5.0 * i / 999, 0.0) for i in range(1000)])]),
    ]


def make_structured():
    equal_rows = [(1, 1, 1)] * 1000
    increasing_rows = [(1.0 + 9.0 * i / 999, 10, 100) for i in range(1000)]
    decreasing_rows = [(10.0 - 9.0 * i / 999, 10.0 - 5.0 * i / 999, 100) for i in range(1000)]
    alternating_rows = [(1 if i % 2 == 0 else 10, 10, 10) for i in range(6)]
    clustered_rows = [(1.0 + i / 1000, 1.0 + i / 1000, 1.0 + (i % 7)) for i in range(100)]
    block = [(1, 1, 1), (2, 2, 2), (3, 3, 3), (1, 2, 3), (2, 1, 2)]
    return [
        render([(1000, 100000, equal_rows)]),
        render([(1000, 1000000, increasing_rows)]),
        render([(1000, 1000, decreasing_rows)]),
        render([(6, 100000, alternating_rows)]),
        render([(100, 10000, clustered_rows)]),
        render([(len(block) * 4, 1000, block * 4)]),
    ]


def sawtooth_rows(seed, day_count, blocks, rate_mode):
    rng = random.Random(seed)
    block_length = day_count // blocks
    rows = []
    for block in range(blocks):
        mone_start = 10.0 - block * 0.01
        luck_start = 10.0 - block * 0.005
        mone_end = 0.02 + block * 0.0001
        luck_end = 5.0 - block * 0.001
        for step in range(block_length):
            position = step / (block_length - 1)
            mone_rate = mone_start + (mone_end - mone_start) * position
            luck_rate = luck_start + (luck_end - luck_start) * position
            if rate_mode == 0:
                share_rate = 100.0
            elif rate_mode == 1:
                share_rate = 50.0 + 50.0 * ((step * 37 + block * 11 + seed) % 100) / 99.0
            elif rate_mode == 2:
                share_rate = 1.0 + 99.0 * ((step * 13 + block * 7 + seed) % 1000) / 999.0
            else:
                share_rate = 100.0 - 99.0 * ((step * 17 + block * 3 + seed) % 1000) / 999.0
            rows.append((round(mone_rate, 6), round(luck_rate, 6), round(share_rate, 6)))
    return rows


def make_adversarial():
    capitals = [0.9, 1.5, 0.3, 2.0, 0.7]
    cases = []
    for case_index in range(MAX_CASES):
        rows = sawtooth_rows(1000 + case_index, MAX_DAYS, 5, case_index)
        cases.append((MAX_DAYS, capitals[case_index], rows))
    return render(cases)


def make_max_input():
    capitals = [100.0, 50.0, 20.0, 10.0, 5.0]
    cases = []
    for case_index in range(MAX_CASES):
        rows = sawtooth_rows(2000 + case_index, MAX_DAYS, 4, (case_index + 1) % 4)
        cases.append((MAX_DAYS, capitals[case_index], rows))
    return render(cases)


def make_random(rng, count):
    case_count = min(count, MAX_CASES)
    cases = []
    for case_index in range(case_count):
        day_count = rng.randint(1, 500)
        block_count = min(rng.randint(1, 3), day_count)
        small_range = rng.random() < 0.5
        capital = round(rng.uniform(1.0, 1000000.0), 3)
        rows = []
        block_length = day_count // block_count
        for block in range(block_count):
            if small_range:
                mone_start = rng.uniform(0.5, 1.5)
                luck_start = rng.uniform(0.5, 1.5)
                mone_end = rng.uniform(0.5, mone_start)
                luck_end = rng.uniform(0.5, luck_start)
                rate_cap = 10.0
            else:
                mone_start = rng.uniform(1.0, 10.0)
                luck_start = rng.uniform(1.0, 10.0)
                mone_end = rng.uniform(1.0, mone_start)
                luck_end = rng.uniform(1.0, luck_start)
                rate_cap = 100.0
            for step in range(block_length):
                position = step / max(1, block_length - 1)
                mone_rate = mone_start + (mone_end - mone_start) * position
                luck_rate = luck_start + (luck_end - luck_start) * position
                share_rate = rng.uniform(0.0, rate_cap)
                rows.append((round(mone_rate, 6), round(luck_rate, 6), round(share_rate, 6)))
        while len(rows) < day_count:
            rows.append((round(rows[-1][0] * 0.999, 6), round(rows[-1][1] * 0.999, 6), round(rows[-1][2], 6)))
        cases.append((day_count, capital, rows))
    return render(cases)


def exhaustive_blocks():
    values = [0, 1, 2]
    single = [(mone_rate, luck_rate, share_rate)
              for mone_rate in values
              for luck_rate in values
              for share_rate in values]
    group = []
    for index, row in enumerate(single):
        group.append((1, 1, [row]))
        if len(group) == MAX_CASES:
            yield f"n1_{index // MAX_CASES:03d}", render(group)
            group = []
    if group:
        yield "n1_tail", render(group)
    pairs = [(first, second) for first in single for second in single]
    group = []
    for index, (first, second) in enumerate(pairs):
        group.append((2, 1, [first, second]))
        if len(group) == MAX_CASES:
            yield f"n2_{index // MAX_CASES:03d}", render(group)
            group = []
    if group:
        yield "n2_tail", render(group)


def make_format():
    return [
        "1\r\n3 100\r\n1 1 1\r\n1 2 2\r\n2 2 3\r\n",
        "  1  \n  3   100  \n 1 1 1 \n 1 2 2 \n 2 2 3 \n",
        "\n\n2\n\n2 100\n1 1 1\n\n1 2 2\n\n2 100\n1 1 1\n1 2 2\n\n",
        "2\n3 100.000\n1 1 1\n1 2 2\n2 2 3\n1 100\n1 1 1\n",
        "3\n2 100\n1 1 1\n1 2 2\n2 100\n1 1 1\n1 2 2\n2 100\n1 1 1\n1 2 2\n",
        "1\n1 0.500\n0.500 0.500 0.500\n",
    ]


def make_state():
    repeated = [(3, 100, [(1, 1, 1), (1, 2, 2), (2, 2, 3)])] * 5
    mixed = [
        simple_case(1, 100, 1, 1, 1),
        simple_case(5, 100, 2, 1, 3),
        simple_case(10, 100, 1, 2, 4),
        simple_case(2, 100, 10, 10, 100),
        simple_case(3, 100, 0, 10, 100),
    ]
    zero_then_positive = [
        simple_case(2, 100, 1, 0, 100),
        simple_case(2, 100, 1, 1, 1),
        simple_case(2, 0, 10, 10, 100),
        simple_case(2, 999999999, 1, 1, 1),
        simple_case(2, 1, 0, 0, 0),
    ]
    large_then_small = [
        simple_case(3, 999999999, 1, 1, 1),
        simple_case(3, 1, 1, 1, 1),
        simple_case(3, 500000000, 2, 2, 2),
        simple_case(3, 0.001, 1, 1, 1),
        simple_case(3, 1000, 10, 10, 100),
    ]
    block = [(1, 1, 1), (1, 2, 2), (2, 2, 3)]
    return [
        render(repeated),
        render(mixed),
        render(zero_then_positive),
        render(large_then_small),
        render([(len(block) * 5, 100, block * 5)]),
    ]


def make_numeric():
    return [
        render([(1, 999999999.999, [(1, 1, 1)])]),
        render([(2, 900000, [(0.01, 0, 100), (10, 0, 0)])]),
        render([(30, 900000, [(0.01 + i * 0.001, 0, 100) if i < 15 else (10, 0, 0) for i in range(30)])]),
        render([(1000, 999999999, [(10.0 - 9.0 * i / 999, 10.0 - 5.0 * i / 999, 100.0) for i in range(1000)])]),
        render([(6, 1, [(0.000001, 10, 100), (10, 0.000001, 100)] * 3)]),
        render([(3, 0.000001, [(1, 1, 1), (2, 2, 2), (3, 3, 3)])]),
    ]


assert oracle(SAMPLE) == "225.000\n"
assert oracle("1\n1 100\n1 1 1\n") == "100.000\n"
assert oracle("1\n2 10\n1 1 1\n10 10 1\n") == "100.000\n"
assert oracle("1\n2 10\n1 1 1\n2 2 1\n") == "20.000\n"
assert oracle("1\n2 100\n1 0 100\n10 0 0\n") == "1000.000\n"
assert fast_case(6, 100, [1, 2, 1, 2, 1, 2], [1, 1, 1, 1, 1, 1], [1, 1, 1, 1, 1, 1]) == brute_case(
    6, 100, [1, 2, 1, 2, 1, 2], [1, 1, 1, 1, 1, 1], [1, 1, 1, 1, 1, 1])

suite = Suite("EXCHANGE", oracle, ROOT)
suite.sample(SAMPLE)

for index, text in enumerate(make_tiny()):
    add_case(suite, "02_tiny", f"c{index:03d}", text)

for index, text in enumerate(make_boundary()):
    add_case(suite, "03_boundary", f"c{index:03d}", text)

for index, text in enumerate(make_structured()):
    add_case(suite, "04_structured", f"c{index:03d}", text)

add_case(suite, "05_adversarial", "max_shape", make_adversarial())
suite.random_cases(make_random, seeds=16, per_seed=5)
suite.exhaustive_cases(exhaustive_blocks)
add_case(suite, "08_max_input", "legal_max", make_max_input())

output_capitals = [999999999.999, 999999999.998, 999999999.997, 999999999.996, 999999999.995]
add_cases(suite, "09_max_output", "formatted", [(1, value, [(1, 1, 1)]) for value in output_capitals])

for index, text in enumerate(make_format()):
    add_case(suite, "10_format", f"c{index:03d}", text)

for index, text in enumerate(make_state()):
    add_case(suite, "11_state", f"c{index:03d}", text)

for index, text in enumerate(make_numeric()):
    add_case(suite, "12_numeric", f"c{index:03d}", text)

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
