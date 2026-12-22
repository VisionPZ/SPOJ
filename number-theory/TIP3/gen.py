#!/usr/bin/env python3
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def is_prime(value):
    if value < 2:
        return False
    small = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for prime in small:
        if value == prime:
            return True
        if value % prime == 0:
            return False
    odd_part = value - 1
    shifts = 0
    while (odd_part & 1) == 0:
        odd_part >>= 1
        shifts += 1
    for witness in small:
        if witness >= value:
            break
        power = pow(witness, odd_part, value)
        if power == 1 or power == value - 1:
            continue
        passed = False
        for _ in range(shifts - 1):
            power = (power * power) % value
            if power == value - 1:
                passed = True
                break
        if not passed:
            return False
    return True


def build_small_primes(limit):
    marks = bytearray(b"\x01") * (limit + 1)
    marks[0] = 0
    marks[1] = 0
    for val in range(2, math.isqrt(limit) + 1):
        if marks[val]:
            marks[val * val :: val] = bytes(len(range(val * val, limit + 1, val)))
    return [val for val in range(5, limit + 1) if marks[val]]


SMALL_PRIMES = build_small_primes(2000)


def is_digit_permutation(first, second):
    return sorted(str(first)) == sorted(str(second))


def solve_small_sieve(limit_m):
    if limit_m <= 21:
        return "No solution."
    phi = list(range(limit_m))
    for val in range(2, limit_m):
        if phi[val] == val:
            for mult in range(val, limit_m, val):
                phi[mult] -= phi[mult] // val
    best_n = 0
    best_phi = 0
    for cand in range(2, limit_m):
        cur_phi = phi[cand]
        if (cand - cur_phi) % 9 == 0 and is_digit_permutation(cand, cur_phi):
            if best_n == 0 or cand * best_phi <= best_n * cur_phi:
                best_n = cand
                best_phi = cur_phi
    return "No solution." if best_n == 0 else str(best_n)


def solve_desc_p(limit_m):
    limit_minus_one = limit_m - 1
    root = math.isqrt(limit_minus_one)
    best_n = 0
    best_d = 1
    prime_low = root if (root & 1) == 1 else root - 1
    while prime_low >= 3:
        if best_n > 0 and (prime_low * prime_low - prime_low + limit_minus_one) * best_n > best_d * (prime_low * limit_minus_one):
            break
        if is_prime(prime_low):
            max_high = limit_minus_one // prime_low
            prime_high = max_high if (max_high & 1) == 1 else max_high - 1
            while prime_high >= prime_low:
                cand_n = prime_low * prime_high
                cand_d = prime_low + prime_high - 1
                if best_n > 0 and cand_d * best_n > best_d * cand_n:
                    break
                if cand_d % 9 == 0 and is_digit_permutation(cand_n, cand_n - cand_d) and is_prime(prime_high):
                    if (
                        best_n == 0
                        or cand_d * best_n < best_d * cand_n
                        or (cand_d * best_n == best_d * cand_n and cand_n > best_n)
                    ):
                        best_n = cand_n
                        best_d = cand_d
                prime_high -= 2
        prime_low -= 2
    return "No solution." if best_n == 0 else str(best_n)


def solve_huge_exact(limit_m):
    limit_minus_one = limit_m - 1
    root = math.isqrt(limit_minus_one)
    lo_u = root
    while lo_u % 9 != 5:
        lo_u -= 1
    hi_u = root + 1
    while hi_u % 9 != 5:
        hi_u += 1
    best_n = 0
    best_d = 1
    active = []
    while True:
        lo_ok = lo_u >= 5
        if lo_ok and (2 * lo_u - 1) * limit_minus_one <= (2 * hi_u - 1) * (lo_u * lo_u):
            cur_u = lo_u
            n_max = lo_u * lo_u
            lo_u -= 9
        else:
            cur_u = hi_u
            n_max = limit_minus_one
            hi_u += 9
        cur_d = 2 * cur_u - 1
        if best_n > 0 and cur_d * best_n > best_d * n_max:
            break
        cur_u2 = cur_u * cur_u
        start_t = 1 if cur_u2 <= limit_minus_one else math.isqrt(cur_u2 - limit_minus_one - 1) + 1
        while start_t % 3 != 0 or (start_t & 1) == (cur_u & 1):
            start_t += 1
        if cur_u > 5 and start_t <= cur_u - 5:
            active.append([cur_u, cur_d, cur_u2, start_t])
        if lo_u >= 5 and (2 * lo_u - 1) * limit_minus_one <= (2 * hi_u - 1) * (lo_u * lo_u):
            ceil_d = 2 * lo_u - 1
            ceil_n = lo_u * lo_u
        else:
            ceil_d = 2 * hi_u - 1
            ceil_n = limit_minus_one
        if best_n > 0 and best_d * ceil_n <= ceil_d * best_n:
            ceil_d = best_d
            ceil_n = best_n
        for entry in active:
            eu, ed, eu2, et = entry
            min_n = (ed * ceil_n + ceil_d - 1) // ceil_d
            if min_n > eu2:
                continue
            limit_t = min(eu - 5, math.isqrt(eu2 - min_n))
            if et > limit_t:
                continue
            length = (limit_t - et) // 6 + 1
            marks = bytearray(b"\x01") * length
            safe = eu - limit_t
            for prime in SMALL_PRIMES:
                if prime >= safe:
                    break
                inv6 = (prime + 1) // 6 if prime % 6 == 5 else (5 * prime + 1) // 6
                pos1 = ((eu - et) * inv6) % prime
                pos2 = ((-eu - et) * inv6) % prime
                if pos1 < length:
                    marks[pos1::prime] = bytes(len(range(pos1, length, prime)))
                if pos2 < length:
                    marks[pos2::prime] = bytes(len(range(pos2, length, prime)))
            idx = marks.find(1)
            while idx != -1:
                cur_t = et + idx * 6
                cand_n = eu2 - cur_t * cur_t
                if best_n > 0 and ed * best_n > best_d * cand_n:
                    break
                if is_digit_permutation(cand_n, cand_n - ed):
                    if is_prime(eu - cur_t) and is_prime(eu + cur_t):
                        if (
                            best_n == 0
                            or ed * best_n < best_d * cand_n
                            or (ed * best_n == best_d * cand_n and cand_n > best_n)
                        ):
                            best_n = cand_n
                            best_d = ed
                            if best_d * ceil_n <= ceil_d * best_n:
                                ceil_d = best_d
                                ceil_n = best_n
                idx = marks.find(1, idx + 1)
            entry[3] = et + length * 6
    return "No solution." if best_n == 0 else str(best_n)


def oracle(text):
    limit_m = int(text.strip())
    if limit_m <= 200000:
        return solve_small_sieve(limit_m) + "\n"
    if limit_m <= 10**14:
        return solve_desc_p(limit_m) + "\n"
    return solve_huge_exact(limit_m) + "\n"


def self_check():
    assert oracle("22\n") == "21\n"
    assert oracle("222\n") == "63\n"
    assert oracle("2222\n") == "291\n"
    assert oracle("21\n") == "No solution.\n"
    assert oracle("63\n") == "21\n"
    assert oracle("64\n") == "63\n"
    assert oracle("2818\n") == "2817\n"
    assert solve_huge_exact(10**12) == solve_desc_p(10**12)
    assert solve_huge_exact(10**14) == solve_desc_p(10**14)


def main():
    self_check()
    suite = Suite(
        "TIP3",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=28,
        max_output_bytes=28,
    )

    suite.sample("22\n")
    suite.add("01_sample", "sample2", "222\n")
    suite.add("01_sample", "sample3", "2222\n")

    for label, val in [
        ("m2", 2),
        ("m3", 3),
        ("m20", 20),
        ("m21", 21),
        ("m23", 23),
        ("m62", 62),
        ("m63", 63),
        ("m64", 64),
    ]:
        suite.add("02_tiny", label, f"{val}\n")

    for label, val in [
        ("rec_291", 291),
        ("rec_292", 292),
        ("rec_2817", 2817),
        ("rec_2818", 2818),
        ("rec_2991", 2991),
        ("rec_2992", 2992),
        ("rec_4435", 4435),
        ("rec_4436", 4436),
        ("rec_20617", 20617),
        ("rec_20618", 20618),
        ("sieve_edge_lo", 1000000),
        ("sieve_edge_hi", 1000001),
        ("radix_lo", 10**15 - 1),
        ("radix_eq", 10**15),
        ("radix_hi", 10**15 + 1),
        ("max_minus_2", 10**27 - 2),
    ]:
        suite.add("03_boundary", label, f"{val}\n")

    for label, val in [
        ("pow10_6", 10**6),
        ("pow10_10", 10**10),
        ("pow10_12", 10**12),
        ("pow10_14", 10**14),
        ("pow10_16", 10**16),
        ("pow10_18", 10**18),
        ("pow10_20", 10**20),
        ("pow10_22", 10**22),
        ("pow10_24", 10**24),
        ("pow10_26", 10**26),
        ("repdigit_1", int("1" * 27)),
        ("repdigit_7", int("7" * 27)),
        ("sq_18", (10**9) ** 2 + 1),
        ("sq_26", (10**13) ** 2 - 1),
    ]:
        if val != 10**6:
            suite.add("04_structured", label, f"{val}\n")

    for label, val in [
        ("hard_u9", 171495369713845602392622671),
        ("hard_u4", 968748790292771883749820887),
        ("hard_u3", 945192694295143522711905887),
        ("hard_max_t", 761233136785987984683823075),
        ("just_above_10p24_rec", 999999999983987215398422),
        ("equal_to_10p24_rec", 999999999983987215398421),
    ]:
        suite.add("05_adversarial", label, f"{val}\n")

    def make_random(rng, per_seed):
        draws = [rng.randint(2, 10**27 - 1) for _ in range(per_seed)]
        bucket = rng.randrange(4)
        if bucket == 0:
            val = rng.randint(200001, 10**12)
        elif bucket == 1:
            val = rng.randint(10**12, 10**18)
        elif bucket == 2:
            val = rng.randint(10**18, 10**25)
        else:
            val = draws[-1]
        return f"{val}\n"

    suite.random_cases(make_random, seeds=32, per_seed=200)

    def make_exhaustive():
        items = []
        for val in range(4, 20):
            items.append((f"v{val:02d}", f"{val}\n"))
        for val in range(24, 34):
            items.append((f"v{val:02d}", f"{val}\n"))
        return items

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "max27", f"{10**27 - 1}\n")
    suite.add("09_max_output", "out27", f"{10**27 - 3}\n")

    suite.add("10_format", "spaces", "   2222   \n", expected=oracle("2222\n"))
    suite.add("10_format", "crlf", "4436\r\n", expected=oracle("4436\n"), raw=True)
    suite.add("10_format", "blank_before", "\n\n2818\n", expected=oracle("2818\n"), raw=True)
    suite.add("10_format", "blank_after", "20618\n\n\n", expected=oracle("20618\n"), raw=True)

    suite.add("11_state", "tie_pair_a", "45421\n")
    suite.add("11_state", "tie_pair_b", "45422\n")
    suite.add("11_state", "tie_pair_c", "69271\n")
    suite.add("11_state", "tie_pair_d", "69272\n")

    for label, val in [
        ("p2_32", 1 << 32),
        ("p2_63_m1", (1 << 63) - 1),
        ("p2_63", 1 << 63),
        ("p2_64_m1", (1 << 64) - 1),
        ("p2_64", 1 << 64),
        ("p2_80", 1 << 80),
        ("p2_89", 1 << 89),
    ]:
        suite.add("12_numeric", label, f"{val}\n")

    for label, val in [
        ("long_a", 181746782544822318166435571),
        ("long_b", 541892303810070262476329637),
        ("long_c", 612918411683339446043053225),
        ("long_d", 263482855100572637973761561),
    ]:
        suite.add("13_long_run", label, f"{val}\n")

    suite.add("14_extreme", "near_10p27", f"{10**27 - 10}\n")

    suite.add("15_envelope", "no_newline", "2222", expected=oracle("2222\n"), raw=True)
    suite.add("15_envelope", "leading_zeros", "00000000002818\n", expected=oracle("2818\n"))
    suite.add("15_envelope", "tabs_crlf", "\t\t999999999999999999999999\t \r\n", expected=oracle("999999999999999999999999\n"), raw=True)
    suite.add("15_envelope", "zeros_large", "000999999999999999999999999\n", expected=oracle("999999999999999999999999\n"))

    suite.skip(
        "16_recursion",
        "TIP3 reads one integer M and runs only iterative sieves and loops without recursion or trees.",
    )
    suite.skip(
        "17_memory",
        "TIP3 allocates only fixed small prime tables, a 1000-entry histogram, and a 128 KB chunk sieve.",
    )
    suite.add("18_precision", "near_tie_27", f"{10**27 - 100}\n")
    suite.add("18_precision", "near_tie_26", f"{10**26 - 101}\n")
    suite.add("18_precision", "floor_trap_27", "440379570224021803375790637\n")
    suite.skip(
        "19_collision",
        "TIP3 uses flat indexed arrays only and contains no hash tables or keyed collision structures.",
    )
    suite.add("20_heuristic_trap", "non_semi_63", "65\n")
    suite.add("20_heuristic_trap", "non_semi_2817", "2819\n")
    suite.add("20_heuristic_trap", "above_sqrt_wins", "999999999999999999999999995\n")

    suite.write()


if __name__ == "__main__":
    main()
