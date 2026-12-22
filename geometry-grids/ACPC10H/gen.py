#!/usr/bin/env python3
import itertools
import math
import random
import string
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

ALPHABET = string.ascii_uppercase
MAX_INPUT_BYTES = 3_700_000
MAX_OUTPUT_BYTES = 3_250_000


def simulate_step_by_step(seconds, initial):
    beans = list(initial)
    size = len(beans)
    jump_counts = {letter: 0 for letter in beans}
    for second in range(1, seconds + 1):
        least = min(jump_counts.values())
        chosen_pos = 0
        for idx, letter in enumerate(beans):
            if jump_counts[letter] == least:
                chosen_pos = idx
                break
        chosen_letter = beans[chosen_pos]
        jump_counts[chosen_letter] += 1
        pos = chosen_pos
        for _ in range(second):
            if pos == size - 1:
                beans = [beans[size - 1]] + beans[: size - 1]
                pos = 0
            else:
                beans[pos], beans[pos + 1] = beans[pos + 1], beans[pos]
                pos += 1
    return "".join(beans)


def compose(left_perm, right_perm):
    return [left_perm[idx] for idx in right_perm]


def power_perm(base_perm, exponent):
    size = len(base_perm)
    result = list(range(size))
    current = list(base_perm)
    remaining = exponent
    while remaining > 0:
        if remaining & 1:
            result = compose(result, current)
        current = compose(current, current)
        remaining >>= 1
    return result


def build_oracle_tables():
    tables = {}
    for size in range(1, 27):
        identity = [chr(ord("A") + idx) for idx in range(size)]
        partials = []
        for rem in range(size + 1):
            text = simulate_step_by_step(rem, identity)
            partials.append([ord(ch) - ord("A") for ch in text])
        tables[size] = partials
    return tables


ORACLE_TABLES = build_oracle_tables()


def solve_by_matrix_power(seconds, initial):
    size = len(initial)
    if seconds <= 60:
        return simulate_step_by_step(seconds, initial)
    partials = ORACLE_TABLES[size]
    round_perm = partials[size]
    rounds = seconds // size
    rem = seconds % size
    powered = power_perm(round_perm, rounds)
    combined = compose(powered, partials[rem])
    return "".join(initial[idx] for idx in combined)


def verify_oracle():
    assert simulate_step_by_step(3, "ABCD") == "CABD"
    assert simulate_step_by_step(13, "ACM") == "CAM"
    assert solve_by_matrix_power(1, "Z") == "Z"
    assert solve_by_matrix_power(26, ALPHABET) == simulate_step_by_step(26, ALPHABET)
    for size in range(1, 9):
        sample_str = ALPHABET[:size]
        for seconds in (1, size - 1 or 1, size, size + 1, 2 * size + 3, 61, 85):
            direct = simulate_step_by_step(seconds, sample_str)
            partials = ORACLE_TABLES[size]
            combined = compose(power_perm(partials[size], seconds // size), partials[seconds % size])
            fast = "".join(sample_str[idx] for idx in combined)
            assert direct == fast, f"mismatch size={size} s={seconds}: {direct} != {fast}"


def oracle(text):
    tokens = text.split()
    output_lines = []
    pos = 0
    case_index = 0
    while pos < len(tokens):
        seconds = int(tokens[pos])
        pos += 1
        if seconds == 0:
            break
        initial = tokens[pos]
        pos += 1
        case_index += 1
        answer = solve_by_matrix_power(seconds, initial)
        output_lines.append(f"{case_index}. {answer}")
    return "\n".join(output_lines) + "\n" if output_lines else ""


def round_order(size):
    perm = ORACLE_TABLES[size][size]
    visited = [False] * size
    order = 1
    for start in range(size):
        if not visited[start]:
            current = start
            length = 0
            while not visited[current]:
                visited[current] = True
                current = perm[current]
                length += 1
            order = math.lcm(order, length)
    return order


def format_cases(pairs):
    return "\n".join(f"{seconds} {label}" for seconds, label in pairs) + "\n0"


def shuffled_alphabet(rng, size):
    chars = rng.sample(ALPHABET, size)
    return "".join(chars)


def make_random_block(rng, per_seed):
    pairs = []
    for idx in range(per_seed):
        if idx % 5 == 0:
            size = rng.randint(1, 5)
        elif idx % 5 == 1:
            size = 26
        else:
            size = rng.randint(1, 26)
        choice = rng.randint(0, 3)
        if choice == 0:
            seconds = rng.randint(1, 100)
        elif choice == 1:
            seconds = rng.randint(1, 100_000)
        else:
            seconds = rng.randint(1, 999_999_999)
        pairs.append((seconds, shuffled_alphabet(rng, size)))
    return format_cases(pairs)


def make_exhaustive_cases():
    items = []
    for size in (1, 2, 3, 4):
        base = ALPHABET[:size]
        pairs = [(seconds, base) for seconds in range(1, size * 4 + 1)]
        items.append((f"n{size}", format_cases(pairs)))
    perm_pairs = []
    for perm in itertools.permutations("ABC"):
        word = "".join(perm)
        for seconds in range(1, 10):
            perm_pairs.append((seconds, word))
    items.append(("perm3", format_cases(perm_pairs)))
    return items


def main():
    verify_oracle()
    suite = Suite(
        "ACPC10H",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("3 ABCD\n13 ACM\n0")

    suite.add("02_tiny", "single_one", format_cases([(1, "A"), (2, "Z")]))
    suite.add("02_tiny", "single_max", format_cases([(26, "M"), (999_999_999, "Q")]))
    suite.add("02_tiny", "two_small", format_cases([(1, "AB"), (2, "AB"), (3, "AB"), (4, "AB")]))
    suite.add("02_tiny", "two_large", format_cases([(5, "BA"), (999_999_998, "CD"), (999_999_999, "ZY")]))

    suite.add("03_boundary", "t_one_all", format_cases([(1, ALPHABET[:size]) for size in range(1, 27)]))
    suite.add("03_boundary", "t_n_minus_1", format_cases([(max(1, size - 1), ALPHABET[:size]) for size in range(2, 27)]))
    suite.add("03_boundary", "t_n_exact", format_cases([(size, ALPHABET[:size]) for size in range(1, 27)]))
    suite.add("03_boundary", "t_n_plus_1", format_cases([(size + 1, ALPHABET[:size]) for size in range(1, 27)]))
    suite.add("03_boundary", "t_max_all", format_cases([(999_999_998, ALPHABET[:size]) for size in range(1, 27)] + [(999_999_999, ALPHABET[:size]) for size in range(1, 27)]))

    asc_pairs = [(seconds, ALPHABET[:size]) for size in (4, 8, 13, 20, 26) for seconds in (size - 1, size, size + 1, 123_456_789)]
    desc_pairs = [(seconds, ALPHABET[:size][::-1]) for size in (4, 8, 13, 20, 26) for seconds in (size - 1, size, size + 1, 987_654_321)]
    alt_pairs = [(seconds, "".join(ALPHABET[i] for i in range(0, size, 2)) + "".join(ALPHABET[i] for i in range(1, size, 2))) for size in (4, 8, 13, 20, 26) for seconds in (size * 2 + 1, size * 3 + 2, 123_456_789)]
    rot_pairs = [(size * 5 + shift, ALPHABET[shift:] + ALPHABET[:shift]) for shift in range(26) for size in (26,)]
    suite.add("04_structured", "sorted", format_cases(asc_pairs))
    suite.add("04_structured", "reversed", format_cases(desc_pairs))
    suite.add("04_structured", "alternating", format_cases(alt_pairs))
    suite.add("04_structured", "rotated", format_cases(rot_pairs))

    orders = [(round_order(size), size) for size in range(1, 27)]
    orders.sort(reverse=True)
    for rank, (order, size) in enumerate(orders[:3]):
        word = ALPHABET[:size]
        pairs = []
        for rounds in (0, 1, order - 1 if order > 1 else 1, order, order + 1, (999_999_999 // (size * order)) * order):
            for rem in (0, 1, size // 2, size - 1):
                seconds = rounds * size + rem
                if 1 <= seconds <= 999_999_999:
                    pairs.append((seconds, word))
        suite.add("05_adversarial", f"max_order_{rank}", format_cases(pairs))
    all_rem_pairs = [(999_999_999 - rem, ALPHABET) for rem in range(26)] + [(999_999_999 - rem, ALPHABET[:25]) for rem in range(25)]
    suite.add("05_adversarial", "all_rems_large", format_cases(all_rem_pairs))

    suite.random_cases(make_random_block, seeds=32, per_seed=50)
    suite.exhaustive_cases(make_exhaustive_cases)

    max_input_lines = []
    for idx in range(100_000):
        seconds = 999_999_999 - (idx % 100_000)
        shift = idx % 26
        word = ALPHABET[shift:] + ALPHABET[:shift]
        max_input_lines.append(f"{seconds} {word}")
    max_input_lines.append("0")
    suite.add("08_max_input", "hundred_k_max", "\n".join(max_input_lines))

    max_output_lines = []
    for idx in range(100_000):
        seconds = 500_000_000 + idx
        shift = (idx * 7) % 26
        word = ALPHABET[shift:] + ALPHABET[:shift]
        max_output_lines.append(f"{seconds} {word}")
    max_output_lines.append("0")
    suite.add("09_max_output", "hundred_k_out", "\n".join(max_output_lines))

    suite.add("10_format", "extra_spaces", "\n  3    ABCD  \n  13    ACM  \n  1   Z  \n   0   \n")
    suite.add("10_format", "tabs_and_blanks", "\n\n\t7\tABCDEFG\t\n\n\t19\tZYXWV\n\n\t0\n")
    suite.add("10_format", "leading_trailing", "   15 ABCDEF\n   20   XYZ   \n0   \n")

    state_pairs = []
    pattern_words = [ALPHABET, "A", ALPHABET[:13], "ABCD", "ACM", "ZYXWVUTSRQPONMLKJIHGFEDCBA", "Q", "AB"]
    for idx in range(1000):
        word = pattern_words[idx % len(pattern_words)]
        seconds = (idx * 997 + 1) % 999_999_999 or 1
        state_pairs.append((seconds, word))
    suite.add("11_state", "mixed_reset", format_cases(state_pairs))

    suite.add("12_numeric", "pow2_minus_1", format_cases([((1 << bit) - 1, ALPHABET[: (bit % 26) + 1]) for bit in range(1, 30)]))
    suite.add("12_numeric", "pow2_exact", format_cases([(1 << bit, ALPHABET[: (bit % 26) + 1]) for bit in range(1, 30)]))
    suite.add("12_numeric", "pow2_plus_1", format_cases([((1 << bit) + 1, ALPHABET[: (bit % 26) + 1]) for bit in range(1, 30) if (1 << bit) + 1 < 1_000_000_000]))

    long_run_lines = []
    for idx in range(50_000):
        seconds = 900_000_000 + idx * 13
        if seconds > 999_999_999:
            seconds = 1 + (seconds % 999_999_998)
        shift = idx % 26
        word = ALPHABET[shift:] + ALPHABET[:shift]
        long_run_lines.append(f"{seconds} {word}")
    long_run_lines.append("0")
    suite.add("13_long_run", "fifty_k_full", "\n".join(long_run_lines))

    extreme_lines = []
    rng_ext = random.Random(20261010)
    for idx in range(100_000):
        seconds = 999_999_999 if idx % 2 == 0 else 999_999_998
        shift = idx % 26
        base = ALPHABET[shift:] + ALPHABET[:shift]
        if idx % 10 == 0:
            base = "".join(rng_ext.sample(ALPHABET, 26))
        extreme_lines.append(f"{seconds} {base}")
    extreme_lines.append("0")
    suite.add("14_extreme", "combined_max", "\n".join(extreme_lines))

    suite.add("15_envelope", "leading_zeros", "00003 ABCD\n000000013 ACM\n000999999999 ABCDEFGHIJKLMNOPQRSTUVWXYZ\n000\n")
    envelope_text = "00005 ABCDE\r\n000000026\tZYXWVUTSRQPONMLKJIHGFEDCBA  \r\n000123456789 QWERTY\r\n0"
    suite.add("15_envelope", "crlf_no_eof_nl", envelope_text, raw=True)

    suite.skip("16_recursion", "Statement defines a flat line of at most 26 distinct uppercase letters with no tree, graph, or recursive structure.")
    suite.skip("17_memory", "Statement restricts S to distinct uppercase letters A..Z, bounding every test state to at most 26 bytes.")
    suite.skip("18_precision", "Statement uses only exact discrete letter permutations and integer second counts T < 10^9 with no floating point.")
    suite.skip("19_collision", "Statement requires deterministic simulation of at most 26 distinct uppercase letters with no hashing or key collisions.")
    suite.skip("20_heuristic_trap", "Statement uniquely specifies which bean jumps at every second, leaving no optimization or greedy choice.")

    suite.write()


if __name__ == "__main__":
    main()
