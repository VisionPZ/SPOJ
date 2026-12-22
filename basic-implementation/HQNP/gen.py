#!/usr/bin/env python3
from pathlib import Path
import random
import re
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

LEET_SRC = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
LEET_DST = "48(03=6#|JXLM~09Q257UVW%Y2a6<d3f9hijk1m^0p9r57uvw*y2O!ZEA$G/B9"
LEET_MAP = dict(zip(LEET_SRC, LEET_DST))


def sieve_primes_and_pow2(limit):
    is_prime = [False, False] + [True] * max(0, limit - 1)
    d = 2
    while d * d <= limit:
        if is_prime[d]:
            for mult in range(d * d, limit + 1, d):
                is_prime[mult] = False
        d += 1
    removed = set()
    for val in range(1, limit + 1):
        if is_prime[val]:
            removed.add(val)
    power = 1
    while power <= limit:
        removed.add(power)
        power *= 2
    return removed


REMOVED_SET = sieve_primes_and_pow2(500)
KEPT_LIST = [k for k in range(1, 501) if k not in REMOVED_SET]


def simulate_hq(program):
    assert 0 < len(program) <= 10000, f"invalid program length {len(program)}"
    buf = ""
    acc = 0
    for ch in program:
        if ch in "hH":
            buf += "helloworld"
        elif ch in "qQ":
            buf += program
        elif "0" <= ch <= "9":
            buf *= int(ch)
        elif ch == "+":
            acc += 1
        elif ch == "-":
            acc -= 1
        elif ch in "iI":
            buf = "".join(chr(ord(c) + 1) for c in buf)
        elif ch in "nN":
            chars = []
            for c in buf:
                if "A" <= c <= "Z":
                    chars.append(chr((ord(c) - 65 + 13) % 26 + 65))
                elif "a" <= c <= "z":
                    chars.append(chr((ord(c) - 97 + 13) % 26 + 97))
                elif "0" <= c <= "9":
                    chars.append(chr((ord(c) - 48 + 13) % 10 + 48))
                else:
                    chars.append(c)
            buf = "".join(chars)
        elif ch in "cC":
            buf = buf.swapcase()
        elif ch in "oO":
            n = len(buf)
            buf = "".join(c for i, c in enumerate(buf) if (n - i) not in REMOVED_SET)
        elif ch in "mM":
            acc = len(buf)
        elif ch in "pP":
            buf = "".join(c for i, c in enumerate(buf) if (i + 1) not in REMOVED_SET)
        elif ch in "uU":
            buf = buf.upper()
        elif ch in "tT":
            buf = "".join(sorted(buf))
        elif ch in "aA":
            buf = "".join(str(ord(c)) for c in buf)
        elif ch in "bB":
            buf = "".join(format(ord(c), "08b") for c in buf)
        elif ch in "lL":
            buf = buf.lower()
        elif ch in "eE":
            buf = "".join(LEET_MAP[c] for c in buf)
        elif ch == "?":
            buf = buf[:-47] if len(buf) > 47 else ""
        elif ch == "!":
            buf = buf[47:] if len(buf) > 47 else ""
        else:
            raise AssertionError(f"unknown command {ch!r}")
        assert len(buf) <= 10000, f"buffer exceeded 10000: {len(buf)}"
        for c in buf:
            assert c.isascii() and c.isalnum(), f"non-alnum buffer char {c!r}"
    return buf


def verify_vm_examples():
    assert simulate_hq("h5!") == "rld"
    assert simulate_hq("QCq") == "qcQQCq"
    assert simulate_hq("q23") == "q23q23q23q23q23q23"
    assert simulate_hq("h?h") == "helloworld"
    assert simulate_hq("H2O") == "hlwolheo"
    assert simulate_hq("h4op") == "ollwldwlhe"
    assert simulate_hq("hint") == "ccfkrsvzzz"
    assert simulate_hq("q18N") == "d41Ad41Ad41Ad41Ad41Ad41Ad41Ad41A"
    assert simulate_hq("3QAh") == "518165104helloworld"
    assert simulate_hq("Qb") == "0101000101100010"
    assert simulate_hq("opaque") == "094QU3"
    assert simulate_hq("h1Qt") == "1Qdehhllloortw"
    assert simulate_hq("LMAO") == ""


def build_program(digits):
    length = len(digits)
    assert 1 <= length <= len(KEPT_LIST)
    slots = ["c"] * KEPT_LIST[length - 1]
    slots[-1] = "o"
    slots[-2] = "q"
    total_len = len(slots)
    for idx, ch in enumerate(digits):
        dist_from_end = KEPT_LIST[length - 1 - idx]
        slots[total_len - dist_from_end] = ch
    program = "".join(slots)
    assert len(program) <= 10000
    assert program.isascii() and program.isalnum()
    assert simulate_hq(program) == digits, f"oracle mismatch for {digits}: {program}"
    return program


def oracle(text):
    tokens = re.findall(r"[0-9]+", text)
    if not tokens:
        return ""
    case_count = int(tokens[0])
    lines = []
    for raw_number in tokens[1 : 1 + case_count]:
        digits = raw_number.lstrip("0") or "0"
        lines.append(build_program(digits))
    if not lines:
        return ""
    return "\n".join(lines) + "\n"


def format_case(numbers):
    return f"{len(numbers)}\n" + "\n".join(str(x) for x in numbers) + "\n"


def make_random_block(rng, count):
    t = count if rng.random() < 0.7 else rng.randint(1, count)
    values = []
    for _ in range(t):
        mode = rng.randint(0, 4)
        if mode == 0:
            values.append("0")
        elif mode == 1:
            values.append(str(rng.randint(1, 9999)))
        elif mode == 2:
            digits = rng.randint(5, 50)
            first = rng.choice("123456789")
            rest = "".join(rng.choice("0123456789") for _ in range(digits - 1))
            values.append(first + rest)
        elif mode == 3:
            digits = rng.randint(51, 100)
            first = rng.choice("123456789")
            rest = "".join(rng.choice("0123456789") for _ in range(digits - 1))
            values.append(first + rest)
        else:
            if rng.random() < 0.25:
                values.append("1" + "0" * 100)
            else:
                values.append("".join(rng.choice("0123456789") for _ in range(100)).lstrip("0") or "0")
    return format_case(values)


def main():
    verify_vm_examples()
    max_in_bytes = len("100\n") + 100 * 102
    max_out_bytes = 100 * (KEPT_LIST[100] + 1)
    suite = Suite(
        "HQNP",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=max_in_bytes,
        max_output_bytes=max_out_bytes,
    )

    suite.sample("3\n0\n321\n4124144\n")

    suite.add("02_tiny", "zero_batch", "0\n", raw=True)
    suite.add("02_tiny", "single_zero", format_case(["0"]))
    suite.add("02_tiny", "single_one", format_case(["1"]))
    suite.add("02_tiny", "single_nine", format_case(["9"]))

    suite.add("03_boundary", "small_powers", format_case([str(10**e) for e in range(0, 20)]))
    suite.add("03_boundary", "minus_one_powers", format_case([str(10**e - 1) for e in range(1, 21)]))
    suite.add("03_boundary", "mid_and_max", format_case(["1" + "0" * 49, "9" * 50, "9" * 100, "1" + "0" * 100]))
    suite.add("03_boundary", "lengths_1_to_100", format_case(["1" + "2" * (k - 1) for k in range(1, 101)]))

    suite.add("04_structured", "all_nines_lengths", format_case(["9" * k for k in range(1, 101)]))
    suite.add("04_structured", "ascending_repeating", format_case(["".join(str((i + j) % 10) for j in range(100)).lstrip("0") or "0" for i in range(1, 101)]))
    suite.add("04_structured", "alternating_digits", format_case([("10" * (k // 2) + ("1" if k % 2 else "")) for k in range(1, 101)]))

    suite.add("05_adversarial", "max_nines_and_tens", format_case(["9" * 100 if i % 2 == 0 else "1" + "0" * 100 for i in range(100)]))
    suite.add("05_adversarial", "palindromes_up_to_100", format_case([("9" * k + "0" * (100 - 2 * k) + "9" * k) for k in range(1, 51)] + [("1" + "0" * k + "1") for k in range(0, 50)]))

    suite.random_cases(make_random_block, seeds=32, per_seed=100)

    suite.add("07_exhaustive", "digits_0_to_9", format_case([str(i) for i in range(10)]))
    suite.add("07_exhaustive", "vals_10_to_39", format_case([str(i) for i in range(10, 40)]))
    suite.add("07_exhaustive", "vals_40_to_69", format_case([str(i) for i in range(40, 70)]))
    suite.add("07_exhaustive", "vals_70_to_99", format_case([str(i) for i in range(70, 100)]))

    suite.add("08_max_input", "hundred_max_pow10", format_case(["1" + "0" * 100] * 100))
    suite.add("08_max_input", "hundred_99_nines_and_max", format_case(["9" * 100] * 50 + ["1" + "0" * 100] * 50))

    suite.add("09_max_output", "hundred_max_length_varied", format_case(["1" + "0" * 100] * 100)[:-1] + " \n", raw=True)

    suite.add("10_format", "blank_lines_and_spaces", "3\n\n   0  \n\n  321\n   \n4124144   \n\n")
    suite.add("10_format", "single_line_separated", "5 0 1 42 999 1000000\n")

    suite.add("11_state", "repeated_alternating_max", format_case(["1" + "0" * 100, "0", "9" * 100, "1"] * 25))

    suite.add("12_numeric", "powers_of_10_full", format_case([str(10**e) for e in range(0, 100)]))
    suite.add("12_numeric", "powers_of_2_high", format_case([str(2**e) for e in range(233, 333)]))
    suite.add("12_numeric", "near_10_pow_100", format_case([str(10**100 - k) for k in range(100)]))

    suite.add("13_long_run", "hundred_distinct_99d", format_case(["1" + f"{i:02d}" + "7" * 97 for i in range(100)]))
    suite.add("13_long_run", "hundred_distinct_100d", format_case([str(10**99 + i * 10**90 + 123456789) for i in range(100)]))

    suite.add("14_extreme", "mixed_extremes_spaced", "100\n" + "\n".join(
        f"  {v}  " for v in (["1" + "0" * 100] * 40 + ["9" * 100] * 30 + ["0"] * 15 + [str(10**100 - k) for k in range(1, 16)])
    ) + "\n")

    suite.add("15_envelope", "leading_zeros", "5\n0000\n0001\n00042\n00000000000999\n" + "0" * 20 + "12345\n")
    suite.add("15_envelope", "crlf_and_tabs", "3\r\n\t0\t\r\n321\r\n  4124144\t\r\n", raw=True)
    suite.add("15_envelope", "no_trailing_newline", "2\n0\n987654321", raw=True)

    suite.add("17_memory", "peak_batch_allocation", format_case([str(10**100 - (i * 97)) for i in range(1, 101)]))

    suite.skip("16_recursion", "HQNP takes independent decimal integers up to 10^100 with no graph, tree, or recursive input structure")
    suite.skip("18_precision", "HQNP inputs and outputs are exact decimal integers and command strings with no floating-point or rounding")
    suite.skip("19_collision", "HQNP maps each decimal digit directly by position with no hash table, dictionary, or key bucketing")
    suite.skip("20_heuristic_trap", "HQNP accepts any valid program up to 10000 commands and requires no greedy choice or optimization target")

    report = suite.write()
    print(f"generated {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    main()
