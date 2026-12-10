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

BRUTE_LIMIT = 20000
MAX_N = 10 ** 9


def brute_pairs(n):
    found = {}
    for first in range(10, n + 1):
        second = n - first
        text = str(first)
        for position in range(len(text)):
            remaining = text[:position] + text[position + 1:]
            if int(remaining) == second:
                found[first] = second
                break
    return found


def constructive_pairs(n):
    found = {}
    for suffix_digits in range(10):
        base = 10 ** suffix_digits
        quotient, remainder = divmod(n, base)
        for removed_digit in range(10):
            candidates = []
            if remainder % 2 == 0:
                candidates.append((quotient, remainder // 2))
            doubled = remainder + base
            if quotient >= 1 and doubled % 2 == 0:
                candidates.append((quotient - 1, doubled // 2))
            for eleven_prefix, suffix in candidates:
                prefix_eleven = eleven_prefix - removed_digit
                if prefix_eleven < 0 or prefix_eleven % 11 != 0:
                    continue
                prefix = prefix_eleven // 11
                if suffix >= base:
                    continue
                if prefix == 0 and removed_digit == 0:
                    continue
                first = prefix * 10 ** (suffix_digits + 1) + removed_digit * base + suffix
                second = prefix * base + suffix
                if first < 10 or first + second != n:
                    continue
                found[first] = second
    return found


def pairs_for(n):
    if n <= BRUTE_LIMIT:
        return brute_pairs(n)
    return constructive_pairs(n)


def format_answer(n, found):
    lines = [str(len(found))]
    for first in sorted(found):
        second_text = str(found[first]).zfill(len(str(first)) - 1)
        lines.append(f"{first} + {second_text} = {n}")
    return "\n".join(lines) + "\n"


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    answers = []
    for _ in range(case_count):
        n = int(tokens[position])
        position += 1
        answers.append(format_answer(n, pairs_for(n)))
    return "".join(answers)


SAMPLE = "2\n302\n11\n"
assert oracle(SAMPLE) == (
    "5\n251 + 51 = 302\n275 + 27 = 302\n276 + 26 = 302\n281 + 21 = 302\n301 + 01 = 302\n"
    "1\n10 + 1 = 11\n"
)

for value in range(10, 601):
    assert brute_pairs(value) == constructive_pairs(value), value
checking = random.Random(99)
for _ in range(100):
    value = checking.randint(10, 3000)
    assert brute_pairs(value) == constructive_pairs(value), value
for _ in range(200):
    value = checking.randint(10, MAX_N)
    for first, second in constructive_pairs(value).items():
        text = str(first)
        assert first + second == value
        assert any(int(text[:position] + text[position + 1:]) == second
                   for position in range(len(text))), (value, first, second)

MAX_INPUT = "20\n" + "1000000000\n" * 20
MANY_PAIRS = 470178226
MAX_OUTPUT = "20\n" + f"{MANY_PAIRS}\n" * 20
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("PAIRINT", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))

suite.sample(SAMPLE)

suite.add("02_tiny", "smallest", "1\n10\n")
suite.add("02_tiny", "two_digit_sum", "1\n11\n")
suite.add("02_tiny", "two_cases", "2\n10\n11\n")
suite.add("02_tiny", "twelve", "1\n12\n")
suite.add("02_tiny", "hundred", "1\n100\n")
suite.add("02_tiny", "two_digits_max", "1\n99\n")

suite.add("03_boundary", "maximum", "1\n1000000000\n")
suite.add("03_boundary", "maximum_minus_one", "1\n999999999\n")
suite.add("03_boundary", "hundred_million", "1\n100000000\n")
suite.add("03_boundary", "maximum_minus_two", "1\n999999998\n")
suite.add("03_boundary", "power_edges", "5\n99999999\n100000000\n999999999\n1000000000\n123456789\n")

suite.add("04_structured", "repeated_digits", "4\n111111111\n222222222\n909090909\n123454321\n")
suite.add("04_structured", "clustered_nines", "3\n900000001\n109999999\n555555555\n")
suite.add("04_structured", "palindromes", "4\n100000001\n1234321\n98766789\n500000005\n")
suite.add("04_structured", "ascending_digits", "3\n123456789\n234567890\n345678901\n")

suite.add("05_adversarial", "many_pairs", f"1\n{MANY_PAIRS}\n")
suite.add("05_adversarial", "neighbours", f"3\n{MANY_PAIRS - 1}\n{MANY_PAIRS}\n{MANY_PAIRS + 1}\n")
suite.add("05_adversarial", "all_nines", "2\n999999999\n99999999\n")
suite.add("05_adversarial", "descending", "2\n987654321\n876543210\n")


def random_input(rng, count):
    cases = []
    for _ in range(count):
        if rng.random() < 0.3:
            cases.append(rng.randint(10, 1000))
        else:
            cases.append(rng.randint(10, MAX_N))
    return str(len(cases)) + "\n" + "".join(f"{value}\n" for value in cases)


suite.random_cases(random_input, seeds=32, per_seed=20)


def exhaustive_inputs():
    values = list(range(10, 501))
    chunk = 0
    for start in range(0, len(values), 20):
        block = values[start:start + 20]
        yield f"chunk{chunk:02d}", str(len(block)) + "\n" + "".join(f"{value}\n" for value in block)
        chunk += 1


suite.exhaustive_cases(exhaustive_inputs)
suite.add("08_max_input", "twenty_ten_digit", MAX_INPUT)
suite.add("09_max_output", "twenty_many_pairs", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

suite.add("10_format", "crlf", SAMPLE.replace("\n", "\r\n"), raw=True)
suite.add("10_format", "blank_lines", "2\n\n302\n\n11\n", raw=True)
suite.add("10_format", "spaced_tokens", "2\n  302   11  \n", raw=True)
suite.add("10_format", "leading_zeros", "1\n0000000010\n", raw=True)
suite.add("10_format", "trailing_spaces", "2\n302   \n11   \n", raw=True)

suite.add("11_state", "same_case_repeated", "6\n302\n302\n302\n302\n302\n302\n")
suite.add("11_state", "alternating_blocks", "8\n302\n11\n302\n11\n302\n11\n302\n11\n")
suite.add("11_state", "shrinking_and_growing", "6\n1000000000\n10\n500000000\n11\n1000000000\n10\n")
suite.add("11_state", "mixed_blocks", "4\n470178226\n999999999\n470178226\n999999999\n")

suite.add("12_numeric", "maximum", "2\n1000000000\n999999999\n")
suite.add("12_numeric", "minimum", "3\n10\n11\n12\n")
suite.add("12_numeric", "ten_digit_edge", "3\n1000000000\n999999998\n999999999\n")
suite.add("12_numeric", "power_ten_chain", "5\n10\n100\n1000\n10000\n100000\n")

suite.add("13_long_run", "twenty_deep", "20\n" + "".join(
    f"{MAX_N - index * 7}\n" for index in range(20)))
suite.add("14_extreme", "combined_maximum", "20\n" + "".join(
    f"{MAX_N - index}\n" for index in range(20)))

suite.add("15_envelope", "no_final_newline", "2\n302\n11", raw=True)
suite.add("15_envelope", "tabs", "2\n\t302\n\t11\n", raw=True)
suite.add("15_envelope", "leading_zeros", "2\n0000000302\n0000000011\n", raw=True)
suite.add("15_envelope", "crlf_trailing_spaces", "2 \r\n302 \r\n11 \r\n", raw=True)
suite.add("15_envelope", "blank_only_separators", "2\n\n\n302\n\n11\n\n", raw=True)

suite.skip("16_recursion",
           "the program enumerates digit positions in flat loops with no recursive call")
suite.skip("17_memory",
           "the fixed tables hold a few hundred entries, far below the 1536 MB limit")
suite.skip("18_precision",
           "all values are exact integers below 10^10 and no floating point is used")
suite.skip("19_collision",
           "the candidate list is scanned linearly and no hash container is used")
suite.skip("20_heuristic_trap",
           "the enumeration covers every digit position and digit exactly, so no heuristic choice exists")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
