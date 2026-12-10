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

MOD = 1000000007
TERM_CACHE = {}


def bm(sequence):
    connection = [1]
    previous = [1]
    order = 0
    shift = 1
    last_discrepancy = 1
    for index in range(len(sequence)):
        discrepancy = sequence[index]
        for coefficient_index in range(1, order + 1):
            discrepancy = (discrepancy + connection[coefficient_index] * sequence[index - coefficient_index]) % MOD
        if discrepancy == 0:
            shift += 1
            continue
        saved = connection[:]
        factor = discrepancy * pow(last_discrepancy, MOD - 2, MOD) % MOD
        wanted = len(previous) + shift
        if len(connection) < wanted:
            connection.extend([0] * (wanted - len(connection)))
        for previous_index in range(len(previous)):
            connection[previous_index + shift] = (connection[previous_index + shift] - factor * previous[previous_index]) % MOD
        if 2 * order <= index:
            order = index + 1 - order
            previous = saved
            last_discrepancy = discrepancy
            shift = 1
        else:
            shift += 1
    return connection[:order + 1]


def recurrence_term(initial, recurrence, index):
    order = len(recurrence) - 1
    if index < len(initial):
        return initial[index]

    def combine(left, right):
        product = [0] * (2 * order - 1)
        for left_index in range(order):
            if left[left_index] == 0:
                continue
            for right_index in range(order):
                if right[right_index]:
                    product[left_index + right_index] = (product[left_index + right_index] + left[left_index] * right[right_index]) % MOD
        for degree in range(2 * order - 2, order - 1, -1):
            value = product[degree]
            if value == 0:
                continue
            for coefficient_index in range(1, order + 1):
                product[degree - coefficient_index] = (product[degree - coefficient_index] + value * ((MOD - recurrence[coefficient_index]) % MOD)) % MOD
        return product[:order]

    result = [0] * order
    result[0] = 1
    base = [0] * order
    if order == 1:
        base[0] = (MOD - recurrence[1]) % MOD
    else:
        base[1] = 1
    exponent = index
    while exponent > 0:
        if exponent & 1:
            result = combine(result, base)
        base = combine(base, base)
        exponent //= 2
    answer = 0
    for term_index in range(order):
        answer = (answer + result[term_index] * initial[term_index]) % MOD
    return answer


def build_states(part_count):
    states = []
    transitions = []
    width = part_count + 1
    for high in range(part_count + 1):
        for middle in range(part_count - high + 1):
            low = part_count - high - middle
            index = high * width + middle
            entries = []
            if low > 0:
                if low >= 2:
                    entries.append((high * width + middle + 1, low))
                else:
                    entries.append((high, 1))
            if middle > 0:
                if low >= 1:
                    entries.append(((high + 1) * width + middle - 1, middle))
                else:
                    entries.append((high + 1, middle))
            if high > 0 and low == 0:
                entries.append((width + high - 1, high))
            states.append(index)
            transitions.append(entries)
    return width, states, transitions


def total_terms(part_count, limit):
    cached = TERM_CACHE.get(part_count)
    if cached is None:
        width = part_count + 1
        cached = {"width": width, "current": [0] * (width * width), "totals": [1], "states": None, "transitions": None}
        cached["current"][0] = 1
        if part_count > 0:
            width, states, transitions = build_states(part_count)
            cached["states"] = states
            cached["transitions"] = transitions
        TERM_CACHE[part_count] = cached
    totals = cached["totals"]
    if limit < len(totals):
        return totals
    if part_count == 0:
        totals.append(1)
        return totals
    state_count = cached["width"] * cached["width"]
    current = cached["current"]
    states = cached["states"]
    transitions = cached["transitions"]
    while len(totals) <= limit:
        following = [0] * state_count
        for state_index, entries in zip(states, transitions):
            value = current[state_index]
            if value == 0:
                continue
            for next_index, multiplier in entries:
                following[next_index] = (following[next_index] + value * multiplier) % MOD
        current = following
        cached["current"] = current
        totals.append(sum(current) % MOD)
    return totals


def answer(part_count, step_count):
    if part_count == 1:
        return 1
    order_guess = (part_count + 1) // 2 + 2
    sample_count = 2 * order_guess + 8
    phase = step_count % part_count
    limit = phase + (sample_count - 1) * part_count
    totals = total_terms(part_count, limit)
    samples = [totals[phase + index * part_count] for index in range(sample_count)]
    recurrence = bm(samples)
    order = len(recurrence) - 1
    initial = samples[:order]
    return recurrence_term(initial, recurrence, step_count // part_count)


def brute_count(steps, parts):
    state = {(0,) * parts: 1}
    for _ in range(steps):
        following = {}
        for counts, ways in state.items():
            for index in range(parts):
                updated = list(counts)
                updated[index] += 1
                updated.sort()
                if updated[-1] - updated[0] <= 2:
                    key = tuple(updated)
                    following[key] = (following.get(key, 0) + ways) % MOD
        state = following
    return sum(state.values()) % MOD


assert brute_count(3, 2) == 6
assert brute_count(4, 2) == 12
assert brute_count(1, 1) == 1
assert answer(2, 3) == 6
assert answer(2, 4) == 12
assert answer(1, 10 ** 18) == 1
assert answer(3, 3) == 24


def oracle(text):
    tokens = [int(value) for value in text.split()]
    case_count = tokens[0]
    answers = []
    for case_index in range(case_count):
        step_count = tokens[1 + case_index * 2]
        part_count = tokens[2 + case_index * 2]
        answers.append(str(answer(part_count, step_count)))
    return "\n".join(answers) + "\n"


SAMPLE = "3\n1 1\n2 2\n3 2\n"
SAMPLE_OUT = "1\n4\n6\n"
assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("2\n5 1\n4 3\n") == "1\n54\n"
assert oracle("1\n6 2\n") == "36\n"


def case_text(cases):
    return str(len(cases)) + "\n" + "".join(f"{steps} {parts}\n" for steps, parts in cases)


def main():
    cases = []

    def add(cls, label, text, expected=None, seed="", raw=False):
        cases.append((cls, label, text, expected, seed, raw))

    add("01_sample", "sample", SAMPLE, SAMPLE_OUT, raw=True)
    add("02_tiny", "one_one", case_text([(1, 1)]))
    add("02_tiny", "one_part_many", case_text([(1, 50), (2, 50), (50, 50)]))
    add("02_tiny", "two_parts", case_text([(1, 2), (2, 2), (3, 2), (6, 2)]))
    add("02_tiny", "few_parts", case_text([(3, 3), (4, 3), (5, 3)]))

    add("03_boundary", "min_steps", case_text([(1, 50)]))
    add("03_boundary", "max_steps", case_text([(10 ** 18, 50)]))
    add("03_boundary", "max_steps_min_parts", case_text([(10 ** 18, 1)]))
    add("03_boundary", "one_below_max", case_text([(10 ** 18 - 1, 50)]))
    add("03_boundary", "min_parts", case_text([(10 ** 18, 1), (10 ** 18, 2)]))

    add("04_structured", "all_two", case_text([(steps, 2) for steps in [1, 2, 3, 4, 5, 10, 100, 10 ** 6, 10 ** 18]]))
    ascending = [(10 ** 18, parts) for parts in range(1, 51)]
    for chunk in range(0, len(ascending), 20):
        add("04_structured", f"ascending{chunk:02d}", case_text(ascending[chunk:chunk + 20]))
    descending = [(10 ** 18, parts) for parts in range(50, 0, -1)]
    for chunk in range(0, len(descending), 20):
        add("04_structured", f"descending{chunk:02d}", case_text(descending[chunk:chunk + 20]))
    add("04_structured", "same_steps", case_text([(123456789, 50), (123456789, 49), (123456789, 48)]))
    add("04_structured", "alternating", case_text([(10 ** 18 if index % 2 == 0 else 1, 50 - index % 2) for index in range(20)]))

    add("05_adversarial", "widest", case_text([(10 ** 18 - index, 50) for index in range(20)]))
    add("05_adversarial", "near_order", case_text([(10 ** 18, parts) for parts in [50, 49, 48, 47, 46, 45, 44, 43, 42, 41]]))

    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        for block_index in range(10):
            block = [(rng.randint(1, 10 ** 18), rng.randint(1, 50)) for _ in range(20)]
            add("06_random", f"s{seed:02d}_{block_index:02d}", case_text(block), seed=seed)

    exhaustive = [(steps, parts) for parts in range(1, 9) for steps in range(1, 13)]
    for chunk in range(0, len(exhaustive), 20):
        add("07_exhaustive", f"small_grid{chunk:02d}", case_text(exhaustive[chunk:chunk + 20]))

    add("08_max_input", "twenty_max", case_text([(10 ** 18 - index * 37, 50) for index in range(20)]))
    add("09_max_output", "twenty_values", case_text([(10 ** 18 - index, 50 - index % 2) for index in range(20)]))
    add("10_format", "blank_lines", "3\n\n1 1\n\n2 2\n\n3 2\n", raw=True)
    add("10_format", "spaces", "3\n  1   1  \n 2   2\n  3 2\n", raw=True)
    add("10_format", "crlf", "3\r\n1 1\r\n2 2\r\n3 2\r\n", raw=True)
    add("11_state", "repeat", case_text([(10 ** 18, 50), (1, 50)] * 10))
    add("11_state", "mixed", case_text([(10 ** 18, 50), (10 ** 18, 49), (10 ** 18, 50), (10 ** 18, 49)] * 5))
    add("12_numeric", "max_mod", case_text([(10 ** 18, 50), (10 ** 18 - 1, 49), (10 ** 18 - 2, 48)]))
    add("12_numeric", "tiny_steps", case_text([(1, 50), (2, 50), (3, 50)]))
    add("13_long_run", "twenty_repeat", case_text([(10 ** 18 - index * 1000003, 50) for index in range(20)]))
    add("13_long_run", "mixed_sizes", case_text([(10 ** 18 - index * 999983, 50 - index % 10) for index in range(20)]))
    add("14_extreme", "combined", case_text([(10 ** 18, 50) for _ in range(20)]))
    add("15_envelope", "no_newline", "3\n1 1\n2 2\n3 2", raw=True)
    add("15_envelope", "tabs", "3\n1\t1\n2\t2\n3\t2\n", raw=True)
    add("15_envelope", "leading_zeros", "3\n0001 0001\n0002 0002\n0003 0002\n", raw=True)
    add("15_envelope", "crlf", "4\r\n1 1\r\n2 2\r\n3 2\r\n10 3\r\n", raw=True)

    expected_outputs = []
    for cls, label, text, expected, seed, raw in cases:
        if expected is None:
            expected = oracle(text)
        expected_outputs.append(expected)
    max_input = max(len(text.encode("utf-8")) for (cls, _, text, _, _, _), value in zip(cases, expected_outputs) if cls == "08_max_input")
    max_output = max(len(value.encode("utf-8")) for (cls, _, _, _, _, _), value in zip(cases, expected_outputs) if cls == "09_max_output")

    suite = Suite("MACHMAY", oracle, ROOT, level=2,
                  max_input_bytes=max_input, max_output_bytes=max_output)
    for (cls, label, text, expected, seed, raw), computed in zip(cases, expected_outputs):
        suite.add(cls, label, text, seed=seed,
                  expected=expected if expected is not None else computed, raw=raw)
    suite.skip("16_recursion", "The state DP and the recurrence evaluation are iterative; no recursion appears in the input.")
    suite.skip("17_memory", "The level DP keeps about 1300 states for N<=50; no large table is allocated.")
    suite.skip("18_precision", "All counts are exact modulo 1000000007; the statement has no floating point.")
    suite.skip("19_collision", "The solution uses fixed-size integer arrays and no hash container.")
    suite.skip("20_heuristic_trap", "Berlekamp-Massey recovers the exact recurrence; no greedy choice remains.")

    report = suite.write()
    print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")


if __name__ == "__main__":
    main()
