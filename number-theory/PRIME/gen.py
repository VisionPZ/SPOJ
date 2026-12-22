#!/usr/bin/env python3
from collections import deque
import math
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def is_prime(x):
    if x < 2:
        return False
    d = 2
    while d * d <= x:
        if x % d == 0:
            return False
        d += 1
    return True


FACTORIALS = [math.factorial(k) for k in range(46)]


def factor_quotient(quotient, max_a):
    if quotient == 1:
        return ()
    upper = min(max_a, len(FACTORIALS) - 1)
    while upper >= 2 and FACTORIALS[upper] > quotient:
        upper -= 1
    if upper < 2:
        return None
    queue = deque()
    seen = set()
    queue.append((quotient, upper, ()))
    seen.add((quotient, upper))
    while queue:
        rem, cap, chosen = queue.popleft()
        for a in range(cap, 1, -1):
            f = FACTORIALS[a]
            if f > rem or rem % f != 0:
                continue
            nxt = rem // f
            if nxt == 1:
                return tuple(reversed(chosen + (a,)))
            state = (nxt, a)
            if state not in seen:
                seen.add(state)
                queue.append((nxt, a, chosen + (a,)))
    return None


def oracle(text):
    tokens = text.split()
    n = int(tokens[0])
    if is_prime(n):
        return "No solution\n"
    prev_prime = n - 1
    while not is_prime(prev_prime):
        prev_prime -= 1
    best = None
    quotient = 1
    for largest in range(n - 1, prev_prime - 1, -1):
        quotient *= largest + 1
        sub = factor_quotient(quotient, prev_prime - 1)
        if sub is not None:
            cand = sub + (largest,)
            if best is None or len(cand) < len(best):
                best = cand
            if len(best) == 2:
                break
    if best is None:
        return "No solution\n"
    prod = 1
    for term in best:
        assert 2 <= term < n
        prod *= math.factorial(term)
    assert prod == math.factorial(n)
    assert list(best) == sorted(best)
    return f"{n}! = " + " * ".join(f"{term}!" for term in best) + "\n"


def self_check():
    assert oracle("9\n") == "9! = 2! * 3! * 3! * 7!\n"
    assert oracle("10\n") == "10! = 6! * 7!\n"
    assert oracle("16\n") == "16! = 2! * 5! * 14!\n"
    assert oracle("2\n") == "No solution\n"


def main():
    self_check()
    suite = Suite(
        "PRIME",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=5,
        max_output_bytes=57,
    )
    used_ints = set()

    def take(cls, label, n, raw=False, fmt=None):
        text = fmt if fmt is not None else f"{n}\n"
        if fmt is None:
            used_ints.add(n)
        suite.add(cls, label, text, raw=raw)

    take("01_sample", "sample", 9)

    for n in (2, 3, 4, 5, 6):
        take("02_tiny", f"n{n}", n)

    for n in (7, 8, 11, 997, 998):
        take("03_boundary", f"n{n}", n)

    for n in (24, 32, 64, 120, 128, 256, 720):
        take("04_structured", f"n{n}", n)

    for n in (12, 25, 50, 81, 126, 225, 523, 540, 887, 953, 970):
        take("05_adversarial", f"n{n}", n)

    take("08_max_input", "n1000", 1000)
    take("09_max_output", "n512", 512)

    take("10_format", "spaced_10", 10, fmt="  10  \n")
    take("10_format", "blank_720", 720, fmt="\n\n 720 \n\n")

    take("11_state", "lead_9", 9, fmt=" 9\n")
    take("11_state", "lead_16", 16, fmt=" 16\n")

    for n in (900, 961, 975, 996):
        take("12_numeric", f"n{n}", n)

    take("13_long_run", "n999", 999)
    take("14_extreme", "n906", 906)

    take("15_envelope", "eof_512", 512, raw=True, fmt="512")
    take("15_envelope", "zeros_9", 9, raw=True, fmt="0009\n")
    take("15_envelope", "tabs_crlf_16", 16, raw=True, fmt="\t16\t\r\n")
    take("15_envelope", "mix_crlf_720", 720, raw=True, fmt="  00720  \r\n")
    take("15_envelope", "eof_1000", 1000, raw=True, fmt="1000")

    take("20_heuristic_trap", "n10", 10)
    take("20_heuristic_trap", "n16", 16)

    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        n = rng.randint(2, 1000)
        while n in used_ints:
            n = rng.randint(2, 1000)
        used_ints.add(n)
        suite.add("06_random", f"s{seed:02d}", f"{n}\n", seed=seed)

    solvable_rest = (
        36, 48, 72, 96, 144, 192, 216, 240,
        288, 384, 432, 480, 576, 768, 864, 960,
    )
    for n in solvable_rest:
        if n not in used_ints:
            take("07_exhaustive", f"n{n}", n)

    suite.skip(
        "16_recursion",
        "Single integer n<=1000 yields at most 10 factorization terms, so deep recursion cannot occur.",
    )
    suite.skip(
        "17_memory",
        "Input is a single integer n<=1000; all tables use fixed constant memory under 4 KiB.",
    )
    suite.skip(
        "18_precision",
        "All arithmetic uses exact integer prime exponents up to 10; no floating point exists.",
    )
    suite.skip(
        "19_collision",
        "Input is a single integer n<=1000 with no keys, strings, or hash tables.",
    )

    report = suite.write()
    print(f"generated {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    main()
