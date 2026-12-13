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

MOD = 1000000007
LIMIT = 10000
SAMPLE = "1\n5\n"


def build_lcm(limit):
    spf = [0] * (limit + 1)
    for i in range(2, limit + 1):
        if spf[i] == 0:
            for j in range(i, limit + 1, i):
                if spf[j] == 0:
                    spf[j] = i
    table = [1] * (limit + 1)
    for n in range(2, limit + 1):
        rest = n
        prime = spf[n]
        while rest % prime == 0:
            rest //= prime
        table[n] = table[n - 1] * (prime if rest == 1 else 1) % MOD
    return table


LCM = build_lcm(LIMIT)
WIDEST = max(range(1, LIMIT + 1), key=lambda n: len(str(LCM[n])))

running = 1
for n in range(1, 201):
    running = math.lcm(running, n)
    assert running % MOD == LCM[n], n

is_prime = [True] * (LIMIT + 1)
is_prime[0] = is_prime[1] = False
for p in range(2, int(LIMIT ** 0.5) + 1):
    if is_prime[p]:
        for multiple in range(p * p, LIMIT + 1, p):
            is_prime[multiple] = False
contribution = [1] * (LIMIT + 1)
for p in range(2, LIMIT + 1):
    if is_prime[p]:
        power = p
        while power <= LIMIT:
            contribution[power] *= p
            power *= p
expected = 1
for n in range(1, LIMIT + 1):
    expected = expected * contribution[n] % MOD
    assert expected == LCM[n], n


def oracle(text):
    tokens = text.split()
    position = 1
    lines = []
    for _ in range(int(tokens[0])):
        n = int(tokens[position])
        position += 1
        lines.append(str(LCM[n]))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "60\n"


def document(values):
    return f"{len(values)}\n" + "".join(f"{n}\n" for n in values)


generator = random.Random(20261213)
MAX_INPUT = document([LIMIT] * 500)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([WIDEST] * 500)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_OUTPUT_EXPECTED) == 500 * (len(str(LCM[WIDEST])) + 1)

suite = Suite("SMALL", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    "1\n1\n",
    "1\n2\n",
    "2\n1\n2\n",
    "3\n1\n2\n3\n",
])
suite.add_many("03_boundary", [
    "1\n10000\n",
    "1\n9999\n",
    "1\n9998\n",
    "2\n9999\n10000\n",
])
suite.add_many("04_structured", [
    document(range(1, 51)),
    document(range(50, 0, -1)),
    document([7] * 10),
    document([5, 5, 5, 3, 3, 1]),
    document([1, 10000] * 5),
])
suite.add_many("05_adversarial", [
    document([8192, 6561, 9973]),
    document([9999, 9998, 9997]),
    document([10000, 1, 10000, 1, 10000]),
])
suite.add_many("10_format", [
    " 1 \n 5 \n",
    "2\n  1 \n2\n",
    "\n\n1\n5\n\n",
    "1\n5 \n",
])
suite.add_many("11_state", [
    "4\n10000\n1\n10000\n1\n",
    "4\n1\n10000\n1\n10000\n",
    "2\n3\n3\n",
])
suite.add_many("12_numeric", [
    "3\n10000\n10000\n10000\n",
    "2\n1\n1\n",
])
suite.add("13_long_run", "legal_max_repeated", document([9999] * 500))
suite.add("14_extreme", "alternating_maxima",
          document([10000 if index % 2 == 0 else 9999 for index in range(500)]))
suite.add_many("15_envelope", [
    "2\n1\t\n2\t\n",
    "2\r\n1\r\n2\r\n",
    "1\n0005\n",
    "1\n5   \n",
])
suite.add("15_envelope", "no_final_newline", "1\n5", raw=True)

suite.random_cases(lambda rng, count: document(
    [rng.randint(1, LIMIT) for _ in range(rng.randint(1, 30))]),
    seeds=32, per_seed=20)


def exhaustive_blocks():
    cases = list(range(1, 101))
    for index in range(0, len(cases), 10):
        yield f"g{index:03d}", document(cases[index:index + 10])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "five_hundred_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "widest_answers", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

suite.skip("16_recursion", "no recursion is involved: the answer is a sieve product")
suite.skip("17_memory", "the solution keeps two arrays of at most 10001 entries")
suite.skip("18_precision", "products stay below 10^13, exact in 64-bit integers")
suite.skip("19_collision", "no hashing or unordered containers are used anywhere")
suite.skip("20_heuristic_trap", "the answer is an exact prime-power product, with no heuristic")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes "
      f"({len(report['skips'])} skips), widest N={WIDEST} "
      f"max_in={report['max_input_bytes']} max_out={report['max_output_bytes']}")
