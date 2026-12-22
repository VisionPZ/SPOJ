#!/usr/bin/env python3
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

SAMPLE_INPUT = ""
STATEMENT_EXAMPLE = "0\n0\n561\n"
MAX_LINES = 1000
MAX_DIGITS = 500
MAX_INPUT_TARGET = 4096

BASELINE_WITNESSES = {
    2: 9,
    3: 561,
    5: 10585,
    7: 1729,
    11: 488881,
    13: 399001,
    19: 1857241,
    23: 6189121,
    31: 50201089,
}


def legendre_mod(value, base, exponent):
    residue = pow(base, exponent, value)
    if residue * 2 > value:
        return residue - value
    return residue


def jacobi_symbol(numerator, modulus):
    residue = numerator % modulus
    sign = 1
    current = modulus
    while residue != 0:
        while (residue & 1) == 0:
            residue >>= 1
            tail = current & 7
            if tail == 3 or tail == 5:
                sign = -sign
        residue, current = current, residue
        if (residue & 3) == 3 and (current & 3) == 3:
            sign = -sign
        residue %= current
    return sign if current == 1 else 0


def is_prime_int(number):
    if number < 2:
        return False
    if number < 4:
        return True
    if (number & 1) == 0:
        return False
    divisor = 3
    while divisor * divisor <= number:
        if number % divisor == 0:
            return False
        divisor += 2
    return True


def primes_up_to(limit):
    sieve = [True] * (limit + 1)
    for factor in range(2, int(limit ** 0.5) + 1):
        if sieve[factor]:
            sieve[factor * factor :: factor] = [False] * len(sieve[factor * factor :: factor])
    return [value for value in range(2, limit + 1) if sieve[value]]


SMALL_PRIMES = primes_up_to(MAX_LINES)


def first_solovay_strassen_witness(number, limit):
    exponent = (number - 1) // 2
    upper = min(number, limit)
    if legendre_mod(number, 1, exponent) != jacobi_symbol(1, number):
        return 1
    for base in SMALL_PRIMES:
        if base > upper:
            break
        if legendre_mod(number, base, exponent) != jacobi_symbol(base, number):
            return base
    if upper >= 2 and not is_prime_int(upper):
        if legendre_mod(number, upper, exponent) != jacobi_symbol(upper, number):
            return upper
    return 0


def verify_certificate(input_text, output_text, require_full_lines=False):
    if output_text == "":
        return False, 0.0, {}, "empty output"
    raw_lines = output_text.splitlines()
    if require_full_lines and len(raw_lines) != MAX_LINES:
        return False, 0.0, {}, f"expected {MAX_LINES} lines, got {len(raw_lines)}"
    assessed = raw_lines[:MAX_LINES]
    total_score = 0.0
    nonzero_lines = 0
    max_digits_seen = 0
    for index, raw_line in enumerate(assessed, start=1):
        token = raw_line.strip()
        if not token or not token.isascii() or not token.isdigit():
            return False, 0.0, {}, f"line {index}: non-integer token {raw_line!r}"
        if token != "0" and token.startswith("0"):
            return False, 0.0, {}, f"line {index}: leading zero"
        if token == "0":
            continue
        if len(token) > MAX_DIGITS:
            return False, 0.0, {}, f"line {index}: {len(token)} digits exceeds {MAX_DIGITS}"
        value = int(token)
        if value <= 2 or (value & 1) == 0:
            return False, 0.0, {}, f"line {index}: must be odd integer > 2"
        detected = first_solovay_strassen_witness(value, index)
        if detected != index:
            return False, 0.0, {}, f"line {index}: detected at {detected}, expected {index}"
        total_score += index / math.log10(value)
        nonzero_lines += 1
        if len(token) > max_digits_seen:
            max_digits_seen = len(token)
    detail = {
        "line_count": len(raw_lines),
        "nonzero_lines": nonzero_lines,
        "max_digits": max_digits_seen,
    }
    return True, total_score, detail, "ok"


def build_baseline_output():
    lines = []
    for index in range(1, MAX_LINES + 1):
        lines.append(str(BASELINE_WITNESSES.get(index, 0)))
    return "\n".join(lines) + "\n"


BASELINE_OUTPUT = build_baseline_output()
MAX_OUTPUT_TARGET = len(BASELINE_OUTPUT.encode("utf-8"))


def oracle(input_text):
    return BASELINE_OUTPUT


def run_self_checks():
    ok, ex_score, ex_detail, ex_msg = verify_certificate("", STATEMENT_EXAMPLE)
    assert ok and ex_detail["nonzero_lines"] == 1, ex_msg
    assert abs(ex_score - 3.0 / math.log10(561)) < 1e-12
    assert not verify_certificate("", "9\n")[0]
    assert not verify_certificate("", "0\n4\n")[0]
    assert not verify_certificate("", "0\n0\n9\n")[0]
    assert not verify_certificate("", "0\n0\n0\n15\n")[0]
    assert not verify_certificate("", "0\n7\n")[0]
    assert not verify_certificate("", "0\n09\n")[0]
    assert not verify_certificate("", "0\n" + ("1" * 500 + "3") + "\n")[0]
    bok, bscore, bdetail, bmsg = verify_certificate("", BASELINE_OUTPUT, require_full_lines=True)
    assert bok and bdetail["nonzero_lines"] == len(BASELINE_WITNESSES), bmsg
    assert bscore > 15.0
    assert oracle("ignored\n") == BASELINE_OUTPUT
    assert sum(1 for candidate in range(2, MAX_LINES + 1) if is_prime_int(candidate)) == 168


def build_suite():
    run_self_checks()
    suite = Suite(
        "SOLSTRAS",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )
    suite.add("01_sample", "sample", SAMPLE_INPUT, raw=True)
    suite.add("02_tiny", "single_zero", "0\n")
    suite.add("02_tiny", "single_one", "1\n")
    suite.add("02_tiny", "blank_line", "\n", raw=True)
    suite.add("03_boundary", "example_number", "561\n")
    suite.add("03_boundary", "max_line_index", "1000\n")
    suite.add("03_boundary", "max_digits_token", "9" * 500 + "\n")
    suite.add("04_structured", "ascending_primes", "2 3 5 7 11 13 17 19 23 29 31\n")
    suite.add("04_structured", "descending_primes", "997 991 983 977 971 967 953 947\n")
    suite.add("04_structured", "repeated_zeros", "0 " * 100 + "\n")
    suite.add("04_structured", "alternating_bits", "1 0 " * 80 + "\n")
    suite.add("05_adversarial", "composite_indices", "4 6 8 9 10 12 14 15 16 18 20 21\n")
    suite.add("05_adversarial", "carmichael_list", "561 1105 1729 2465 2821 6601 8911 10585\n")
    suite.add("05_adversarial", "word_tokens", "SOLSTRAS prime composite legendre jacobi\n")

    def make_random_block(rng, count):
        return " ".join(str(rng.randint(0, 10**6)) for _ in range(count)) + "\n"

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    suite.add("07_exhaustive", "digits_0_to_9", "0123456789\n")
    for digit in range(10):
        suite.add("07_exhaustive", f"single_digit_{digit}", f"{digit} {digit}\n")

    suite.add("08_max_input", "ignored_4096", ("123456789012345 " * 256)[:MAX_INPUT_TARGET], raw=True)
    suite.add("09_max_output", "full_certificate", "output check\n")
    suite.add("10_format", "leading_trailing_spaces", "   561   1729   \n", raw=True)
    suite.add("10_format", "blank_separators", "\n\n561\n\n\n1729\n\n", raw=True)
    suite.add("11_state", "repeated_blocks", "9\n561\n1729\n" * 40)
    suite.add("12_numeric", "large_64bit_ignored", "9223372036854775807 18446744073709551615\n")
    suite.add("13_long_run", "long_ignored_stream", "997 " * 900 + "\n")
    suite.add("14_extreme", "max_token_and_lines", ("9" * 500 + "\n") * 7 + "1000\n")
    suite.add("15_envelope", "crlf_no_final_nl", "1\r\n2\r\n3\t4   \r\n000561", raw=True)
    suite.add("15_envelope", "tabs_only", "\t\t\t\t", raw=True)
    suite.skip(
        "16_recursion",
        "SOLSTRAS takes no input graph or tree and uses strictly iterative loops with zero recursion",
    )
    suite.skip(
        "17_memory",
        "SOLSTRAS takes no input allocation bound; all working arrays have fixed size under 1 MB",
    )
    suite.skip(
        "18_precision",
        "SOLSTRAS requires exact integer modular exponentiation and Jacobi symbols with zero floating-point math",
    )
    suite.skip(
        "19_collision",
        "SOLSTRAS takes no input keys and builds no hash table, so hash collisions cannot occur",
    )
    suite.skip(
        "20_heuristic_trap",
        "SOLSTRAS evaluates a fixed mathematical construction verified line-by-line by exact Solovay-Strassen checks",
    )
    suite.write()


if __name__ == "__main__":
    if "--verify-example" in sys.argv:
        run_self_checks()
        print("example OK")
    else:
        build_suite()
