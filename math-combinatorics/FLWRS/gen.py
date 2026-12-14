#!/usr/bin/env python3
import itertools
import math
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

SAMPLE = "5\n11\n"
MAX_N = 2000
MAX_M = 1000000000

_count_cache = {}


def exact_count(pot_count):
    if pot_count in _count_cache:
        return _count_cache[pot_count]
    bond_count = pot_count - 1
    factorials = [1] * (pot_count + 1)
    for value in range(1, pot_count + 1):
        factorials[value] = factorials[value - 1] * value
    powers = [1] * (bond_count + 1)
    for runs in range(1, bond_count + 1):
        powers[runs] = powers[runs - 1] * 2
    total = factorials[pot_count]
    for chosen in range(1, bond_count + 1):
        term = 0
        for runs in range(1, min(chosen, bond_count - chosen + 1) + 1):
            term += (math.comb(chosen - 1, runs - 1)
                     * math.comb(bond_count - chosen + 1, runs)
                     * powers[runs])
        contribution = term * factorials[pot_count - chosen]
        if chosen % 2 == 0:
            total += contribution
        else:
            total -= contribution
    _count_cache[pot_count] = total
    return total


def brute(pot_count):
    count = 0
    for order in itertools.permutations(range(pot_count)):
        if all(abs(order[index] - order[index + 1]) != 1
               for index in range(pot_count - 1)):
            count += 1
    return count


for small in range(1, 9):
    assert exact_count(small) == brute(small), small
assert exact_count(5) == 14


def oracle(text):
    tokens = text.split()
    answers = []
    position = 0
    while position + 1 < len(tokens):
        pot_count = int(tokens[position])
        modulus = int(tokens[position + 1])
        position += 2
        answers.append(str(exact_count(pot_count) % modulus))
    return "\n".join(answers) + "\n"


assert oracle(SAMPLE) == "3\n"


def document(pairs):
    return "".join(f"{pot_count}\n{modulus}\n" for pot_count, modulus in pairs)


MAX_INPUT = document([(MAX_N, MAX_M)])
MAX_OUTPUT = str(exact_count(MAX_N) % MAX_M) + "\n"
assert len(MAX_INPUT.encode("ascii")) == 16
assert len(MAX_OUTPUT.encode("ascii")) == 10

suite = Suite("FLWRS", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([(1, 2)]),
    document([(2, 2)]),
    document([(2, 7)]),
    document([(3, 3)]),
])
suite.add_many("03_boundary", [
    document([(1, MAX_M)]),
    document([(2, MAX_M)]),
    document([(MAX_N, 2)]),
    document([(MAX_N, 3)]),
    document([(1999, 2)]),
])
suite.add_many("04_structured", [
    document([(MAX_N, 4)]),
    document([(MAX_N, 1024)]),
    document([(1000, MAX_M)]),
    document([(1999, MAX_M)]),
])
suite.add_many("05_adversarial", [
    document([(MAX_N, 536870912)]),
    document([(MAX_N, 999999937)]),
])


def random_block(rng, count):
    pairs = [(rng.randint(1, 80), rng.randint(2, MAX_M))
             for _ in range(rng.randint(1, count))]
    return document(pairs)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    pairs = [(pot_count, modulus) for pot_count in range(1, 9)
             for modulus in range(2, 13)]
    for start in range(0, len(pairs), 8):
        yield f"c{start:03d}", document(pairs[start:start + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "fifteen_byte_case", document([(MAX_N, 999999999)]))
suite.add("09_max_output", "ten_byte_answer", document([(MAX_N, MAX_M)]), expected=MAX_OUTPUT)
suite.add_many("10_format", [
    " 5 \n 11 \n",
    "0005\n0011\n",
    "5\r\n11\r\n",
    "\n\n5\n\n11\n\n",
    "5\t11\n",
])
suite.add_many("11_state", [
    document([(5, 11), (5, 11)]),
    document([(7, 13), (13, 7)]),
    document([(1, 2), (2, 2), (1, 2)]),
])
suite.add_many("12_numeric", [
    document([(MAX_N, 999999998)]),
    document([(1999, 999999999)]),
    document([(MAX_N, 97)]),
])
suite.add("13_long_run", "eight_max_cases", document([
    (MAX_N, 7), (MAX_N, 11), (MAX_N, 13), (MAX_N, 17),
    (MAX_N, 19), (MAX_N, 23), (MAX_N, 29), (MAX_N, 31),
]))
suite.add("14_extreme", "combined_maxima", document([
    (MAX_N, MAX_M), (1, 2), (MAX_N, 2),
]))
suite.add("15_envelope", "no_final_newline", "5\n11", raw=True)
suite.add("15_envelope", "tabs_only", "\t5\t11\t", raw=True)
suite.add("15_envelope", "space_separated", "5 11", raw=True)
suite.add("15_envelope", "leading_zeros", "005\n011\n", raw=True)
suite.add("15_envelope", "trailing_blank_line", "5\n11\n\n", raw=True)
suite.add("17_memory", "max_arrays", document([(MAX_N, 999999989)]))
suite.skip("16_recursion", "The dynamic program is a flat loop over bonds; the statement has no recursive structure.")
suite.skip("18_precision", "Every value is an exact integer modulo M; the statement has no floating-point quantity.")
suite.skip("19_collision", "The solution uses flat index arrays and integer arithmetic; no hash container exists to collide.")
suite.skip("20_heuristic_trap", "The count is an exact inclusion-exclusion sum, with no greedy or approximate choice to trap.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
