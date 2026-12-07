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

VALUE_LIMIT = 10 ** 9
PLANT_LIMIT = 5000
BRUTE_BUDGET = 8000000
INPUT_TARGET_BYTES = 50011
OUTPUT_TARGET_BYTES = 17


def make_case(plants, separators, values):
    if len(values) != plants or not 1 <= separators < plants:
        raise ValueError(f"illegal case {plants} {separators}")
    if any(value < 0 or value > VALUE_LIMIT for value in values):
        raise ValueError("value out of range")
    return f"{plants} {separators}\n" + " ".join(str(value) for value in values) + "\n"


def segment_table(values):
    plants = len(values)
    table = [[0] * (plants + 1) for _ in range(plants + 1)]
    for right in range(1, plants + 1):
        row = table[right]
        previous = table[right - 1]
        right_value = values[right - 1]
        added = 0
        for left in range(right - 1, -1, -1):
            added += values[left] ^ right_value
            row[left] = previous[left] + added
    return table


def brute_answer(values, separators):
    plants = len(values)
    table = segment_table(values)
    previous = [0] + [table[right][0] for right in range(1, plants + 1)]
    for segment_count in range(2, separators + 2):
        current = [0] * (plants + 1)
        for right in range(segment_count, plants + 1):
            row = table[right]
            best = None
            for split in range(segment_count - 1, right):
                candidate = previous[split] + row[split]
                if best is None or candidate < best:
                    best = candidate
            current[right] = best
        previous = current
    return previous[plants]


def one_cut_answer(values):
    plants = len(values)
    bits = max(values).bit_length()
    ones = [[0] * (plants + 1) for _ in range(bits)]
    for bit in range(bits):
        row = ones[bit]
        for index in range(plants):
            row[index + 1] = row[index] + ((values[index] >> bit) & 1)
    best = None
    for split in range(1, plants):
        total = 0
        for bit in range(bits):
            row = ones[bit]
            left_ones = row[split]
            right_ones = row[plants] - row[split]
            total += (1 << bit) * left_ones * (split - left_ones)
            total += (1 << bit) * right_ones * (plants - split - right_ones)
        if best is None or total < best:
            best = total
    return best


def one_kept_pair_answer(values):
    return min(values[index] ^ values[index + 1] for index in range(len(values) - 1))


def oracle(text):
    tokens = text.split()
    plants = int(tokens[0])
    separators = int(tokens[1])
    values = [int(token) for token in tokens[2:2 + plants]]
    if len(values) != plants or not 1 <= separators < plants:
        raise ValueError("oracle input out of the statement bounds")
    changes = sum(1 for index in range(1, plants) if values[index] != values[index - 1])
    if separators >= changes:
        return "0\n"
    if plants * plants * (separators + 1) <= BRUTE_BUDGET:
        return str(brute_answer(values, separators)) + "\n"
    if separators == 1:
        return str(one_cut_answer(values)) + "\n"
    if separators == plants - 2:
        return str(one_kept_pair_answer(values)) + "\n"
    raise ValueError(f"no exact oracle for plants={plants} separators={separators}")


SAMPLE = "6 1\n1 2 3 4 5 6\n"
SECOND = "7 2\n5 3 5 3 5 3 4\n"
THIRD = "9 4\n1 2 3 4 5 6 7 666 1024\n"
FOURTH = ("30 8\n" + " ".join(
    "629470789 417274987 617986533 841737683 297969800 432044389 708142005 "
    "156958893 499363651 434034331 176735187 525172817 747109631 949700868 "
    "259681519 357968078 818249370 456939952 450487335 529013233 327250536 "
    "90354657 643708145 141755216 656041628 661580907 204072850 469709611 "
    "834069223 681347499".split()) + "\n")
assert oracle(SAMPLE) == "12\n"
assert oracle(SECOND) == "24\n"
assert oracle(THIRD) == "8\n"
assert oracle(FOURTH) == "16154467281\n"

probe = random.Random(4242)
probe_values = [probe.randint(0, VALUE_LIMIT) for _ in range(60)]
assert one_cut_answer(probe_values) == brute_answer(probe_values, 1)
assert one_kept_pair_answer(probe_values) == brute_answer(probe_values, len(probe_values) - 2)
assert brute_answer([4, 4, 9, 9, 9, 1], 2) == 0
assert brute_answer([0, 0, 9, 5], 1) == 12

suite = Suite("ADAMOLD", oracle, ROOT, level=2,
              max_input_bytes=INPUT_TARGET_BYTES,
              max_output_bytes=OUTPUT_TARGET_BYTES)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    make_case(2, 1, [VALUE_LIMIT, VALUE_LIMIT]),
    make_case(2, 1, [VALUE_LIMIT, 0]),
    make_case(3, 1, [VALUE_LIMIT, 0, VALUE_LIMIT]),
    make_case(3, 2, [5, 5, 5]),
    make_case(4, 2, [1, 2, 4, 8]),
    make_case(5, 1, [1, 1, 2, 2, 3]),
    make_case(6, 1, [1, 2, 3, 4, 5, 7]),
    make_case(7, 1, [0, 0, 0, 0, 0, 0, 0]),
])

suite.add_many("03_boundary", [
    make_case(2, 1, [0, VALUE_LIMIT]),
    make_case(3, 2, [VALUE_LIMIT, 0, VALUE_LIMIT]),
    make_case(4, 1, [0, VALUE_LIMIT, 0, VALUE_LIMIT]),
    make_case(5, 1, [VALUE_LIMIT] * 5),
    make_case(6, 1, [0] * 6),
    make_case(7, 6, [1, 2, 3, 4, 5, 6, 7]),
    make_case(100, 99, list(range(100))),
    make_case(101, 98, list(range(0, 505, 5))),
    make_case(PLANT_LIMIT, PLANT_LIMIT - 1,
              random.Random(31).sample(range(VALUE_LIMIT + 1), PLANT_LIMIT)),
])

sorted_values = sorted(random.Random(41).sample(range(VALUE_LIMIT + 1), 120))
clustered_random = random.Random(42)
clustered_values = [clustered_random.randint(0, 15) for _ in range(100)]
duplicate_random = random.Random(43)
duplicate_values = [duplicate_random.choice([3, 3, 3, 9, 27]) for _ in range(100)]
suite.add_many("04_structured", [
    make_case(120, 50, sorted_values),
    make_case(120, 50, sorted_values[::-1]),
    make_case(200, 3, [VALUE_LIMIT] * 200),
    make_case(60, 11, [1 << index for index in range(30)] * 2),
    make_case(100, 7, [0 if index % 2 else VALUE_LIMIT for index in range(100)]),
    make_case(100, 5, clustered_values),
    make_case(100, 20, duplicate_values),
    make_case(90, 44, sorted(clustered_values[:90])),
])

adversarial_values = random.Random(501).sample(range(VALUE_LIMIT + 1), PLANT_LIMIT)
mid_row_random = random.Random(502)
small_row_random = random.Random(503)
wide_row_random = random.Random(504)
suite.add("05_adversarial", "max_rows",
          make_case(PLANT_LIMIT, PLANT_LIMIT - 2, adversarial_values))
suite.add("05_adversarial", "mid_row",
          make_case(120, 119, [mid_row_random.randrange(VALUE_LIMIT + 1)
                               for _ in range(120)]))
suite.add("05_adversarial", "small_values",
          make_case(100, 50, [small_row_random.randrange(8) for _ in range(100)]))
suite.add("05_adversarial", "wide_row",
          make_case(180, 1, [wide_row_random.randrange(VALUE_LIMIT + 1)
                             for _ in range(180)]))


def make_random_block(rng, item_count):
    plants = rng.randint(8, min(item_count, 120))
    separators = rng.randint(1, plants - 1)
    shape = rng.randrange(4)
    if shape == 0:
        values = [rng.randint(0, VALUE_LIMIT) for _ in range(plants)]
    elif shape == 1:
        top = rng.choice([1, 3, 15, 255])
        values = [rng.randint(0, top) for _ in range(plants)]
    elif shape == 2:
        values = [1 << rng.randint(0, 29) for _ in range(plants)]
    else:
        values = [rng.choice([0, VALUE_LIMIT // 2, VALUE_LIMIT]) for _ in range(plants)]
    return make_case(plants, separators, values)


suite.random_cases(make_random_block, seeds=32, per_seed=200)


def exhaustive_cases():
    for plants in range(2, 5):
        for code in range(3 ** plants):
            values = []
            rest = code
            for _ in range(plants):
                values.append(rest % 3)
                rest //= 3
            for separators in range(1, plants):
                yield f"n{plants}v{code}k{separators}", make_case(plants, separators, values)
    for code in range(2 ** 5):
        values = [(code >> index) & 1 for index in range(5)]
        for separators in range(1, 5):
            yield f"n5v{code}k{separators}", make_case(5, separators, values)


suite.exhaustive_cases(exhaustive_cases)

max_input_random = random.Random(601)
max_input_values = [max_input_random.randint(100000000, VALUE_LIMIT)
                    for _ in range(PLANT_LIMIT)]
suite.add("08_max_input", "plants", make_case(PLANT_LIMIT, 1, max_input_values))
max_output_values = [0] * 2500 + [VALUE_LIMIT] * 2500
suite.add("09_max_output", "plants", make_case(PLANT_LIMIT, 1, max_output_values))

format_random = random.Random(605)
format_values = [format_random.randint(0, VALUE_LIMIT) for _ in range(45)]
wrapped_tokens = [str(value) for value in format_values[:12]]
stacked_tokens = [str(value) for value in format_values[12:21]]
suite.add_many("10_format", [
    "\n".join(["12 3", " ".join(wrapped_tokens[:5]), " ".join(wrapped_tokens[5:9]),
               " ".join(wrapped_tokens[9:])]) + "\n",
    "9 2\n" + "  ".join(stacked_tokens) + "  \n",
    "13 4\r\n" + " ".join(str(value) for value in format_values[21:34]) + "\r\n",
    "11 2\n" + "\n".join(str(value) for value in format_values[34:45]) + "\n",
])

suite.add_many("11_state", [
    make_case(90, 10, [1, 2, 3] * 30),
    make_case(120, 5, [5, 3, 5, 3] * 30),
    make_case(80, 3, [VALUE_LIMIT, 0] * 40),
    make_case(100, 1, [7] * 100),
    make_case(150, 20, [VALUE_LIMIT, VALUE_LIMIT - 1] * 75),
])

power_row_random = random.Random(802)
suite.add_many("12_numeric", [
    make_case(300, 1, [VALUE_LIMIT if index % 2 else 0 for index in range(300)]),
    make_case(100, 99, random.Random(801).sample(range(VALUE_LIMIT + 1), 100)),
    make_case(12, 1, [VALUE_LIMIT] * 12),
    make_case(150, 120, [1 << (power_row_random.randrange(30)) for _ in range(150)]),
])

suite.add("13_long_run", "alternating",
          make_case(PLANT_LIMIT, PLANT_LIMIT - 2, [0, VALUE_LIMIT] * 2500))
extreme_random = random.Random(603)
suite.add("14_extreme", "combined",
          make_case(PLANT_LIMIT, PLANT_LIMIT - 2,
                    [extreme_random.randint(100000000, VALUE_LIMIT)
                     for _ in range(PLANT_LIMIT)]))

suite.add("15_envelope", "no_trailing_newline", "6 1\n1 2 3 4 5 6", raw=True,
          expected="12\n")
suite.add("15_envelope", "carriage_returns", "6 1\r\n1 2 3 4 5 6\r\n", raw=True,
          expected="12\n")
suite.add("15_envelope", "tabs_and_leading_zeros", "6\t1\n0001\t2\t3\t4\t5\t6\n",
          raw=True, expected="12\n")
suite.add("15_envelope", "blank_lines", "6 1\n\n1 2 3 4 5 6\n\n", raw=True,
          expected="12\n")

recursion_random = random.Random(604)
suite.add("16_recursion", "deep_split_tree",
          make_case(4096, 1, [recursion_random.randint(0, VALUE_LIMIT)
                              for _ in range(4096)]))
memory_random = random.Random(606)
suite.add("17_memory", "full_table",
          make_case(PLANT_LIMIT, 1, [memory_random.randint(0, VALUE_LIMIT)
                                     for _ in range(PLANT_LIMIT)]))

suite.skip("18_precision",
           "Every value and total is an exact integer XOR sum; the statement has "
           "no fractions, rounding, or floating point quantity.")
suite.skip("19_collision",
           "The program keeps flat index arithmetic and two long rows; the statement "
           "has no keys and no hash container to collide.")

suite.add("20_heuristic_trap", "max_adjacent_cut", make_case(4, 1, [0, 0, 9, 5]))

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
