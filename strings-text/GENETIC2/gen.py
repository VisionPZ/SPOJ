#!/usr/bin/env python3
import itertools
import random
import string
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

SAMPLE_INPUT = """\
rkrk
abcdeABCDE
shcoOCfFHS
END
"""

MAX_CASES_TARGET = 10000
MAX_INPUT_TARGET = MAX_CASES_TARGET * 53 + 4
MAX_OUTPUT_TARGET = MAX_CASES_TARGET * 8
ALPHABET = string.ascii_lowercase


def is_opposite(first_char, second_char):
    return first_char != second_char and first_char.lower() == second_char.lower()


def invert_chain(chain):
    return [ch.swapcase() for ch in reversed(chain)]


def rotate_chain(chain, shift):
    if not chain:
        return chain
    shift %= len(chain)
    return chain[shift:] + chain[:shift]


def cut_and_paste_surgery(chain, target_letter, cut_first, cut_second):
    length = len(chain)
    rotated = rotate_chain(chain, cut_first)
    positions = [idx for idx, ch in enumerate(rotated) if ch.lower() == target_letter]
    first_pos, second_pos = positions[0], positions[1]
    rel_cut = (cut_second - cut_first) % length
    part_one = rotated[:first_pos]
    first_face = rotated[first_pos]
    part_two = rotated[first_pos + 1:rel_cut]
    part_three = rotated[rel_cut:second_pos]
    second_face = rotated[second_pos]
    part_four = rotated[second_pos + 1:]
    if first_face == second_face:
        return (
            part_two
            + [first_face]
            + part_one
            + invert_chain(part_three)
            + [first_face]
            + invert_chain(part_four)
        )
    return part_two + [first_face] + part_one + part_four + [second_face] + part_three


def remove_opposite_adjacent(chain):
    length = len(chain)
    for idx in range(length):
        next_idx = idx + 1 if idx + 1 < length else 0
        if is_opposite(chain[idx], chain[next_idx]):
            if next_idx == 0:
                return chain[1:length - 1], True
            return chain[:idx] + chain[idx + 2:], True
    return chain, False


def remove_same_adjacent(chain):
    length = len(chain)
    for idx in range(length):
        next_idx = idx + 1 if idx + 1 < length else 0
        if chain[idx] == chain[next_idx]:
            if next_idx == 0:
                return chain[1:length - 1], True
            return chain[:idx] + chain[idx + 2:], True
    return chain, False


def remove_alternating_quad(chain):
    length = len(chain)
    if length < 4:
        return chain, False
    for idx in range(length):
        c0 = chain[idx]
        c1 = chain[(idx + 1) % length]
        c2 = chain[(idx + 2) % length]
        c3 = chain[(idx + 3) % length]
        if c0.lower() != c1.lower() and is_opposite(c0, c2) and is_opposite(c1, c3):
            drop = {idx, (idx + 1) % length, (idx + 2) % length, (idx + 3) % length}
            return [ch for pos, ch in enumerate(chain) if pos not in drop], True
    return chain, False


def find_same_face_pair(chain):
    first_seen = {}
    for idx, ch in enumerate(chain):
        key = ch.lower()
        if key in first_seen:
            prev_idx, prev_ch = first_seen[key]
            if prev_ch == ch:
                return key, prev_idx, idx
        else:
            first_seen[key] = (idx, ch)
    return None


def find_crossing_pair(chain):
    length = len(chain)
    first_seen = {}
    best_dist = length + 1
    best_pair = None
    for idx, ch in enumerate(chain):
        key = ch.lower()
        if key in first_seen:
            prev_idx = first_seen[key]
            dist = idx - prev_idx
            if dist < best_dist:
                best_dist = dist
                best_pair = (prev_idx, idx, key)
        else:
            first_seen[key] = idx
    start_pos, end_pos, letter_a = best_pair
    middle_pos = start_pos + 1
    letter_b = chain[middle_pos].lower()
    other_b = None
    for idx in range(length):
        if idx != middle_pos and chain[idx].lower() == letter_b:
            other_b = idx
            break
    shifted = rotate_chain(chain, start_pos)
    new_end = end_pos - start_pos
    new_mid = middle_pos - start_pos
    new_other = (other_b - start_pos) % length
    return shifted, letter_a, letter_b, new_mid, new_end, new_other


def reduce_by_surgeries(strand):
    chain = list(strand)
    arms = 0
    legs = 0
    while chain:
        chain, changed = remove_opposite_adjacent(chain)
        if changed:
            continue
        chain, changed = remove_same_adjacent(chain)
        if changed:
            arms += 1
            continue
        chain, changed = remove_alternating_quad(chain)
        if changed:
            legs += 1
            continue
        same_pair = find_same_face_pair(chain)
        if same_pair is not None:
            letter, first_pos, second_pos = same_pair
            chain = cut_and_paste_surgery(chain, letter, first_pos, second_pos)
            continue
        shifted, letter_a, letter_b, pos_b, pos_big_a, pos_big_b = find_crossing_pair(chain)
        chain = cut_and_paste_surgery(shifted, letter_a, pos_big_b, pos_b + 1)
        pos_first_b = len(shifted[1:pos_b])
        pos_a_after_b = pos_first_b + 1
        pos_second_a = pos_first_b + 3 + len(shifted[pos_big_b + 1:]) + len(shifted[pos_big_a + 1:pos_big_b])
        chain = cut_and_paste_surgery(chain, letter_b, pos_second_a, pos_a_after_b)
    if arms > 0 and legs > 0:
        arms += 2 * legs
        legs = 0
    return arms, legs


def reduce_by_surgeries_fast(strand):
    chain = list(strand)
    arms = 0
    legs = 0
    while chain:
        length = len(chain)
        changed = False
        idx = 0
        while idx < len(chain) and len(chain) >= 2:
            nxt = idx + 1 if idx + 1 < len(chain) else 0
            if is_opposite(chain[idx], chain[nxt]):
                if nxt == 0:
                    del chain[len(chain) - 1]
                    del chain[0]
                else:
                    del chain[idx:idx + 2]
                changed = True
                break
            idx += 1
        if changed:
            continue
        idx = 0
        while idx < len(chain) and len(chain) >= 2:
            nxt = idx + 1 if idx + 1 < len(chain) else 0
            if chain[idx] == chain[nxt]:
                if nxt == 0:
                    del chain[len(chain) - 1]
                    del chain[0]
                else:
                    del chain[idx:idx + 2]
                arms += 1
                changed = True
                break
            idx += 1
        if changed:
            continue
        length = len(chain)
        if length >= 4:
            for idx in range(length):
                c0 = chain[idx]
                c1 = chain[(idx + 1) % length]
                c2 = chain[(idx + 2) % length]
                c3 = chain[(idx + 3) % length]
                if c0.lower() != c1.lower() and is_opposite(c0, c2) and is_opposite(c1, c3):
                    drop = {idx, (idx + 1) % length, (idx + 2) % length, (idx + 3) % length}
                    chain = [ch for pos, ch in enumerate(chain) if pos not in drop]
                    legs += 1
                    changed = True
                    break
        if changed:
            continue
        same_pair = find_same_face_pair(chain)
        if same_pair is not None:
            letter, first_pos, second_pos = same_pair
            chain = cut_and_paste_surgery(chain, letter, first_pos, second_pos)
            continue
        shifted, letter_a, letter_b, pos_b, pos_big_a, pos_big_b = find_crossing_pair(chain)
        part_one = shifted[1:pos_b]
        char_b = shifted[pos_b]
        part_two = shifted[pos_b + 1:pos_big_a]
        part_three = shifted[pos_big_a + 1:pos_big_b]
        part_four = shifted[pos_big_b + 1:]
        chain = part_two + part_one + part_four + part_three
        legs += 1
    if arms > 0 and legs > 0:
        arms += 2 * legs
        legs = 0
    return arms, legs


def format_answer(arms, legs):
    if arms > 0:
        return "1 arm" if arms == 1 else f"{arms} arms"
    if legs > 0:
        return "1 leg" if legs == 1 else f"{legs} legs"
    return "none"


def oracle(text):
    lines = []
    for token in text.split():
        if token == "END":
            break
        arms, legs = reduce_by_surgeries_fast(token)
        lines.append(format_answer(arms, legs))
    return "\n".join(lines) + "\n" if lines else ""


def random_strand(rng, min_pairs=1, max_pairs=26, same_prob=0.5, alphabet=ALPHABET):
    pair_count = rng.randint(min_pairs, max_pairs)
    chosen = rng.sample(alphabet, pair_count)
    chars = []
    for letter in chosen:
        first_up = rng.random() < 0.5
        if rng.random() < same_prob:
            second_up = first_up
        else:
            second_up = not first_up
        chars.append(letter.upper() if first_up else letter)
        chars.append(letter.upper() if second_up else letter)
    rng.shuffle(chars)
    return "".join(chars)


def pack_case(strands, sep="\n", end_line="END\n"):
    return sep.join(strands) + sep + end_line


def make_all_same_adjacent(pair_count):
    return "".join(ch + ch for ch in ALPHABET[:pair_count])


def make_all_same_upper_adjacent(pair_count):
    return "".join(ch.upper() + ch.upper() for ch in ALPHABET[:pair_count])


def make_all_opp_adjacent(pair_count):
    return "".join(ch + ch.upper() for ch in ALPHABET[:pair_count])


def make_nested_opp(pair_count):
    left = ALPHABET[:pair_count]
    return left + left[::-1].upper()


def make_commutator_chain(handle_count):
    parts = []
    for idx in range(handle_count):
        c1 = ALPHABET[2 * idx]
        c2 = ALPHABET[2 * idx + 1]
        parts.append(c1 + c2 + c1.upper() + c2.upper())
    return "".join(parts)


def make_big_orientable_cycle(pair_count):
    left = ALPHABET[:pair_count]
    return left + left.upper()


def make_big_same_cycle(pair_count):
    left = ALPHABET[:pair_count]
    return left + left


def make_klein_chain(klein_count):
    parts = []
    for idx in range(klein_count):
        c1 = ALPHABET[2 * idx]
        c2 = ALPHABET[2 * idx + 1]
        parts.append(c1 + c2 + c1.upper() + c2)
    return "".join(parts)


def make_mixed_surface(handle_count, cap_count):
    parts = []
    used = 0
    for _ in range(handle_count):
        c1 = ALPHABET[used]
        c2 = ALPHABET[used + 1]
        used += 2
        parts.append(c1 + c2 + c1.upper() + c2.upper())
    for _ in range(cap_count):
        c1 = ALPHABET[used]
        used += 1
        parts.append(c1 + c1)
    return "".join(parts)


def verify_oracle_invariants():
    assert reduce_by_surgeries("rkrk") == (1, 0)
    assert reduce_by_surgeries("abcdeABCDE") == (0, 2)
    assert reduce_by_surgeries("shcoOCfFHS") == (0, 0)
    assert reduce_by_surgeries("BacDcAbD") == (3, 0)
    assert reduce_by_surgeries_fast("rkrk") == (1, 0)
    assert reduce_by_surgeries_fast("abcdeABCDE") == (0, 2)
    assert reduce_by_surgeries_fast("shcoOCfFHS") == (0, 0)
    assert reduce_by_surgeries_fast("BacDcAbD") == (3, 0)
    assert reduce_by_surgeries_fast("abAB") == (0, 1)
    rng = random.Random(12345)
    for _ in range(120):
        strand = random_strand(rng, 1, 10)
        assert reduce_by_surgeries_fast(strand) == reduce_by_surgeries(strand)
    assert oracle(SAMPLE_INPUT) == "1 arm\n2 legs\nnone\n"
    for _ in range(100):
        strand = random_strand(rng, 2, 12)
        letter = rng.choice(list({ch.lower() for ch in strand}))
        positions = [idx for idx, ch in enumerate(strand) if ch.lower() == letter]
        length = len(strand)
        cut1_opts = list(range(positions[1] + 1, length)) + list(range(0, positions[0] + 1))
        cut2_opts = list(range(positions[0] + 1, positions[1] + 1))
        transformed = "".join(
            cut_and_paste_surgery(
                list(strand),
                letter,
                rng.choice(cut1_opts),
                rng.choice(cut2_opts),
            )
        )
        assert reduce_by_surgeries_fast(strand) == reduce_by_surgeries_fast(transformed)


def make_exhaustive_small():
    cases = []
    batch_a = []
    for order in itertools.permutations(["a", "A", "b", "B"]):
        batch_a.append("".join(order))
    cases.append(("perm_ab_opp", pack_case(sorted(set(batch_a)))))
    batch_b = []
    for face_a in [(0, 0), (0, 1), (1, 1)]:
        for face_b in [(0, 0), (0, 1), (1, 1)]:
            chars = [
                "A" if face_a[0] else "a",
                "A" if face_a[1] else "a",
                "B" if face_b[0] else "b",
                "B" if face_b[1] else "b",
            ]
            for order in set(itertools.permutations(chars)):
                batch_b.append("".join(order))
    cases.append(("all_two_pair_shapes", pack_case(sorted(set(batch_b)))))
    batch_c = []
    for pos_pattern in set(itertools.permutations([0, 0, 1, 1, 2, 2])):
        chars = []
        seen = [0, 0, 0]
        for idx in pos_pattern:
            letter = ALPHABET[idx]
            chars.append(letter.upper() if seen[idx] == 1 else letter)
            seen[idx] += 1
        batch_c.append("".join(chars))
    cases.append(("all_three_pair_opp", pack_case(sorted(batch_c))))
    return cases


def build_suite():
    verify_oracle_invariants()
    suite = Suite(
        "GENETIC2",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )
    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "single_opp_lower", pack_case(["aA", "Aa", "zZ", "Zz"]))
    suite.add("02_tiny", "single_same", pack_case(["aa", "AA", "zz", "ZZ"]))
    suite.add("02_tiny", "single_pair_each_letter", pack_case(
        [ch + ch.upper() for ch in ALPHABET] + [ch + ch for ch in ALPHABET]
    ))
    suite.add("02_tiny", "empty_before_end", "END\n")

    suite.add("03_boundary", "min_and_max_lengths", pack_case([
        "aA",
        "aa",
        make_all_opp_adjacent(26),
        make_all_same_adjacent(26),
        make_all_same_upper_adjacent(26),
        make_nested_opp(26),
        make_commutator_chain(13),
        make_big_orientable_cycle(26),
        make_big_same_cycle(26),
        make_klein_chain(13),
    ]))
    suite.add("03_boundary", "every_length_2_to_52", pack_case(
        [make_commutator_chain(k) for k in range(1, 14)]
        + [make_all_same_adjacent(k) for k in range(1, 27)]
        + [make_nested_opp(k) for k in range(1, 27)]
    ))
    suite.add("03_boundary", "wrap_around_edges", pack_case([
        "a" + "".join(ch + ch.upper() for ch in ALPHABET[1:]) + "A",
        "a" + "".join(ch + ch.upper() for ch in ALPHABET[1:]) + "a",
        "bABa",
        "krrk",
        "zaZA",
        "yZYz",
    ]))

    suite.add("04_structured", "all_adjacent_variants", pack_case([
        make_all_opp_adjacent(k) for k in range(1, 27)
    ] + [
        make_all_same_adjacent(k) for k in range(1, 27)
    ] + [
        make_all_same_upper_adjacent(k) for k in range(1, 27)
    ]))
    suite.add("04_structured", "nested_and_cyclic", pack_case([
        make_nested_opp(k) for k in range(1, 27)
    ] + [
        make_big_orientable_cycle(k) for k in range(1, 27)
    ] + [
        make_big_same_cycle(k) for k in range(1, 27)
    ]))
    suite.add("04_structured", "mixed_handles_and_caps", pack_case([
        make_mixed_surface(handles, caps)
        for handles in range(0, 8)
        for caps in range(0, 8)
        if 2 * handles + caps >= 1 and 2 * handles + caps <= 26
    ]))
    suite.add("04_structured", "all_rotations_of_sample2", pack_case([
        "abcdeABCDE"[shift:] + "abcdeABCDE"[:shift] for shift in range(10)
    ] + [
        "BacDcAbD"[shift:] + "BacDcAbD"[:shift] for shift in range(8)
    ]))

    adv_rng = random.Random(900101)
    adv_cases = []
    for k in range(1, 14):
        base = make_commutator_chain(k)
        adv_cases.append(base)
        adv_cases.append(base[1:] + base[:1])
        adv_cases.append(base[2:] + base[:2])
        adv_cases.append(base[::-1].swapcase())
    for k in range(2, 27):
        base = make_big_orientable_cycle(k)
        adv_cases.append(base)
        adv_cases.append(make_big_same_cycle(k))
    for _ in range(100):
        adv_cases.append(random_strand(adv_rng, 26, 26, same_prob=0.04))
    suite.add("05_adversarial", "high_genus_and_single_cap", pack_case(adv_cases))
    adv_mixed = []
    for _ in range(150):
        letters = list(ALPHABET)
        adv_rng.shuffle(letters)
        strand = "".join(letters) + "".join(letters).upper()
        chars = list(strand)
        flip_pos = adv_rng.randrange(52)
        chars[flip_pos] = chars[flip_pos].swapcase()
        adv_mixed.append("".join(chars))
    suite.add("05_adversarial", "flipped_orientable_cycles", pack_case(adv_mixed))
    suite.add("05_adversarial", "reverse_alphabet_and_wrapped", pack_case([
        "".join(reversed(ALPHABET)) + "".join(reversed(ALPHABET)).upper(),
        "".join(reversed(ALPHABET)) + "".join(ALPHABET).upper(),
        "".join(reversed(ALPHABET)) + "".join(reversed(ALPHABET)),
        "z" + make_commutator_chain(12) + "Z",
        "z" + make_commutator_chain(12) + "z",
    ]))

    def make_random_block(rng, count):
        strands = []
        for idx in range(count):
            mode = idx % 5
            if mode == 0:
                strands.append(random_strand(rng, 1, 26, same_prob=0.0))
            elif mode == 1:
                strands.append(random_strand(rng, 1, 26, same_prob=1.0))
            elif mode == 2:
                strands.append(random_strand(rng, 1, 26, same_prob=0.08))
            elif mode == 3:
                strands.append(random_strand(rng, 26, 26, same_prob=0.5))
            else:
                strands.append(random_strand(rng, 1, 10, same_prob=0.5))
        return pack_case(strands)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(make_exhaustive_small)

    max_in_strands = []
    max_in_rng = random.Random(777001)
    for idx in range(MAX_CASES_TARGET):
        if idx % 2 == 0:
            max_in_strands.append(make_all_same_adjacent(26))
        else:
            max_in_strands.append(random_strand(max_in_rng, 26, 26, same_prob=0.5))
    suite.add("08_max_input", "max_10k_len52", pack_case(max_in_strands))

    max_out_strands = [make_all_same_adjacent(26) for _ in range(MAX_CASES_TARGET)]
    suite.add("09_max_output", "max_10k_26arms", pack_case(max_out_strands))

    suite.add(
        "10_format",
        "crlf_spaces_blanks",
        "  rkrk  \r\n\r\n\tabcdeABCDE\t\r\n   shcoOCfFHS   \r\n  END  \r\n",
        raw=True,
    )
    suite.add(
        "10_format",
        "blank_lines_and_trailing_after_end",
        "\n\naA\n\n  aa\n\nabAB\n\nEND\nignoredINVALID\n",
        raw=True,
    )
    suite.add(
        "10_format",
        "end_with_leading_spaces",
        "aa\n   END\n",
        raw=True,
    )

    suite.add("11_state", "repeated_identical_blocks", pack_case(
        ["rkrk", "abcdeABCDE", "shcoOCfFHS", "aA", "aa", make_commutator_chain(13)] * 50
    ))
    suite.add("11_state", "alternating_max_and_min", pack_case(
        [make_all_same_adjacent(26), "aA", make_commutator_chain(13), "aa", make_nested_opp(26)] * 40
    ))
    suite.add("11_state", "alphabet_subset_leak_check", pack_case([
        "zZ", "aA", "mm", "eEdD", "nN", "dD", "eEnNdD", "ENdDeN", "endEND",
    ]))

    suite.add("12_numeric", "every_possible_output_value", pack_case(
        ["aA"]
        + [make_commutator_chain(k) for k in range(1, 14)]
        + [make_all_same_adjacent(k) for k in range(1, 27)]
    ))
    suite.add("12_numeric", "two_digit_boundaries", pack_case([
        make_all_same_adjacent(9),
        make_all_same_adjacent(10),
        make_all_same_adjacent(11),
        make_all_same_adjacent(19),
        make_all_same_adjacent(20),
        make_all_same_adjacent(25),
        make_all_same_adjacent(26),
        make_commutator_chain(9),
        make_commutator_chain(10),
        make_commutator_chain(11),
        make_commutator_chain(12),
        make_commutator_chain(13),
    ]))

    long_rng = random.Random(31415926)
    long_strands = []
    for idx in range(MAX_CASES_TARGET):
        shift = idx % 52
        base = make_big_orientable_cycle(26) if idx % 3 == 0 else (
            make_commutator_chain(13) if idx % 3 == 1 else random_strand(long_rng, 26, 26, same_prob=0.1)
        )
        long_strands.append(base[shift:] + base[:shift])
    suite.add("13_long_run", "worst_10k_len52_cycles", pack_case(long_strands))

    extreme_strands = []
    for idx in range(MAX_CASES_TARGET):
        kind = idx % 4
        if kind == 0:
            extreme_strands.append(make_all_same_upper_adjacent(26))
        elif kind == 1:
            extreme_strands.append(make_commutator_chain(13))
        elif kind == 2:
            extreme_strands.append(make_big_same_cycle(26))
        else:
            extreme_strands.append(make_all_same_adjacent(26))
    suite.add("14_extreme", "combined_max_arms_legs_len", pack_case(extreme_strands))

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "rkrk\nabcdeABCDE\nshcoOCfFHS\nEND",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "tabs_and_crlf_no_eof_nl",
        "\t\t" + make_all_same_adjacent(26) + "\r\n  \t" + make_commutator_chain(13) + "\r\n\tEND",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "only_blanks_and_end_no_nl",
        "\r\n \t \r\n\nEND",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "multiple_spaces_between_lines",
        "  \r\n" + make_big_orientable_cycle(26) + "   \r\n   \r\n" + make_big_same_cycle(26) + "\t\nEND\r\n",
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "DNA strings have even length between 2 and 52 with no nested tree or recursive structure in the input specification.",
    )

    mem_rng = random.Random(5551234)
    mem_strands = [random_strand(mem_rng, 26, 26, same_prob=0.5) for _ in range(MAX_CASES_TARGET)]
    suite.add("17_memory", "distinct_10k_max_len", pack_case(mem_strands))

    suite.skip(
        "18_precision",
        "All inputs are ASCII letter pairs and all outputs are exact integer arm or leg counts with no floating-point arithmetic.",
    )
    suite.skip(
        "19_collision",
        "The nucleotide alphabet has only 26 letters (a to z), so fixed 26-slot arrays replace hash containers completely.",
    )

    suite.add("20_heuristic_trap", "counterexamples_to_naive_counts", pack_case([
        "rkrk",
        "abAb",
        "aabb",
        "abcabc",
        "abcdabcd",
        "abcdeABCDE",
        "abABcc",
        "abABcdCDee",
        make_big_same_cycle(26),
        make_big_orientable_cycle(26),
        make_nested_opp(26),
        "BacDcAbD",
        "aBCdADbc",
        "abcABC",
        "abcdABCD",
        "abABcdDC",
        "xxyyzz",
        "xyXyzZ",
    ]))

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"classes={len({c['class'] for c in report['cases']})}, "
        f"skips={len(report['skips'])}, "
        f"seeds={report['random_seed_count']}, "
        f"max_in={report['max_input_bytes']}, "
        f"max_out={report['max_output_bytes']}"
    )


if __name__ == "__main__":
    build_suite()
