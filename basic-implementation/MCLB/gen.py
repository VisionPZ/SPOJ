#!/usr/bin/env python3
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

BITS = 64
ALL_RED_STR = "R" * BITS
ALL_BLUE_STR = "B" * BITS
ALL_RED_DEC = (1 << BITS) - 1
MAX_CASES = 20000
MAX_DIFF = (1 << BITS) - 2

SAMPLE_INPUT = """3
BBRRBRBRBRBBRBBBRBBRBRBBBRBBBRBRRRBBRBRBBRBRBRBRBBRBRBRBRRBBBBBR
BBRRBRBRBRBBRBBBRBBRBRBBBRBBBRBRRRBBRBRBBRBRBRBRBBRBRBRBRBRRRRRR
BBRRBRBRBRBBRBBBRBBRBRBBBRBBBRBRRRBBRBRBBRBRBRBRBBRBRBRBRRBBBBBR
RRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRR
RRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRR
BBRRBRBRBRBBRBBBRBBRBRBBBRBBBRBRRRBBRBRBBRBRBRBRBBRBRBRBRRBBBBBR"""


def dec_to_str(val):
    return format(val, "064b").replace("1", "R").replace("0", "B")


def str_to_dec(text):
    return int(text.replace("R", "1").replace("B", "0"), 2)


def simulate_laser(state):
    chars = list(state)
    for idx in range(BITS - 1, -1, -1):
        if chars[idx] == "R":
            chars[idx] = "B"
            break
        chars[idx] = "R"
    return "".join(chars)


def simulate_distance(start, goal, limit=64):
    if start == ALL_RED_STR or goal == ALL_RED_STR:
        return None
    if start == goal:
        return 0
    cur = start
    for step in range(1, limit + 1):
        cur = simulate_laser(cur)
        if cur == goal:
            return step
        if cur == ALL_RED_STR:
            return None
    return None


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    case_count = int(tokens[0])
    out_lines = []
    pos = 1
    for idx in range(1, case_count + 1):
        start_str = tokens[pos]
        goal_str = tokens[pos + 1]
        pos += 2
        start_dec = str_to_dec(start_str)
        goal_dec = str_to_dec(goal_str)
        if start_dec == ALL_RED_DEC or goal_dec == ALL_RED_DEC or goal_dec > start_dec:
            out_lines.append(f"Case {idx}: The goal state will never be reached!")
        else:
            steps = start_dec - goal_dec
            out_lines.append(f"Case {idx}: The goal state could be reached after {steps} laser beams.")
    if not out_lines:
        return ""
    return "\n".join(out_lines) + "\n"


def format_case(pairs):
    lines = [str(len(pairs))]
    for start_str, goal_str in pairs:
        lines.append(start_str)
        lines.append(goal_str)
    return "\n".join(lines) + "\n"


def verify_oracle_with_simulator():
    sample_expected = (
        "Case 1: The goal state could be reached after 2 laser beams.\n"
        "Case 2: The goal state will never be reached!\n"
        "Case 3: The goal state will never be reached!\n"
    )
    assert oracle(SAMPLE_INPUT) == sample_expected
    prefix_all_r = "R" * 60
    prefix_mix = "BR" * 30
    for prefix in (prefix_all_r, prefix_mix):
        for s_suf in range(16):
            s_str = prefix + format(s_suf, "04b").replace("0", "R").replace("1", "B")
            for g_suf in range(16):
                g_str = prefix + format(g_suf, "04b").replace("0", "R").replace("1", "B")
                sim = simulate_distance(s_str, g_str, limit=20)
                s_dec = str_to_dec(s_str)
                g_dec = str_to_dec(g_str)
                if s_dec == ALL_RED_DEC or g_dec == ALL_RED_DEC or g_dec > s_dec:
                    exp = None
                else:
                    exp = s_dec - g_dec
                assert sim == exp, (s_str, g_str, sim, exp)
    assert simulate_laser("R" * 63 + "B") == "R" * 62 + "BR"
    assert simulate_laser(ALL_BLUE_STR) == ALL_RED_STR
    s_edge = "R" + "B" * 63
    g_edge = "B" + "R" * 63
    assert simulate_distance(s_edge, g_edge, limit=5) == 1
    assert simulate_distance(g_edge, s_edge, limit=5) is None
    assert oracle(format_case([(s_edge, g_edge)])) == (
        "Case 1: The goal state could be reached after 1 laser beams.\n"
    )


def make_random_pairs(rng, per_seed):
    pairs = []
    for i in range(per_seed):
        mode = i & 7
        if mode == 0:
            s_val = rng.randrange(0, ALL_RED_DEC + 1)
            g_val = rng.randrange(0, ALL_RED_DEC + 1)
        elif mode == 1:
            s_val = rng.randrange(1, ALL_RED_DEC)
            delta = rng.randrange(0, min(64, s_val + 1))
            g_val = s_val - delta
        elif mode == 2:
            s_val = rng.randrange(1, ALL_RED_DEC)
            delta = rng.randrange(1, min(1 << 40, s_val + 1))
            g_val = s_val - delta
        elif mode == 3:
            s_val = rng.randrange(1 << 63, ALL_RED_DEC)
            g_val = rng.randrange(0, s_val)
        elif mode == 4:
            g_val = rng.randrange(0, ALL_RED_DEC)
            s_val = rng.randrange(0, g_val + 1)
        elif mode == 5:
            s_val = rng.randrange(0, 64)
            g_val = rng.randrange(0, 64)
        elif mode == 6:
            s_val = ALL_RED_DEC - rng.randrange(0, 64)
            g_val = ALL_RED_DEC - rng.randrange(0, 64)
        else:
            s_val = rng.randrange(0, ALL_RED_DEC)
            g_val = s_val
        pairs.append((dec_to_str(s_val), dec_to_str(g_val)))
    return format_case(pairs)


def make_exhaustive_pairs(prefix):
    pairs = []
    for s_suf in range(16):
        s_str = prefix + format(s_suf, "04b").replace("0", "R").replace("1", "B")
        for g_suf in range(16):
            g_str = prefix + format(g_suf, "04b").replace("0", "R").replace("1", "B")
            pairs.append((s_str, g_str))
    return format_case(pairs)


def make_max_output_pairs(count):
    pairs = []
    for i in range(count):
        s_val = ALL_RED_DEC - 1 - (i % 97)
        g_val = (i * 1315423911) % (1 << 32)
        pairs.append((dec_to_str(s_val), dec_to_str(g_val)))
    return pairs


def make_max_input_pairs(count):
    pairs = []
    for i in range(count):
        kind = i % 5
        if kind == 0:
            s_val = ALL_RED_DEC - 1 - (i % 1000)
            g_val = i % 1000
        elif kind == 1:
            s_val = (1 << 63) + (i % 128)
            g_val = (1 << 63) - 1 - (i % 128)
        elif kind == 2:
            s_val = (i * 2654435761) & ALL_RED_DEC
            g_val = ((i + 1) * 2654435761) & ALL_RED_DEC
        elif kind == 3:
            s_val = ALL_RED_DEC
            g_val = i & ALL_RED_DEC
        else:
            s_val = i % 256
            g_val = ALL_RED_DEC
        pairs.append((dec_to_str(s_val), dec_to_str(g_val)))
    return pairs


def compute_max_output_bytes(count):
    total = 0
    for idx in range(1, count + 1):
        line = f"Case {idx}: The goal state could be reached after {MAX_DIFF} laser beams.\n"
        total += len(line)
    return total


def main():
    verify_oracle_with_simulator()
    max_in_bytes = len(str(MAX_CASES)) + 1 + MAX_CASES * (BITS + 1) * 2
    max_out_bytes = compute_max_output_bytes(MAX_CASES)
    suite = Suite(
        "MCLB",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=max_in_bytes,
        max_output_bytes=max_out_bytes,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "zero_cases", "0\n")
    suite.add("02_tiny", "single_same_nonzero", format_case([(dec_to_str(12345), dec_to_str(12345))]))
    suite.add("02_tiny", "single_one_beam", format_case([(dec_to_str(12345), dec_to_str(12344))]))
    suite.add("02_tiny", "single_start_all_red", format_case([(ALL_RED_STR, ALL_BLUE_STR)]))
    suite.add("02_tiny", "single_goal_all_red", format_case([(ALL_BLUE_STR, ALL_RED_STR)]))
    suite.add("02_tiny", "single_both_all_red", format_case([(ALL_RED_STR, ALL_RED_STR)]))

    suite.add("03_boundary", "max_diff_and_zero", format_case([
        (dec_to_str(ALL_RED_DEC - 1), dec_to_str(0)),
        (dec_to_str(0), dec_to_str(0)),
        (dec_to_str(0), dec_to_str(1)),
        (dec_to_str(ALL_RED_DEC - 1), dec_to_str(ALL_RED_DEC - 2)),
        (dec_to_str(ALL_RED_DEC - 2), dec_to_str(ALL_RED_DEC - 1)),
    ]))
    suite.add("03_boundary", "msb_crossings", format_case([
        (dec_to_str(1 << 63), dec_to_str((1 << 63) - 1)),
        (dec_to_str((1 << 63) - 1), dec_to_str(1 << 63)),
        (dec_to_str(1 << 63), dec_to_str(0)),
        (dec_to_str(ALL_RED_DEC - 1), dec_to_str(1 << 63)),
        (dec_to_str((1 << 63) + 1), dec_to_str((1 << 63) - 1)),
    ]))
    suite.add("03_boundary", "power_of_two_edges", format_case([
        (dec_to_str(1 << k), dec_to_str((1 << k) - 1)) for k in range(1, 64)
    ] + [
        (dec_to_str((1 << k) - 1), dec_to_str(1 << k)) for k in range(1, 64)
    ]))
    suite.add("03_boundary", "all_blue_neighbors", format_case([
        (ALL_BLUE_STR, ALL_BLUE_STR),
        (ALL_BLUE_STR, dec_to_str(1)),
        (dec_to_str(1), ALL_BLUE_STR),
        (dec_to_str(ALL_RED_DEC - 1), ALL_BLUE_STR),
        (ALL_BLUE_STR, dec_to_str(ALL_RED_DEC - 1)),
    ]))

    alt_rb = "RB" * 32
    alt_br = "BR" * 32
    half_rb = "R" * 32 + "B" * 32
    half_br = "B" * 32 + "R" * 32
    suite.add("04_structured", "alternating_and_halves", format_case([
        (alt_rb, alt_br),
        (alt_br, alt_rb),
        (half_rb, half_br),
        (half_br, half_rb),
        (alt_rb, alt_rb),
        (half_rb, half_rb),
    ]))
    suite.add("04_structured", "single_blue_walk", format_case([
        (dec_to_str(ALL_RED_DEC ^ (1 << i)), dec_to_str(ALL_RED_DEC ^ (1 << (i + 1))))
        for i in range(63)
    ]))
    suite.add("04_structured", "single_red_walk", format_case([
        (dec_to_str(1 << i), dec_to_str(1 << (i + 1)))
        for i in range(63)
    ]))

    suite.add("05_adversarial", "signed_int64_cutoffs", format_case([
        (dec_to_str((1 << 63) - 1), dec_to_str(0)),
        (dec_to_str(1 << 63), dec_to_str(0)),
        (dec_to_str((1 << 63) + 1), dec_to_str(0)),
        (dec_to_str(ALL_RED_DEC - 1), dec_to_str(0)),
        (dec_to_str(ALL_RED_DEC - 1), dec_to_str(1)),
        (dec_to_str(ALL_RED_DEC - 2), dec_to_str(0)),
    ]))
    suite.add("05_adversarial", "full_carry_cascades", format_case([
        (dec_to_str((1 << k) + 0), dec_to_str((1 << k) - 1)) for k in range(2, 64)
    ]))
    suite.add("05_adversarial", "single_bit_msb_vs_lsb", format_case([
        (dec_to_str(1), dec_to_str(0)),
        (dec_to_str(0), dec_to_str(1)),
        (dec_to_str(ALL_RED_DEC - 1), dec_to_str((1 << 63) - 1)),
        (dec_to_str((1 << 63) - 1), dec_to_str(ALL_RED_DEC - 1)),
        (dec_to_str(1 << 62), dec_to_str(1 << 61)),
    ]))

    suite.random_cases(make_random_pairs, seeds=32, per_seed=40)

    suite.add("07_exhaustive", "suffix4_prefix_all_r", make_exhaustive_pairs("R" * 60))
    suite.add("07_exhaustive", "suffix4_prefix_all_b", make_exhaustive_pairs("B" * 60))
    suite.add("07_exhaustive", "suffix4_prefix_alt", make_exhaustive_pairs("RB" * 30))

    suite.add("08_max_input", "t20000_mixed", format_case(make_max_input_pairs(MAX_CASES)))
    suite.add("09_max_output", "t20000_max_digits", format_case(make_max_output_pairs(MAX_CASES)))

    suite.add("10_format", "blank_lines_and_spaces", (
        "\n   3  \n\n"
        f"  {dec_to_str(100)}   \n"
        f"\t{dec_to_str(90)}\t\n\n"
        f"{ALL_RED_STR}\n\n"
        f"{ALL_BLUE_STR}\n"
        f"   {dec_to_str(50)}\n"
        f"{dec_to_str(50)}   \n\n"
    ))
    suite.add("10_format", "many_blank_lines", (
        "\n\n\n2\n\n\n"
        f"{dec_to_str(7)}\n\n\n"
        f"{dec_to_str(3)}\n\n\n"
        f"{dec_to_str(3)}\n\n\n"
        f"{dec_to_str(7)}\n\n\n"
    ))
    suite.add("10_format", "tab_padded_header", (
        f"\t\t2\t\n{dec_to_str(1000)}\n{dec_to_str(999)}\n"
        f"{ALL_BLUE_STR}\n{ALL_RED_STR}\n"
    ))

    state_pairs = []
    for rep in range(100):
        state_pairs.extend([
            (ALL_RED_STR, ALL_BLUE_STR),
            (dec_to_str(ALL_RED_DEC - 1 - rep), dec_to_str(rep)),
            (dec_to_str(500 + rep), dec_to_str(500 + rep)),
            (dec_to_str(100 + rep), dec_to_str(200 + rep)),
            (dec_to_str(ALL_RED_DEC - 2), ALL_RED_STR),
        ])
    suite.add("11_state", "repeated_mixed_500", format_case(state_pairs))
    suite.add("11_state", "alternating_end_states", format_case([
        (ALL_RED_STR, ALL_RED_STR),
        (ALL_BLUE_STR, ALL_BLUE_STR),
        (ALL_RED_STR, dec_to_str(1)),
        (dec_to_str(1), ALL_RED_STR),
        (dec_to_str(ALL_RED_DEC - 1), dec_to_str(0)),
        (dec_to_str(0), dec_to_str(ALL_RED_DEC - 1)),
    ] * 25))

    decimal_diffs = [
        0, 1, 2, 9, 10, 11, 99, 100, 101,
        999999999, 1000000000, 1000000001,
        (1 << 31) - 1, 1 << 31, (1 << 32) - 1, 1 << 32,
        (1 << 53) - 1, 1 << 53,
        10**18 - 1, 10**18, 10**18 + 1,
        (1 << 63) - 1, 1 << 63, (1 << 63) + 1,
        10**19 - 1, 10**19, 10**19 + 1,
        MAX_DIFF - 1, MAX_DIFF,
    ]
    suite.add("12_numeric", "decimal_digit_boundaries", format_case([
        (dec_to_str(ALL_RED_DEC - 1), dec_to_str(ALL_RED_DEC - 1 - d))
        for d in decimal_diffs
    ]))
    suite.add("12_numeric", "near_zero_and_top_diffs", format_case([
        (dec_to_str(d), dec_to_str(0)) for d in decimal_diffs if d < ALL_RED_DEC
    ]))

    long_pairs = []
    for i in range(MAX_CASES):
        if i % 3 == 0:
            s_val = ALL_RED_DEC - 1 - (i % 500)
            g_val = i % 500
        elif i % 3 == 1:
            s_val = i % 500
            g_val = ALL_RED_DEC - 1 - (i % 500)
        else:
            s_val = (1 << (1 + (i % 63)))
            g_val = s_val - 1
        long_pairs.append((dec_to_str(s_val), dec_to_str(g_val)))
    suite.add("13_long_run", "t20000_sustained", format_case(long_pairs))

    extreme_pairs = []
    for i in range(MAX_CASES):
        m = i & 7
        if m == 0:
            pair = (dec_to_str(ALL_RED_DEC - 1), dec_to_str(0))
        elif m == 1:
            pair = (dec_to_str(ALL_RED_DEC - 1), dec_to_str(1))
        elif m == 2:
            pair = (dec_to_str(1 << 63), dec_to_str(0))
        elif m == 3:
            pair = (dec_to_str((1 << 63) + 1), dec_to_str(0))
        elif m == 4:
            pair = (ALL_RED_STR, ALL_RED_STR)
        elif m == 5:
            pair = (ALL_BLUE_STR, ALL_RED_STR)
        elif m == 6:
            pair = (ALL_RED_STR, ALL_BLUE_STR)
        else:
            pair = (ALL_BLUE_STR, ALL_BLUE_STR)
        extreme_pairs.append(pair)
    suite.add("14_extreme", "t20000_combined_maxima", format_case(extreme_pairs))

    crlf_body = (
        f"00003\r\n"
        f"{dec_to_str(200)}\r\n"
        f"{dec_to_str(195)}\r\n"
        f"{ALL_RED_STR}\r\n"
        f"{dec_to_str(10)}\r\n"
        f"{dec_to_str(ALL_RED_DEC - 1)}\r\n"
        f"{dec_to_str(0)}\r\n"
    )
    suite.add("15_envelope", "crlf_and_leading_zeros", crlf_body, raw=True, expected=oracle(crlf_body))
    no_eof_nl = (
        f"2\n"
        f"{dec_to_str(50)}\n"
        f"{dec_to_str(42)}\n"
        f"{dec_to_str(42)}\n"
        f"{dec_to_str(50)}"
    )
    suite.add("15_envelope", "no_trailing_newline", no_eof_nl, raw=True, expected=oracle(no_eof_nl))
    leading_ws_tabs = (
        f"\t  \n002  \t\r\n"
        f"  {dec_to_str(ALL_RED_DEC - 1)}  \r\n"
        f"\t{dec_to_str(10**19)}\t\r\n"
        f"{dec_to_str(9)}\r\n"
        f"{dec_to_str(9)}"
    )
    suite.add("15_envelope", "tabs_spaces_crlf_no_eof", leading_ws_tabs, raw=True, expected=oracle(leading_ws_tabs))

    suite.skip("16_recursion", "Closed-form 64-bit unsigned subtraction needs no recursion or deep chain traversal.")
    suite.skip("17_memory", "Fixed 64-crystal state uses O(1) memory with only a streaming I/O buffer per case.")
    suite.skip("18_precision", "Exact 64-bit integer subtraction has no floating-point rounding or approximation error.")
    suite.skip("19_collision", "Direct bit-mask comparison uses no hashing, map, or keyed lookup structure.")
    suite.skip("20_heuristic_trap", "Unique deterministic laser transition leaves no branching or greedy choice to trap.")

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    main()
