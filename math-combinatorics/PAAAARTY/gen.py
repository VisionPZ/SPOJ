#!/usr/bin/env python3
import itertools
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
while ROOT != ROOT.parent and not (ROOT / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_LEN = 1234567
MAX_POW2 = 1 << 20
ALPHABET = "NRGB"
CHAR_VAL = {"N": 0, "R": 1, "G": 2, "B": 3}
TRANS_B0 = str.maketrans("NRGB", "0101")
TRANS_B1 = str.maketrans("NRGB", "0011")


def clean_garland(raw_text):
    return "".join(ch for ch in raw_text if ch in CHAR_VAL)


def simulate_exact(garland, max_steps=4096):
    state = [CHAR_VAL[ch] for ch in garland]
    length = len(state)
    if length == 0:
        return 0
    seen = {}
    steps = 0
    while True:
        if not any(state):
            return steps
        key = tuple(state)
        if key in seen or steps >= max_steps:
            return -1
        seen[key] = steps
        state = [state[idx] ^ state[(idx + 1) % length] for idx in range(length)]
        steps += 1


def build_stride_mask(period, step):
    mask = (1 << step) - 1
    width = step << 1
    while width < period:
        mask |= mask << width
        width <<= 1
    return mask


def mobius_superset_xor(bits, period):
    step = 1
    while step < period:
        mask = build_stride_mask(period, step)
        bits ^= (bits >> step) & mask
        step <<= 1
    return bits


def oracle_seconds(garland):
    length = len(garland)
    if length == 0:
        return 0
    period = length & -length
    base = garland[:period]
    full_repeats = length // period
    if base * full_repeats != garland:
        return -1
    if base == "N" * period:
        return 0
    bits0 = int(base.translate(TRANS_B0)[::-1], 2)
    bits1 = int(base.translate(TRANS_B1)[::-1], 2)
    coeff0 = mobius_superset_xor(bits0, period)
    coeff1 = mobius_superset_xor(bits1, period)
    combined = coeff0 | coeff1
    if combined == 0:
        return 0
    lowbit = combined & -combined
    min_index = lowbit.bit_length() - 1
    return period - min_index


def oracle(raw_text):
    ans = oracle_seconds(clean_garland(raw_text))
    if ans < 0:
        return "Party!\n"
    return f"{ans}\n"


def run_oracle_asserts():
    assert oracle("RGBG\n") == "4\n"
    assert oracle("N\n") == "0\n"
    assert oracle("R\n") == "1\n"
    assert oracle("RGB\n") == "Party!\n"
    assert oracle("R" + "N" * 15 + "\n") == "16\n"
    for length in range(1, 5):
        for combo in itertools.product(ALPHABET, repeat=length):
            text = "".join(combo)
            assert oracle_seconds(text) == simulate_exact(text), text
    for text in ("RGBGR", "RGRGRG", "NRGBNRGB", "NNNNNNNN", "RGBNRGBNRGBN", "NRGBNRGBNRGB"):
        assert oracle_seconds(text) == simulate_exact(text), text


def rand_str(rng, length, alphabet=ALPHABET):
    return "".join(rng.choices(alphabet, k=length))


def make_random_case(rng, per_seed):
    seed_tag = rng.randrange(0, per_seed)
    bucket = seed_tag % 4
    if bucket == 0:
        power = rng.randint(2, 10)
        length = 1 << power
        if rng.random() < 0.35:
            half = 1 << rng.randint(0, power - 1)
            unit = rand_str(rng, half)
            return unit * (length // half)
        return rand_str(rng, length)
    if bucket == 1:
        power = rng.randint(1, 7)
        period = 1 << power
        mult = rng.choice((3, 5, 7, 9, 11, 13))
        unit = rand_str(rng, period)
        return unit * mult
    if bucket == 2:
        power = rng.randint(1, 7)
        period = 1 << power
        mult = rng.choice((3, 5, 7, 9))
        unit = list(rand_str(rng, period) * mult)
        pos = rng.randrange(len(unit))
        unit[pos] = rng.choice([ch for ch in ALPHABET if ch != unit[pos]])
        return "".join(unit)
    length = rng.randint(5, 250)
    alphabet = rng.choice(("NRGB", "NR", "NG", "NB", "RG", "RB", "GB"))
    return rand_str(rng, length, alphabet)


def make_exhaustive_len3():
    return [(f"n3_{''.join(combo)}", "".join(combo)) for combo in itertools.product(ALPHABET, repeat=3)]


def make_bit_pattern(length, mask_value, period_bits):
    out = []
    for idx in range(length):
        state = 0
        if idx == 0:
            state |= mask_value
        if idx % period_bits == 0 and period_bits < length:
            state |= (mask_value ^ 3)
        out.append(ALPHABET[state])
    return "".join(out)


def main():
    run_oracle_asserts()
    suite = Suite(
        "PAAAARTY",
        oracle,
        Path(__file__).resolve().parent,
        level=2,
        max_input_bytes=MAX_LEN,
        max_output_bytes=len(f"{MAX_POW2}\n"),
    )

    suite.sample("RGBG")

    for label, text in (
        ("n1_n", "N"),
        ("n1_r", "R"),
        ("n1_g", "G"),
        ("n1_b", "B"),
        ("n2_nn", "NN"),
        ("n2_rr", "RR"),
        ("n2_gg", "GG"),
        ("n2_bb", "BB"),
        ("n2_rg", "RG"),
        ("n2_rn", "RN"),
        ("n2_gn", "GN"),
        ("n2_bn", "BN"),
        ("n2_gb", "GB"),
    ):
        suite.add("02_tiny", label, text)

    suite.add("03_boundary", "max_odd_all_n", "N" * MAX_LEN)
    suite.add("03_boundary", "max_odd_all_r", "R" * MAX_LEN)
    suite.add("03_boundary", "max_odd_flip_last", "N" * (MAX_LEN - 1) + "R")
    suite.add("03_boundary", "max_odd_flip_first", "R" + "N" * (MAX_LEN - 1))
    suite.add("03_boundary", "max_even_p2_ok", "RG" * (MAX_LEN // 2))
    suite.add("03_boundary", "max_even_p2_bad", "RG" * ((MAX_LEN - 1) // 2 - 1) + "RR")
    suite.add("03_boundary", "pow2_20_single_r", "R" + "N" * (MAX_POW2 - 1))
    suite.add("03_boundary", "pow2_20_minus1", "R" + "N" * (MAX_POW2 - 2))
    suite.add("03_boundary", "pow2_20_plus1", "R" + "N" * MAX_POW2)

    suite.add("04_structured", "rgbg_x3", "RGBG" * 3)
    suite.add("04_structured", "rgbg_x4", "RGBG" * 4)
    suite.add("04_structured", "rgbg_x5", "RGBG" * 5)
    suite.add("04_structured", "alt_rg_16", "RG" * 8)
    suite.add("04_structured", "alt_rn_32", "RN" * 16)
    suite.add("04_structured", "period8_x3", "RGBNGBNR" * 3)
    suite.add("04_structured", "period8_x3_mixed", "BNRNGNRB" * 3)
    suite.add("04_structured", "pal_16", "RGBNGBRRBGNNBGR".replace("NN", "N")[:8] + "RGBNGBRRBGNNBGR".replace("NN", "N")[:8][::-1])
    suite.add("04_structured", "all_g_1024", "G" * 1024)
    suite.add("04_structured", "all_n_1024", "N" * 1024)

    suite.add("05_adversarial", "pow2_20_single_g", "G" + "N" * (MAX_POW2 - 1))
    suite.add("05_adversarial", "pow2_20_mid_b", "N" * (MAX_POW2 // 2 - 1) + "B" + "N" * (MAX_POW2 // 2))
    base_64k = ("NRGB" * 16383) + "NRGR"
    suite.add("05_adversarial", "p64k_x18_ok", base_64k * 18)
    suite.add("05_adversarial", "p64k_x18_bad_last", base_64k * 17 + base_64k[:-1] + "B")
    suite.add("05_adversarial", "p64k_x18_bad_copy2", base_64k + "B" + base_64k[1:] + base_64k * 16)
    base_256k = ("RGBN" * 65535) + "RGBR"
    suite.add("05_adversarial", "p256k_x3_ok", base_256k * 3)
    suite.add("05_adversarial", "p256k_x3_bad_last", base_256k * 2 + base_256k[:-1] + "G")

    suite.random_cases(make_random_case, seeds=32, per_seed=200)

    suite.exhaustive_cases(make_exhaustive_len3)

    suite.add("08_max_input", "max_odd_all_b", "B" * MAX_LEN)
    suite.add("08_max_input", "max_odd_cycle_nrgb", ("NRGB" * (MAX_LEN // 4 + 1))[:MAX_LEN])
    suite.add("08_max_input", "max_p4_ok", "RGBG" * (MAX_LEN // 4))

    suite.add("09_max_output", "pow2_20_single_b", "B" + "N" * (MAX_POW2 - 1))
    suite.add("09_max_output", "pow2_20_all_r_except_one", "R" * (MAX_POW2 - 1) + "N")

    suite.add("10_format", "spaces_crlf_blanks", "\r\n  RGBG  \r\n\r\n", raw=True)

    suite.add("11_state", "shift_0", "RGRNGBNB" * 2)
    suite.add("11_state", "shift_1", "GRNGBNBR" * 2)
    suite.add("11_state", "shift_2", "RNGBNBRG" * 2)

    suite.add("12_numeric", "pow2_19_single_r", "R" + "N" * ((1 << 19) - 1))
    suite.add("12_numeric", "pow2_18_single_r", "R" + "N" * ((1 << 18) - 1))
    suite.add("12_numeric", "ans_1048575", "RR" + "N" * (MAX_POW2 - 2))
    suite.add("12_numeric", "ans_1048574", "RNR" + "N" * (MAX_POW2 - 3))
    suite.add("12_numeric", "ans_524287", "GG" + "N" * ((1 << 19) - 2))
    suite.add("12_numeric", "bit0_max_bit1_one", make_bit_pattern(MAX_POW2, 1, 1))
    suite.add("12_numeric", "bit1_max_bit0_one", make_bit_pattern(MAX_POW2, 2, 1))

    import random
    rng_long = random.Random(20261301)
    unit_128k = rand_str(rng_long, 1 << 17)
    suite.add("13_long_run", "p128k_x9_rand", unit_128k * 9)
    full_1m = rand_str(rng_long, MAX_POW2)
    suite.add("13_long_run", "pow2_20_rand_dense", full_1m)
    suite.add("13_long_run", "max_even_bad_end", "RG" * (MAX_LEN // 2 - 1) + "RB")

    rng_ext = random.Random(20261401)
    ext_1m = list(rand_str(rng_ext, MAX_POW2))
    if oracle_seconds("".join(ext_1m)) != MAX_POW2:
        ext_1m[0] = ALPHABET[CHAR_VAL[ext_1m[0]] ^ 1]
    suite.add("14_extreme", "pow2_20_dense_max_ans", "".join(ext_1m))
    ext_unit = rand_str(rng_ext, 128)
    suite.add("14_extreme", "near_max_p128_ok", ext_unit * (MAX_LEN // 128))

    suite.add("15_envelope", "no_newline", "RGBG", raw=True)
    suite.add("15_envelope", "crlf_only", "RGBG\r\n", raw=True)
    suite.add("15_envelope", "tabs_spaces", "\t  RGBG \t\n", raw=True)
    suite.add("15_envelope", "blank_lines_tabs", "\n\t\nRGBG\n\t\n", raw=True)
    suite.add("15_envelope", "huge_no_newline", "R" * (MAX_LEN - 2), raw=True)

    suite.skip(
        "16_recursion",
        "The garland state transition is iterative period checking and power-of-two halving with no graph, tree, or recursive call structure in the statement.",
    )

    suite.add("17_memory", "max_len_mixed_bytes", ("RGBN" * (MAX_LEN // 4 + 1))[:MAX_LEN])
    suite.add("17_memory", "pow2_20_nrgb_cycle", "NRGB" * (MAX_POW2 // 4))

    suite.skip(
        "18_precision",
        "All bulb states belong to a four-symbol finite group with exact XOR transitions and exact integer output; no floating point exists in the statement.",
    )
    suite.skip(
        "19_collision",
        "The algorithm uses flat sequential byte arrays indexed by integer position and never constructs a hash map, hash set, or key lookup container.",
    )

    suite.add("20_heuristic_trap", "all_colors_equal_finite", "NRGB" * 3)
    suite.add("20_heuristic_trap", "all_colors_equal_party", "NRGBNRBGNBGR")
    suite.add("20_heuristic_trap", "even_len_party", "RRNRRR")
    suite.add("20_heuristic_trap", "mult4_two_colors_party", "RNRNRNRRNRRR")
    suite.add("20_heuristic_trap", "palindrome_len6_party", "RGNNGR")
    suite.add("20_heuristic_trap", "palindrome_len5_party", "RGNGR")

    suite.write()


if __name__ == "__main__":
    main()
