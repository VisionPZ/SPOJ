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

SAMPLE = "3\n3\n1 2 3\n4 4 4\n3\n3 2 1\n6 5 4\n2\n1 0\n10 2\n"
LIMIT = 10 ** 10


def document(cases):
    text = f"{len(cases)}\n"
    for species_a, species_b in cases:
        text += f"{len(species_a)}\n"
        text += " ".join(map(str, species_a)) + "\n"
        text += " ".join(map(str, species_b)) + "\n"
    return text


def backward_feasible(species_a, species_b):
    highest_allowed = None
    for value_a, value_b in zip(reversed(species_a), reversed(species_b)):
        candidates = [value for value in (value_a, value_b)
                      if highest_allowed is None or value <= highest_allowed]
        if not candidates:
            return False
        highest_allowed = max(candidates)
    return True


def brute_feasible(species_a, species_b):
    choices = [list(pair) for pair in zip(species_a, species_b)]
    for picked in itertools.product(*choices):
        if all(picked[index] <= picked[index + 1]
               for index in range(len(picked) - 1)):
            return True
    return False


for trial in range(300):
    generator = random.Random(9100 + trial)
    length = generator.randint(1, 6)
    species_a = [generator.randint(0, 5) for _ in range(length)]
    species_b = [generator.randint(0, 5) for _ in range(length)]
    assert (backward_feasible(species_a, species_b)
            == brute_feasible(species_a, species_b)), (species_a, species_b)


def oracle(text):
    tokens = text.split()
    position = 1
    answers = []
    for _ in range(int(tokens[0])):
        length = int(tokens[position])
        position += 1
        species_a = [int(token) for token in tokens[position:position + length]]
        position += length
        species_b = [int(token) for token in tokens[position:position + length]]
        position += length
        answers.append("YES" if backward_feasible(species_a, species_b) else "NO")
    return "\n".join(answers) + "\n"


assert oracle(SAMPLE) == "YES\nNO\nYES\n"

MAX_INPUT = document([([LIMIT] * 100000, [LIMIT] * 100000) for _ in range(5)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT_INPUT = document(
    [(list(range(100000)), list(range(100000))) for _ in range(5)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT_INPUT)

suite = Suite("NINJA1", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([([0], [0])]),
    document([([5], [3])]),
    document([([0, 0], [0, 0])]),
    document([([LIMIT], [0])]),
])
suite.add_many("03_boundary", [
    document([([LIMIT] * 100000, [LIMIT] * 100000)]),
    document([([0] * 100000, [0] * 100000)]),
    document([([0], [LIMIT])]),
])
suite.add_many("04_structured", [
    document([(list(range(1000)), list(range(1000)))]),
    document([(list(range(1000, 0, -1)), list(range(1000, 0, -1)))]),
    document([([index % 3 for index in range(1000)],
               [(index * 2) % 4 for index in range(1000)])]),
])
force_upper_a = [10] + [0] * 99999
force_upper_b = [10] + [10 + index for index in range(1, 100000)]
fail_last = list(range(100000))
fail_last[-1] = 0
suite.add_many("05_adversarial", [
    document([(force_upper_a, force_upper_b)]),
    document([(fail_last, fail_last)]),
    document([([index % 2 for index in range(1000)],
               [1 - index % 2 for index in range(1000)])]),
])


def random_block(rng, count):
    cases = []
    for _ in range(rng.randint(1, 5)):
        length = rng.randint(1, 80)
        ceiling = rng.choice([2, 10, 100000, LIMIT])
        species_a = [rng.randint(0, ceiling) for _ in range(length)]
        if rng.random() < 0.5:
            species_b = [rng.randint(0, ceiling) for _ in range(length)]
        else:
            species_b = [min(max(value + rng.randint(-2, 2), 0), LIMIT)
                         for value in species_a]
        cases.append((species_a, species_b))
    return document(cases)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    singles = [([first], [second])
               for first in range(0, 5) for second in range(0, 5)]
    pairs = [([first_a, second_a], [first_b, second_b])
             for first_a in range(0, 3) for first_b in range(0, 3)
             for second_a in range(0, 3) for second_b in range(0, 3)]
    cases = singles + pairs
    for index in range(0, len(cases), 12):
        yield f"g{index:03d}", document(cases[index:index + 12])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_yes", MAX_OUTPUT_INPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 3 \n 1  2  3 \n 4 4 4 \n",
    "1\r\n3\r\n1 2 3\r\n4 4 4\r\n",
])
yes_case = ([1, 2, 3], [4, 4, 4])
no_case = ([3, 2, 1], [6, 5, 4])
suite.add_many("11_state", [
    document([yes_case, yes_case, no_case]),
    document([no_case, yes_case, no_case]),
])
suite.add_many("12_numeric", [
    document([([LIMIT, 0], [0, LIMIT])]),
    document([([LIMIT, LIMIT - 1], [LIMIT, LIMIT - 1])]),
    document([([0, LIMIT], [LIMIT, 0])]),
])
climb = ([index for index in range(100000)],
         [index + 1 for index in range(100000)])
drop_last = (list(range(1, 100000)) + [0], list(range(1, 100000)) + [0])
suite.add("13_long_run", "two_max_cases", document([climb, drop_last]))
suite.add("14_extreme", "five_max_mixed", document(
    [([index for index in range(100000)],
      [LIMIT - index for index in range(100000)]) for _ in range(5)]))
suite.add("15_envelope", "no_final_newline", "1\n3\n1 2 3\n4 4 4", raw=True)
suite.add("15_envelope", "tabs_and_spaces", "1\n3\n1\t2 3 \n 4\t4 4\n")
suite.skip("16_recursion", "the solution is one iterative pass over the sequence, with no recursion")
suite.skip("17_memory", "the solution keeps one array of N values and a running bound, far below the judge memory")
suite.skip("18_precision", "all arithmetic is exact integer comparison in 64-bit, with no floating point")
suite.skip("19_collision", "no hash container is used; the algorithm is a linear scan over two integers")
suite.add_many("20_heuristic_trap", [
    document([([10, 5], [2, 5])]),
    document([([100, 99, 98], [50, 50, 50])]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
