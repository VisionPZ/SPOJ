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

LIMIT = 10 ** 18
SAMPLE = "3\n1\n2\n4\n"


def basis_answer(values):
    basis = [0] * 64
    for value in values:
        for bit in range(63, -1, -1):
            if not (value >> bit) & 1:
                continue
            if basis[bit] == 0:
                basis[bit] = value
                break
            value ^= basis[bit]
    answer = 0
    for bit in range(63, -1, -1):
        answer = max(answer, answer ^ basis[bit])
    return answer


def brute(values):
    reachable = {0}
    for value in values:
        reachable |= {current ^ value for current in reachable}
    return max(reachable)


for trial in range(200):
    generator = random.Random(9000 + trial)
    probe = [generator.randint(1, 63) for _ in range(generator.randint(1, 8))]
    assert basis_answer(probe) == brute(probe), probe


def oracle(text):
    tokens = [int(token) for token in text.split()]
    return f"{basis_answer(tokens[1:1 + tokens[0]])}\n"


assert oracle(SAMPLE) == "7\n"


def document(values):
    return f"{len(values)}\n" + "".join(f"{value}\n" for value in values)


generator = random.Random(20261212)
MAX_VALUES = [generator.randint(1, LIMIT) for _ in range(100000)]
MAX_INPUT = document(MAX_VALUES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
FULL_VALUES = [(1 << bit) for bit in range(60)] + [generator.randint(1, LIMIT) for _ in range(5000)]
FULL_INPUT = document(FULL_VALUES)
FULL_EXPECTED = oracle(FULL_INPUT)

suite = Suite("XMAX", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_INPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([1]),
    document([2]),
    document([1, 2]),
    document([1, 1]),
])
suite.add_many("03_boundary", [
    document([LIMIT]),
    document([(1 << 59) - 1, 1 << 59]),
    document([1 << 59]),
    document([(1 << 60) - 1]),
])
suite.add_many("04_structured", [
    document([1 << bit for bit in range(40)]),
    document(list(range(1, 101))),
    document(list(range(100, 0, -1))),
    document([9] * 100),
])
suite.add_many("05_adversarial", [
    document([5, 5, 5, 5, 5]),
    document([(1 << 59), (1 << 59) - 1, (1 << 58), (1 << 58) - 1]),
    document([LIMIT, LIMIT, LIMIT]),
])
suite.random_cases(lambda rng, count: document(
    [rng.randint(1, LIMIT) for _ in range(rng.randint(1, 40))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    seen = set()
    index = 0
    for size in range(1, 3):
        for mask in range(1 << (2 * size)):
            values = [((mask >> (2 * position)) & 3) + 9 for position in range(size)]
            text = document(values)
            if text in seen:
                continue
            seen.add(text)
            yield f"g{index:03d}", text
            index += 1


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "hundred_thousand_values", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "full_bit_span", FULL_INPUT, expected=FULL_EXPECTED)
suite.add_many("10_format", [
    " 3 \n 1 \n 2 \n 4 \n",
    "3\r\n1\r\n2\r\n4\r\n",
])
suite.add_many("11_state", [
    document([7, 7]),
    document([7, 8]),
])
suite.add("12_numeric", "largest_values", document([LIMIT, LIMIT - 1, LIMIT - 2]))
suite.add("13_long_run", "equal_run", document([123456789] * 100000))
suite.add("14_extreme", "combined_maxima", document(
    [LIMIT] + [generator.randint(1, LIMIT) for _ in range(99999)]))
suite.add("15_envelope", "no_final_newline", "3\n1\n2\n4", raw=True)
suite.add("15_envelope", "tabs", "3\n1\t2\t4\n")
suite.add("15_envelope", "leading_zeros", "3\n0001\n0002\n0004\n")
suite.skip("16_recursion", "the linear basis is an iterative loop over at most 64 bits")
suite.skip("17_memory", "the basis holds exactly 64 machine words")
suite.add("18_precision", "sixty_bit_boundary", document(
    [(1 << 60) - 1, (1 << 59), (1 << 59) - 1, (1 << 60) - 2]))
suite.add("19_collision", "xor_dependent_triple", document([5, 6, 3, 8, 14, 6]))
suite.add("20_heuristic_trap", "greedy_trap", document([4, 3, 2, 1, 1024, 7]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
