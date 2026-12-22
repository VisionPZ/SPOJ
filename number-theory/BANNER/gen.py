import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def brute_oracle(width, height, min_len, max_len, mod_base):
    if mod_base == 1:
        return 0
    total = 0
    if min_len == 1:
        total += width * (height + 1) + (width + 1) * height
    low_sq = min_len * min_len
    high_sq = max_len * max_len
    max_dx = min(width, max_len)
    max_dy = min(height, max_len)
    gcd_fn = math.gcd
    for dx in range(1, max_dx + 1):
        dx_sq = dx * dx
        for dy in range(1, max_dy + 1):
            dist_sq = dx_sq + dy * dy
            if low_sq <= dist_sq <= high_sq and gcd_fn(dx, dy) == 1:
                total += 2 * (width + 1 - dx) * (height + 1 - dy)
    return total % mod_base


_SPF_CACHE = []


def ensure_spf(limit):
    global _SPF_CACHE
    if len(_SPF_CACHE) > limit:
        return _SPF_CACHE
    spf = list(range(limit + 1))
    sqrt_limit = math.isqrt(limit)
    for num in range(2, sqrt_limit + 1):
        if spf[num] == num:
            for mult in range(num * num, limit + 1, num):
                if spf[mult] == mult:
                    spf[mult] = num
    _SPF_CACHE = spf
    return spf


def divisor_oracle(width, height, min_len, max_len, mod_base):
    if mod_base == 1:
        return 0
    if width > height:
        width, height = height, width
    total = 0
    if min_len == 1:
        total += width * (height + 1) + (width + 1) * height
    max_dx = min(width, max_len)
    if max_dx == 0:
        return total % mod_base
    spf = ensure_spf(max_dx)
    low_sq = min_len * min_len
    high_sq = max_len * max_len
    height_plus = height + 1
    double_height_plus = 2 * height_plus
    y_hi = min(height, max_len)
    y_lo = min(height + 1, min_len)
    while y_lo > 1 and 1 + (y_lo - 1) * (y_lo - 1) >= low_sq:
        y_lo -= 1
    diag_total = 0
    for dx in range(1, max_dx + 1):
        dx_sq = dx * dx
        while y_hi > 0 and dx_sq + y_hi * y_hi > high_sq:
            y_hi -= 1
        if y_hi == 0:
            break
        while y_lo > 1 and dx_sq + (y_lo - 1) * (y_lo - 1) >= low_sq:
            y_lo -= 1
        if dx_sq + y_lo * y_lo < low_sq:
            continue
        if y_lo > y_hi:
            continue
        lo_bound = y_lo - 1
        temp = dx
        distinct = []
        while temp > 1:
            prime = spf[temp]
            distinct.append(prime)
            while temp % prime == 0:
                temp //= prime
        divs = [(1, 1)]
        for prime in distinct:
            current_len = len(divs)
            for idx in range(current_len):
                prev_d, prev_s = divs[idx]
                next_d = prev_d * prime
                if next_d <= y_hi:
                    divs.append((next_d, -prev_s))
        row_sum = 0
        for divisor, sign in divs:
            cnt_hi = y_hi // divisor
            cnt_lo = lo_bound // divisor
            diff_cnt = cnt_hi - cnt_lo
            if diff_cnt:
                row_sum += sign * diff_cnt * (
                    double_height_plus - divisor * (cnt_hi + cnt_lo + 1)
                )
        diag_total = (diag_total + (width + 1 - dx) * row_sum) % mod_base
    return (total + diag_total) % mod_base


def parse_case(text):
    values = [int(token) for token in re.findall(r"\d+", text)]
    assert len(values) == 5, f"expected 5 integers, got {len(values)}"
    return values


def oracle(text):
    width, height, min_len, max_len, mod_base = parse_case(text)
    if width * height <= 20000:
        return str(brute_oracle(width, height, min_len, max_len, mod_base)) + "\n"
    return str(divisor_oracle(width, height, min_len, max_len, mod_base)) + "\n"


def run_self_checks():
    assert brute_oracle(2, 2, 1, 3, 100) == 28
    assert divisor_oracle(2, 2, 1, 3, 100) == 28
    assert brute_oracle(1, 1, 1, 1, 1000) == 4
    assert divisor_oracle(1, 1, 1, 1, 1000) == 4
    assert brute_oracle(1, 1, 2, 2, 1000) == 0
    assert divisor_oracle(1, 1, 2, 2, 1000) == 0
    assert divisor_oracle(3, 4, 5, 5, 1000) == 2
    assert brute_oracle(3, 4, 5, 5, 1000) == 2
    for w, h, lo, hi, mod in [
        (5, 7, 1, 10, 997),
        (10, 12, 3, 9, 1000),
        (15, 15, 5, 13, 100000),
        (20, 13, 2, 25, 1000000000),
        (8, 25, 1, 1, 50),
        (12, 12, 17, 17, 100),
        (12, 12, 16, 17, 100),
    ]:
        expected = brute_oracle(w, h, lo, hi, mod)
        got = divisor_oracle(w, h, lo, hi, mod)
        assert expected == got, f"mismatch {(w, h, lo, hi, mod)}: {expected} != {got}"


def format_case(width, height, min_len, max_len, mod_base):
    return f"{width} {height} {min_len} {max_len} {mod_base}"


def build_trace():
    lines = ["M=2 N=2 L=1 H=3 B=100"]
    lines.append("axis-aligned (L=1): 2*(2+1) + (2+1)*2 = 12")
    for dx in (1, 2):
        for dy in (1, 2):
            dist_sq = dx * dx + dy * dy
            g = math.gcd(dx, dy)
            ways = 2 * (3 - dx) * (3 - dy) if g == 1 and 1 <= dist_sq <= 9 else 0
            lines.append(f"dx={dx} dy={dy} dist2={dist_sq} gcd={g} ways={ways}")
    lines.append("total = 12 + 8 + 4 + 4 = 28 (mod 100) = 28")
    return "\n".join(lines)


def main():
    run_self_checks()
    suite = Suite(
        "BANNER",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=39,
        max_output_bytes=10,
    )

    suite.sample("2 2 1 3 100")

    suite.add("02_tiny", "unit_len1", format_case(1, 1, 1, 1, 1000))
    suite.add("02_tiny", "unit_len2", format_case(1, 1, 2, 2, 1000))
    suite.add("02_tiny", "unit_diag", format_case(1, 1, 1, 2, 1000))
    suite.add("02_tiny", "strip_1x5", format_case(1, 5, 1, 6, 1000))
    suite.add("02_tiny", "strip_5x1", format_case(5, 1, 2, 5, 1000))
    suite.add("02_tiny", "mod_one", format_case(10, 10, 1, 15, 1))

    suite.add("03_boundary", "pyth_345", format_case(3, 4, 5, 5, 1000))
    suite.add("03_boundary", "pyth_51213", format_case(5, 12, 13, 13, 1000000000))
    suite.add("03_boundary", "len_eq_max_diag", format_case(10, 10, 14, 15, 1000000000))
    suite.add("03_boundary", "len_just_above", format_case(10, 10, 15, 150000, 1000000000))
    suite.add("03_boundary", "thin_max_h", format_case(1, 100000, 1, 150000, 1000000000))
    suite.add("03_boundary", "thin_max_w", format_case(100000, 1, 1, 150000, 1000000000))
    suite.add("03_boundary", "thin_no_diag", format_case(1, 100000, 100000, 150000, 1000000000))
    suite.add("03_boundary", "only_axis", format_case(100000, 100000, 1, 1, 1000000000))
    suite.add("03_boundary", "exact_l2_diag", format_case(100, 100, 2, 2, 1000000000))

    suite.add("04_structured", "square_full", format_case(50, 50, 1, 100, 1000000000))
    suite.add("04_structured", "tall_rect", format_case(17, 97, 5, 40, 1000000000))
    suite.add("04_structured", "wide_rect", format_case(97, 17, 5, 40, 1000000000))
    suite.add("04_structured", "prime_dims", format_case(997, 991, 100, 1200, 999999937))
    suite.add("04_structured", "narrow_ring", format_case(100000, 100000, 50000, 50001, 1000000000))

    suite.add("05_adversarial", "quarter_circle_max", format_case(100000, 100000, 1, 100000, 1000000000))
    suite.add("05_adversarial", "annulus_diag_max", format_case(100000, 100000, 141421, 141422, 1000000000))
    suite.add("05_adversarial", "annulus_mid_max", format_case(100000, 100000, 70710, 100000, 999999999))
    suite.add("05_adversarial", "asymmetric_max", format_case(99991, 100000, 1, 120000, 1000000000))

    def make_random(rng, _per_seed):
        bucket = rng.random()
        if bucket < 0.35:
            width = rng.randint(1, 60)
            height = rng.randint(1, 60)
            max_possible = min(150000, math.isqrt(width * width + height * height) + 2)
            low = rng.randint(1, max_possible)
            high = rng.randint(low, min(150000, max_possible + 5))
            mod = rng.choice([1, 2, 7, 100, 997, 1000000000, rng.randint(2, 1000000000)])
        elif bucket < 0.65:
            width = rng.randint(61, 1500)
            height = rng.randint(61, 1500)
            low = rng.randint(1, 2200)
            high = rng.randint(low, min(150000, low + rng.randint(0, 2000)))
            mod = rng.randint(1, 1000000000)
        else:
            width = rng.randint(2000, 100000)
            height = rng.randint(2000, 100000)
            low = rng.randint(1, 150000)
            high = rng.randint(low, 150000)
            mod = rng.randint(1, 1000000000)
        return format_case(width, height, low, high, mod)

    suite.random_cases(make_random, seeds=36, per_seed=1)

    def make_exhaustive():
        items = []
        for width in (1, 2, 3):
            for height in (1, 2, 3):
                if width > height:
                    continue
                for low in (1, 2, 3):
                    for high in (low, low + 1):
                        if high > 5:
                            continue
                        items.append((
                            f"w{width}h{height}l{low}r{high}",
                            format_case(width, height, low, high, 100000),
                        ))
        return items

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "all_max", format_case(100000, 100000, 150000, 150000, 1000000000))
    suite.add("08_max_input", "all_max_full_range", format_case(100000, 100000, 100000, 150000, 1000000000))

    suite.add("09_max_output", "nine_digit_ans", format_case(100000, 100000, 1, 150000, 999999937))
    suite.add("09_max_output", "nine_digit_alt", format_case(99999, 100000, 1, 141422, 999999999))

    suite.add("10_format", "extra_spaces", "   2   2   1   3   100   ")
    suite.add("10_format", "blank_prefix", "\n\n2 2 1 3 100\n\n")
    suite.add("10_format", "crlf_line", "5 12 13 13 1000000000\r\n", raw=True)

    suite.add("11_state", "repeat_like_max", format_case(100000, 100000, 1, 150000, 1000000000))
    suite.add("11_state", "repeat_sample_mod", format_case(2, 2, 1, 3, 999999999))

    suite.add("12_numeric", "mod_max_full", format_case(100000, 100000, 1, 149999, 1000000000))
    suite.add("12_numeric", "mod_prime_max", format_case(100000, 100000, 1, 150000, 1000000000 - 3))
    suite.add("12_numeric", "mod_one_max", format_case(100000, 100000, 1, 150000, 1))
    suite.add("12_numeric", "mod_two_max", format_case(100000, 100000, 1, 150000, 2))
    suite.add("12_numeric", "no_overflow_axis", format_case(100000, 100000, 1, 2, 999999999))

    suite.add("13_long_run", "full_annulus_1", format_case(100000, 100000, 99999, 141421, 999999937))
    suite.add("13_long_run", "full_annulus_2", format_case(100000, 100000, 100000, 141422, 1000000000))

    suite.add("14_extreme", "max_everything", format_case(100000, 100000, 12345, 150000, 999999999))
    suite.add("14_extreme", "max_tight_l", format_case(100000, 100000, 2, 150000, 1000000000))

    suite.add("15_envelope", "no_newline_eof", "10 10 1 15 1000000000", raw=True)
    suite.add("15_envelope", "leading_zeros", "0002 0002 0001 0003 00000100\n", raw=True)
    suite.add("15_envelope", "tabs_crlf", "\t00003\t\t00004\t00005\t00005\t00001000\r\n", raw=True)

    suite.skip(
        "16_recursion",
        "BANNER uses iterative loops over integers with zero trees, graphs, or recursive structures.",
    )
    suite.add("17_memory", "max_sieve_alloc", format_case(100000, 99999, 1, 141421, 1000000000))
    suite.add("18_precision", "sqrt_exact_pyth", format_case(100000, 100000, 141420, 141423, 1000000000))
    suite.add("18_precision", "sqrt_triple_169", format_case(120, 120, 169, 169, 1000000000))
    suite.add("18_precision", "sqrt_triple_off1", format_case(120, 120, 168, 170, 1000000000))
    suite.add("18_precision", "sqrt_diag_floor", format_case(100000, 100000, 141422, 141422, 1000000000))
    suite.skip(
        "19_collision",
        "BANNER reads five scalar integers and uses flat indexed arrays with no hash container or keys.",
    )
    suite.skip(
        "20_heuristic_trap",
        "BANNER asks for an exact modulo count with no optimization, greedy choice, or approximation.",
    )

    if "--trace" in sys.argv:
        print(build_trace())
        return
    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    main()
