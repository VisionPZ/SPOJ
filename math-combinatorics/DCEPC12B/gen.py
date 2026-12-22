#!/usr/bin/env python3
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


def retrograde_values(length):
    state_count = 1 << length
    infinity = 10 ** 9
    distance = [infinity] * state_count
    for _ in range(state_count + 4):
        next_distance = [infinity] * state_count
        for start_state in range(state_count):
            def play(pos, out_state):
                if pos == length:
                    if out_state == 0:
                        return 1
                    if distance[out_state] >= infinity:
                        return infinity
                    return 1 + distance[out_state]
                zero_val = play(pos + 1, out_state)
                one_val = play(pos + 1, out_state | (1 << pos))
                if (start_state >> pos) & 1:
                    return zero_val if zero_val < one_val else one_val
                return zero_val if zero_val > one_val else one_val
            next_distance[start_state] = play(0, 0)
        if next_distance == distance:
            break
        distance = next_distance
    return distance


SMALL_TABLES = {length: retrograde_values(length) for length in range(1, 6)}


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    assert 1 <= case_count <= 20
    lines = []
    for index in range(case_count):
        bit_string = tokens[1 + index]
        length = len(bit_string)
        assert 1 <= length <= 50
        assert set(bit_string).issubset({"0", "1"})
        value = int(bit_string, 2)
        if length in SMALL_TABLES:
            scans = SMALL_TABLES[length][value]
        else:
            scans = (1 << length) - value
        lines.append(f"WIN {scans}")
    return "\n".join(lines) + "\n"


def format_case(strings, sep="\n", header_prefix="", line_prefix="", line_suffix="", trailing="\n"):
    parts = [f"{header_prefix}{len(strings)}"]
    for bit_string in strings:
        parts.append(f"{line_prefix}{bit_string}{line_suffix}")
    return sep.join(parts) + trailing


def from_target_scans(target_scans, length):
    assert 1 <= target_scans <= (1 << length)
    value = (1 << length) - target_scans
    return format(value, f"0{length}b")


def self_check():
    for length, table in SMALL_TABLES.items():
        for value in range(1 << length):
            assert table[value] == (1 << length) - value
    assert oracle("2\n1\n10\n") == "WIN 1\nWIN 2\n"
    assert oracle("4\n0\n00\n01\n000\n") == "WIN 2\nWIN 4\nWIN 3\nWIN 8\n"
    assert oracle("2\n" + ("0" * 50) + "\n" + ("1" * 50) + "\n") == "WIN 1125899906842624\nWIN 1\n"


def build_random_block(rng, per_seed):
    count = min(20, max(1, per_seed))
    strings = []
    for idx in range(count):
        if idx < 4:
            length = rng.randint(1, 8)
        elif idx < 12:
            length = rng.randint(9, 35)
        else:
            length = rng.randint(36, 50)
        if rng.random() < 0.15:
            bit = "0" if rng.random() < 0.5 else "1"
            lead_len = rng.randint(1, length - 1) if length > 1 else length
            tail = "".join(rng.choice("01") for _ in range(length - lead_len))
            strings.append(bit * lead_len + tail)
        else:
            strings.append("".join(rng.choice("01") for _ in range(length)))
    return format_case(strings)


def main():
    self_check()
    suite = Suite(
        "DCEPC12B",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=1023,
        max_output_bytes=420,
    )

    suite.sample("2\n1\n10\n")

    suite.add("02_tiny", "single_zero", format_case(["0"]))
    suite.add("02_tiny", "single_one", format_case(["1"]))
    suite.add("02_tiny", "pair_all", format_case(["00", "01", "10", "11"]))
    suite.add("02_tiny", "len3_edges", format_case(["000", "001", "010", "100", "110", "111"]))

    suite.add("03_boundary", "len50_extremes", format_case([
        "0" * 50,
        "1" * 50,
        "0" + "1" * 49,
        "1" + "0" * 49,
        "1" * 49 + "0",
        "0" * 49 + "1",
    ]))
    suite.add("03_boundary", "word_widths", format_case([
        "0" * 30,
        "0" * 31,
        "0" * 32,
        "0" * 33,
        "0" * 48,
        "0" * 49,
        "0" * 50,
        "1" * 31,
        "1" * 32,
        "1" * 33,
    ]))
    suite.add("03_boundary", "base1e9_rollover_32", format_case([
        from_target_scans(999999998, 32),
        from_target_scans(999999999, 32),
        from_target_scans(1000000000, 32),
        from_target_scans(1000000001, 32),
        from_target_scans(1000000005, 32),
        from_target_scans(1999999999, 32),
        from_target_scans(2000000000, 32),
        from_target_scans(2000000001, 32),
    ]))
    suite.add("03_boundary", "base1e9_rollover_50", format_case([
        from_target_scans(999999999, 50),
        from_target_scans(1000000000, 50),
        from_target_scans(1000000001, 50),
        from_target_scans(1000000000000, 50),
        from_target_scans(1000000000000000, 50),
        from_target_scans(1000000000000001, 50),
        from_target_scans(1000000000000999, 50),
    ]))
    suite.add("03_boundary", "max_t_ascending_len", format_case([
        "0" * length for length in range(31, 51)
    ]))

    suite.add("04_structured", "alternating", format_case([
        "01" * 25,
        "10" * 25,
        "01" * 24 + "0",
        "10" * 24 + "1",
        "0011" * 12 + "00",
        "1100" * 12 + "11",
    ]))
    suite.add("04_structured", "halves", format_case([
        "0" * k + "1" * (50 - k) for k in range(5, 50, 5)
    ]))
    suite.add("04_structured", "reverse_halves", format_case([
        "1" * k + "0" * (50 - k) for k in range(5, 50, 5)
    ]))
    suite.add("04_structured", "single_zero_sweep", format_case([
        "1" * k + "0" + "1" * (49 - k) for k in range(0, 50, 3)
    ]))

    suite.add("05_adversarial", "carry_chains", format_case([
        "1" * 49 + "0",
        "0" + "1" * 48 + "0",
        "0" * 25 + "1" * 25,
        from_target_scans(10 ** 9, 50),
        from_target_scans(2 * 10 ** 9, 50),
        from_target_scans(10 ** 12, 50),
        from_target_scans(10 ** 15, 50),
        from_target_scans(1125899000000000, 50),
    ]))
    suite.add("05_adversarial", "single_one_sweep", format_case([
        "0" * k + "1" + "0" * (49 - k) for k in range(0, 50, 3)
    ]))
    suite.add("05_adversarial", "padded_zero_clusters", format_case([
        from_target_scans(k * 1000000000 + offset, 50)
        for k in (1, 2, 5, 1000)
        for offset in (0, 1, 7, 999999999)
    ]))

    suite.random_cases(build_random_block, seeds=32, per_seed=20)

    suite.add("07_exhaustive", "len_1_to_3", format_case(
        [format(v, f"0{length}b") for length in (1, 2, 3) for v in range(1 << length)]
    ))
    suite.add("07_exhaustive", "len_4_all", format_case(
        [format(v, "04b") for v in range(16)]
    ))
    suite.add("07_exhaustive", "len_5_low", format_case(
        [format(v, "05b") for v in range(16)]
    ))
    suite.add("07_exhaustive", "len_5_high", format_case(
        [format(v, "05b") for v in range(16, 32)]
    ))

    suite.add("08_max_input", "twenty_len50_mixed", format_case([
        format((v * 0x2492492492492) & ((1 << 50) - 1), "050b")
        for v in range(1, 21)
    ]))

    suite.add("09_max_output", "twenty_len50_zeros", format_case(["0" * 50] * 20))

    suite.add("10_format", "blank_lines", "3\n\n001\n\n1010\n\n111\n")
    suite.add("10_format", "spaces_around", "  3  \n  010  \n\t1100\t\n   00000   \n")
    suite.add("10_format", "crlf_lines", "4\r\n1\r\n10\r\n01\r\n00\r\n", raw=True, expected="WIN 1\nWIN 2\nWIN 3\nWIN 4\n")
    suite.add("10_format", "leading_zeros_t_and_s", "04\n00001\n00000\n0111\n00010\n")

    suite.add("11_state", "max_then_min_alternating", format_case(
        ["0" * 50, "1"] * 10
    ))
    suite.add("11_state", "all_identical_zeros", format_case(["0" * 35] * 20))
    suite.add("11_state", "decreasing_lengths", format_case(
        ["0" * length for length in range(50, 30, -1)]
    ))

    suite.add("12_numeric", "powers_of_two", format_case([
        from_target_scans(1 << exp, 50) for exp in (1, 10, 20, 29, 30, 31, 32, 33, 40, 48, 49, 50)
    ]))
    suite.add("12_numeric", "mersenne_values", format_case([
        from_target_scans((1 << exp) - 1, 50) for exp in (2, 16, 30, 31, 32, 33, 40, 48, 49, 50)
    ]))
    suite.add("12_numeric", "multiples_of_1e9", format_case([
        from_target_scans(k * 1000000000, 50) for k in (1, 2, 3, 10, 100, 1000, 10000, 100000, 1000000, 1125899)
    ]))

    suite.add("13_long_run", "twenty_alternating_50", format_case(
        [("01" * 25 if idx % 2 == 0 else "10" * 25) for idx in range(20)]
    ))
    suite.add("13_long_run", "twenty_padded_50", format_case(
        [from_target_scans(1125899000000000 - idx * 100000000 + 17, 50) for idx in range(20)]
    ))

    suite.add("14_extreme", "combined_maxima", format_case([
        "0" * 50,
        "1" * 50,
        "0" + "1" * 49,
        "1" + "0" * 49,
        "01" * 25,
        "10" * 25,
        from_target_scans(1000000000, 50),
        from_target_scans(999999999, 50),
        from_target_scans(1000000001, 50),
        from_target_scans((1 << 32), 50),
        from_target_scans((1 << 32) - 1, 50),
        from_target_scans((1 << 32) + 1, 50),
        from_target_scans(1000000000000, 50),
        from_target_scans(1000000000000000, 50),
        from_target_scans(1125899000000000, 50),
        from_target_scans(1125899906842623, 50),
        "0" * 25 + "1" * 25,
        "1" * 25 + "0" * 25,
        "00001" * 10,
        "11110" * 10,
    ]))

    suite.add("15_envelope", "no_trailing_newline", "2\n001\n110", raw=True, expected="WIN 7\nWIN 2\n")
    suite.add("15_envelope", "tabs_and_blanks", "\t03\t\n\n\t 01 \t\n\r\n   10\r\n00\t", raw=True, expected="WIN 3\nWIN 2\nWIN 4\n")
    suite.add("15_envelope", "leading_zero_header", "00020\n" + "\n".join("0" * 48 + format(i % 4, "02b") for i in range(20)) + "\n")
    suite.add("15_envelope", "crlf_max_len", "3\r\n" + ("0" * 50) + "\r\n" + ("01" * 25) + "\r\n" + ("1" * 50), raw=True, expected=f"WIN {1 << 50}\nWIN {(1 << 50) - int('01' * 25, 2)}\nWIN 1\n")

    suite.skip("16_recursion", "The problem operates on a flat binary string of length at most 50 with no recursion or graph structure.")
    suite.skip("17_memory", "The statement caps each input at 20 binary strings of length at most 50, requiring only constant working state.")
    suite.skip("18_precision", "All counts are exact nonnegative integers up to 2^50 with no floating-point numbers or rounding rules.")
    suite.skip("19_collision", "Each binary string maps independently to one integer result without hashing, maps, or key lookups.")

    suite.add("20_heuristic_trap", "leading_zeros_matter", format_case([
        "1", "01", "001", "0001", "00001",
        "10", "010", "0010", "00010",
    ]))
    suite.add("20_heuristic_trap", "not_infinite_play", format_case([
        "0", "00", "01", "010", "0101", "00101", "10010", "0000000000", "0101010101", "1010101010",
    ]))

    suite.write()


if __name__ == "__main__":
    main()
