#!/usr/bin/env python3
import random
import sys
from array import array
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

try:
    import numpy
except ImportError:
    numpy = None

SEQUENCE_LENGTH = 5000000
MASK32 = 0xFFFFFFFF


def oracle(text):
    tokens = [int(token) for token in text.split()]
    first_seed, second_seed, modulus, rank = tokens[:4]
    state_first = first_seed
    state_second = second_seed
    generated = array("I")
    append = generated.append
    for _ in range(SEQUENCE_LENGTH):
        state_first = 31014 * (state_first & 65535) + (state_first >> 16)
        state_second = 17508 * (state_second & 65535) + (state_second >> 16)
        append((((state_first << 16) + state_second) & MASK32) % modulus)
    if numpy is not None:
        values = numpy.frombuffer(generated, dtype=numpy.uint32)
        answer = int(numpy.partition(values, rank - 1)[rank - 1])
    else:
        answer = sorted(generated)[rank - 1]
    return str(answer) + "\n"


assert oracle("2 3 100000007 23\n") == "434\n"
assert oracle("0 0 2 1\n") == "0\n"
assert oracle("65535 65535 4294967291 2500000\n") == "2149249703\n"


def random_case(rng, _count):
    first_seed = rng.randint(0, 65535)
    second_seed = rng.randint(0, 65535)
    if rng.random() < 0.5:
        modulus = rng.randint(2, 2000)
    else:
        modulus = rng.randint(65537, MASK32)
    rank = rng.randint(1, SEQUENCE_LENGTH)
    return f"{first_seed} {second_seed} {modulus} {rank}\n"


def exhaustive_cases():
    for first_seed in range(2):
        for second_seed in range(2):
            for modulus in (4, 5):
                for rank in (1, 2):
                    label = f"ab{first_seed}{second_seed}_m{modulus}_k{rank}"
                    yield label, f"{first_seed} {second_seed} {modulus} {rank}\n"


suite = Suite("KSMALL", oracle, ROOT, level=2,
              max_input_bytes=32, max_output_bytes=11)
suite.sample("2 3 100000007 23\n")
suite.add_many("02_tiny", [
    "0 0 2 1",
    "0 0 2 5000000",
    "0 0 3 1",
    "0 65535 2 2",
    "65535 0 2 1",
    "1 1 2 5000000",
])
suite.add_many("03_boundary", [
    "0 0 4294967295 1",
    "0 0 4294967295 5000000",
    "65535 65535 2 1",
    "65535 65535 2 5000000",
    "0 65535 65536 2500000",
    "65535 0 65537 2500000",
    "1 2 4294967294 2500000",
    "2 3 100000007 2",
    "2 3 100000007 4999999",
])
suite.add_many("04_structured", [
    "0 0 100000007 2500000",
    "0 65535 4294967295 2500000",
    "65535 0 4294967295 2500000",
    "32768 32768 2147483647 2500000",
    "1 1 1048577 2500000",
    "12345 12345 16777217 2500000",
    "54321 54321 131073 2500000",
])
suite.add_many("05_adversarial", [
    "65535 65535 4294967291 2500000",
    "65535 65535 4294967293 5000000",
    "65534 65533 4294967295 2500001",
    "1 1 2147483647 1",
    "0 1 4294967291 2500000",
])
suite.random_cases(random_case, seeds=32, per_seed=1)
suite.exhaustive_cases(exhaustive_cases)
suite.add("08_max_input", "max", "65535 65535 4294967295 5000000\n")
suite.add("09_max_output", "digits", "65535 65535 4294967291 4999999\n")
suite.add_many("10_format", [
    "2  3   100000007    23\n",
    " 2 3 100000007 23 \n",
    "2\t3\t100000007\t23\r\n",
    "00002 00003 100000007 00023\n",
    "3 2 100000007 23",
])
suite.add_many("11_state", [
    "2 3 100000007 22",
    "2 3 100000007 24",
    "65535 65535 4294967291 2499999",
    "65535 65535 4294967291 2500001",
])
suite.add_many("12_numeric", [
    "65535 65535 4294967295 1",
    "65535 65535 4294967294 5000000",
    "1 2 2147483648 2500000",
    "1 2 2147483649 2500000",
    "0 0 4294967294 5000000",
    "65535 65535 3 2500000",
])

suite.add("13_long_run", "near_extreme_rank",
          "65535 65535 4294967295 4999999\n")
suite.add("14_extreme", "extreme_seeds",
          "65534 65533 4294967295 5000000\n")
suite.add("15_envelope", "leading_zeros_no_newline",
          "00002 00003 000100000007 0000023", raw=True)
suite.add("15_envelope", "tabs", "2\t3\t100000007\t23\n", raw=True)
suite.add("17_memory", "full_value_array",
          "65535 65534 4294967292 5000000\n")
suite.skip("16_recursion", "The generator is a flat loop over five million values; the statement has no recursive structure.")
suite.skip("18_precision", "Every value and comparison is a 32-bit unsigned integer; the statement has no floating-point values.")
suite.skip("19_collision", "The solution uses direct counting buckets, not a hash table, so no key set can collide.")
suite.skip("20_heuristic_trap", "The statement asks for an exact rank; the solution counts every bucket and makes no greedy choice.")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
