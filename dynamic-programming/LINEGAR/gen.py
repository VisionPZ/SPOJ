#!/usr/bin/env python3
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_N = 1000000
MAX_M = 10000000
MIN_M = 7
MAX_INPUT_BYTES = len(str(MAX_N)) + 1 + len(str(MAX_M)) + 1 + MAX_N + 1
MAX_OUTPUT_BYTES = len(str(MAX_M - 1)) + 1


def parse_input(text):
    tokens = text.split()
    plant_count = int(tokens[0])
    modulus = int(tokens[1])
    garden = "".join(tokens[2:])
    assert len(garden) == plant_count
    return plant_count, modulus, garden


def oracle_dp(plant_count, modulus, garden):
    state_w1 = [0] * plant_count
    state_w2_mid = [0] * plant_count
    state_w2_edge = [0] * plant_count
    cur_w1 = 1
    cur_w2_mid = 1
    cur_w2_edge = 1
    state_w1[0] = cur_w1
    state_w2_mid[0] = cur_w2_mid
    state_w2_edge[0] = cur_w2_edge
    for rem in range(1, plant_count):
        next_w1 = cur_w1 + cur_w2_edge
        if next_w1 >= modulus:
            next_w1 -= modulus
        next_w2_mid = cur_w2_edge + cur_w2_edge
        if next_w2_mid >= modulus:
            next_w2_mid -= modulus
        next_w2_edge = cur_w2_mid
        cur_w1 = next_w1
        cur_w2_mid = next_w2_mid
        cur_w2_edge = next_w2_edge
        state_w1[rem] = cur_w1
        state_w2_mid[rem] = cur_w2_mid
        state_w2_edge[rem] = cur_w2_edge
    low = 0
    high = 0
    balance = 0
    rank = 1
    last_index = plant_count - 1
    for index, ch in enumerate(garden):
        if ch == "P":
            new_balance = balance + 1
            new_high = new_balance if new_balance > high else high
            span = new_high - low
            if span <= 2:
                rem = last_index - index
                if span == 1:
                    rank += state_w1[rem]
                elif new_balance - low == 1:
                    rank += state_w2_mid[rem]
                else:
                    rank += state_w2_edge[rem]
                if rank >= modulus:
                    rank -= modulus
            balance -= 1
            if balance < low:
                low = balance
        else:
            balance += 1
            if balance > high:
                high = balance
    return f"{rank}\n"


def oracle(text):
    plant_count, modulus, garden = parse_input(text)
    return oracle_dp(plant_count, modulus, garden)


def brute_force_all(length):
    valid = []
    for mask in range(1 << length):
        chars = []
        low = 0
        high = 0
        bal = 0
        ok = True
        for bit in range(length - 1, -1, -1):
            if (mask >> bit) & 1:
                chars.append("P")
                bal -= 1
            else:
                chars.append("L")
                bal += 1
            if bal < low:
                low = bal
            if bal > high:
                high = bal
            if high - low > 2:
                ok = False
                break
        if ok:
            valid.append("".join(chars))
    valid.sort()
    return valid


def random_garden(rng, length):
    chars = []
    low = 0
    high = 0
    bal = 0
    for _ in range(length):
        can_l = (max(high, bal + 1) - low) <= 2
        can_p = (high - min(low, bal - 1)) <= 2
        if can_l and can_p:
            pick = "L" if rng.getrandbits(1) == 0 else "P"
        elif can_l:
            pick = "L"
        else:
            pick = "P"
        chars.append(pick)
        if pick == "L":
            bal += 1
            if bal > high:
                high = bal
        else:
            bal -= 1
            if bal < low:
                low = bal
    return "".join(chars)


def greedy_first(length):
    chars = []
    low = 0
    high = 0
    bal = 0
    for _ in range(length):
        if max(high, bal + 1) - low <= 2:
            chars.append("L")
            bal += 1
            if bal > high:
                high = bal
        else:
            chars.append("P")
            bal -= 1
            if bal < low:
                low = bal
    return "".join(chars)


def greedy_last(length):
    chars = []
    low = 0
    high = 0
    bal = 0
    for _ in range(length):
        if high - min(low, bal - 1) <= 2:
            chars.append("P")
            bal -= 1
            if bal < low:
                low = bal
        else:
            chars.append("L")
            bal += 1
            if bal > high:
                high = bal
    return "".join(chars)


def unrank_garden(length, target_rank):
    w1 = [1] * length
    w2_mid = [1] * length
    w2_edge = [1] * length
    for rem in range(1, length):
        w1[rem] = w1[rem - 1] + w2_edge[rem - 1]
        w2_mid[rem] = w2_edge[rem - 1] * 2
        w2_edge[rem] = w2_mid[rem - 1]
    low = 0
    high = 0
    bal = 0
    remaining_rank = target_rank
    chars = []
    for index in range(length):
        rem = length - 1 - index
        try_bal = bal + 1
        try_high = try_bal if try_bal > high else high
        span = try_high - low
        count_l = 0
        if span <= 2:
            if span == 1:
                count_l = w1[rem]
            elif try_bal - low == 1:
                count_l = w2_mid[rem]
            else:
                count_l = w2_edge[rem]
        if count_l >= remaining_rank:
            chars.append("L")
            bal = try_bal
            high = try_high
        else:
            remaining_rank -= count_l
            chars.append("P")
            bal -= 1
            if bal < low:
                low = bal
    return "".join(chars)


def alternating(length, start_l=True):
    pair = "LP" if start_l else "PL"
    return (pair * ((length + 1) // 2))[:length]


def paired(length, start_l=True):
    block = "LLPP" if start_l else "PPLL"
    return (block * ((length + 3) // 4))[:length]


def case_text(plant_count, modulus, garden):
    return f"{plant_count}\n{modulus}\n{garden}\n"


def check_oracle():
    for length in range(1, 8):
        all_gardens = brute_force_all(length)
        for mod in (7, 8, 13, 10000000):
            for idx, garden in enumerate(all_gardens, 1):
                got = int(oracle_dp(length, mod, garden))
                assert got == idx % mod, (length, mod, garden, idx, got)
    assert oracle(case_text(5, 7, "PLPPL")) == "5\n"


def build_suite():
    check_oracle()
    suite = Suite(
        "LINEGAR",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(case_text(5, 7, "PLPPL"))

    suite.add("02_tiny", "n1_l", case_text(1, 7, "L"))
    suite.add("02_tiny", "n1_p", case_text(1, 7, "P"))
    suite.add("02_tiny", "n2_ll", case_text(2, 7, "LL"))
    suite.add("02_tiny", "n2_lp", case_text(2, 7, "LP"))
    suite.add("02_tiny", "n2_pl", case_text(2, 7, "PL"))
    suite.add("02_tiny", "n2_pp", case_text(2, 7, "PP"))

    suite.add("03_boundary", "min_m_long", case_text(1000, MIN_M, greedy_last(1000)))
    suite.add("03_boundary", "max_m_small", case_text(1, MAX_M, "L"))
    suite.add("03_boundary", "pow2_m8", case_text(50, 8, alternating(50, False)))
    suite.add("03_boundary", "pow2_max", case_text(200, 1 << 23, alternating(200, False)))
    suite.add("03_boundary", "prime_max", case_text(500, 9999991, paired(500, False)))
    suite.add("03_boundary", "max_m_minus1", case_text(500, MAX_M - 1, greedy_first(500)))

    suite.add("04_structured", "alt_l", case_text(400, 1000003, alternating(400, True)))
    suite.add("04_structured", "alt_p", case_text(400, 1000003, alternating(400, False)))
    suite.add("04_structured", "pair_l", case_text(400, 1000003, paired(400, True)))
    suite.add("04_structured", "pair_p", case_text(400, 1000003, paired(400, False)))
    suite.add("04_structured", "first_lex", case_text(500, 9999991, greedy_first(500)))
    suite.add("04_structured", "last_lex", case_text(500, 9999991, greedy_last(500)))
    suite.add(
        "04_structured",
        "w1_then_w2",
        case_text(600, 7654321, alternating(300, True) + "LL" + alternating(298, False)),
    )

    suite.add("05_adversarial", "max_last_lex", case_text(MAX_N, 9999991, greedy_last(MAX_N)))
    suite.add("05_adversarial", "max_alt_p_pow2", case_text(MAX_N, 1 << 23, alternating(MAX_N, False)))

    mod_choices = [7, 8, 9, 16, 17, 64, 100, 1024, 999983, 1000000, 8388608, 9999991, MAX_M]

    def make_random_case(rng, per_seed):
        if rng.random() < 0.2:
            length = rng.randint(1, 30)
        elif rng.random() < 0.5:
            length = rng.randint(31, per_seed)
        else:
            length = rng.randint(per_seed + 1, 5000)
        modulus = mod_choices[rng.randrange(len(mod_choices))] if rng.random() < 0.4 else rng.randint(MIN_M, MAX_M)
        return case_text(length, modulus, random_garden(rng, length))

    suite.random_cases(make_random_case, seeds=32, per_seed=200)

    def make_exhaustive():
        for length in (3, 4, 5):
            mod = 11 if length == 3 else (8 if length == 4 else 9)
            for idx, garden in enumerate(brute_force_all(length), 1):
                yield f"n{length}_r{idx:02d}", case_text(length, mod, garden)

    suite.exhaustive_cases(make_exhaustive)

    rng_big = random.Random(20261222)
    suite.add("08_max_input", "max_n_max_m", case_text(MAX_N, MAX_M, greedy_first(MAX_N)))

    max_out_garden = unrank_garden(44, MAX_M - 1)
    assert oracle_dp(44, MAX_M, max_out_garden) == f"{MAX_M - 1}\n"
    suite.add("09_max_output", "max_val_9999999", case_text(44, MAX_M, max_out_garden))

    suite.add(
        "10_format",
        "blanks_spaces",
        "\n  5  \n\n   7\t\n  PLPPL  \n\n",
        raw=True,
    )
    suite.add(
        "10_format",
        "crlf_spaces",
        " 5 \r\n\r\n 7 \r\n PLPPL \r\n",
        raw=True,
    )

    suite.add(
        "11_state",
        "flip_a",
        case_text(300, 1234567, alternating(100, True) + "PP" + paired(100, False) + alternating(98, True)),
    )
    suite.add(
        "11_state",
        "flip_b",
        case_text(300, 1234567, alternating(100, False) + "LL" + paired(100, True) + alternating(98, False)),
    )

    zero_mod_garden = unrank_garden(44, MAX_M)
    assert oracle_dp(44, MAX_M, zero_mod_garden) == "0\n"
    suite.add("12_numeric", "mod_zero_max", case_text(44, MAX_M, zero_mod_garden))
    suite.add("12_numeric", "mod_zero_seven", case_text(5, 7, "LPPLP"))
    suite.add("12_numeric", "mod_six_seven", case_text(5, 7, "PPLLP"))
    suite.add("12_numeric", "neg_wrap_m16", case_text(200, 16, alternating(200, False)))
    suite.add("12_numeric", "double_neg_wrap_m16", case_text(200, 16, "PLPP" + alternating(196, True)))
    suite.add("12_numeric", "pow2_m1048576", case_text(300, 1 << 20, alternating(300, False)))

    suite.add("13_long_run", "rand_max_n", case_text(MAX_N, 9999991, random_garden(rng_big, MAX_N)))

    extreme_garden = greedy_last(MAX_N)
    if oracle_dp(MAX_N, MAX_M, extreme_garden).strip().zfill(7)[0] == "0":
        extreme_garden = alternating(MAX_N, False)
    suite.add("14_extreme", "max_n_max_m_last", case_text(MAX_N, MAX_M, extreme_garden))

    suite.add(
        "15_envelope",
        "no_trailing_nl",
        "5\n7\nPLPPL",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "leading_zeros",
        "0000005\n0000007\nPLPPL\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "crlf_zeros_no_nl",
        "\t0005 \r\n\r\n 0007\t\r\nPLPPL",
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "The problem describes a single linear string of L and P plants with no tree, graph, or recursive structure; the computation is a flat single pass.",
    )

    rng_mem = random.Random(20269999)
    suite.add("17_memory", "max_pow2_table", case_text(MAX_N, 9999989, random_garden(rng_mem, MAX_N)))

    suite.skip(
        "18_precision",
        "All inputs, intermediate counts, and outputs are exact integers modulo M; the problem involves no floating-point values, ratios, or rounding.",
    )

    suite.skip(
        "19_collision",
        "The task counts valid strings over a two-letter alphabet with a fixed range width of at most two; no dictionary, set, or hash container is needed.",
    )

    suite.add("20_heuristic_trap", "span_limit_block", case_text(10, 1000000, "LLPPLLPPLP"))
    suite.add("20_heuristic_trap", "w1_incl_excl", case_text(30, 1000000, alternating(30, False)))

    suite.write()


if __name__ == "__main__":
    build_suite()
