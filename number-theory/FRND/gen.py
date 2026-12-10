#!/usr/bin/env python3
import itertools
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

NAME_BITS = 20
NAME_LIMIT = 1000000
MAX_RESIDENT_COUNT = 1000000
MAX_INPUT_BYTES = 7000010
MAX_OUTPUT_BYTES = 19


def brute_total(names):
    total = 0
    for first_index in range(len(names)):
        first = names[first_index]
        for second_index in range(first_index + 1, len(names)):
            total += first ^ names[second_index]
    return total


def sliced_total(names):
    resident_count = len(names)
    packed = int.from_bytes(array("I", names).tobytes(), "little")
    cell_mask = int.from_bytes(b"\x01\x00\x00\x00" * resident_count, "little")
    total = 0
    for bit in range(NAME_BITS):
        ones_count = ((packed >> bit) & cell_mask).bit_count()
        total += ones_count * (resident_count - ones_count) * (1 << bit)
    return total


def planet_value(names):
    if len(names) == 1:
        return names[0]
    if len(names) <= 400:
        return brute_total(names)
    return sliced_total(names)


def oracle(text):
    tokens = text.split()
    resident_count = int(tokens[0])
    names = [int(token) for token in tokens[1:1 + resident_count]]
    assert len(names) == resident_count
    return str(planet_value(names)) + "\n"


def block(names):
    values = list(names)
    return str(len(values)) + "\n" + "\n".join(str(value) for value in values) + "\n"


assert array("I").itemsize == 4
assert oracle("2\n19\n10\n") == "25\n"
assert oracle("3\n7\n3\n5\n") == "12\n"
assert oracle("1\n7\n") == "7\n"
assert oracle("4\n9\n9\n9\n9\n") == "0\n"
assert oracle("3\n1\n2\n4\n") == "14\n"
assert oracle("2\n1\n999999\n") == "999998\n"
assert oracle("2\n524287\n524288\n") == "1048575\n"
assert oracle(" 2\r\n\t0019 \r\n10") == "25\n"

cross_rng = random.Random(20261203)
for _ in range(40):
    sample_names = [cross_rng.randint(1, 999999) for _ in range(cross_rng.randint(1, 80))]
    if len(sample_names) == 1:
        assert planet_value(sample_names) == sample_names[0]
    else:
        assert sliced_total(sample_names) == brute_total(sample_names)
assert sliced_total([524287, 524288] * 3) == brute_total([524287, 524288] * 3)
assert sliced_total([1, 999999] * 5) == brute_total([1, 999999] * 5)

suite = Suite("FRND", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES,
              max_output_bytes=MAX_OUTPUT_BYTES)

suite.sample("""2
19
10
""")
suite.add("01_sample", "sample2", """3
7
3
5
""")

suite.add_many("02_tiny", [
    block([7]),
    block([999999]),
    block([1, 1]),
    block([1, 999999]),
    block([1, 2, 4]),
    block([1, 1, 1]),
    block([524287, 524288]),
    block([1, 2, 4, 8]),
    block([2, 3]),
    block([999999, 999998]),
])

suite.add_many("03_boundary", [
    block([1, 999998, 999999]),
    block([999999, 999999]),
    block([524287, 524288, 524289]),
    block([1, 2, 3, 999997, 999998, 999999]),
    block([1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 524288]),
    block([2, 999999]),
    block([1, 2]),
    block([1, 524288]),
])

structured_rng = random.Random(4004)
distinct_names = structured_rng.sample(range(1, NAME_LIMIT), 1000)
structured_rng.shuffle(distinct_names)
suite.add_many("04_structured", [
    block(range(1, 1001)),
    block(range(1000, 0, -1)),
    block([123456] * 1000),
    block(distinct_names),
    block([index % 500 + 1 for index in range(1000)]),
    block([1, 999998] * 500),
    block([1] * 250 + [1000] * 250 + [500000] * 250 + [999999] * 250),
    block([(index * index + 7) % 999999 + 1 for index in range(1000)]),
])

adversarial_names = [999999 if index % 2 == 0 else 999998 for index in range(500000)]
suite.add("05_adversarial", "max_count_max_width", block(adversarial_names))

random_rng = random.Random(6060)


def random_block(rng, count):
    size = rng.randint(count // 2, count * 2)
    style = rng.random()
    if style < 0.45:
        names = [rng.randint(1, 64) for _ in range(size)]
    elif style < 0.75:
        names = [rng.randint(1, NAME_LIMIT - 1) for _ in range(size)]
    else:
        ceiling = rng.choice([3, 7, 1023, 65535, 999999])
        names = [rng.randint(1, ceiling) for _ in range(size)]
    return block(names)


suite.random_cases(random_block, seeds=32, per_seed=200)


def exhaustive_blocks():
    for value in (3, 6, 9, 11, 13):
        yield f"one_{value}", block([value])
    for pair in itertools.combinations_with_replacement((3, 6, 9, 11, 13), 2):
        yield "two_" + "_".join(map(str, pair)), block(list(pair))
    for triple in itertools.combinations_with_replacement((3, 6, 9, 11), 3):
        yield "three_" + "_".join(map(str, triple)), block(list(triple))
    for quadruple in itertools.combinations_with_replacement((3, 6, 9), 4):
        yield "four_" + "_".join(map(str, quadruple)), block(list(quadruple))
    for pair in itertools.combinations_with_replacement((4, 8, 16, 32, 64, 524289, 999997), 2):
        yield "edge_" + "_".join(map(str, pair)), block(list(pair))


suite.exhaustive_cases(exhaustive_blocks)

max_input_rng = random.Random(8080)
max_input_names = [max_input_rng.randint(100000, 999999) for _ in range(MAX_RESIDENT_COUNT)]
suite.add("08_max_input", "max_names_max_width", block(max_input_names))

max_output_names = [524287 if index % 2 == 0 else 524288 for index in range(MAX_RESIDENT_COUNT)]
suite.add("09_max_output", "widest_total", block(max_output_names))

suite.add_many("10_format", [
    "2\r\n19\r\n10\r\n",
    " 2 \n 19 \n 10 \n",
    "2\n\n19\n\n10\n",
    "2\n\t19\n\t10\n",
    "2 19 10\n",
])

suite.add_many("11_state", [
    block([19] * 1000),
    block([19, 10] * 500),
    block([123456, 654321, 19] * 300),
    block([7, 3, 5] * 333),
    block([999999, 1, 524288] * 250),
])

numeric_names = [999999 if index % 2 == 0 else 1 for index in range(200000)]
suite.add_many("12_numeric", [
    block(numeric_names),
    block([999999, 1]),
    block([524288, 524287]),
    block([1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024]),
    block([999999] * 999 + [1]),
])

long_run_names = [123456] * MAX_RESIDENT_COUNT
suite.add("13_long_run", "max_count_single_value", block(long_run_names))

extreme_names = [1 if index % 2 == 0 else 999999 for index in range(MAX_RESIDENT_COUNT)]
suite.add("14_extreme", "max_count_spanning_extremes", block(extreme_names))

suite.add("15_envelope", "eof_crlf_zeros_tabs", "0000003\r\n\t0000019 \r\n0010\r\n999998")

suite.skip("16_recursion", "Names are consumed by one flat loop over at most 1000000 residents, so no recursive chain exists to deepen")
suite.skip("17_memory", "The reader keeps one fixed 32 MiB buffer that already exceeds the 7 MB statement maximum input, so no larger allocation exists")
suite.skip("18_precision", "Every value is an exact integer below 2^20 and the total stays under 2^63, so no floating rounding boundary exists")

collision_names = [17, 17, 999983, 17] * 30000
suite.add("19_collision", "duplicate_heavy_names", block(collision_names))

trap_names = [1 << (index % 20) for index in range(60000)]
suite.add("20_heuristic_trap", "pair_greedy_powers", block(trap_names))

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes, "
      f"{report['total_input_bytes']} input bytes, {report['total_output_bytes']} output bytes")
