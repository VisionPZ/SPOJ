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

INF = 10 ** 18
answer_cache = {}


def fast_dp(floorCount, valuesA, valuesB, waiting):
    prefix = [0] * (floorCount + 1)
    for floor in range(floorCount):
        prefix[floor + 1] = prefix[floor] + waiting[floor]
    totalPeople = prefix[floorCount]

    sameState = [0] * (prefix[1] + 1)
    currentA = []
    currentB = []
    onlyA = [INF] * floorCount
    onlyB = [INF] * floorCount
    onlyA[0] = 0
    onlyB[0] = 0

    for floor in range(1, floorCount):
        before = prefix[floor]
        here = waiting[floor]
        after = prefix[floor + 1]
        stepA = valuesA[floor - 1] ^ valuesA[floor]
        stepB = valuesB[floor - 1] ^ valuesB[floor]
        nextA = [[INF] * (after + 1) for _ in range(floor)]
        nextB = [[INF] * (after + 1) for _ in range(floor)]
        bestBoth = INF

        for loadA in range(before + 1):
            cost = sameState[loadA]
            if cost >= INF:
                continue
            loadB = before - loadA
            movedA = cost + (stepA ^ loadA)
            movedB = cost + (stepB ^ loadB)
            both = movedA + (stepB ^ loadB)
            if both < bestBoth:
                bestBoth = both
            if movedA < nextA[floor - 1][loadA + here]:
                nextA[floor - 1][loadA + here] = movedA
            if movedB < nextB[floor - 1][loadA]:
                nextB[floor - 1][loadA] = movedB

        for otherStop in range(floor - 1):
            table = currentA[otherStop]
            legB = valuesB[otherStop] ^ valuesB[floor]
            for loadA in range(before + 1):
                cost = table[loadA]
                if cost >= INF:
                    continue
                loadB = before - loadA
                movedA = cost + (stepA ^ loadA)
                both = movedA + (legB ^ loadB)
                if both < bestBoth:
                    bestBoth = both
                if movedA < nextA[otherStop][loadA + here]:
                    nextA[otherStop][loadA + here] = movedA
                movedB = cost + (legB ^ loadB)
                if movedB < nextB[floor - 1][loadA]:
                    nextB[floor - 1][loadA] = movedB

        for otherStop in range(floor - 1):
            table = currentB[otherStop]
            legA = valuesA[otherStop] ^ valuesA[floor]
            for loadA in range(before + 1):
                cost = table[loadA]
                if cost >= INF:
                    continue
                loadB = before - loadA
                movedA = cost + (legA ^ loadA)
                both = movedA + (stepB ^ loadB)
                if both < bestBoth:
                    bestBoth = both
                if movedA < nextA[floor - 1][loadA + here]:
                    nextA[floor - 1][loadA + here] = movedA
                movedB = cost + (stepB ^ loadB)
                if movedB < nextB[otherStop][loadA]:
                    nextB[otherStop][loadA] = movedB

        bestOnlyA = INF
        bestOnlyB = INF
        if onlyA[floor - 1] < INF:
            bestOnlyA = onlyA[floor - 1] + ((valuesA[floor - 1] ^ valuesA[floor]) ^ before)
        if onlyB[floor - 1] < INF:
            bestOnlyB = onlyB[floor - 1] + ((valuesB[floor - 1] ^ valuesB[floor]) ^ before)
        if bestBoth < bestOnlyA:
            bestOnlyA = bestBoth
        if bestBoth < bestOnlyB:
            bestOnlyB = bestBoth
        onlyA[floor] = bestOnlyA
        onlyB[floor] = bestOnlyB

        if bestBoth < INF:
            sameState = [bestBoth] * (after + 1)
        else:
            sameState = [INF] * (after + 1)
        currentA = nextA
        currentB = nextB

    top = floorCount - 1
    finalA = valuesA[top] ^ valuesA[floorCount]
    finalB = valuesB[top] ^ valuesB[floorCount]
    answer = INF
    if onlyA[top] < INF:
        candidate = onlyA[top] + ((valuesA[top] ^ valuesA[floorCount]) ^ totalPeople)
        if candidate < answer:
            answer = candidate
    if onlyB[top] < INF:
        candidate = onlyB[top] + ((valuesB[top] ^ valuesB[floorCount]) ^ totalPeople)
        if candidate < answer:
            answer = candidate
    for loadA in range(totalPeople + 1):
        cost = sameState[loadA]
        if cost < INF:
            candidate = cost + (finalA ^ loadA) + (finalB ^ (totalPeople - loadA))
            if candidate < answer:
                answer = candidate
    for otherStop in range(top):
        table = currentA[otherStop]
        legB = valuesB[otherStop] ^ valuesB[floorCount]
        for loadA in range(totalPeople + 1):
            cost = table[loadA]
            if cost < INF:
                candidate = cost + (finalA ^ loadA) + (legB ^ (totalPeople - loadA))
                if candidate < answer:
                    answer = candidate
        table = currentB[otherStop]
        legA = valuesA[otherStop] ^ valuesA[floorCount]
        for loadA in range(totalPeople + 1):
            cost = table[loadA]
            if cost < INF:
                candidate = cost + (legA ^ loadA) + (finalB ^ (totalPeople - loadA))
                if candidate < answer:
                    answer = candidate
    return answer


def routes(floorCount):
    result = [[0]]
    for finalFloor in range(1, floorCount + 1):
        middle = list(range(1, finalFloor))
        for mask in range(1 << len(middle)):
            stops = [0] + [middle[i] for i in range(len(middle)) if mask >> i & 1] + [finalFloor]
            result.append(stops)
    return result


def route_flow(floorCount, valuesA, valuesB, waiting, routeA, routeB):
    finalA = routeA[-1]
    finalB = routeB[-1]
    stopA = set(routeA)
    stopB = set(routeB)
    for floor in range(floorCount):
        if floor not in stopA and floor not in stopB:
            return INF
    states = {(loadA, waiting[0] - loadA): 0 for loadA in range(waiting[0] + 1)}
    lastA = 0
    lastB = 0
    for floor in range(1, floorCount + 1):
        here = waiting[floor] if floor < floorCount else 0
        aliveA = floor <= finalA
        aliveB = floor <= finalB
        stopHereA = aliveA and floor in stopA
        stopHereB = aliveB and floor in stopB
        endsA = floor == finalA and floor < floorCount
        endsB = floor == finalB and floor < floorCount
        nxt = {}
        for (loadA, loadB), cost in states.items():
            if not aliveA and loadA:
                continue
            if not aliveB and loadB:
                continue
            total = cost
            if stopHereA:
                total += valuesA[lastA] ^ valuesA[floor] ^ loadA
            if stopHereB:
                total += valuesB[lastB] ^ valuesB[floor] ^ loadB
            pool = here + (loadA if stopHereA else 0) + (loadB if stopHereB else 0)
            baseA = 0 if stopHereA else loadA
            baseB = 0 if stopHereB else loadB
            if endsA:
                baseA = 0
            if endsB:
                baseB = 0
            shareA = stopHereA and not endsA
            shareB = stopHereB and not endsB
            if not shareA and not shareB:
                if pool:
                    continue
                key = (baseA, baseB)
                if key not in nxt or total < nxt[key]:
                    nxt[key] = total
                continue
            if shareA and shareB:
                for extra in range(pool + 1):
                    key = (baseA + extra, baseB + pool - extra)
                    if key not in nxt or total < nxt[key]:
                        nxt[key] = total
            elif shareA:
                key = (baseA + pool, baseB)
                if key not in nxt or total < nxt[key]:
                    nxt[key] = total
            else:
                key = (baseA, baseB + pool)
                if key not in nxt or total < nxt[key]:
                    nxt[key] = total
        states = nxt
        if stopHereA:
            lastA = floor
        if stopHereB:
            lastB = floor
    if not states:
        return INF
    return min(states.values())


def brute(floorCount, valuesA, valuesB, waiting):
    best = INF
    for routeA in routes(floorCount):
        for routeB in routes(floorCount):
            cost = route_flow(floorCount, valuesA, valuesB, waiting, routeA, routeB)
            if cost < best:
                best = cost
    return best


def solve_case(floorCount, valuesA, valuesB, waiting):
    key = (floorCount, tuple(valuesA), tuple(valuesB), tuple(waiting))
    cached = answer_cache.get(key)
    if cached is not None:
        return cached
    if floorCount <= 4 and sum(waiting) <= 10:
        value = brute(floorCount, valuesA, valuesB, waiting)
    else:
        value = fast_dp(floorCount, valuesA, valuesB, waiting)
    answer_cache[key] = value
    return value


def parse_cases(text):
    tokens = [int(token) for token in text.split()]
    cursor = 0
    caseCount = tokens[cursor]
    cursor += 1
    cases = []
    for _ in range(caseCount):
        floorCount = tokens[cursor]
        cursor += 1
        valuesA = tokens[cursor:cursor + floorCount + 1]
        cursor += floorCount + 1
        valuesB = tokens[cursor:cursor + floorCount + 1]
        cursor += floorCount + 1
        waiting = tokens[cursor:cursor + floorCount]
        cursor += floorCount
        cases.append((floorCount, valuesA, valuesB, waiting))
    return cases


def oracle(text):
    answers = [str(solve_case(*case)) for case in parse_cases(text)]
    return "\n".join(answers) + "\n"


def block(caseList):
    lines = [str(len(caseList))]
    for floorCount, valuesA, valuesB, waiting in caseList:
        lines.append(str(floorCount))
        lines.append(" ".join(map(str, valuesA)))
        lines.append(" ".join(map(str, valuesB)))
        lines.append(" ".join(map(str, waiting)))
    return "\n".join(lines) + "\n"


SAMPLE = """2
2
0 1 3
0 1 5
2 1
4
1 3 5 7 9
2 4 6 8 10
1 2 3 4
"""
SAMPLE_OUT = """1
16
"""

assert oracle(SAMPLE) == SAMPLE_OUT
assert solve_case(1, [1, 4], [2, 8], [3]) == 6
assert solve_case(1, [0, 0], [0, 0], [1]) == 1
assert solve_case(2, [1, 7, 0], [6, 6, 0], [3, 2]) == 4
assert solve_case(2, [0, 5, 3], [0, 5, 3], [1, 1]) == 8

check_rng = random.Random(918273)
for _ in range(90):
    check_floors = check_rng.randint(1, 3)
    check_a = [check_rng.randint(0, 9) for _ in range(check_floors + 1)]
    check_b = [check_rng.randint(0, 9) for _ in range(check_floors + 1)]
    check_w = [check_rng.randint(1, 2) for _ in range(check_floors)]
    assert brute(check_floors, check_a, check_b, check_w) == fast_dp(check_floors, check_a, check_b, check_w)
for _ in range(24):
    check_floors = 4
    check_a = [check_rng.randint(0, 7) for _ in range(check_floors + 1)]
    check_b = [check_rng.randint(0, 7) for _ in range(check_floors + 1)]
    check_w = [check_rng.randint(1, 2) for _ in range(check_floors)]
    assert brute(check_floors, check_a, check_b, check_w) == fast_dp(check_floors, check_a, check_b, check_w)

HEAVY_CASE = (30, [1000] * 31, [1000] * 31, [971] + [1] * 29)
MAX_INPUT_CASE = (30, [1000] * 31, [1000] * 31, [100] * 7 + [10] * 23)
MAX_OUTPUT_A = [420, 622, 569, 586, 470, 899, 277, 495, 723, 97, 763,
                290, 541, 381, 884, 22, 715, 378, 484, 816, 620, 136,
                223, 874, 646, 110, 510, 593, 723, 90, 398]
MAX_OUTPUT_B = [785, 220, 420, 985, 212, 485, 212, 630, 822, 432, 378,
                764, 913, 238, 746, 349, 167, 947, 174, 778, 654, 926,
                886, 20, 412, 0, 1000, 691, 488, 5, 616]
MAX_OUTPUT_W = [1, 2, 3, 2, 1, 2, 1, 3, 3, 1, 1, 2, 1, 2, 3, 3, 2, 3, 1,
                3, 1, 3, 1, 2, 1, 3, 3, 3, 2, 2]
MAX_OUTPUT_CASE = (30, MAX_OUTPUT_A, MAX_OUTPUT_B, MAX_OUTPUT_W)
MAX_INPUT_BLOCK = block([MAX_INPUT_CASE] * 10)
MAX_OUTPUT_BLOCK = block([MAX_OUTPUT_CASE] * 10)
MAX_INPUT_BYTES = len(MAX_INPUT_BLOCK.encode("utf-8"))
MAX_OUTPUT_BYTES = len(oracle(MAX_OUTPUT_BLOCK).encode("utf-8"))

suite = Suite("PARTYTIM", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES,
              max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    block([(1, [0, 0], [0, 0], [1])]),
    block([(1, [0, 1], [1, 0], [1])]),
    block([(1, [0, 1000], [1000, 0], [1])]),
    block([(1, [1000, 1000], [1000, 1000], [1])]),
    block([(2, [0, 0, 0], [0, 0, 0], [1, 1])]),
    block([(2, [1000, 0, 1000], [0, 1000, 0], [1, 1])]),
    block([(3, [0, 1, 2, 3], [3, 2, 1, 0], [1, 1, 1])]),
    block([(2, [0, 0, 0], [0, 0, 0], [2, 1])]),
])

suite.add_many("03_boundary", [
    block([(30, [0] * 31, [0] * 31, [1] * 30)]),
    block([(30, [1000] * 31, [1000] * 31, [1] * 30)]),
    block([(1, [0, 1000], [1000, 0], [1000])]),
    block([(30, [0] * 31, [1000] * 31, [971] + [1] * 29)]),
    block([(30, [1000, 0] * 15 + [1000], [0, 1000] * 15 + [0], [1] * 30)]),
    block([(2, [1000, 0, 1000], [0, 1000, 0], [999, 1])]),
    block([HEAVY_CASE, (1, [0, 0], [0, 0], [1])]),
])

suite.add_many("04_structured", [
    block([(8, list(range(9)), list(range(8, -1, -1)), [1] * 8)]),
    block([(8, [5] * 9, [5] * 9, [1] * 8)]),
    block([(6, [0, 1, 0, 1, 0, 1, 0], [1, 0, 1, 0, 1, 0, 1], [1, 2, 1, 2, 1, 2])]),
    block([(5, [1000, 0, 1000, 0, 1000, 0], [0, 1000, 0, 1000, 0, 1000], [3, 1, 4, 1, 5])]),
    block([(10, [4, 4, 7, 7, 4, 4, 7, 7, 4, 4, 7], [7, 7, 4, 4, 7, 7, 4, 4, 7, 7, 4], [1] * 10)]),
    block([(3, [0, 1000, 0, 1000], [1000, 0, 1000, 0], [10, 1, 10])]),
    block([(7, [1000, 1000, 0, 0, 1000, 1000, 0, 0], [0, 0, 1000, 1000, 0, 0, 1000, 1000], [1, 1, 1, 100, 1, 1, 1])]),
])

suite.add_many("05_adversarial", [
    block([(2, [1, 7, 0], [6, 6, 0], [3, 2])]),
    block([(2, [3, 7, 4], [0, 6, 1], [1, 3])]),
    block([(3, [1, 5, 6, 3], [4, 4, 7, 6], [3, 1, 2])]),
    block([(4, [0, 4, 2, 3, 0], [4, 1, 1, 4, 4], [3, 1, 2, 3])]),
    block([(30, [0, 1000] * 15 + [0], [0, 1000] * 15 + [0], [1] * 30)]),
    block([(30, [1000, 0] * 15 + [1000], [1000, 0] * 15 + [1000], [1] * 30)]),
    block([(30, [0, 999] * 15 + [0], [999, 0] * 15 + [999], [1] * 30)]),
    block([(2, [0, 0, 0], [0, 0, 0], [1, 1]), HEAVY_CASE]),
])


def random_block(rng, per_seed):
    case_total = max(1, min(10, per_seed // 20))
    case_list = []
    for _ in range(case_total):
        floorCount = rng.randint(1, 12)
        valuesA = [rng.randint(0, 1000) for _ in range(floorCount + 1)]
        valuesB = [rng.randint(0, 1000) for _ in range(floorCount + 1)]
        waiting = [1] * floorCount
        for _ in range(rng.randint(0, 40)):
            waiting[rng.randrange(floorCount)] += 1
        case_list.append((floorCount, valuesA, valuesB, waiting))
    return block(case_list)


suite.random_cases(random_block, seeds=34, per_seed=200)

exhaustive_blocks = []
single_floor_cases = []
for a_low in range(2):
    for a_high in range(2):
        for b_low in range(2):
            for b_high in range(2):
                for people in (1, 2):
                    single_floor_cases.append((1, [a_low, a_high], [b_low, b_high], [people]))
for start in range(0, len(single_floor_cases), 10):
    exhaustive_blocks.append((f"n1_{start // 10:02d}", block(single_floor_cases[start:start + 10]), 0))
two_floor_cases = []
for a_mask in range(8):
    for b_mask in range(8):
        valuesA = [(a_mask >> i) & 1 for i in range(3)]
        valuesB = [(b_mask >> i) & 1 for i in range(3)]
        two_floor_cases.append((2, valuesA, valuesB, [1, 1]))
for start in range(0, len(two_floor_cases), 10):
    exhaustive_blocks.append((f"n2_{start // 10:02d}", block(two_floor_cases[start:start + 10]), 0))
suite.add_many("07_exhaustive", exhaustive_blocks)

suite.add("08_max_input", "ten", MAX_INPUT_BLOCK)
suite.add("09_max_output", "ten", MAX_OUTPUT_BLOCK)

suite.add_many("10_format", [
    "1\n1\n0 1\n0 1\n1\n",
    "1\r\n1\r\n0 1\r\n0 1\r\n1\r\n",
    "\n\n1\n\n1\n0 1\n0 1\n1\n\n",
    " 1\n1\n 0  1 \n0 1\n1\n",
    "2\n1\n0 1\n0 1\n1\n1\n1000 0\n0 1000\n2\n",
    "1\n1\n0\t1\n0 1\n1\n",
    "3\n1\n0 1\n0 1\n1\n2\n1 0 1\n0 1 0\n1 1\n1\n1000 1000\n1000 1000\n1\n",
    "  2  \n\n1\n0   1\n0  1\n  1\n\n1\n1000\t1000\n1000 1000\n1\n",
])

state_base = (3, [7, 1, 9, 4], [2, 8, 3, 6], [2, 3, 1])
suite.add_many("11_state", [
    block([state_base] * 10),
    block([(1, [5, 5], [5, 5], [1]), (2, [0, 1, 2], [2, 1, 0], [1, 1])] * 5),
    block([(30, [0] * 31, [0] * 31, [1] * 30), (1, [0, 0], [0, 0], [1])] * 5),
])

suite.add_many("12_numeric", [
    block([(1, [1000, 0], [0, 1000], [1000])]),
    block([(30, [1000] * 31, [0] * 31, [971] + [1] * 29)]),
    block([(30, [0] * 31, [1000] * 31, [969, 3] + [1] * 28)]),
    block([(2, [999, 1000, 0], [0, 1000, 999], [999, 1])]),
    block([(30, [0, 1000] * 15 + [0], [1000, 0] * 15 + [1000], [500] + [17] * 29)]),
    block([HEAVY_CASE, (1, [1000, 1000], [1000, 1000], [1])]),
])

long_run_case = (30, [0, 1000] * 15 + [0], [1000, 0] * 15 + [1000], [2] * 30)
suite.add("13_long_run", "ten", block([long_run_case] * 10))

extreme_case = (30, [1000] * 31, [0, 1000] * 15 + [0], [971] + [1] * 29)
extreme_block = block([extreme_case] + [(30, [1000] * 31, [1000] * 31, [1] * 30)] * 9)
suite.add("14_extreme", "ten", extreme_block)

suite.add_many("15_envelope", [
    "1\n1\n0 1\n0 1\n1\n\n",
    "  \n1\t\n1\n0 1\n0 1\n1\n",
    "1\n01\n0001 0000\n0000 0001\n001\n",
    "2\r\n1\r\n0 1\r\n0 1\r\n1\r\n1\r\n1000 1000\r\n1000 1000\r\n1\r\n",
    "1\n1\n0 1   \n0 1\t\n1\n",
    "1\n1\n0 0001\n0001 0\n1\n",
])
suite.add("15_envelope", "no_newline", "1\n1\n0 1\n0 1\n1", raw=True)

suite.skip("16_recursion", "The floor sweep is a bounded iterative loop over at most 30 floors, so the statement allows no recursive call chain and no stack depth to exhaust.")
suite.add("17_memory", "max_alloc", block([HEAVY_CASE]))
suite.skip("18_precision", "Every quantity in the statement is an integer XOR and an integer cost, so no floating point value, rounding boundary or precision comparison can occur.")
suite.skip("19_collision", "The solution keeps flat integer arrays indexed by floor and rider count, so the statement provides no hash keys, buckets or collision ordering to attack.")
suite.add_many("20_heuristic_trap", [
    block([(2, [4, 9, 8], [12, 11, 995], [1, 2])]),
    block([(2, [0, 0, 0], [0, 0, 1000], [1, 1])]),
    block([(3, [0, 8, 15, 11], [16, 20, 15, 5], [1, 2, 1])]),
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
