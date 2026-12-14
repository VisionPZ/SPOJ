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

SAMPLE = "8\n11001011\n"


def transform(text):
    return [int(ch) ^ (i & 1) for i, ch in enumerate(text)]


def manacher_even(values):
    size = len(values)
    radius = [0] * size
    left, right = 0, -1
    total = 0
    for center in range(size):
        if center > right:
            reach = 0
        else:
            reach = min(radius[left + right - center + 1], right - center + 1)
        while (center + reach < size and center - reach - 1 >= 0
               and values[center + reach] == values[center - reach - 1]):
            reach += 1
        radius[center] = reach
        total += reach
        if center + reach - 1 > right:
            left = center - reach
            right = center + reach - 1
    return total


def brute(text):
    total = 0
    for start in range(len(text)):
        for end in range(start + 2, len(text) + 1, 2):
            piece = text[start:end]
            if all(piece[i] != piece[-1 - i] for i in range(len(piece))):
                total += 1
    return total


for trial in range(300):
    check = random.Random(1200 + trial)
    length = check.randint(1, 12)
    sample_text = "".join(check.choice("01") for _ in range(length))
    assert manacher_even(transform(sample_text)) == brute(sample_text), sample_text


def oracle(text):
    tokens = text.split()
    size = int(tokens[0])
    bits = tokens[1] if len(tokens) > 1 else ""
    return f"{manacher_even(transform(bits[:size]))}\n"


assert oracle(SAMPLE) == "7\n"


def document(bits):
    return f"{len(bits)}\n{bits}\n"


def alternating(size, start="0"):
    other = "1" if start == "0" else "0"
    return ((start + other) * ((size + 1) // 2))[:size]


def thue_morse(size):
    values = [0]
    while len(values) < size:
        values += [1 - value for value in values]
    return "".join(map(str, values[:size]))


def fibonacci_word(size):
    first, second = "0", "01"
    while len(second) < size:
        first, second = second, second + first
    return second[:size]


def random_string(rng, size):
    return "".join(rng.choices("01", k=size))


generator = random.Random(20261214)
MAX_INPUT = document(random_string(generator, 500000))
MAX_OUTPUT = document(alternating(500000))
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("STC02", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document("0"),
    document("1"),
    document("01"),
    document("00"),
    document("10"),
    document("010"),
])
suite.add_many("03_boundary", [
    document("0" * 500000),
    document("1" * 499999),
    document("101"),
    document("0110"),
])
suite.add_many("04_structured", [
    ("alternating", document(alternating(1000)), ""),
    ("zero_one_halves", document("0" * 250 + "1" * 250), ""),
    ("one_zero_halves", document("1" * 250 + "0" * 250), ""),
    ("duplicated_block", document("0011" * 500), ""),
    ("sorted_runs", document("0" * 1000 + "1" * 1000), ""),
])
suite.add_many("05_adversarial", [
    ("thue_morse", document(thue_morse(500000)), ""),
    ("fibonacci", document(fibonacci_word(500000)), ""),
    ("almost_alternating", document(alternating(999) + "00"), ""),
    ("palindrome_bait", document("0" * 1000 + "1" + "0" * 1000), ""),
])

RANDOM_SIZES = [20, 50, 100, 500, 1000, 5000, 20000, 50000,
                100000, 200000, 300000, 500000]
suite.random_cases(lambda rng, count: document(
    random_string(rng, rng.choice(RANDOM_SIZES))), seeds=32, per_seed=1)


def exhaustive_documents():
    index = 0
    for size in (5, 6):
        for value in range(1 << size):
            yield f"g{index:03d}", document(format(value, f"0{size}b"))
            index += 1


suite.exhaustive_cases(exhaustive_documents)
suite.add("08_max_input", "random_max", MAX_INPUT)
suite.add("09_max_output", "alternating_max", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    ("spaces", " 8 \n 11001011 \n", ""),
    ("crlf", SAMPLE.replace("\n", "\r\n"), ""),
    ("blank_lines", "8\n\n11001011\n\n", ""),
    ("leading_zeros", "0008\n11001011\n", ""),
])
suite.add_many("11_state", [
    ("repeated_block", document("1100" * 125000), ""),
    ("period_two", document("10" * 250000), ""),
])
suite.add_many("12_numeric", [
    ("answer_over_32bit", document(alternating(400000)), ""),
    ("large_answer", document(alternating(100000)), ""),
])
suite.add("13_long_run", "all_ones_max", document("1" * 500000))
suite.add("14_extreme", "max_length_short_of_output", document(alternating(499999) + "0"))
suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add_many("15_envelope", [
    ("trailing_spaces", "8 \n11001011   \n", ""),
    ("tabs_around_n", "\t8\n11001011\n", ""),
])
suite.skip("16_recursion", "The solution is a single iterative Manacher scan, so there is no recursion depth to exercise.")
suite.add("17_memory", "second_max_buffer", document(random_string(generator, 500000)))
suite.add_many("18_precision", [
    ("exact_2_pow_32", document(alternating(131072)), ""),
    ("exact_2_pow_30", document(alternating(65536)), ""),
])
suite.add("19_collision", "mirrored_block", document("0110" * 125000))
suite.add("20_heuristic_trap", "long_alternating_prefix", document(alternating(400000) + "1" * 100000))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
