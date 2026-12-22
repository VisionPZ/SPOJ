import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_INPUT_BYTES = 19_200_000
MAX_OUTPUT_BYTES = 6_400_000
MAX_LINE_COUNT = 666_666
MAX_LENGTH = 10**18
MAX_MOD = 10**9
TWO_29 = 1 << 29
SEVEN_10 = 7**10

QUOTIENT_MATRIX = (
    (0, 2, 0, 0, 0, 0),
    (1, 0, 1, 1, 0, 0),
    (0, 1, 1, 0, 1, 0),
    (0, 2, 0, 0, 2, 0),
    (0, 0, 1, 1, 1, 1),
    (0, 0, 0, 0, 2, 2),
)
ORBIT_WEIGHTS = (4, 8, 8, 4, 8, 4)


def grid_dp_count(length):
    counts = [1] * 36
    for _ in range(length - 1):
        updated = [0] * 36
        for row in range(6):
            row_offset = row * 6
            for col in range(6):
                total = 0
                if row > 0:
                    total += counts[row_offset - 6 + col]
                if row < 5:
                    total += counts[row_offset + 6 + col]
                if col > 0:
                    total += counts[row_offset + col - 1]
                if col < 5:
                    total += counts[row_offset + col + 1]
                updated[row_offset + col] = total
        counts = updated
    return sum(counts)


def mat_mul_6(left, right, modulus):
    result = []
    for row in range(6):
        left_row = left[row]
        out_row = [0] * 6
        for mid in range(6):
            factor = left_row[mid]
            if factor:
                right_row = right[mid]
                out_row[0] += factor * right_row[0]
                out_row[1] += factor * right_row[1]
                out_row[2] += factor * right_row[2]
                out_row[3] += factor * right_row[3]
                out_row[4] += factor * right_row[4]
                out_row[5] += factor * right_row[5]
        result.append(tuple(val % modulus for val in out_row))
    return tuple(result)


def mat_pow_6(steps, modulus):
    acc = (
        (1, 0, 0, 0, 0, 0),
        (0, 1, 0, 0, 0, 0),
        (0, 0, 1, 0, 0, 0),
        (0, 0, 0, 1, 0, 0),
        (0, 0, 0, 0, 1, 0),
        (0, 0, 0, 0, 0, 1),
    )
    base = QUOTIENT_MATRIX
    exp = steps
    while exp > 0:
        if exp & 1:
            acc = mat_mul_6(acc, base, modulus)
        exp >>= 1
        if exp > 0:
            base = mat_mul_6(base, base, modulus)
    return acc


def count_walks_mod(length, modulus):
    mat = mat_pow_6(length - 1, modulus)
    total = 0
    for row in range(6):
        row_sum = mat[row][0] + mat[row][1] + mat[row][2] + mat[row][3] + mat[row][4] + mat[row][5]
        total += ORBIT_WEIGHTS[row] * row_sum
    return total % modulus


def walk_state_sequence(start_length, count, modulus):
    mat = mat_pow_6(start_length - 1, modulus)
    state = [
        (mat[0][col] * 4 + mat[1][col] * 8 + mat[2][col] * 8 +
         mat[3][col] * 4 + mat[4][col] * 8 + mat[5][col] * 4) % modulus
        for col in range(6)
    ]
    answers = [0] * count
    answers[0] = (state[0] + state[1] + state[2] + state[3] + state[4] + state[5]) % modulus
    s0, s1, s2, s3, s4, s5 = state
    for idx in range(1, count):
        n0 = s1 % modulus
        n1 = (s0 * 2 + s2 + s3 * 2) % modulus
        n2 = (s1 + s2 + s4) % modulus
        n3 = (s1 + s4) % modulus
        n4 = (s2 + s3 * 2 + s4 + s5 * 2) % modulus
        n5 = (s4 + s5 * 2) % modulus
        s0, s1, s2, s3, s4, s5 = n0, n1, n2, n3, n4, n5
        answers[idx] = (s0 + s1 + s2 + s3 + s4 + s5) % modulus
    return answers


def verify_oracle():
    assert grid_dp_count(1) == 36
    assert grid_dp_count(2) == 120
    assert grid_dp_count(3) == 416
    assert count_walks_mod(1, 10) == 6
    assert count_walks_mod(2, 100) == 20
    assert count_walks_mod(987654321123456789, 1000000000) == 831617808
    for length in range(1, 12):
        exact = grid_dp_count(length)
        assert count_walks_mod(length, 10**9) == exact
    seq_check = walk_state_sequence(10, 10, 999999937)
    for offset in range(10):
        assert seq_check[offset] == count_walks_mod(10 + offset, 999999937)


def oracle(text):
    tokens = re.findall(r"\d+", text)
    assert len(tokens) % 2 == 0
    lines = []
    for idx in range(0, len(tokens), 2):
        length = int(tokens[idx])
        modulus = int(tokens[idx + 1])
        lines.append(str(count_walks_mod(length, modulus)))
    return "\n".join(lines) + ("\n" if lines else "")


def format_pairs(pairs):
    return "".join(f"{length} {modulus}\n" for length, modulus in pairs)


def build_block_stream(total_lines, start_length, moduli):
    num_mods = len(moduli)
    chunk_size = total_lines // num_mods
    remainder = total_lines % num_mods
    input_parts = []
    output_parts = []
    cursor = start_length
    for idx, modulus in enumerate(moduli):
        count = chunk_size + (1 if idx < remainder else 0)
        seq = walk_state_sequence(cursor, count, modulus)
        for offset in range(count):
            input_parts.append(f"{cursor + offset} {modulus}\n")
            output_parts.append(f"{seq[offset]}\n")
        cursor += count
    return "".join(input_parts), "".join(output_parts)


def make_random_block(rng, per_seed):
    pairs = []
    for idx in range(per_seed):
        if idx % 10 == 0:
            length = rng.randint(1, 40)
            modulus = rng.randint(2, 100)
        elif idx % 10 == 1:
            length = rng.randint(MAX_LENGTH - 10**6, MAX_LENGTH)
            modulus = rng.randint(TWO_29 - 100, MAX_MOD)
        elif idx % 10 == 2:
            length = rng.randint(1, MAX_LENGTH)
            modulus = 7 * rng.randint(1, MAX_MOD // 7)
        elif idx % 10 == 3:
            length = rng.randint(1, MAX_LENGTH)
            modulus = 2 * rng.randint(1, MAX_MOD // 2)
        else:
            length = rng.randint(1, MAX_LENGTH)
            modulus = rng.randint(2, MAX_MOD)
        pairs.append((length, modulus))
    return format_pairs(pairs)


def make_exhaustive_cases():
    pairs = []
    for length in range(1, 11):
        for modulus in range(2, 16):
            pairs.append((length, modulus))
    yield "small_grid", format_pairs(pairs)
    seven_pairs = []
    for length in range(1, 45):
        seven_pairs.append((length, 7))
        seven_pairs.append((length, 49))
    yield "mod7_cycle", format_pairs(seven_pairs)


def main():
    verify_oracle()
    suite = Suite(
        "SPPC",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample("1 10\n2 100\n987654321123456789 1000000000\n")

    suite.add("02_tiny", "min_single", "1 2\n")
    suite.add("02_tiny", "min_pair", "1 2\n1 3\n2 2\n2 3\n3 2\n3 3\n")
    suite.add("02_tiny", "tiny_powers", format_pairs([
        (1, 4), (1, 7), (1, 8), (2, 4), (2, 7), (2, 8),
        (3, 4), (3, 7), (3, 8), (4, 8), (4, 16), (5, 16),
    ]))

    boundary_mods = [
        2, 3, 4, 5, 6, 7, 8, 9, 14, 16, 21, 32, 49, 64, 98, 343, 2401,
        TWO_29 - 1, TWO_29, TWO_29 + 1, 1 << 28,
        SEVEN_10, 2 * SEVEN_10, 3 * SEVEN_10,
        MAX_MOD - 63, MAX_MOD - 1, MAX_MOD,
    ]
    boundary_lengths = [1, 2, 3, 28, 29, 30, 42, 43, MAX_LENGTH - 2, MAX_LENGTH - 1, MAX_LENGTH]
    suite.add("03_boundary", "all_extremes", format_pairs([
        (length, modulus) for length in boundary_lengths for modulus in boundary_mods
    ]))
    suite.add("03_boundary", "threshold_split", format_pairs([
        (10**18 - offset, TWO_29 - 3 + offset) for offset in range(10)
    ]))

    suite.add("04_structured", "powers_of_two", format_pairs([
        (1 << shift, 1 << mod_shift) for shift in range(0, 60) for mod_shift in (1, 4, 10, 20, 29)
    ]))
    suite.add("04_structured", "powers_of_seven", format_pairs([
        (7**exp, 7**mod_exp) for exp in range(0, 22) for mod_exp in range(1, 11)
    ]))
    suite.add("04_structured", "alternating", format_pairs([
        (1 if idx % 2 == 0 else MAX_LENGTH - idx, 2 if idx % 2 == 0 else MAX_MOD - idx)
        for idx in range(200)
    ]))
    suite.add("04_structured", "consecutive_mod42", format_pairs([
        (42 * idx + 1, 7 * (idx + 1)) for idx in range(1, 120)
    ]))

    rng_adv = random.Random(20261337)
    adv_pairs = []
    for idx in range(500):
        high_bits = ((1 << 60) - 1) - (idx * 7919)
        if high_bits > MAX_LENGTH:
            high_bits = MAX_LENGTH - idx
        modulus = rng_adv.randint(TWO_29 + 1, MAX_MOD) | 1
        adv_pairs.append((high_bits, modulus))
    suite.add("05_adversarial", "odd_high_bits", format_pairs(adv_pairs))
    suite.add("05_adversarial", "heavy_seven_and_two", format_pairs([
        (MAX_LENGTH - idx, mult * SEVEN_10) for idx in range(100) for mult in (1, 2, 3)
    ] + [
        (MAX_LENGTH - idx, TWO_29) for idx in range(100)
    ] + [
        (29 - idx, TWO_29) for idx in range(29)
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive_cases)

    rng_mod = random.Random(20260808)
    max_in_mods = [
        MAX_MOD, MAX_MOD - 1, MAX_MOD - 63, SEVEN_10, 2 * SEVEN_10, 3 * SEVEN_10,
        TWO_29, TWO_29 - 1, TWO_29 + 1, 7 * 142857141, 14 * 71428569,
    ]
    while len(max_in_mods) < 120:
        cand = rng_mod.randint(TWO_29 + 1, MAX_MOD) | 1
        if cand not in max_in_mods:
            max_in_mods.append(cand)
    max_in_text, max_in_out = build_block_stream(MAX_LINE_COUNT, MAX_LENGTH - MAX_LINE_COUNT + 1, max_in_mods)
    suite.add("08_max_input", "full_666666", max_in_text, expected=max_in_out, raw=True)

    max_out_mods = [MAX_MOD - idx * 2 - 1 for idx in range(120)]
    max_out_text, max_out_expected = build_block_stream(
        MAX_LINE_COUNT, MAX_LENGTH - 2 * MAX_LINE_COUNT, max_out_mods
    )
    suite.add("09_max_output", "full_666666_high_mod", max_out_text, expected=max_out_expected, raw=True)

    suite.add("10_format", "blank_and_spaces", "\n  1   10  \n\n\n2\t100\n   987654321123456789    1000000000   \n\n")
    suite.add("10_format", "crlf_pairs", "1 10\r\n2 100\r\n3 1000\r\n987654321123456789 1000000000\r\n", raw=False)
    suite.add("10_format", "repeated_sample", "1 10\n2 100\n987654321123456789 1000000000\n" * 20)

    state_pairs = []
    for _ in range(5):
        state_pairs.extend([
            (1, 2), (MAX_LENGTH, MAX_MOD), (MAX_LENGTH - 1, SEVEN_10),
            (5, TWO_29), (12345678901234567, 999999937), (2, 49),
            (3, 3 * SEVEN_10), (42, 14), (1, 10**9), (10**18, 2),
        ])
    suite.add("11_state", "mixed_blocks", format_pairs(state_pairs))
    suite.add("11_state", "identical_repeats", format_pairs([(987654321123456789, 999999999)] * 80))

    suite.add("12_numeric", "redc_boundaries", format_pairs([
        (length, modulus)
        for length in (1, 2, 10**18 - 1, 10**18, (1 << 59) - 1, 1 << 59)
        for modulus in (
            TWO_29 - 3, TWO_29 - 1, TWO_29, TWO_29 + 1, TWO_29 + 3,
            MAX_MOD - 2, MAX_MOD - 1, MAX_MOD,
            SEVEN_10, 2 * SEVEN_10, 3 * SEVEN_10,
            7**9, 2 * 7**9, 7**8, 49 * 10000003,
        )
    ]))
    suite.add("12_numeric", "pow2_short_steps", format_pairs([
        (length, 1 << shift) for shift in range(1, 30) for length in (1, shift, shift + 1, shift + 2)
    ]))

    long_mods = [TWO_29 + 1 + 2 * idx * 100003 for idx in range(100)]
    long_text, long_expected = build_block_stream(100_000, MAX_LENGTH - 3 * MAX_LINE_COUNT, long_mods)
    suite.add("13_long_run", "worst_odd_100k", long_text, expected=long_expected, raw=True)

    extreme_mods = [
        MAX_MOD, MAX_MOD - 1, SEVEN_10, 2 * SEVEN_10, 3 * SEVEN_10,
        TWO_29 - 1, TWO_29, TWO_29 + 1, 999999937, 7 * 142857141,
    ] + [MAX_MOD - 101 - 2 * idx for idx in range(90)]
    extreme_text, extreme_expected = build_block_stream(100_000, MAX_LENGTH - 4 * MAX_LINE_COUNT, extreme_mods)
    suite.add("14_extreme", "combined_max_100k", extreme_text, expected=extreme_expected, raw=True)

    suite.add("15_envelope", "no_trailing_nl", "1 10\n2 100\n987654321123456789 1000000000", expected="6\n20\n831617808\n", raw=True)
    suite.add("15_envelope", "leading_zeros_tabs_crlf", "0001\t0010\r\n   000002\t\t000100   \r\n\r\n000987654321123456789   001000000000", expected="6\n20\n831617808\n", raw=True)
    suite.add("15_envelope", "blank_separators", "\n\n1 10\n   \n\t\n2 100\n\n\n3 1000\n   ", expected="6\n20\n416\n", raw=True)

    suite.skip("16_recursion", "iterative modular exponentiation on a fixed 6x6 keypad; no recursive structure or tree input exists")
    suite.skip("17_memory", "streaming pair solver uses fixed constant-size buffers with no variable-size tables or graphs in the statement")
    suite.skip("18_precision", "exact integer walk counting modulo M for integer N and M; no floating-point values or rounding exist")
    suite.skip("19_collision", "independent streaming N M pairs require no hash table, dictionary, or key-collision structure")
    suite.skip("20_heuristic_trap", "exact closed-form modular recurrence count on a fixed 6x6 grid; no greedy choice or approximation exists")

    report = suite.write()
    print(f"generated {report['case_count']} cases, {report['total_input_bytes']}B in, {report['total_output_bytes']}B out")


if __name__ == "__main__":
    main()
