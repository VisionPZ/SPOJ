#!/usr/bin/env python3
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


def fatal_time(health, poison, heal):
    if poison >= health:
        return 1
    linear = poison - 2 * heal
    discriminant = linear * linear + 8 * poison * (health - heal)
    attack = (math.isqrt(discriminant) - linear) // (2 * poison)
    if attack < 1:
        attack = 1
    while attack > 1:
        last_damage = poison * (attack - 1) * attack // 2
        carried = health + (attack - 2) * heal
        if last_damage < carried:
            break
        attack -= 1
    while poison * attack * (attack + 1) // 2 < health + (attack - 1) * heal:
        attack += 1
    return 2 * attack - 1


def simulate(health, poison, heal):
    attack = 1
    current = health
    while current > 0:
        current -= attack * poison
        if current <= 0:
            return 2 * attack - 1
        current += heal
        attack += 1
    return 2 * attack - 3


def oracle(text):
    tokens = [int(value) for value in text.split()]
    case_count = tokens[0]
    cursor = 1
    answers = []
    for _ in range(case_count):
        health, poison, heal = tokens[cursor], tokens[cursor + 1], tokens[cursor + 2]
        cursor += 3
        answers.append(str(fatal_time(health, poison, heal)))
    return "\n".join(answers) + "\n"


def block(cases):
    return str(len(cases)) + "\n" + "".join(f"{h} {p} {a}\n" for h, p, a in cases)


def random_block(rng, count):
    cases = []
    for _ in range(max(1, count // 4)):
        poison = rng.randint(1, 1000)
        cases.append((rng.randint(1, 1000), poison, rng.randint(0, poison - 1)))
    return block(cases)


def exhaustive_blocks():
    cases = []
    for health in range(1, 9):
        for poison in range(1, 5):
            for heal in range(0, poison):
                cases.append((health, poison, heal))
    for start in range(0, len(cases), 40):
        yield f"g{start:03d}", block(cases[start:start + 40])


for health in range(1, 40):
    for poison in range(1, 20):
        for heal in range(0, poison):
            assert fatal_time(health, poison, heal) == simulate(health, poison, heal), (health, poison, heal)

assert oracle("3\n3 7 2\n81 4 1\n87 8 4\n") == "1\n13\n9\n"

suite = Suite("VENOM", oracle, ROOT, level=2,
              max_input_bytes=23000008, max_output_bytes=5000000)
suite.sample("3\n3 7 2\n81 4 1\n87 8 4\n")
suite.add_many("02_tiny", [
    block([(1, 1, 0)]),
    block([(1, 1000000, 999999)]),
    block([(2, 1, 0)]),
    block([(999999, 1, 0)]),
    block([(3, 7, 2), (1, 1, 0), (2, 2, 1)]),
])
suite.add_many("03_boundary", [
    block([(1000000, 1, 0)]),
    block([(1000000, 1000000, 999999)]),
    block([(1, 1000000, 0)]),
    block([(1000000, 2, 1)]),
])
suite.add_many("04_structured", [
    block([(index, 1, 0) for index in range(1, 500)]),
    block([(1000000, poison, poison - 1) for poison in range(1, 500)]),
    block([(1000, 1, 0)] * 500),
    block([(1000, 1000, 0)] * 500),
])
suite.add("05_adversarial", "max_work", block([
    (1000000, 1, 0) if index % 3 == 0 else
    (1000000, random.Random(index).randint(1, 1000000),
     random.Random(index + 7).randint(0, 999998))
    for index in range(100000)]))
suite.random_cases(random_block, seeds=32, per_seed=200)
suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "million_lines", block([(1000000, 1000000, 999999)] * 1000000))
suite.add("09_max_output", "long_lines", block([(1000000, 1, 0)] * 1000000))
suite.add_many("10_format", [
    "3\n3 7 2\n81 4 1\n87 8 4\n".replace("\n", "\r\n"),
    " 3  3 7 2  81 4 1  87 8 4 \n",
    "3\n\n3 7 2\n\n81 4 1\n87 8 4\n",
])
suite.add_many("11_state", [
    block([(3, 7, 2), (81, 4, 1), (87, 8, 4)] * 100),
    block([(1, 1, 0), (1000000, 1, 0), (1000000, 1000000, 999999)] * 100),
])
suite.add_many("12_numeric", [
    block([(1000000, 1000000, 0)]),
    block([(999998, 1000000, 999999)]),
    block([(1, 1, 0), (1000000, 1, 0)]),
])

suite.add("13_long_run", "near_max_health", block([(999999, 1, 0)] * 300000))
suite.add("14_extreme", "max_health_count",
          block([(1000000, 1, 0)] * 400000))
suite.add("15_envelope", "no_newline", "3\n3 7 2\n81 4 1\n87 8 4", raw=True)
suite.add("15_envelope", "leading_zeros",
          "0003\n0003 0007 0002\n0081 0004 0001\n0087 0008 0004\n", raw=True)
suite.add("15_envelope", "crlf",
          "2\r\n1000000 1 0\r\n1 1 0\r\n", raw=True)
suite.add("15_envelope", "tabs", "3\n3\t7\t2\n81\t4\t1\n87\t8\t4\n", raw=True)
suite.add("17_memory", "hundred_thousand_inputs",
          block([(1000000, 2, 1)] * 100000))
suite.skip("16_recursion", "The kill time is found by an explicit doubling and binary search; the statement has no recursive structure.")
suite.skip("18_precision", "Every health, poison and answer is an integer; the statement has no floating-point values.")
suite.skip("19_collision", "The solution keeps no hash table; the statement supplies only three integers per case.")
suite.skip("20_heuristic_trap", "The statement fixes the attack sequence exactly; the solution makes no greedy or approximate choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
