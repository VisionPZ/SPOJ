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


def random_values(seed, count, top=VALUE_LIMIT):
    rng = random.Random(seed)
    return [rng.randint(0, top) for _ in range(count)]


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
THIRD = "7 2\n5 3 5 3 5 3 4\n"
FOURTH = "9 4\n1 2 3 4 5 6 7 666 1024\n"
FIFTH = ("30 8\n" + " ".join(
    "629470789 417274987 617986533 841737683 297969800 432044389 708142005 "
    "156958893 499363651 434034331 176735187 525172817 747109631 949700868 "
    "259681519 357968078 818249370 456939952 450487335 529013233 327250536 "
    "90354657 643708145 141755216 656041628 661580907 204072850 469709611 "
    "834069223 681347499".split()) + "\n")
assert oracle(SAMPLE) == "12\n"
assert oracle(THIRD) == "24\n"
assert oracle(FOURTH) == "8\n"
assert oracle(FIFTH) == "16154467281\n"

probe = random.Random(4242)
probe_values = [probe.randint(0, VALUE_LIMIT) for _ in range(60)]
assert one_cut_answer(probe_values) == brute_answer(probe_values, 1)
assert one_kept_pair_answer(probe_values) == brute_answer(probe_values, len(probe_values) - 2)
assert oracle(make_case(40, 7, probe_values[9:49])) == str(brute_answer(probe_values[9:49], 7)) + "\n"

suite = Suite("ADAMOLD", oracle, ROOT)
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
suite.add("05_adversarial", "max_rows",
          make_case(PLANT_LIMIT, PLANT_LIMIT - 2, adversarial_values))
suite.add("05_adversarial", "mid_row", make_case(200, 120, random_values(502, 200)))
suite.add("05_adversarial", "small_values", make_case(160, 120, random_values(503, 160, 7)))
suite.add("05_adversarial", "wide_row", make_case(180, 90, random_values(504, 180)))


def random_case(rng, index):
    if index < 8:
        plants = rng.randint(50, 120)
        separators = rng.randint(1, plants - 1)
        values = [rng.randint(0, VALUE_LIMIT) for _ in range(plants)]
    elif index < 14:
        plants = rng.randint(40, 100)
        separators = rng.randint(1, plants - 1)
        top = rng.choice([1, 3, 15])
        values = [rng.randint(0, top) for _ in range(plants)]
    elif index < 18:
        plants = rng.randint(40, 90)
        separators = rng.randint(1, plants - 1)
        values = [1 << rng.randint(0, 29) for _ in range(plants)]
    else:
        plants = rng.randint(300, 500)
        separators = 1
        values = [rng.randint(0, VALUE_LIMIT) for _ in range(plants)]
    return make_case(plants, separators, values)


for seed in range(20):
    suite.add("06_random", f"s{seed:02d}", random_case(random.Random(7000 + seed), seed), seed=seed)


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

max_input_values = random_values(601, PLANT_LIMIT)
suite.add("08_max_input", "plants", make_case(PLANT_LIMIT, 1, max_input_values))
max_output_values = [0 if index % 2 else VALUE_LIMIT for index in range(PLANT_LIMIT)]
suite.add("09_max_output", "plants", make_case(PLANT_LIMIT, 1, max_output_values))

format_values = random_values(605, 45)
wrapped_tokens = [str(value) for value in format_values[:12]]
wrapped_lines = ["12 3", " ".join(wrapped_tokens[:5]), " ".join(wrapped_tokens[5:9]),
                 " ".join(wrapped_tokens[9:])]
stacked_tokens = [str(value) for value in format_values[12:21]]
suite.add_many("10_format", [
    "\n".join(wrapped_lines) + "\n",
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

suite.add_many("12_numeric", [
    make_case(300, 1, [VALUE_LIMIT if index % 2 else 0 for index in range(300)]),
    make_case(200, 199, random.Random(801).sample(range(VALUE_LIMIT + 1), 200)),
    make_case(12, 1, [VALUE_LIMIT] * 12),
    make_case(150, 120, [1 << (value % 30) for value in random_values(802, 150, 29)]),
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
