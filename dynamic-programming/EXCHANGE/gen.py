#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for parent in ROOT.parents:
    tools = parent / "skills" / "spoj" / "tools" / "spoj_hardcases.py"
    if tools.exists():
        sys.path.insert(0, str(tools.parent))
        break
    fallback = parent / "bin" / "spoj_hardcases.py"
    if fallback.exists():
        sys.path.insert(0, str(fallback.parent))
        break
from spoj_hardcases import Suite

MAX_CASES = 5
MAX_DAYS = 100000
ANSWER_LIMIT = 1e9
WIDEST_ROW_BYTES = 28
MAX_INPUT_BYTES = MAX_CASES * (MAX_DAYS * WIDEST_ROW_BYTES + 16) + 8
MAX_OUTPUT_BYTES = MAX_CASES * 14
SAMPLE = "1\n3 100\n1 1 1\n1 2 2\n2 2 3\n"


def direct_answer(dayCount, capital, monePrices, luckPrices, shareLimits):
    cash = [capital] * (dayCount + 1)
    for dayIndex in range(1, dayCount + 1):
        best = cash[dayIndex - 1]
        for earlier in range(1, dayIndex):
            denominator = monePrices[earlier - 1] * shareLimits[earlier - 1] + luckPrices[earlier - 1]
            if denominator <= 0.0:
                continue
            candidate = cash[earlier] * (shareLimits[earlier - 1] * monePrices[dayIndex - 1]
                                         + luckPrices[dayIndex - 1]) / denominator
            if candidate > best:
                best = candidate
        cash[dayIndex] = best
    return cash[dayCount]


def divide_answer(dayCount, capital, monePrices, luckPrices, shareLimits):
    cash = [capital] * (dayCount + 1)
    denominators = [monePrices[index] * shareLimits[index] + luckPrices[index]
                    for index in range(dayCount)]

    def divide(left, right):
        if left >= right:
            if left > 0 and cash[left - 1] > cash[left]:
                cash[left] = cash[left - 1]
            return
        middle = (left + right) >> 1
        divide(left, middle)
        lines = []
        for earlier in range(left, middle + 1):
            denominator = denominators[earlier - 1]
            value = cash[earlier]
            if denominator > 0.0 and value > 0.0:
                lines.append((value * shareLimits[earlier - 1] / denominator,
                              value / denominator))
        if lines:
            lines.sort()
            hull = []
            for slope, intercept in lines:
                if hull and slope == hull[-1][0]:
                    if intercept <= hull[-1][1]:
                        continue
                    hull.pop()
                while len(hull) >= 2:
                    firstSlope, firstIntercept = hull[-2]
                    secondSlope, secondIntercept = hull[-1]
                    if ((firstIntercept - secondIntercept) * (slope - secondSlope)
                            >= (secondIntercept - intercept) * (secondSlope - firstSlope)):
                        hull.pop()
                    else:
                        break
                hull.append((slope, intercept))
            queries = []
            infiniteQueries = []
            for dayIndex in range(middle + 1, right + 1):
                if luckPrices[dayIndex - 1] > 0.0:
                    queries.append((monePrices[dayIndex - 1] / luckPrices[dayIndex - 1], dayIndex))
                elif monePrices[dayIndex - 1] > 0.0:
                    infiniteQueries.append(dayIndex)
            if queries:
                queries.sort()
                lastHull = len(hull) - 1
                pointer = 0
                for coordinate, dayIndex in queries:
                    while pointer < lastHull:
                        current = hull[pointer][0] * coordinate + hull[pointer][1]
                        following = hull[pointer + 1][0] * coordinate + hull[pointer + 1][1]
                        if following >= current:
                            pointer += 1
                        else:
                            break
                    candidate = (hull[pointer][0] * coordinate + hull[pointer][1]) * luckPrices[dayIndex - 1]
                    if candidate > cash[dayIndex]:
                        cash[dayIndex] = candidate
            if infiniteQueries:
                bestSlope = hull[-1][0]
                for dayIndex in infiniteQueries:
                    candidate = bestSlope * monePrices[dayIndex - 1]
                    if candidate > cash[dayIndex]:
                        cash[dayIndex] = candidate
        divide(middle + 1, right)

    divide(1, dayCount)
    return cash[dayCount]


def solve_case(dayCount, capital, monePrices, luckPrices, shareLimits):
    if dayCount <= 120:
        return direct_answer(dayCount, capital, monePrices, luckPrices, shareLimits)
    return divide_answer(dayCount, capital, monePrices, luckPrices, shareLimits)


def oracle(text):
    tokens = text.split()
    cursor = 0
    caseCount = int(tokens[cursor])
    cursor += 1
    answers = []
    for _ in range(caseCount):
        dayCount = int(tokens[cursor])
        cursor += 1
        capital = float(tokens[cursor])
        cursor += 1
        monePrices = [0.0] * dayCount
        luckPrices = [0.0] * dayCount
        shareLimits = [0.0] * dayCount
        for dayIndex in range(dayCount):
            monePrices[dayIndex] = float(tokens[cursor])
            luckPrices[dayIndex] = float(tokens[cursor + 1])
            shareLimits[dayIndex] = float(tokens[cursor + 2])
            cursor += 3
        answers.append(f"{solve_case(dayCount, capital, monePrices, luckPrices, shareLimits):.3f}")
    return "\n".join(answers) + "\n"


def format_value(value, digits):
    if digits is not None:
        return f"{value:.{digits}f}"
    if abs(value) < 1e-12:
        return "0"
    if abs(value - round(value)) < 1e-9:
        return str(int(round(value)))
    text = f"{value:.6f}".rstrip("0").rstrip(".")
    return text if text else "0"


def render(cases, digits=None):
    pieces = [str(len(cases))]
    for dayCount, capital, rows in cases:
        pieces.append(f"{dayCount} {format_value(capital, digits)}")
        for monePrice, luckPrice, shareLimit in rows:
            pieces.append(" ".join(format_value(value, digits)
                                   for value in (monePrice, luckPrice, shareLimit)))
    return "\n".join(pieces) + "\n"


def add_case(suite, caseClass, label, text, expected=None, raw=False):
    if raw:
        answerText = expected
        suite.add(caseClass, label, text, expected=answerText, raw=True)
        return
    normalized = text if text.endswith("\n") else text + "\n"
    answerText = expected if expected is not None else oracle(normalized)
    answers = answerText.split()
    assert len(answers) == int(normalized.split()[0]), f"{caseClass}_{label}: answer count"
    for answer in answers:
        assert float(answer) < ANSWER_LIMIT, f"{caseClass}_{label}: answer {answer} over bound"
    suite.add(caseClass, label, normalized, expected=answerText)


def add_cases(suite, caseClass, label, cases, digits=None):
    add_case(suite, caseClass, label, render(cases, digits))


def constant_case(dayCount, capital, monePrice, luckPrice, shareLimit):
    return dayCount, capital, [(monePrice, luckPrice, shareLimit)] * dayCount


def sawtooth_rows(seed, dayCount, blockCount, rateMode):
    source = random.Random(seed)
    blockLength = max(1, dayCount // blockCount)
    rows = []
    for block in range(blockCount):
        moneStart = 9.5 - block * 0.15
        moneEnd = 0.5 + block * 0.05
        luckStart = 9.0 - block * 0.05
        luckEnd = 1.0 + block * 0.02
        for step in range(blockLength):
            position = step / max(1, blockLength - 1)
            monePrice = moneStart + (moneEnd - moneStart) * position
            luckPrice = luckStart + (luckEnd - luckStart) * position
            if rateMode == 0:
                shareLimit = 100.0
            elif rateMode == 1:
                shareLimit = 1.0 + (step % 97) * 0.5
            elif rateMode == 2:
                shareLimit = 50.0 + (step * 37) % 50
            elif rateMode == 3:
                shareLimit = source.uniform(0.0, 100.0)
            else:
                shareLimit = 0.5 + (step % 13)
            rows.append((round(monePrice, 2), round(luckPrice, 2), round(shareLimit, 2)))
    while len(rows) < dayCount:
        rows.append(rows[-1])
    return rows


def make_tiny():
    return [
        render([constant_case(1, 100, 1, 1, 1)]),
        render([constant_case(1, 100, 0, 0, 0)]),
        render([constant_case(1, 0, 10, 10, 100)]),
        render([constant_case(1, 1, 10, 0, 100)]),
        render([constant_case(1, 1, 0, 10, 100)]),
        render([constant_case(1, 0.001, 10, 10, 0)]),
        render([constant_case(2, 10, 1, 1, 1)]),
        render([(2, 10, [(1, 1, 1), (2, 2, 1)])]),
        render([(2, 100, [(1, 0, 100), (10, 0, 0)])]),
        render([(2, 100, [(0, 10, 100), (0, 0, 0)])]),
        render([(3, 1, [(1, 1, 1), (10, 10, 100), (0, 0, 0)])]),
        render([(3, 2, [(2, 0, 0), (0, 2, 0), (0, 0, 0)])]),
    ]


def make_boundary():
    return [
        render([constant_case(1, 999999999.999, 0, 0, 0),
                constant_case(1, 999999999.999, 10, 10, 100),
                constant_case(1, 1, 0, 10, 0),
                constant_case(1, 1, 10, 0, 0),
                constant_case(1, 1, 10, 10, 0)]),
        render([(2, 1, [(0.01, 10, 100), (10, 0.01, 100)]),
                (2, 1, [(10, 0.01, 0), (0.01, 10, 100)]),
                (2, 999999999.999, [(1, 1, 1), (1, 1, 1)]),
                (2, 1, [(0, 10, 100), (10, 10, 100)]),
                (2, 1, [(10, 0, 100), (10, 10, 0)])]),
        render([(1000, 1, [(10.0 - 9.0 * index / 999, 10.0 - 5.0 * index / 999, 100.0)
                           for index in range(1000)])]),
        render([(1000, 999999999.999, [(10.0 - 9.0 * index / 999, 10.0 - 5.0 * index / 999, 0.0)
                                       for index in range(1000)])]),
        render([constant_case(20000, 1, 10, 10, 0)]),
    ]


def make_structured():
    equalRows = [(1, 1, 1)] * 1000
    increasingRows = [(1.0 + 9.0 * index / 999, 10, 100) for index in range(1000)]
    decreasingRows = [(10.0 - 9.0 * index / 999, 10.0 - 5.0 * index / 999, 100) for index in range(1000)]
    alternatingRows = [(1 if index % 2 == 0 else 10, 10, 10) for index in range(6)]
    clusteredRows = [(1.0 + index / 1000, 1.0 + index / 1000, 1.0 + (index % 7)) for index in range(100)]
    block = [(1, 1, 1), (2, 2, 2), (3, 3, 3), (1, 2, 3), (2, 1, 2)]
    return [
        render([(1000, 100000, equalRows)]),
        render([(1000, 1000000, increasingRows)]),
        render([(1000, 1000, decreasingRows)]),
        render([(6, 100000, alternatingRows)]),
        render([(100, 10000, clusteredRows)]),
        render([(len(block) * 4, 1000, block * 4)]),
        render([(400, 5000, sawtooth_rows(11, 400, 4, 3))]),
    ]


def make_adversarial():
    return [
        render([(5000, 3.0, sawtooth_rows(1000 + caseIndex, 5000, 4, caseIndex))
                for caseIndex in range(MAX_CASES)]),
        render([(5000, 1.5, sawtooth_rows(2000 + caseIndex, 5000, 4, (caseIndex + 1) % 5))
                for caseIndex in range(MAX_CASES)]),
    ]


def make_max_input():
    rows = sawtooth_rows(3000, MAX_DAYS, 4, 0)
    capitals = [6.25, 12.5, 25.0, 50.0, 100.0]
    monePrices = [row[0] for row in rows]
    luckPrices = [row[1] for row in rows]
    shareLimits = [row[2] for row in rows]
    baseAnswer = divide_answer(MAX_DAYS, capitals[0], monePrices, luckPrices, shareLimits)
    doubledAnswer = divide_answer(MAX_DAYS, capitals[1], monePrices, luckPrices, shareLimits)
    assert doubledAnswer == 2.0 * baseAnswer, "max input is not scale stable"
    answerText = "\n".join(f"{baseAnswer * factor:.3f}"
                           for factor in (1.0, 2.0, 4.0, 8.0, 16.0)) + "\n"
    return render([(MAX_DAYS, capital, rows) for capital in capitals], digits=6), answerText


def make_random(source, blockSize):
    caseCount = min(blockSize, MAX_CASES)
    cases = []
    for _ in range(caseCount):
        dayCount = source.randint(1, 400)
        capital = round(source.uniform(0.5, 1000000.0), 3)
        rows = []
        blockCount = min(source.randint(1, 4), dayCount)
        blockLength = max(1, dayCount // blockCount)
        for block in range(blockCount):
            moneStart = source.uniform(0.5, 10.0)
            luckStart = source.uniform(0.5, 10.0)
            moneEnd = source.uniform(0.5, 10.0)
            luckEnd = source.uniform(0.5, 10.0)
            rateCap = source.choice([1.0, 10.0, 50.0, 100.0])
            for step in range(blockLength):
                position = step / max(1, blockLength - 1)
                monePrice = moneStart + (moneEnd - moneStart) * position
                luckPrice = luckStart + (luckEnd - luckStart) * position
                shareLimit = source.uniform(0.0, rateCap)
                rows.append((round(monePrice, 3), round(luckPrice, 3), round(shareLimit, 3)))
        while len(rows) < dayCount:
            rows.append(rows[-1])
        cases.append((dayCount, capital, rows))
    return render(cases)


def exhaustive_blocks():
    values = [0, 1, 2]
    single = [(monePrice, luckPrice, shareLimit)
              for monePrice in values
              for luckPrice in values
              for shareLimit in values]
    group = []
    for index, row in enumerate(single):
        group.append((1, 1, [row]))
        if len(group) == MAX_CASES:
            yield f"n1_{index // MAX_CASES:03d}", render(group)
            group = []
    if group:
        yield "n1_tail", render(group)
    subset = [(0, 0, 0), (0, 1, 2), (1, 0, 1), (1, 1, 1), (2, 1, 0),
              (1, 2, 0), (2, 2, 2), (0, 2, 1), (2, 0, 2)]
    pairs = [(first, second) for first in subset for second in subset]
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
        "1\n3 100\n1.00 1.00 1.000000\n1.000 2.0000 2.0\n2 2 3\n",
    ]


def make_state():
    repeated = [(3, 100, [(1, 1, 1), (1, 2, 2), (2, 2, 3)])] * 5
    mixed = [
        constant_case(1, 100, 1, 1, 1),
        constant_case(5, 100, 2, 1, 3),
        constant_case(10, 100, 1, 2, 4),
        constant_case(2, 100, 10, 10, 100),
        constant_case(3, 100, 0, 10, 100),
    ]
    zeroThenPositive = [
        constant_case(2, 100, 1, 0, 100),
        constant_case(2, 100, 1, 1, 1),
        constant_case(2, 0, 10, 10, 100),
        constant_case(2, 999999999.999, 1, 1, 1),
        constant_case(2, 1, 0, 0, 0),
    ]
    largeThenSmall = [
        constant_case(3, 999999999.999, 1, 1, 1),
        constant_case(3, 1, 1, 1, 1),
        constant_case(3, 500000000, 2, 2, 2),
        constant_case(3, 0.001, 1, 1, 1),
        constant_case(3, 1000, 10, 10, 100),
    ]
    block = [(1, 1, 1), (1, 2, 2), (2, 2, 3)]
    return [
        render(repeated),
        render(mixed),
        render(zeroThenPositive),
        render(largeThenSmall),
        render([(len(block) * 5, 100, block * 5)]),
        render([(20, 7, [(1, 1, 1)] * 10 + [(10, 1, 100)] * 10)]),
    ]


def make_numeric():
    return [
        render([constant_case(1, 999999999.999, 1, 1, 1)]),
        render([(2, 900000, [(0.01, 0, 100), (10, 0, 0)])]),
        render([(30, 900000, [(0.01 + index * 0.001, 0, 100) if index < 15 else (10, 0, 0)
                             for index in range(30)])]),
        render([(1000, 999999999.999, [(10.0 - 9.0 * index / 999, 10.0 - 5.0 * index / 999, 100.0)
                                       for index in range(1000)])]),
        render([(6, 1, [(0.01, 10, 100), (10, 0.01, 100)] * 3)]),
        render([(3, 0.000001, [(1, 1, 1), (2, 2, 2), (3, 3, 3)])]),
        render([(4, 1e-09, [(10, 10, 100), (0.01, 0.01, 100), (10, 0.01, 100), (0.01, 10, 100)])]),
    ]


def make_long_run():
    rows = sawtooth_rows(4000, MAX_DAYS, 3, 2)
    case = (MAX_DAYS, 2.0, rows)
    single = render([case], digits=2)
    repeated = render([case] * MAX_CASES, digits=2)
    singleAnswer = oracle(single).strip()
    return repeated, "\n".join([singleAnswer] * MAX_CASES) + "\n"


def make_extreme():
    rows = []
    blockLength = MAX_DAYS // 4
    for block in range(4):
        for step in range(blockLength):
            position = step / max(1, blockLength - 1)
            if block % 2 == 0:
                monePrice = 10.0 - 9.99 * position
                luckPrice = 10.0 - 9.99 * position
                shareLimit = 100.0
            else:
                monePrice = 0.01 + 9.99 * position
                luckPrice = 0.01 + 9.99 * position
                shareLimit = 0.0
            rows.append((round(monePrice, 2), round(luckPrice, 2), round(shareLimit, 2)))
    while len(rows) < MAX_DAYS:
        rows.append(rows[-1])
    cases = [(MAX_DAYS, 0.01, rows)]
    cases.append(constant_case(1, 999999999.99, 10, 10, 100))
    cases.append(constant_case(1, 0.01, 0.01, 10, 0))
    cases.append(constant_case(1, 0.01, 10, 10, 100))
    cases.append(constant_case(2, 0.01, 0, 10, 100))
    return render(cases, digits=2)


def make_envelope():
    text = ("2\r\n"
            "007\t100\r\n"
            "0001 1.00 1\r\n"
            "1 2 2\r\n"
            "2 2 3\r\n"
            "1 2 3\r\n"
            "1 2 3\r\n"
            "1 2 3\r\n"
            "1 2 3\r\n"
            "2 50\r\n"
            " 10.00   10.00\t100.0 \r\n"
            "0.01 10.00 100 ")
    return text


def make_precision():
    return [
        render([constant_case(1, 1.0005, 1, 1, 1)]),
        render([constant_case(1, 0.0005, 1, 1, 1)]),
        render([constant_case(1, 2.0005, 1, 1, 1),
                constant_case(1, 3.0005, 1, 1, 1),
                constant_case(1, 4.0005, 1, 1, 1),
                constant_case(1, 5.0005, 1, 1, 1),
                constant_case(1, 6.0005, 1, 1, 1)]),
        render([(2, 1000, [(1, 3, 1), (1, 3, 1)]),
                (2, 1000, [(3, 1, 1), (3, 1, 1)]),
                (2, 999999999.999, [(1, 1, 100), (1, 1, 100)])]),
    ]


def make_collision():
    sharedRows = [(1.5, 3.0, 25.0)] * 900
    mixedRows = [(1.5, 3.0, 25.0)] * 450 + [(3.0, 6.0, 50.0)] * 450
    return [
        render([(900, 10, sharedRows)]),
        render([(900, 10, mixedRows)]),
        render([(600, 10, [(1, 2, 1)] * 300 + [(1, 2, 100)] * 300)]),
    ]


def single_trade_answer(dayCount, capital, rows):
    best = capital
    for sellIndex in range(1, dayCount):
        moneNow, luckNow, _ = rows[sellIndex]
        for buyIndex in range(sellIndex):
            moneBuy, luckBuy, shareBuy = rows[buyIndex]
            denominator = moneBuy * shareBuy + luckBuy
            if denominator <= 0.0:
                continue
            candidate = capital * (shareBuy * moneNow + luckNow) / denominator
            if candidate > best:
                best = candidate
    return best


def make_heuristic_trap():
    trapRows = [(2, 2, 2), (2, 4, 4), (4, 4, 6)]
    chainedRows = [(1, 1, 1), (1, 2, 2), (2, 2, 3)] * 6
    growthRows = [(1, 1, 1), (1, 3, 3), (3, 3, 9)]
    doubleRows = [(0.5, 0.5, 1), (0.5, 4, 4), (4, 4, 10)]
    for rows in (trapRows, chainedRows, growthRows, doubleRows):
        optimal = direct_answer(len(rows), 100.0,
                                [row[0] for row in rows],
                                [row[1] for row in rows],
                                [row[2] for row in rows])
        naive = single_trade_answer(len(rows), 100.0, rows)
        assert optimal > naive * 1.0000001, "heuristic trap case is not a trap"
    return [
        render([(len(trapRows), 100, trapRows)]),
        render([(len(chainedRows), 100, chainedRows)]),
        render([(len(growthRows), 100, growthRows)]),
        render([(len(doubleRows), 100, doubleRows)]),
    ]


assert oracle(SAMPLE) == "225.000\n"
assert oracle("1\n1 100\n1 1 1\n") == "100.000\n"
assert oracle("1\n2 10\n1 1 1\n10 10 1\n") == "100.000\n"
assert oracle("1\n2 10\n1 1 1\n2 2 1\n") == "20.000\n"
assert oracle("1\n2 100\n1 0 100\n10 0 0\n") == "1000.000\n"

crossCheck = random.Random(20260107)
for trialIndex in range(6):
    dayCount = 130 + trialIndex * 25
    monePrices = [round(crossCheck.uniform(0.05, 10.0), 2) for _ in range(dayCount)]
    luckPrices = [round(crossCheck.uniform(0.05, 10.0), 2) for _ in range(dayCount)]
    shareLimits = [round(crossCheck.uniform(0.0, 100.0), 2) for _ in range(dayCount)]
    cashValues = [crossCheck.uniform(1.0, 1000.0)]
    fastValue = divide_answer(dayCount, cashValues[0], monePrices, luckPrices, shareLimits)
    slowValue = direct_answer(dayCount, cashValues[0], monePrices, luckPrices, shareLimits)
    assert abs(fastValue - slowValue) <= 1e-9 * max(1.0, slowValue), "divide and direct disagree"

suite = Suite("EXCHANGE", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)

for index, text in enumerate(make_tiny()):
    add_case(suite, "02_tiny", f"c{index:03d}", text)

for index, text in enumerate(make_boundary()):
    add_case(suite, "03_boundary", f"c{index:03d}", text)

for index, text in enumerate(make_structured()):
    add_case(suite, "04_structured", f"c{index:03d}", text)

for index, text in enumerate(make_adversarial()):
    add_case(suite, "05_adversarial", f"c{index:03d}", text)

suite.random_cases(make_random, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)

maxInputText, maxInputAnswer = make_max_input()
add_case(suite, "08_max_input", "legal_max", maxInputText, expected=maxInputAnswer)

add_cases(suite, "09_max_output", "widest",
          [(1, 999999999.999, [(1, 1, 1)]),
           (1, 999999999.998, [(1, 1, 1)]),
           (1, 999999999.997, [(1, 1, 1)]),
           (1, 999999999.996, [(1, 1, 1)]),
           (1, 999999999.995, [(1, 1, 1)])])

for index, text in enumerate(make_format()):
    add_case(suite, "10_format", f"c{index:03d}", text)

for index, text in enumerate(make_state()):
    add_case(suite, "11_state", f"c{index:03d}", text)

for index, text in enumerate(make_numeric()):
    add_case(suite, "12_numeric", f"c{index:03d}", text)

longRunText, longRunAnswer = make_long_run()
add_case(suite, "13_long_run", "repeat", longRunText, expected=longRunAnswer)

add_case(suite, "14_extreme", "combined", make_extreme())

envelopeText = make_envelope()
add_case(suite, "15_envelope", "mixed", envelopeText, expected=oracle(envelopeText), raw=True)

suite.skip("16_recursion", "The statement lists a flat sequence of days, so no input nests or recurses.")

suite.skip("17_memory", "The largest legal case already sizes every array: one flat day list plus hull.")

for index, text in enumerate(make_precision()):
    add_case(suite, "18_precision", f"c{index:03d}", text)

for index, text in enumerate(make_collision()):
    add_case(suite, "19_collision", f"c{index:03d}", text)

for index, text in enumerate(make_heuristic_trap()):
    add_case(suite, "20_heuristic_trap", f"c{index:03d}", text)

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
