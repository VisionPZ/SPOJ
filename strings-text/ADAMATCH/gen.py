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

ALPHABET = "ACGT"
SAMPLE = "ACTGACTGACTG\nACCG\n"
EXAMPLES = ("ACTGACTGACTG\nACCG\nAAAAAACCA\nAAACA\nACGC\nGGG\n"
            "ACTTTG\nTTTGA\nACTGACTGACTG\nACTG\n")

CHUNK_BYTES = 4
CHUNK_MASK = (1 << (8 * CHUNK_BYTES)) - 1


def pack(text, symbol):
    table = bytes.maketrans(b"ACGT", bytes(1 if c == symbol else 0 for c in ALPHABET))
    mapped = text.encode("ascii").translate(table)
    buffer = bytearray(len(text) * CHUNK_BYTES)
    buffer[0::CHUNK_BYTES] = mapped
    return int.from_bytes(buffer, "little")


def naive(s, r):
    m = len(r)
    return min(sum(a != b for a, b in zip(s[p:p + m], r))
               for p in range(len(s) - m + 1))


def convolution_matches(s, r):
    n, m = len(s), len(r)
    total = [0] * (n - m + 1)
    for symbol in ALPHABET:
        if symbol not in s or symbol not in r:
            continue
        product = pack(s, symbol) * pack(r[::-1], symbol)
        data = product.to_bytes((product.bit_length() + 7) // 8 + CHUNK_BYTES, "little")
        for p in range(n - m + 1):
            offset = CHUNK_BYTES * (p + m - 1)
            total[p] += int.from_bytes(data[offset:offset + CHUNK_BYTES], "little")
    return total


def min_hamming(s, r):
    if len(s) * len(r) <= 2_000_000:
        return naive(s, r)
    return len(r) - max(convolution_matches(s, r))


for trial in range(300):
    rng = random.Random(9100 + trial)
    n = rng.randint(1, 14)
    m = rng.randint(1, n)
    s = "".join(rng.choice(ALPHABET) for _ in range(n))
    r = "".join(rng.choice(ALPHABET) for _ in range(m))
    assert min_hamming(s, r) == naive(s, r), (s, r)

for trial in range(6):
    rng = random.Random(9700 + trial)
    s = "".join(rng.choice(ALPHABET) for _ in range(1500))
    r = "".join(rng.choice(ALPHABET) for _ in range(rng.randint(300, 900)))
    assert len(r) - max(convolution_matches(s, r)) == naive(s, r), trial


def oracle(text):
    tokens = text.split()
    lines = []
    for position in range(0, len(tokens) - 1, 2):
        lines.append(str(min_hamming(tokens[position], tokens[position + 1])))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == "1\n"
assert oracle(EXAMPLES) == "1\n1\n2\n3\n0\n"


def document(pairs):
    return "".join(f"{s}\n{r}\n" for s, r in pairs)


def random_pair(rng, max_length=300):
    n = rng.randint(1, max_length)
    m = rng.randint(1, n)
    s = "".join(rng.choice(ALPHABET) for _ in range(n))
    r = "".join(rng.choice(ALPHABET) for _ in range(m))
    return s, r


generator = random.Random(20261214)
MAX_S = "".join(generator.choice(ALPHABET) for _ in range(500000))
MAX_R = "".join(generator.choice(ALPHABET) for _ in range(500000))
MAX_INPUT = document([(MAX_S, MAX_R)])
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document([("A" * 500000, "C" * 500000)])
MAX_OUTPUT_EXPECTED = "500000\n"

PRECISION_S = "".join(generator.choice(ALPHABET) for _ in range(500000))
window = list(PRECISION_S[100000:130000])
for index in range(0, 30000, 6000):
    window[index] = ALPHABET[(ALPHABET.index(window[index]) + 1) % 4]
PRECISION_R = "".join(window)

MEMORY_S = "".join(generator.choice(ALPHABET) for _ in range(500000))
MEMORY_R = MEMORY_S[1:500000]

EXTREME_S = "".join(generator.choice(ALPHABET) for _ in range(500000))
EXTREME_R = "".join(generator.choice(ALPHABET) for _ in range(499999))

suite = Suite("ADAMATCH", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document([("A", "A")]),
    document([("C", "A")]),
    document([("AC", "A")]),
    document([("ACGT", "T")]),
])
suite.add_many("03_boundary", [
    document([("ACGT", "ACGT")]),
    document([("AAAA", "CCCC")]),
    document([("A" * 500000, "A")]),
    document([("ACGT" * 125000, "ACGT")]),
])
suite.add_many("04_structured", [
    document([("ACGT" * 500, "ACGT" * 100)]),
    document([("A" * 1000 + "C" * 1000 + "G" * 1000 + "T" * 1000, "ACGT" * 50)]),
    document([("ACACAC" * 200, "CACACA" * 50)]),
    document([("A" * 2000, "A" * 1000)]),
])
suite.add_many("05_adversarial", [
    document([("AC" * 2500, "CA" * 1250)]),
    document([("A" * 4999 + "C", "A" * 2500)]),
    document([("ACGT" * 1250, "TGCA" * 625)]),
    document([("AAAC" * 1250, "AAC" * 833)]),
])

suite.random_cases(lambda rng, count: document(
    [random_pair(rng) for _ in range(count)]), seeds=32, per_seed=2)


def exhaustive_blocks():
    pairs = []
    for s in ("".join(p) for p in itertools.product("AC", repeat=3)):
        for length in (1, 2, 3):
            for r in ("".join(p) for p in itertools.product("AC", repeat=length)):
                pairs.append((s, r))
    for index in range(0, len(pairs), 8):
        yield f"g{index:03d}", document(pairs[index:index + 8])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "random_max", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_mismatch", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    EXAMPLES,
    " ACTG \n AC \n",
    "ACTG\tAC\n",
    "ACTG\r\nAC\r\n",
    "\n\nACTG\n\nAC\n\n",
])
suite.add_many("11_state", [
    document([("ACTG", "AC")] * 3),
    document([("ACTG", "AC"), ("AC", "AC"), ("ACTG", "AC")]),
])
suite.add("12_numeric", "identical_max",
          document([("A" * 500000, "A" * 500000)]), expected="0\n")
suite.add("12_numeric", "single_symbol_pattern", document([("C" * 500000, "A")]))
suite.add("13_long_run", "periodic_prefix",
          document([("ACGT" * 125000, "ACGT" * 62500)]), expected="0\n")
suite.add("14_extreme", "one_short", document([(EXTREME_S, EXTREME_R)]))
suite.add_many("15_envelope", [
    ("tabs", "ACTG\tACCG\n", ""),
    ("crlf", "ACTG\r\nACCG\r\n", ""),
    ("trailing_spaces", "ACTG   \nACCG  \n", ""),
])
suite.add("15_envelope", "no_final_newline", "ACTGACTG\nACCG", raw=True)
suite.add("17_memory", "max_substring", document([(MEMORY_S, MEMORY_R)]),
          expected="0\n")
suite.add("18_precision", "mutated_window", document([(PRECISION_S, PRECISION_R)]))
suite.skip("16_recursion",
           "The statement has no recursion or nested structure; the strings are flat.")
suite.skip("19_collision",
           "No hashing is involved: the comparison is an exact FFT convolution.")
suite.skip("20_heuristic_trap",
           "The algorithm is exact: every alignment is evaluated, so no greedy choice exists.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
