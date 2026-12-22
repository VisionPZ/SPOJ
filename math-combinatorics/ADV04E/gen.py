#!/usr/bin/env python3
import itertools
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

CODE = "ADV04E"
SAMPLE = "1\n2 1\n1 2\n"
MAX_BODIES = 200
MAX_TESTS = 50


def scan_ints(blob):
    numbers = []
    value = 0
    inside = False
    for byte in blob:
        if 48 <= byte <= 57:
            value = value * 10 + byte - 48
            inside = True
        elif inside:
            numbers.append(value)
            value = 0
            inside = False
    if inside:
        numbers.append(value)
    return numbers


def parse_tests(text):
    numbers = scan_ints(text.encode())
    cursor = 0
    test_count = numbers[cursor]
    cursor += 1
    tests = []
    for _ in range(test_count):
        body_count = numbers[cursor]
        switch_count = numbers[cursor + 1]
        cursor += 2
        pairs = []
        for _ in range(switch_count):
            pairs.append((numbers[cursor], numbers[cursor + 1]))
            cursor += 2
        tests.append((body_count, pairs))
    return tests


def check(input_text, output_text):
    tests = parse_tests(input_text)
    numbers = scan_ints(output_text.encode())
    cursor = 0
    for case_index, (body_count, input_pairs) in enumerate(tests):
        if cursor >= len(numbers):
            return False, f"case {case_index}: missing switch count"
        declared = numbers[cursor]
        cursor += 1
        if declared < 0 or declared > 3 * body_count:
            return False, f"case {case_index}: {declared} switches over 3n"
        used = set()
        for first, second in input_pairs:
            used.add((min(first, second), max(first, second)))
        occupant = list(range(1, body_count + 3))
        for first, second in input_pairs:
            occupant[first - 1], occupant[second - 1] = occupant[second - 1], occupant[first - 1]
        for _ in range(declared):
            if cursor + 1 >= len(numbers):
                return False, f"case {case_index}: truncated switch list"
            first = numbers[cursor]
            second = numbers[cursor + 1]
            cursor += 2
            if not (1 <= first <= body_count + 2 and 1 <= second <= body_count + 2):
                return False, f"case {case_index}: body {first} {second} out of range"
            if first == second:
                return False, f"case {case_index}: self switch {first}"
            key = (min(first, second), max(first, second))
            if key in used:
                return False, f"case {case_index}: pair {key} repeated"
            used.add(key)
            occupant[first - 1], occupant[second - 1] = occupant[second - 1], occupant[first - 1]
        if occupant != list(range(1, body_count + 3)):
            return False, f"case {case_index}: bodies not restored {occupant}"
    if cursor != len(numbers):
        return False, "trailing numbers after the last case"
    return True, "ok"


def reference(text):
    lines = []
    for body_count, pairs in parse_tests(text):
        mind_in_body = list(range(body_count))
        for first, second in pairs:
            mind_in_body[first - 1], mind_in_body[second - 1] = (
                mind_in_body[second - 1], mind_in_body[first - 1])
        visited = [False] * body_count
        switch_store = []
        buffer_x = body_count
        buffer_y = body_count + 1
        for start in range(body_count - 1, -1, -1):
            if visited[start] or mind_in_body[start] == start:
                continue
            cycle = []
            walk = start
            while not visited[walk]:
                visited[walk] = True
                cycle.append(walk)
                walk = mind_in_body[walk]
            length = len(cycle)
            for index in range(length - 1):
                switch_store.append((cycle[index], buffer_x))
            switch_store.append((cycle[length - 1], buffer_y))
            switch_store.append((cycle[length - 1], buffer_x))
            switch_store.append((cycle[0], buffer_y))
            buffer_x, buffer_y = buffer_y, buffer_x
        if buffer_x != body_count:
            switch_store.append((body_count, body_count + 1))
        lines.append(str(len(switch_store)))
        for first, second in switch_store:
            lines.append(f"{first + 1} {second + 1}")
    return "\n".join(lines) + "\n"


def oracle(text):
    answer = reference(text)
    accepted, reason = check(text, answer)
    assert accepted, (reason, text[:120])
    return answer


def test_text(body_count, pairs):
    return f"{body_count} {len(pairs)}\n" + "".join(
        f"{first} {second}\n" for first, second in pairs)


def input_text(tests):
    return f"{len(tests)}\n" + "".join(test_text(body_count, pairs)
                                      for body_count, pairs in tests)


def all_pairs(body_count):
    return [(first, second) for first in range(1, body_count + 1)
            for second in range(first + 1, body_count + 1)]


def switches_for_permutation(sigma):
    body_count = len(sigma)
    visited = [False] * body_count
    switches = []
    for start in range(body_count):
        if visited[start] or sigma[start] == start:
            continue
        cycle = []
        walk = start
        while not visited[walk]:
            visited[walk] = True
            cycle.append(walk)
            walk = sigma[walk]
        for index in range(1, len(cycle)):
            switches.append((cycle[0] + 1, cycle[index] + 1))
    return switches


def random_block(rng, per_seed):
    body_count = rng.randint(5, 60)
    pair_space = all_pairs(body_count)
    switch_count = min(per_seed, len(pair_space))
    pairs = rng.sample(pair_space, switch_count)
    return input_text([(body_count, pairs)])


def exhaustive_inputs():
    tests = []
    for body_count in (2, 3, 4):
        for sigma in itertools.permutations(range(body_count)):
            if all(sigma[index] == index for index in range(body_count)):
                continue
            tests.append((body_count, switches_for_permutation(list(sigma))))
    yield "all_permutations_up_to_four", input_text(tests)


def nested_permutation(body_count):
    sigma = list(range(body_count))
    cursor = 0
    length = 2
    while cursor + length <= body_count:
        for offset in range(length):
            sigma[cursor + offset] = cursor + (offset + 1) % length
        cursor += length
        length += 1
    return sigma


def long_cycle_permutation(body_count):
    sigma = list(range(body_count))
    sigma[1] = 2
    for index in range(2, body_count - 1):
        sigma[index] = index + 1
    sigma[body_count - 1] = 1
    return sigma


def main():
    max_pairs = all_pairs(MAX_BODIES)
    max_block = test_text(MAX_BODIES, max_pairs)
    max_input_text = "50\n" + max_block * 50

    huge_tests = [(MAX_BODIES, [(index, MAX_BODIES + 1 - index)
                                for index in range(1, MAX_BODIES // 2 + 1)])
                  for _ in range(MAX_TESTS)]
    max_output_text = input_text(huge_tests)

    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=len(max_input_text),
                  max_output_bytes=len(oracle(max_output_text)))

    assert oracle(SAMPLE).splitlines()[0] == "5"
    assert check(SAMPLE, oracle(SAMPLE))[0]
    assert oracle("1\n2 1\n2 1\n").splitlines()[0] == "5"

    suite.sample(SAMPLE)

    suite.add("02_tiny", "two_one", "1\n2 1\n2 1\n")
    suite.add("02_tiny", "three_chain", "1\n3 2\n1 2\n2 3\n")
    suite.add("02_tiny", "three_triangle", "1\n3 3\n1 2\n2 3\n1 3\n")
    suite.add("02_tiny", "four_pairs", "1\n4 2\n1 2\n3 4\n")

    suite.add("03_boundary", "max_single", "1\n200 1\n1 200\n")
    suite.add("03_boundary", "one_below_max", input_text(
        [(MAX_BODIES, max_pairs[:-1])]))
    suite.add("03_boundary", "max_pairs_one_test", input_text([(MAX_BODIES, max_pairs)]))
    suite.add("03_boundary", "fifty_min_tests", "50\n" + "2 1\n1 2\n" * 50)
    suite.add("03_boundary", "all_pairs_three", input_text([(3, all_pairs(3))]))

    suite.add("04_structured", "star", input_text(
        [(MAX_BODIES, [(1, other) for other in range(2, MAX_BODIES + 1)])]))
    suite.add("04_structured", "reverse_sorted", input_text(
        [(MAX_BODIES, max_pairs[::-1])]))
    suite.add("04_structured", "clustered", input_text([(MAX_BODIES, all_pairs(20))]))
    suite.add("04_structured", "half_shift", input_text(
        [(MAX_BODIES, switches_for_permutation(
            [(index + MAX_BODIES // 2) % MAX_BODIES for index in range(MAX_BODIES)]))]))
    suite.add("04_structured", "nested_cycles", input_text(
        [(MAX_BODIES, switches_for_permutation(nested_permutation(MAX_BODIES)))]))

    suite.add("05_adversarial", "single_long_cycle", input_text(
        [(MAX_BODIES, switches_for_permutation(long_cycle_permutation(MAX_BODIES)))]))
    suite.add("05_adversarial", "hundred_transpositions", input_text(
        [(MAX_BODIES, [(index, index + 1) for index in range(1, MAX_BODIES + 1, 2)])]))
    suite.add("05_adversarial", "many_tests_many_cycles", input_text(
        [(MAX_BODIES, [(index, index + 1) for index in range(1, MAX_BODIES + 1, 2)])
         for _ in range(MAX_TESTS)]))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    suite.add("08_max_input", "fifty_full_tests", max_input_text)

    suite.add("09_max_output", "fifty_short_tests", max_output_text)

    suite.add("10_format", "blank_lines", "1\n\n2 1\n\n1 2\n")
    suite.add("10_format", "spaces", " 1 \n 2 1 \n 1 2 \n")
    suite.add("10_format", "carriage_returns", "1\r\n2 1\r\n1 2\r\n")
    suite.add("10_format", "tabs", "1\n2\t1\n1\t2\n")
    suite.add("10_format", "two_cases_same", "2\n2 1\n1 2\n2 1\n1 2\n")

    suite.add("11_state", "repeat_ten", "10\n" + "3 2\n1 2\n2 3\n" * 10)
    suite.add("11_state", "alternating_blocks", "4\n2 1\n1 2\n3 2\n1 2\n2 3\n"
              "2 1\n1 2\n3 2\n1 2\n2 3\n")
    suite.add("11_state", "mixed_blocks", "6\n2 1\n1 2\n2 1\n2 1\n3 3\n1 2\n2 3\n1 3\n"
              "2 1\n1 2\n3 1\n1 3\n2 1\n2 1\n")

    suite.add("12_numeric", "max_pairs_by_second", input_text(
        [(MAX_BODIES, sorted(max_pairs, key=lambda pair: (pair[1], pair[0])))]))
    suite.add("12_numeric", "max_bodies_fifty", input_text(
        [(MAX_BODIES, max_pairs[:19900:7]) for _ in range(MAX_TESTS)]))

    rng = random.Random(13579)
    shuffled = max_pairs[:]
    rng.shuffle(shuffled)
    suite.add("13_long_run", "fifty_shuffled", "50\n" + test_text(MAX_BODIES, shuffled) * 50)

    suite.add("14_extreme", "fifty_reversed", "50\n" + test_text(MAX_BODIES, max_pairs[::-1]) * 50)

    suite.add("15_envelope", "no_trailing_newline", "1\n2 1\n1 2", raw=True)
    suite.add("15_envelope", "leading_zeros", "1\n0002 0001\n0001 0002\n", raw=True)
    suite.add("15_envelope", "trailing_spaces", "1\n2 1 \n1 2 \n", raw=True)
    suite.add("15_envelope", "blank_only_separators", "\n\n1\n\n2 1\n\n1 2\n\n", raw=True)
    suite.add("15_envelope", "huge_leading_token", "1\n" + "0" * 100000 + "2 1\n1 2\n", raw=True)

    suite.add("17_memory", "ten_full_tests", "10\n" + max_block * 10)

    suite.add("20_heuristic_trap", "direct_undo_forbidden", "1\n3 1\n2 3\n")
    suite.add("20_heuristic_trap", "pivot_pair_used", input_text(
        [(4, switches_for_permutation([1, 2, 3, 0]))]))

    suite.skip("16_recursion",
               "the solution walks permutation cycles with a flat loop; the statement defines no recursive structure")
    suite.skip("18_precision",
               "the statement deals only with body indices and swap counts; there is no floating point")
    suite.skip("19_collision",
               "the solution indexes bodies directly in a sequence; the statement has no hash container")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds, "
          f"max in {report['max_input_bytes']}B, max out {report['max_output_bytes']}B")


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--check":
        source_text = Path(sys.argv[2]).read_text()
        answer_text = Path(sys.argv[3]).read_text()
        accepted, why = check(source_text, answer_text)
        if not accepted:
            print(why)
            raise SystemExit(1)
        raise SystemExit(0)
    main()
