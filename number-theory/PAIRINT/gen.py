#!/usr/bin/env python3
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def oracle(N):
    """
    Generate all valid (X, Y) pairs for a given N using the
    algebraic formula on deletion position k.
    """
    results = set()
    maxK = len(str(N)) + 1
    for k in range(maxK + 2):
        pow10 = 10 ** k
        pow10Next = pow10 * 10
        if pow10 > N * 10:
            break
        q = N // pow10
        r = N % pow10
        for carry in (0, 1):
            if carry == 0:
                if r & 1:
                    continue
                b = r // 2
            else:
                total = r + pow10
                if total & 1:
                    continue
                b = total // 2
                if b >= pow10:
                    continue
            val = q - carry
            if val < 0:
                continue
            a = val // 11
            d = val % 11
            if d > 9:
                continue
            if a == 0 and d == 0:
                continue
            if a == 0 and d > 0 and k < 1:
                continue
            X = a * pow10Next + d * pow10 + b
            Y = a * pow10 + b
            if X + Y != N:
                continue
            if X < 10:
                continue
            results.add((X, Y))
    return sorted(results)


def brute_small(N):
    """
    Brute-force oracle for small N (< 10000) by enumerating X candidates.
    Y = X with one digit removed.
    """
    results = set()
    sN = str(N)
    maxDigits = len(sN) + 1
    for X in range(10, min(N + 1, 200000)):
        sX = str(X)
        dX = len(sX)
        for pos in range(dX):
            sY = sX[:pos] + sX[pos + 1:]
            Y = int(sY) if sY else 0
            if X + Y == N:
                results.add((X, Y))
    return sorted(results)


def formatY(X, Y):
    """Format Y with leading zeros to have len(str(X)) - 1 digits."""
    return str(Y).zfill(len(str(X)) - 1)


def format_case(N, pairs):
    lines = [str(len(pairs))]
    for X, Y in pairs:
        lines.append(f"{X} + {formatY(X, Y)} = {N}")
    lines.append("")
    return "\n".join(lines)


def write_case(name, Ns):
    (ROOT / "in").mkdir(exist_ok=True)
    (ROOT / "out").mkdir(exist_ok=True)
    input_text = str(len(Ns)) + "\n" + "".join(f"{N}\n" for N in Ns)
    output_parts = []
    for N in Ns:
        pairs = oracle(N)
        output_parts.append(str(len(pairs)))
        for X, Y in pairs:
            output_parts.append(f"{X} + {formatY(X, Y)} = {N}")
    (ROOT / "in" / f"{name}.txt").write_text(input_text)
    (ROOT / "out" / f"{name}.out").write_text("\n".join(output_parts) + "\n")


for N in range(10, 500):
    alg = oracle(N)
    brute = brute_small(N)
    if alg != brute:
        print(f"Mismatch for N={N}: alg={alg}, brute={brute}")
        raise SystemExit(1)

assert oracle(302) == [(251, 51), (275, 27), (276, 26), (281, 21), (301, 1)]
assert oracle(11) == [(10, 1)]
assert len(oracle(1000000000)) == 13
assert oracle(10) == [(10, 0)]
assert oracle(12) == [(11, 1)]
assert len(oracle(100)) == 3
print("all assertions passed")
write_case("1_sample", [302, 11])
write_case("2_edges", [10, 11, 12, 13, 99, 100, 110, 1000, 9999, 1000000000, 100000000])
write_case("3_wide", [1000000000, 999999999, 500000000, 100000000, 10000000])
rg = random.Random(20261201)
Ns = [rg.randint(10, 1000000000) for _ in range(20)]
write_case("4_random", Ns)
write_case("5_io", [rg.randint(10, 1000000000) for _ in range(20)])