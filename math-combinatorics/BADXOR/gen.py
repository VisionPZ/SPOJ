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

MOD = 100000007
BITS = 10
MAX_CASES = 20
MAX_ELEMENTS = 1000
MAX_VALUE = 1000

SAMPLE = "2\n2 3\n1 2\n0 1 2\n1 3\n1\n0 1 2\n"


def answer(values, forbidden):
    basis = [0] * BITS
    rank = 0
    for value in values:
        reduced = value
        for bit in range(BITS - 1, -1, -1):
            if not (reduced >> bit) & 1:
                continue
            if basis[bit] == 0:
                basis[bit] = reduced
                rank += 1
                reduced = 0
                break
            reduced ^= basis[bit]
    blocked = 0
    for value in forbidden:
        reduced = value
        for bit in range(BITS - 1, -1, -1):
            if not (reduced >> bit) & 1:
                continue
            if basis[bit] == 0:
                reduced = -1
                break
            reduced ^= basis[bit]
        if reduced == 0:
            blocked += 1
    total = pow(2, len(values), MOD)
    per_value = pow(2, len(values) - rank, MOD)
    return (total - blocked * per_value) % MOD


def brute(values, forbidden):
    banned = set(forbidden)
    good = 0
    for mask in range(1 << len(values)):
        xor = 0
        for index, value in enumerate(values):
            if mask >> index & 1:
                xor ^= value
        if xor not in banned:
            good += 1
    return good % MOD


for trial in range(300):
    generator = random.Random(9100 + trial)
    count = generator.randint(0, 9)
    values = [generator.randint(0, 15) for _ in range(count)]
    forbidden = generator.sample(range(16), generator.randint(0, 5))
    assert answer(values, forbidden) == brute(values, forbidden), (values, forbidden)


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    lines = []
    for case_index in range(1, case_count + 1):
        n = int(tokens[position])
        m = int(tokens[position + 1])
        position += 2
        values = [int(tokens[position + offset]) for offset in range(n)]
        position += n
        forbidden = [int(tokens[position + offset]) for offset in range(m)]
        position += m
        lines.append(f"Case {case_index}: {answer(values, forbidden)}")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "Case 1: 1\nCase 2: 0\n"


def document(cases):
    text = f"{len(cases)}\n"
    for values, forbidden in cases:
        text += f"{len(values)} {len(forbidden)}\n"
        text += " ".join(map(str, values)) + "\n"
        text += " ".join(map(str, forbidden)) + "\n"
    return text


documents = []


def doc(cls, label, text, raw=False, seed=""):
    documents.append((cls, label, text, raw, seed))


generator = random.Random(20261213)
MAX_INPUT_CASES = [
    ([generator.randint(0, MAX_VALUE) for _ in range(MAX_ELEMENTS)],
     generator.sample(range(MAX_VALUE + 1), MAX_ELEMENTS))
    for _ in range(MAX_CASES)
]
MAX_INPUT = document(MAX_INPUT_CASES)

SPAN_VALUES = [1 << bit for bit in range(BITS)] + [0] * (MAX_ELEMENTS - BITS)
MAX_OUTPUT_SIZE = next(
    size for size in range(MAX_ELEMENTS, -1, -1)
    if len(str(answer(SPAN_VALUES, list(range(size))))) == 8)
MAX_OUTPUT = document([(SPAN_VALUES, list(range(MAX_OUTPUT_SIZE)))] * MAX_CASES)

TOTAL = pow(2, MAX_ELEMENTS, MOD)
PER_VALUE = pow(2, MAX_ELEMENTS - BITS, MOD)
PRECISION_SIZE = next(
    size for size in range(MAX_ELEMENTS, -1, -1)
    if TOTAL - size * PER_VALUE < 0)

doc("01_sample", "sample", SAMPLE)

doc("02_tiny", "empty", document([([], [])]))
doc("02_tiny", "no_values_zero_banned", document([([], [0])]))
doc("02_tiny", "no_banned", document([([0], [])]))
doc("02_tiny", "zero_and_one_banned", document([([0], [0, 1])]))
doc("02_tiny", "single_one", document([([1], [1])]))

doc("03_boundary", "all_zero_banned", document([([0] * MAX_ELEMENTS, [0])]))
doc("03_boundary", "all_max_banned", document([([MAX_VALUE] * MAX_ELEMENTS, [MAX_VALUE])]))
doc("03_boundary", "no_values_full_banned", document([([], list(range(MAX_ELEMENTS)))]))
doc("03_boundary", "max_value_zero_banned", document([([MAX_VALUE], [0, MAX_VALUE])]))

doc("04_structured", "all_equal", document([([7] * MAX_ELEMENTS, [7])]))
doc("04_structured", "sorted_even_banned", document([(list(range(MAX_ELEMENTS)), list(range(0, MAX_ELEMENTS, 2)))]))
doc("04_structured", "reversed", document([(list(range(MAX_ELEMENTS, 0, -1)), [1, 2, 3])]))
doc("04_structured", "cyclic_seven", document([([index % 7 for index in range(MAX_ELEMENTS)], [0, 7, 14])]))

doc("05_adversarial", "banned_outside_span", document([([1], [2, 3])]))
doc("05_adversarial", "duplicate_elements", document([([1, 1], [1])]))
doc("05_adversarial", "high_bit", document([([512], [512, 0])]))
doc("05_adversarial", "zero_and_max", document([([0, MAX_VALUE], [MAX_VALUE])]))

for seed in range(32):
    rng = random.Random(20260000 + seed * 7919)
    cases = []
    for _ in range(MAX_CASES):
        n = rng.randint(0, 60)
        m = rng.randint(0, 30)
        cases.append(([rng.randint(0, MAX_VALUE) for _ in range(n)],
                      rng.sample(range(MAX_VALUE + 1), m)))
    doc("06_random", f"s{seed:02d}", document(cases), seed=seed)

EXHAUSTIVE = []
for n in range(3):
    for values in itertools.product(range(3), repeat=n):
        for size in range(4):
            for forbidden in itertools.combinations(range(3), size):
                EXHAUSTIVE.append((list(values), list(forbidden)))
for position in range(0, len(EXHAUSTIVE), MAX_CASES):
    doc("07_exhaustive", f"g{position:03d}", document(EXHAUSTIVE[position:position + MAX_CASES]))

doc("08_max_input", "twenty_max_cases", MAX_INPUT)
doc("09_max_output", "eight_digit_answers", MAX_OUTPUT)

doc("10_format", "spare_spaces", " 1 \n 2  3 \n 1  2 \n 0  1  2 \n")
doc("10_format", "crlf", "1\r\n2 2\r\n1 2\r\n0 1\r\n")

doc("11_state", "repeated_case", document([([1, 2, 4], [3]), ([1, 2, 4], [3])]))
doc("11_state", "full_then_empty", document([([1, 2, 4], [3]), ([], [3])]))
doc("11_state", "rank_changes", document([([MAX_VALUE], [MAX_VALUE]), ([1], [1])]))

doc("12_numeric", "max_values", document([([MAX_VALUE] * MAX_ELEMENTS, [0, MAX_VALUE])]))
doc("12_numeric", "mixed_extremes", document([([MAX_VALUE, 0, MAX_VALUE], [MAX_VALUE, 0])]))

LONG_RUN_CASES = [
    ([(index * 7 + start) % (MAX_VALUE + 1) for index in range(MAX_ELEMENTS)],
     list(range(start, start + 50)))
    for start in range(0, MAX_VALUE, 50)
]
doc("13_long_run", "twenty_max_cases", document(LONG_RUN_CASES))

doc("14_extreme", "combined_maxima",
    document([([MAX_VALUE] * MAX_ELEMENTS, list(range(MAX_ELEMENTS)))] * MAX_CASES))

doc("15_envelope", "no_final_newline", "1\n2 2\n1 2\n0 1", raw=True)
doc("15_envelope", "tabs", "1\n2 2\n1\t2\n0\t1\n")

doc("18_precision", "modulo_wrap", document([(SPAN_VALUES, list(range(PRECISION_SIZE)))]))

doc("20_heuristic_trap", "duplicate_elements", document([([1, 1, 1], [1])]))

expected = [oracle(text) for _, _, text, _, _ in documents]
suite = Suite("BADXOR", oracle, ROOT, level=2,
              max_input_bytes=max(len(text.encode("utf-8")) for _, _, text, _, _ in documents),
              max_output_bytes=max(len(text.encode("utf-8")) for text in expected))
for (cls, label, text, raw, seed), output in zip(documents, expected):
    suite.add(cls, label, text, seed=seed, raw=raw, expected=output)
suite.skip("16_recursion", "no recursion: the basis is ten fixed bit positions")
suite.skip("17_memory", "constant memory: a ten-element basis and two counters")
suite.skip("19_collision", "no hashing: the basis is indexed by bit position")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
