#!/usr/bin/env python3
from fractions import Fraction
import heapq
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

SCALE_EXACT = 10 ** 12


def parse_input(text):
    tokens = text.split()
    if not tokens:
        return []
    pos = 0
    t = int(tokens[pos])
    pos += 1
    cases = []
    for _ in range(t):
        n = int(tokens[pos])
        s = int(tokens[pos + 1])
        pos += 2
        parties = []
        votes = []
        acm_idx = -1
        for i in range(n):
            name = tokens[pos]
            raw_vote = tokens[pos + 1]
            pos += 2
            val = int(raw_vote.replace(",", ""))
            assert 0 <= val <= 10 ** 9, f"vote out of range: {raw_vote}"
            if name == "ACM":
                assert acm_idx == -1, "duplicate ACM"
                acm_idx = i
            parties.append(name)
            votes.append(val)
        assert acm_idx != -1, "missing ACM"
        assert 2 <= n <= 10000 and 2 <= s <= 10000, f"bad n,s: {n},{s}"
        cases.append((n, s, acm_idx, votes))
    return cases


def oracle_heap_fraction(votes, acm_idx, seat_count, step):
    if votes[acm_idx] == 0 or max(votes) == 0:
        return 0
    heap = []
    for idx, v in enumerate(votes):
        heapq.heappush(heap, (-Fraction(v, 1), idx, 0))
    acm_seats = 0
    for _ in range(seat_count):
        neg_q, idx, taken = heapq.heappop(heap)
        taken += 1
        if idx == acm_idx:
            acm_seats += 1
        heapq.heappush(heap, (-Fraction(votes[idx], step * taken + 1), idx, taken))
    return acm_seats


def count_ge_scaled(votes, threshold, seat_count, step):
    total = 0
    for v in votes:
        if v == 0:
            continue
        max_d = (v * SCALE_EXACT) // threshold
        if max_d >= 1:
            total += (max_d - 1) // step + 1
            if total >= seat_count:
                return True
    return False


def oracle_int_exact(votes, acm_idx, seat_count, step):
    max_v = max(votes)
    if max_v == 0 or votes[acm_idx] == 0:
        return 0
    sum_v = sum(votes)
    n = len(votes)
    lo = max(1, (sum_v * SCALE_EXACT) // (step * seat_count + n) - 2)
    hi = max_v * SCALE_EXACT
    if step * seat_count > n:
        cand_hi = (sum_v * SCALE_EXACT) // (step * seat_count - n) + 2
        if cand_hi < hi:
            hi = cand_hi
    if lo > hi:
        lo = 1
    while lo > 1 and not count_ge_scaled(votes, lo, seat_count, step):
        lo = max(1, lo // 2)
    while hi < max_v * SCALE_EXACT and count_ge_scaled(votes, hi + 1, seat_count, step):
        hi = min(max_v * SCALE_EXACT, hi * 2)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if count_ge_scaled(votes, mid, seat_count, step):
            lo = mid
        else:
            hi = mid - 1
    strict_total = 0
    acm_strict = 0
    acm_tied = False
    tied_before = 0
    for idx, v in enumerate(votes):
        if v == 0:
            continue
        scaled = v * SCALE_EXACT
        md_all = scaled // lo
        all_s = (md_all - 1) // step + 1 if md_all >= 1 else 0
        md_str = scaled // (lo + 1)
        str_s = (md_str - 1) // step + 1 if md_str >= 1 else 0
        strict_total += str_s
        if idx == acm_idx:
            acm_strict = str_s
            acm_tied = all_s > str_s
        elif idx < acm_idx and all_s > str_s:
            tied_before += 1
    remaining = seat_count - strict_total
    if acm_tied and tied_before < remaining:
        return acm_strict + 1
    return acm_strict


def oracle(text):
    cases = parse_input(text)
    lines = []
    for k, (n, s, acm_idx, votes) in enumerate(cases, 1):
        d = oracle_int_exact(votes, acm_idx, s, 1)
        sl = oracle_int_exact(votes, acm_idx, s, 2)
        if n <= 30 and s <= 30:
            assert d == oracle_heap_fraction(votes, acm_idx, s, 1)
            assert sl == oracle_heap_fraction(votes, acm_idx, s, 2)
        if d > sl:
            ans = "D"
        elif sl > d:
            ans = "S"
        else:
            ans = "No difference"
        lines.append(f"Case {k}: {ans}")
    return "\n".join(lines) + ("\n" if lines else "")


def alpha_name(idx, width=0):
    chars = []
    x = idx + 1
    while x > 0:
        x -= 1
        chars.append(chr(ord("a") + (x % 26)))
        x //= 26
    name = "".join(reversed(chars))
    if width > len(name):
        name = ("P" * (width - len(name))) + name
    if name == "ACM":
        name = "acm"
    return name


def fmt_vote(v, mode=0):
    s = str(v)
    if mode == 0 or len(s) <= 1:
        return s
    if mode == 1:
        return f"{v:,}"
    if mode == 2:
        mid = len(s) // 2
        return s[:mid] + "," + s[mid:]
    if mode == 3:
        return ",".join(s)
    return s


def build_case(n, s, votes, acm_idx, name_width=0, vote_mode=0, sep=" ",
               custom_names=None, line_end="\n"):
    lines = [f"{n}{sep}{s}"]
    for i in range(n):
        if i == acm_idx:
            name = "ACM"
        elif custom_names is not None and i < len(custom_names):
            name = custom_names[i]
        else:
            name = alpha_name(i, name_width)
        vm = vote_mode(i) if callable(vote_mode) else vote_mode
        lines.append(f"{name}{sep}{fmt_vote(votes[i], vm)}")
    return line_end.join(lines)


def pack_cases(case_strs, line_end="\n"):
    return str(len(case_strs)) + line_end + line_end.join(case_strs) + line_end


def make_random_block(rng, count):
    items = []
    for c in range(count):
        kind = rng.randint(0, 5)
        if kind == 0:
            n = rng.randint(2, 12)
            s = rng.randint(2, 15)
        elif kind == 1:
            n = rng.randint(2, 40)
            s = rng.randint(2, 40)
        elif kind == 2:
            n = rng.randint(10, 120)
            s = rng.randint(10, 120)
        elif kind == 3:
            n = rng.randint(2, 25)
            s = rng.randint(200, 1000)
        elif kind == 4:
            n = rng.randint(100, 400)
            s = rng.randint(2, 200)
        else:
            n = rng.randint(2, 20)
            s = rng.randint(2, 20)
        dist = rng.randint(0, 5)
        if dist == 0:
            votes = [rng.randint(0, 1000) for _ in range(n)]
        elif dist == 1:
            votes = [rng.randint(0, 10 ** 9) for _ in range(n)]
        elif dist == 2:
            base = rng.randint(1, 50)
            votes = [base * rng.randint(0, 10) for _ in range(n)]
        elif dist == 3:
            votes = [0 if rng.random() < 0.4 else rng.randint(1, 10 ** 6) for _ in range(n)]
        elif dist == 4:
            v = rng.randint(1, 10 ** 9)
            votes = [v + rng.randint(-5, 5) for _ in range(n)]
            votes = [max(0, min(10 ** 9, x)) for x in votes]
        else:
            votes = [int(10 ** rng.uniform(0, 9)) for _ in range(n)]
        acm_idx = rng.randint(0, n - 1)
        vm = rng.randint(0, 2)
        items.append(build_case(n, s, votes, acm_idx, vote_mode=vm))
    return pack_cases(items)


def main():
    sample_text = (
        "1\n"
        "6 10\n"
        "Yellow 47000\n"
        "White 16000\n"
        "Red 15900\n"
        "ACM 12000\n"
        "Blue 6000\n"
        "Pink 3100\n"
    )
    assert oracle(sample_text) == "Case 1: No difference\n"
    assert oracle(pack_cases([build_case(2, 2, [100, 50], 0)])) == "Case 1: D\n"
    assert oracle(pack_cases([build_case(2, 2, [100, 50], 1)])) == "Case 1: S\n"
    assert oracle(pack_cases([build_case(2, 2, [50, 100], 0)])) == "Case 1: No difference\n"
    assert oracle(pack_cases([build_case(2, 2, [0, 0], 1)])) == "Case 1: No difference\n"

    suite = Suite("EGYPAR", oracle, ROOT, level=2,
                  max_input_bytes=350000, max_output_bytes=4096)
    suite.sample(sample_text)

    suite.add("02_tiny", "equal_2_2", pack_cases([
        build_case(2, 2, [100, 100], 0),
        build_case(2, 2, [100, 100], 1),
        build_case(2, 2, [100, 50], 0),
        build_case(2, 2, [100, 50], 1),
        build_case(2, 2, [50, 100], 0),
        build_case(2, 2, [50, 100], 1),
    ]))
    suite.add("02_tiny", "zeros", pack_cases([
        build_case(2, 2, [0, 0], 0),
        build_case(2, 2, [0, 0], 1),
        build_case(2, 2, [0, 1], 0),
        build_case(2, 2, [0, 1], 1),
        build_case(2, 2, [1, 0], 0),
        build_case(2, 2, [1, 0], 1),
        build_case(3, 5, [0, 0, 0], 2),
    ]))
    suite.add("02_tiny", "commas_tiny", pack_cases([
        "2 2\nA 12,7\nACM 1,2,7",
        "2 3\nACM 1,0\nB 0,5",
        "2 4\nACM 0,0\nB 0,0",
        "3 5\nP 1,2,0\nACM 6,0\nQ 5,9",
    ]))

    suite.add("03_boundary", "n2_s10000", pack_cases([
        build_case(2, 10000, [10 ** 9, 1], 0),
        build_case(2, 10000, [10 ** 9, 1], 1),
        build_case(2, 10000, [10 ** 9, 10 ** 9], 0),
        build_case(2, 10000, [10 ** 9, 0], 1),
        build_case(2, 10000, [10 ** 9, 0], 0),
        build_case(2, 10000, [1, 0], 0),
        build_case(2, 10000, [10 ** 9, 999999999], 0),
        build_case(2, 10000, [10 ** 9, 999999999], 1),
    ]))
    suite.add("03_boundary", "n10000_s2", pack_cases([
        build_case(10000, 2, [10 ** 9] * 10000, 0),
        build_case(10000, 2, [10 ** 9] * 10000, 1),
        build_case(10000, 2, [10 ** 9] * 10000, 2),
        build_case(10000, 2, [10 ** 9] * 10000, 9999),
    ]))
    suite.add("03_boundary", "small_votes_large_s", pack_cases([
        build_case(3, 10000, [1, 1, 1], 0),
        build_case(3, 10000, [1, 1, 1], 2),
        build_case(4, 9999, [2, 1, 1, 0], 0),
        build_case(4, 9999, [1, 2, 3, 4], 3),
        build_case(2, 9999, [10 ** 9, 500000000], 0),
    ]))

    suite.add("04_structured", "sorted_asc_desc", pack_cases([
        build_case(500, 1000, list(range(1, 501)), 0),
        build_case(500, 1000, list(range(1, 501)), 499),
        build_case(500, 1000, list(range(500, 0, -1)), 0),
        build_case(500, 1000, list(range(500, 0, -1)), 250),
    ]))
    suite.add("04_structured", "alternating_equal", pack_cases([
        build_case(400, 600, [1000 if i % 2 == 0 else 500 for i in range(400)], 0),
        build_case(400, 600, [1000 if i % 2 == 0 else 500 for i in range(400)], 1),
        build_case(400, 400, [777777] * 400, 199),
        build_case(400, 400, [777777] * 400, 200),
    ]))
    suite.add("04_structured", "powers_and_dups", pack_cases([
        build_case(30, 500, [1 << i for i in range(30)], 20),
        build_case(30, 500, [1 << (29 - i) for i in range(30)], 2),
        build_case(100, 300, [(i // 10) * 100000 for i in range(100)], 55),
    ]))

    suite.add("05_adversarial", "all_equal_10000", pack_cases([
        build_case(10000, 5000, [10 ** 9] * 10000, 4999),
        build_case(10000, 5000, [10 ** 9] * 10000, 5000),
        build_case(10000, 9999, [10 ** 9] * 10000, 9998),
        build_case(10000, 9999, [10 ** 9] * 10000, 9999),
    ]))
    suite.add("05_adversarial", "one_giant_many_tiny", pack_cases([
        build_case(10000, 10000, [10 ** 9] + [1] * 9999, 0),
        build_case(10000, 10000, [10 ** 9] + [1] * 9999, 1),
        build_case(10000, 10000, [1] * 9999 + [10 ** 9], 9999),
        build_case(10000, 10000, [10 ** 9] + [0] * 9999, 0),
        build_case(10000, 10000, [0] * 9999 + [10 ** 9], 9999),
    ]))

    suite.random_cases(make_random_block, seeds=36, per_seed=6)

    ex2 = []
    for s in range(2, 6):
        for v0 in range(6):
            for v1 in range(6):
                ex2.append(build_case(2, s, [v0, v1], 0))
                ex2.append(build_case(2, s, [v0, v1], 1))
    suite.add("07_exhaustive", "n2_all_small", pack_cases(ex2))

    ex3 = []
    for s in (2, 3, 4):
        for v0 in range(4):
            for v1 in range(4):
                for v2 in range(4):
                    ex3.append(build_case(3, s, [v0, v1, v2], 1))
    suite.add("07_exhaustive", "n3_all_small", pack_cases(ex3))

    rng_max = random.Random(20269991)
    max_votes = [10 ** 9 - rng_max.randint(0, 50000) for _ in range(10000)]
    suite.add("08_max_input", "n10000_s10000_commas", pack_cases([
        build_case(10000, 10000, max_votes, 4321, name_width=20, vote_mode=1),
    ]))
    max_votes_2 = [rng_max.randint(10 ** 8, 10 ** 9) for _ in range(10000)]
    suite.add("08_max_input", "n10000_s9999_varied", pack_cases([
        build_case(10000, 9999, max_votes_2, 8765, name_width=20, vote_mode=1),
    ]))

    out_cases = []
    for k in range(240):
        n = 2 + (k % 5)
        s = 2 + ((k * 3) % 12)
        votes = [(k * 17 + i * 31) % 200 for i in range(n)]
        out_cases.append(build_case(n, s, votes, k % n, vote_mode=(k % 3)))
    suite.add("09_max_output", "many_cases_240", pack_cases(out_cases))

    suite.add("10_format", "blanks_spaces_commas", (
        "\n  4  \n\n"
        "  2    3  \n"
        "  Alpha   1,2,3,4,5  \n\n"
        "  ACM   00,12,34,5  \n\n"
        "3\t4\n"
        "A\t\t1,000000000\n"
        "ACM\t\t50,0000,000\n"
        "B\t\t000,000\n\n"
        "2 2\n"
        "ACM 12,7\n"
        "Z 6,3\n"
        "2 2\n"
        "X 1,,2,,3\n"
        "ACM 123\n"
    ))

    state_cases = []
    for k in range(40):
        if k % 5 == 0:
            state_cases.append(build_case(2, 2, [0, 0], k % 2))
        elif k % 5 == 1:
            state_cases.append(build_case(100, 200, [10 ** 9] * 100, k % 100))
        elif k % 5 == 2:
            state_cases.append(build_case(5, 3, [1, 10 ** 9, 0, 500000000, 1], k % 5))
        elif k % 5 == 3:
            state_cases.append(build_case(3, 5000, [999999999, 500000000, 1], k % 3))
        else:
            state_cases.append(build_case(10, 10, [100 - i * 10 for i in range(10)], 9 - (k % 10)))
    suite.add("11_state", "mixed_40_cases", pack_cases(state_cases))

    suite.add("12_numeric", "int32_overflow_guards", pack_cases([
        build_case(2, 10000, [10 ** 9, 999999999], 0, vote_mode=1),
        build_case(2, 10000, [10 ** 9, 999999999], 1, vote_mode=1),
        build_case(3, 10000, [999999999, 999999998, 999999997], 2, vote_mode=1),
        build_case(4, 10000, [10 ** 9, 500000000, 333333333, 250000000], 1, vote_mode=1),
        build_case(2, 10000, [1000000000, 1000000000], 1, vote_mode=3),
    ]))

    rng_long = random.Random(20265555)
    long_cases = [
        build_case(10000, 10000, [rng_long.randint(1, 10 ** 9) for _ in range(10000)], 5000, vote_mode=1),
        build_case(10000, 10000, [10 ** 9 - (i % 7) for i in range(10000)], 9999, vote_mode=1),
        build_case(10000, 10000, [500000000 + (i * 13) % 1000 for i in range(10000)], 0, vote_mode=1),
    ]
    suite.add("13_long_run", "three_max_cases", pack_cases(long_cases))

    ext_votes = [10 ** 9 - (i % 1000) for i in range(10000)]
    suite.add("14_extreme", "all_max_last_acm", pack_cases([
        build_case(10000, 10000, ext_votes, 9999, name_width=20, vote_mode=1),
    ]))
    suite.add("14_extreme", "all_max_first_acm", pack_cases([
        build_case(10000, 10000, ext_votes, 0, name_width=20, vote_mode=1),
    ]))

    env_text = (
        "0003\r\n"
        "002\t003  \r\n"
        "FirstParty\t0001,234,567   \r\n"
        "ACM\t0000,617,283\r\n"
        "\r\n"
        "0004 0005\r\n"
        "alpha 0000\r\n"
        "beta 0,0,1,0\r\n"
        "ACM 00,2,0\r\n"
        "gamma 0010\r\n"
        "2 2\r\n"
        "ACM 00010\r\n"
        "other 00005"
    )
    suite.add("15_envelope", "crlf_tabs_leading_zeros_no_eof_nl", env_text, raw=True,
              expected=oracle(env_text))

    suite.skip(
        "16_recursion",
        "Seat allocation uses iterative quotients and threshold search with no recursive graph or tree structure.",
    )

    mem_votes = [999999999 - i for i in range(10000)]
    suite.add("17_memory", "max_alloc_20char", pack_cases([
        build_case(10000, 10000, mem_votes, 5555, name_width=20, vote_mode=1),
    ]))

    prec_cases = [
        build_case(2, 10000, [50000 * 19999, 50000 * 19997], 0),
        build_case(2, 10000, [50000 * 19999, 50000 * 19997], 1),
        build_case(2, 10000, [999999999, 999899999], 0),
        build_case(2, 10000, [999999999, 999899999], 1),
        build_case(2, 10000, [999950000, 999850000], 0),
        build_case(2, 10000, [999950000, 999850000], 1),
        build_case(3, 10000, [10000 * 99999, 9999 * 100000, 9998 * 100001], 0),
        build_case(3, 10000, [10000 * 99999, 9999 * 100000, 9998 * 100001], 1),
        build_case(3, 10000, [10000 * 99999, 9999 * 100000, 9998 * 100001], 2),
        build_case(2, 9999, [49999 * 19997, 49999 * 19995], 1),
        build_case(2, 9999, [50000 * 19999, 50000 * 19999 - 1], 1),
        build_case(2, 9999, [50000 * 19999, 50000 * 19999 - 1], 0),
    ]
    suite.add("18_precision", "exact_rational_near_ties", pack_cases(prec_cases))

    decoy_names = [
        "acm", "Acm", "ACm", "AcM", "aCM", "aCm", "acM",
        "AC", "CM", "ACMM", "AACM", "XACMX", "ACMA", "AACMA", "ACMZ",
    ]
    col_cases = []
    for pos in (0, 5, 14):
        names = list(decoy_names)
        votes = [1000 + i * 73 for i in range(len(names))]
        col_cases.append(build_case(len(names), 40, votes, pos, custom_names=names))
    suite.add("19_collision", "near_acm_names", pack_cases(col_cases))

    trap_cases = [
        build_case(4, 5, [70, 60, 50, 30], 0),
        build_case(4, 5, [70, 60, 50, 30], 1),
        build_case(4, 5, [70, 60, 50, 30], 2),
        build_case(4, 5, [70, 60, 50, 30], 3),
        build_case(4, 5, [30, 50, 60, 70], 0),
        build_case(4, 5, [30, 50, 60, 70], 2),
        build_case(3, 4, [100, 35, 34], 0),
        build_case(3, 4, [100, 35, 34], 1),
        build_case(3, 4, [100, 35, 34], 2),
        build_case(2, 3, [127, 63], 0, vote_mode=2),
        build_case(2, 3, [127, 63], 1, vote_mode=2),
    ]
    suite.add("20_heuristic_trap", "dhondt_vs_sainte_and_ties", pack_cases(trap_cases))

    report = suite.write()
    print(f"generated {report['case_count']} cases, "
          f"max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    main()
