#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

SAMPLE = (
    "5\n"
    "10111\n"
    "10101010\n"
    "1\n"
    "10\n"
    "1011010101\n"
    "11100010\n"
    "2\n"
)


def rule_from_int(rule_id):
    return "".join("1" if (rule_id >> bit) & 1 else "0" for bit in range(8))


def oracle_direct_case(message, rule, rounds):
    length = len(message)
    current = [1 if ch == "1" else 0 for ch in message]
    rule_bits = [1 if ch == "1" else 0 for ch in rule]
    for _ in range(rounds):
        updated = [
            rule_bits[(current[(pos - 1) % length] << 2) | (current[pos] << 1) | current[(pos + 1) % length]]
            for pos in range(length)
        ]
        if updated == current:
            break
        current = updated
    return "".join("1" if bit else "0" for bit in current)


def oracle_bigint_case(message, rule, rounds):
    length = len(message)
    if rounds == 0:
        return message
    mask = (1 << length) - 1
    state = int(message[::-1], 2)
    active = [idx for idx, ch in enumerate(rule) if ch == "1"]
    if not active:
        return "0" * length
    if len(active) == 8:
        return "1" * length
    shift_last = length - 1
    for _ in range(rounds):
        left = ((state << 1) & mask) | (state >> shift_last)
        right = (state >> 1) | ((state & 1) << shift_last)
        not_left = mask ^ left
        not_mid = mask ^ state
        not_right = mask ^ right
        next_state = 0
        for code in active:
            term = left if (code & 4) else not_left
            term &= state if (code & 2) else not_mid
            term &= right if (code & 1) else not_right
            next_state |= term
        if next_state == state:
            break
        state = next_state
    bits = bin(state)[2:].zfill(length)
    return bits[::-1]


def verify_oracles():
    assert oracle_direct_case("10111", "10101010", 1) == "10000"
    assert oracle_direct_case("1011010101", "11100010", 2) == "1011010101"
    assert oracle_bigint_case("10111", "10101010", 1) == "10000"
    assert oracle_bigint_case("1011010101", "11100010", 2) == "1011010101"
    rng = random.Random(1337)
    for length in (1, 2, 3, 4, 7, 63, 64, 65, 130):
        for _ in range(12):
            msg = "".join(rng.choice("01") for _ in range(length))
            rule = rule_from_int(rng.randrange(256))
            rounds = rng.choice((0, 1, 2, 5, 13))
            assert oracle_direct_case(msg, rule, rounds) == oracle_bigint_case(msg, rule, rounds)


def oracle(text):
    tokens = text.split()
    output = []
    idx = 0
    total = len(tokens)
    while idx < total:
        length = int(tokens[idx])
        message = tokens[idx + 1]
        rule = tokens[idx + 2]
        rounds = int(tokens[idx + 3])
        idx += 4
        if len(message) != length:
            raise ValueError(f"message length mismatch: {len(message)} != {length}")
        if length * rounds <= 40000:
            output.append(oracle_direct_case(message, rule, rounds))
        else:
            output.append(oracle_bigint_case(message, rule, rounds))
    return "\n".join(output) + ("\n" if output else "")


def format_cases(cases):
    return "".join(f"{len(msg)}\n{msg}\n{rule}\n{rounds}\n" for msg, rule, rounds in cases)


def rand_bits(rng, length):
    return f"{rng.getrandbits(length):0{length}b}"


def main():
    verify_oracles()
    max_target = 500000
    suite = Suite(
        "SEAGOD",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=max_target,
        max_output_bytes=max_target,
    )

    suite.sample(SAMPLE)

    suite.add("02_tiny", "l1_zero_rules", format_cases([
        ("0", "00000000", 0),
        ("0", "00000000", 1),
        ("0", "10000000", 1),
        ("0", "10000000", 2),
        ("0", "10000000", 3),
        ("0", "00000001", 5),
        ("0", "11111111", 10),
    ]))
    suite.add("02_tiny", "l1_one_rules", format_cases([
        ("1", "00000000", 0),
        ("1", "00000000", 1),
        ("1", "10000000", 1),
        ("1", "10000000", 2),
        ("1", "00000001", 7),
        ("1", "11111110", 4),
        ("1", "01010101", 9999),
        ("1", "10101010", 10000),
    ]))
    suite.add("02_tiny", "l2_all_msgs", format_cases([
        (f"{val:02b}", rule, rounds)
        for val in range(4)
        for rule in ("01111000", "01011010", "10101010", "01010101", "00001111")
        for rounds in (0, 1, 2, 5)
    ]))
    suite.add("02_tiny", "l3_zero_rounds", format_cases([
        (f"{val:03b}", rule_from_int(val * 31), 0)
        for val in range(8)
    ]))

    rng_b = random.Random(202603)
    suite.add("03_boundary", "word_edges_63_64_65", format_cases([
        (rand_bits(rng_b, length), rule, rounds)
        for length in (63, 64, 65)
        for rule in ("01111000", "01011010", "01101001", "01010101", "00001111", "11001100")
        for rounds in (0, 1, 2, 63, 64, 65)
    ]))
    suite.add("03_boundary", "word_edges_127_128_129", format_cases([
        (rand_bits(rng_b, length), rule, rounds)
        for length in (127, 128, 129)
        for rule in ("01110110", "00011101", "10101010", "01010101")
        for rounds in (0, 1, 127, 128, 129, 1000)
    ]))
    suite.add("03_boundary", "max_l_round_edges", format_cases([
        (rand_bits(rng_b, 10000), "01111000", 0),
        (rand_bits(rng_b, 10000), "01111000", 1),
        (rand_bits(rng_b, 10000), "01011010", 2),
        (rand_bits(rng_b, 10000), "01110110", 9999),
        (rand_bits(rng_b, 10000), "01101001", 10000),
        (rand_bits(rng_b, 9999), "01111000", 10000),
    ]))
    suite.add("03_boundary", "word_seam_single_bits", format_cases([
        ("1" + "0" * 9999, "01010101", 1),
        ("0" * 63 + "1" + "0" * 9936, "01010101", 1),
        ("0" * 64 + "1" + "0" * 9935, "00001111", 1),
        ("0" * 9999 + "1", "00001111", 1),
        ("0" * 9999 + "1", "01010101", 1),
    ]))

    suite.add("04_structured", "uniform_and_checkerboard", format_cases([
        ("0" * 1000, "00000000", 5),
        ("0" * 1000, "10101010", 1),
        ("0" * 1000, "10101010", 2),
        ("1" * 1000, "01010101", 5),
        ("1" * 1000, "11111110", 3),
        ("01" * 500, "01011010", 7),
        ("10" * 500, "01101001", 11),
        ("01" * 250 + "10" * 250, "01111000", 25),
    ]))
    suite.add("04_structured", "impulse_and_palindrome", format_cases([
        ("0" * 500 + "1" + "0" * 499, "01111000", 100),
        ("0" * 500 + "1" + "0" * 499, "01011010", 128),
        ("1" * 500 + "0" + "1" * 499, "01110110", 100),
        ("1" + "0" * 9998 + "1", "01010101", 5),
        ("1" + "0" * 9998 + "1", "00001111", 5),
        (("00110110" * 125), "00011101", 50),
        (("00110110" * 125)[::-1], "00011101", 50),
    ]))

    rng_a = random.Random(202605)
    chaotic_rules = [
        "01111000",
        "01011010",
        "01110110",
        "01101001",
        "10110100",
        "10010010",
        "01100110",
        "00011101",
    ]
    suite.add("05_adversarial", "chaotic_rules", format_cases([
        (rand_bits(rng_a, 2048), rule, 2000) for rule in chaotic_rules
    ]))
    suite.add("05_adversarial", "shifts_and_flips", format_cases([
        (rand_bits(rng_a, 5000), "01010101", 4999),
        (rand_bits(rng_a, 5000), "00001111", 5001),
        (rand_bits(rng_a, 5000), "00110011", 10000),
        (rand_bits(rng_a, 5000), "11001100", 9999),
        (rand_bits(rng_a, 5000), "11001100", 10000),
        (rand_bits(rng_a, 5000), "10101010", 10000),
    ]))

    def make_random_block(rng, count):
        items = []
        for _ in range(count):
            choice = rng.randrange(10)
            if choice == 0:
                length = rng.randint(1, 5)
            elif choice < 4:
                length = rng.randint(60, 70)
            elif choice < 7:
                length = rng.randint(1, 200)
            else:
                length = rng.randint(120, 260)
            msg = rand_bits(rng, length)
            rule = rule_from_int(rng.randrange(256))
            rounds = rng.choice((0, 1, 2, 3, 5, 10, 25, 40)) if rng.randrange(4) == 0 else rng.randint(0, 30)
            items.append((msg, rule, rounds))
        return format_cases(items)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    suite.add("07_exhaustive", "all_256_rules_l1", format_cases([
        (msg, rule_from_int(rule_id), rounds)
        for rule_id in range(256)
        for msg in ("0", "1")
        for rounds in (0, 1, 2, 3)
    ]))
    suite.add("07_exhaustive", "all_256_rules_l2", format_cases([
        (f"{val:02b}", rule_from_int(rule_id), rounds)
        for rule_id in range(256)
        for val in range(4)
        for rounds in (1, 2)
    ]))
    suite.add("07_exhaustive", "all_256_rules_l3", format_cases([
        (f"{val:03b}", rule_from_int(rule_id), 1)
        for rule_id in range(256)
        for val in range(8)
    ]))
    suite.add("07_exhaustive", "sampled_rules_l4_all_msgs", format_cases([
        (f"{val:04b}", rule_from_int(rule_id), rounds)
        for rule_id in range(0, 256, 8)
        for val in range(16)
        for rounds in (1, 3)
    ]))

    rng_m = random.Random(202608)
    suite.add("08_max_input", "fifty_max_length_cases", format_cases([
        (rand_bits(rng_m, 10000), chaotic_rules[idx % len(chaotic_rules)], (idx * 37) % 500)
        for idx in range(50)
    ]))

    rng_o = random.Random(202609)
    suite.add("09_max_output", "fifty_max_output_cases", format_cases([
        (rand_bits(rng_o, 10000), rule_from_int((idx * 29) & 255), idx * 10)
        for idx in range(50)
    ]))

    suite.add("10_format", "blank_lines_and_spaces", (
        "\n\n  5  \n   10111\t\n  10101010  \n   1\n\n\n"
        "\t10\t\n  1011010101 \n\n 11100010 \n\t2\t\n\n"
        "  1 \n 0 \n 11111111 \n 1 \n\n"
    ))
    suite.add("10_format", "inline_single_spaces", (
        "5 10111 10101010 1 "
        "10 1011010101 11100010 2 "
        "4 0101 01011010 3\n"
    ))

    rng_s = random.Random(202611)
    suite.add("11_state", "size_swing_and_repeats", format_cases([
        (rand_bits(rng_s, 10000), "01111000", 50),
        ("1", "10101010", 3),
        ("10111", "10101010", 1),
        ("10111", "10101010", 1),
        ("10111", "00110011", 0),
        (rand_bits(rng_s, 10000), "00000000", 1),
        (rand_bits(rng_s, 10000), "11111111", 1),
        ("0" * 64, "11001100", 1),
        ("0" * 64, "11001100", 2),
        (rand_bits(rng_s, 65), "01011010", 10),
        ("10", "01010101", 1),
        (rand_bits(rng_s, 10000), "01101001", 100),
    ]))

    rng_n = random.Random(202612)
    suite.add("12_numeric", "extreme_rounds_and_constants", format_cases([
        (rand_bits(rng_n, 10000), "00000000", 10000),
        (rand_bits(rng_n, 10000), "11111111", 10000),
        (rand_bits(rng_n, 10000), "11001100", 9999),
        (rand_bits(rng_n, 10000), "11001100", 10000),
        (rand_bits(rng_n, 10000), "01010101", 10000),
        (rand_bits(rng_n, 10000), "00001111", 10000),
        (rand_bits(rng_n, 9999), "01010101", 9999),
        (rand_bits(rng_n, 1), "10000000", 10000),
        (rand_bits(rng_n, 1), "10000000", 9999),
    ]))

    rng_l = random.Random(202613)
    suite.add("13_long_run", "fifty_max_l_max_n_chaotic", format_cases([
        (rand_bits(rng_l, 10000), chaotic_rules[idx % len(chaotic_rules)], 10000)
        for idx in range(50)
    ]))

    rng_e = random.Random(202614)
    extreme_patterns = [
        "0" * 10000,
        "1" * 10000,
        "01" * 5000,
        "10" * 5000,
        "0" * 5000 + "1" + "0" * 4999,
        "1" * 5000 + "0" + "1" * 4999,
    ]
    suite.add("14_extreme", "combined_maxima", format_cases([
        (
            extreme_patterns[idx] if idx < len(extreme_patterns) else rand_bits(rng_e, 10000),
            chaotic_rules[idx % len(chaotic_rules)],
            10000,
        )
        for idx in range(50)
    ]))

    envelope_crlf = (
        "00005\r\n"
        "10111\r\n"
        "10101010\r\n"
        "00001\r\n"
        "\r\n"
        "\t00010\t\r\n"
        "1011010101\r\n"
        "11100010\r\n"
        "00002\r\n"
        "   \r\n"
        "00001\r\n"
        "1\r\n"
        "10000000\r\n"
        "00000"
    )
    envelope_expected = oracle(envelope_crlf)
    suite.add("15_envelope", "crlf_leading_zeros_no_eof_nl", envelope_crlf, expected=envelope_expected, raw=True)

    envelope_no_nl = "00008\n11001010\n01101001\n00007"
    suite.add("15_envelope", "no_trailing_newline", envelope_no_nl, expected=oracle(envelope_no_nl), raw=True)

    envelope_max_token = "00010000\n" + ("10" * 5000) + "\n01111000\n00003"
    suite.add("15_envelope", "max_token_no_eol", envelope_max_token, expected=oracle(envelope_max_token), raw=True)

    envelope_tabs_only = "\t0003\t\n\t101\t\n\t01011010\t\n\t0005\t\n   \n\t0004\t\n\t0011\t\n\t11001100\t\n\t0001\t\n"
    suite.add("15_envelope", "tabs_and_blank_separator", envelope_tabs_only, expected=oracle(envelope_tabs_only), raw=True)

    rng_mem = random.Random(202617)
    suite.add("17_memory", "multi_flush_max_buffers", format_cases([
        (rand_bits(rng_mem, 10000), chaotic_rules[idx % len(chaotic_rules)], 100 + (idx % 10) * 50)
        for idx in range(52)
    ]))

    suite.skip(
        "16_recursion",
        "Iterative cellular automaton simulation on fixed-length bit arrays uses zero recursion at any L <= 10000 or N <= 10000.",
    )
    suite.skip(
        "18_precision",
        "Statement defines only discrete binary bits 0 and 1 and integer bounds L and N with no floating-point arithmetic.",
    )
    suite.skip(
        "19_collision",
        "Direct bit-indexed word arrays simulate every cell deterministically without any hash container or key lookup.",
    )
    suite.skip(
        "20_heuristic_trap",
        "Deterministic transition evaluation applies the exact 8-bit rule table every round with no greedy or heuristic choice.",
    )

    suite.write()


if __name__ == "__main__":
    main()
