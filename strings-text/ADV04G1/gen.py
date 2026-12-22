#!/usr/bin/env python3
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1] / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def parse_pattern(pattern):
    atoms = []
    index = 0
    length = len(pattern)
    while index < length:
        symbol = pattern[index]
        index += 1
        kind = ""
        if index < length and pattern[index] in "?*+":
            kind = pattern[index]
            index += 1
        atoms.append((symbol, kind))
    return atoms


def build_bitmask_tables(atoms):
    atom_count = len(atoms)
    step_masks = {}
    stay_masks = {}
    nullable_bits = 0
    for index, (symbol, kind) in enumerate(atoms):
        bit = 1 << index
        step_masks[symbol] = step_masks.get(symbol, 0) | bit
        if kind == "*" or kind == "+":
            stay_masks[symbol] = stay_masks.get(symbol, 0) | (bit << 1)
        if kind == "?" or kind == "*":
            nullable_bits |= bit
    accept_bit = 1 << atom_count
    eps_closure = [0] * (atom_count + 1)
    for index in range(atom_count + 1):
        reach = 1 << index
        cursor = index
        while cursor < atom_count and (nullable_bits & (1 << cursor)):
            cursor += 1
            reach |= 1 << cursor
        eps_closure[index] = reach
    return step_masks, stay_masks, nullable_bits, accept_bit, eps_closure


def close_epsilon(mask, nullable_bits):
    while True:
        added = ((mask & nullable_bits) << 1) & ~mask
        if added == 0:
            return mask
        mask |= added


def match_regex_bitmask(text, pattern):
    atoms = parse_pattern(pattern)
    step_masks, stay_masks, nullable_bits, accept_bit, eps_closure = build_bitmask_tables(atoms)
    text_len = len(text)
    initial_mask = eps_closure[0]
    for start_pos in range(text_len + 1):
        active = initial_mask
        best_end = start_pos if (active & accept_bit) else -1
        for end_pos in range(start_pos, text_len):
            symbol = text[end_pos]
            step = step_masks.get(symbol, 0)
            stay = stay_masks.get(symbol, 0)
            moved = ((active & step) << 1) | (active & stay)
            if moved == 0:
                break
            active = close_epsilon(moved, nullable_bits)
            if active & accept_bit:
                best_end = end_pos + 1
        if best_end != -1:
            return text[start_pos:best_end]
    return "-1"


def oracle(raw_text):
    tokens = raw_text.split()
    if not tokens:
        return ""
    cursor = 0
    test_count = int(tokens[cursor])
    cursor += 1
    lines = []
    for _ in range(test_count):
        text = tokens[cursor]
        cursor += 1
        query_count = int(tokens[cursor])
        cursor += 1
        for _ in range(query_count):
            pattern = tokens[cursor]
            cursor += 1
            lines.append(match_regex_bitmask(text, pattern))
    return "\n".join(lines) + "\n"


def format_input(cases):
    parts = [str(len(cases))]
    for text, patterns in cases:
        parts.append(text)
        parts.append(str(len(patterns)))
        parts.extend(patterns)
    return "\n".join(parts) + "\n"


def check_oracle():
    sample_input = (
        "1\n"
        "aabbcc\n"
        "5\n"
        "b*c\n"
        "a?b+c+\n"
        "ab?c\n"
        "b?c?\n"
        "a?b?c?\n"
    )
    assert oracle(sample_input) == "bbc\nabbcc\n-1\n\na\n"
    pairs = [
        ("baaa", "a*", ""),
        ("ab", "a*", "a"),
        ("b", "a+", "-1"),
        ("abacaba", "a?c?a", "a"),
        ("aaabb", "a?b+", "abb"),
        ("aaa", "a?a", "aa"),
        ("aaaa", "a*a+a", "aaaa"),
        ("aabbcc", "a*b+c+", "aabbcc"),
        ("aabbcc", "b*c", "bbc"),
        ("aabbcc", "ab?c", "-1"),
        ("aabbcc", "b?c?", ""),
        ("aabbcc", "a?b?c?", "a"),
        ("zzzzxy", "x?y+", "xy"),
        ("cccddd", "a?b?c+d+", "cccddd"),
    ]
    for text, pattern, expected in pairs:
        got = match_regex_bitmask(text, pattern)
        assert got == expected, (text, pattern, got, expected)
        found = re.search(pattern, text)
        re_got = "-1" if found is None else found.group(0)
        assert got == re_got, (text, pattern, got, re_got)


def random_pattern(rng, alphabet, max_len, mode):
    chars = []
    remaining = max_len
    while remaining > 0:
        letter = rng.choice(alphabet)
        chars.append(letter)
        remaining -= 1
        if remaining == 0:
            break
        roll = rng.random()
        if mode == "nullable":
            if roll < 0.45:
                chars.append("?")
                remaining -= 1
            elif roll < 0.90:
                chars.append("*")
                remaining -= 1
        elif mode == "quantified":
            if roll < 0.30:
                chars.append("?")
                remaining -= 1
            elif roll < 0.60:
                chars.append("*")
                remaining -= 1
            elif roll < 0.90:
                chars.append("+")
                remaining -= 1
        elif mode == "literal":
            if roll < 0.12:
                chars.append(rng.choice("?*+"))
                remaining -= 1
        else:
            if roll < 0.22:
                chars.append("?")
                remaining -= 1
            elif roll < 0.44:
                chars.append("*")
                remaining -= 1
            elif roll < 0.66:
                chars.append("+")
                remaining -= 1
    return "".join(chars)


def make_random_block(rng, _per_seed):
    profile = rng.randrange(5)
    if profile == 0:
        alphabet = "ab"
        mode = "quantified"
        test_count = 15
    elif profile == 1:
        alphabet = "abc"
        mode = "mixed"
        test_count = 15
    elif profile == 2:
        alphabet = "abcd"
        mode = "nullable"
        test_count = 12
    elif profile == 3:
        alphabet = "abcdefghijklmnopqrstuvwxyz"
        mode = "literal"
        test_count = 15
    else:
        alphabet = "abcde"
        mode = "mixed"
        test_count = 12
    cases = []
    for _ in range(test_count):
        text_len = rng.randint(1, 200)
        text = "".join(rng.choice(alphabet) for _ in range(text_len))
        query_count = rng.randint(1, 10)
        patterns = [
            random_pattern(rng, alphabet, rng.randint(1, 100), mode)
            for _ in range(query_count)
        ]
        cases.append((text, patterns))
    return format_input(cases)


def make_exhaustive():
    one_atom = ["a", "b", "a?", "b?", "a*", "b*", "a+", "b+"]
    two_atom = ["ab", "ba", "a?b", "a*b", "a+b", "ab?", "ab*", "ab+", "a?a", "a*a", "a+a", "a?b?"]
    texts = []
    for length in range(1, 4):
        for mask in range(1 << length):
            chars = ["b" if ((mask >> bit) & 1) else "a" for bit in range(length)]
            texts.append("".join(chars))
    group_one = [(text, one_atom) for text in texts[:7]]
    group_two = [(text, one_atom) for text in texts[7:]]
    group_three = [(text, two_atom[:10]) for text in texts[:8]]
    group_four = [(text, two_atom[:10]) for text in texts[8:]]
    return [
        ("one_atom_part1", format_input(group_one)),
        ("one_atom_part2", format_input(group_two)),
        ("two_atom_part1", format_input(group_three)),
        ("two_atom_part2", format_input(group_four)),
    ]


def build_suite():
    check_oracle()
    suite = Suite(
        "ADV04G1",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=121404,
        max_output_bytes=201000,
    )

    suite.sample(
        "1\n"
        "aabbcc\n"
        "5\n"
        "b*c\n"
        "a?b+c+\n"
        "ab?c\n"
        "b?c?\n"
        "a?b?c?\n"
    )

    suite.add("02_tiny", "single_match", format_input([("a", ["a", "a?", "a*", "a+", "b", "b?", "b*", "b+"])]))
    suite.add("02_tiny", "two_chars", format_input([("ab", ["a", "b", "ab", "a?b", "b?a", "b*c*", "c*a+", "b+a?"])]))
    suite.add("02_tiny", "single_z_miss", format_input([("z", ["a", "a+", "z?", "z*", "z+", "zz", "z?z", "z+z"])]))
    suite.add("02_tiny", "double_same", format_input([("aa", ["a", "a?", "a*", "a+", "aa", "a?a", "a*a", "a+a", "a+a+", "aaa"])]))
    suite.add("02_tiny", "triple_mixed", format_input([("aba", ["a?", "b?", "b+", "a+b+", "b+a+", "a?b?a?", "a*b+a*", "b*a+", "c*b+", "a+a+"])]))

    alpha100 = "".join(chr(ord("a") + (index % 26)) for index in range(100))
    alpha200 = "".join(chr(ord("a") + (index % 26)) for index in range(200))
    suite.add(
        "03_boundary",
        "len_limits",
        format_input([
            (alpha200, [
                "a",
                "z",
                alpha100,
                alpha200[100:],
                alpha200[99:199],
                alpha200[100:199] + "z",
                "a" + "b" * 99,
                "a*" * 50,
                "a?" * 50,
                "a+" * 50,
            ]),
            ("m", [
                "m" * 100,
                "m?" * 50,
                "m*" * 50,
                "m+" * 50,
                "n?" * 49 + "m+",
                "n*" * 49 + "m*",
                "n?" * 50,
                "m" + "n?" * 49 + "x",
                "z" * 100,
                "m",
            ]),
            ("a" * 200, [
                "a" * 99 + "+",
                "a" * 100,
                "a" * 99 + "b",
                "b" + "a" * 99,
                "a?" * 49 + "ab",
                "a*" * 49 + "ab",
                "a+" * 49 + "ab",
                "a+" * 50,
                "a*" * 50,
                "a?" * 50,
            ]),
        ]),
    )
    suite.add(
        "03_boundary",
        "exact_fit_offsets",
        format_input([
            ("z" * 99 + "a" * 100 + "z", [
                "a" * 100,
                "a" * 99 + "+",
                "z+" + "a" * 100 + "z",
                "z*" + "a" * 99 + "a",
                "z?" + "a" * 100 + "z?",
                "a" * 99 + "b",
                "a" * 50 + "a" * 50,
                "z" * 99 + "a",
                "z" * 98 + "a",
                "z" * 99 + "b",
            ]),
        ]),
    )

    suite.add(
        "04_structured",
        "shapes",
        format_input([
            ("a" * 200, ["a+", "a*", "a?", "a" * 50, "a+" * 25, "b*a+", "a+b+", "b*c?", "a?a+a*", "a" * 99 + "a"]),
            ("".join(chr(ord("a") + (i // 8)) for i in range(200)), [
                "a+b+c+d+e+",
                "x+y+",
                "a*b*c*d*e*f*g*h*i*j*k*l*m*n*o*p*q*r*s*t*u*v*w*x*y*",
                "b?c?d+",
                "m+n?o+p*",
                "z+y+",
                "a+b?c",
                "f+g+h+i+",
                "x*y*z*",
                "y+",
            ]),
            ("".join(chr(ord("z") - (i // 8)) for i in range(200)), [
                "z+y+x+w+",
                "a+b+",
                "m+l+k+j+",
                "c+b+a+",
                "d?c?b*a+",
                "z*y*x*w*v*",
                "b+c+",
                "a+",
                "z+" * 10,
                "k*j*i*h*g*f*",
            ]),
            ("ab" * 100, [
                "a?b?a?b?a?b?",
                "b?a+b+a+",
                "a*b*a*b*",
                "b+a+b+",
                "a+" * 25,
                "b+" * 25,
                "ab" * 50,
                "ba" * 50,
                "c?a+b+c?",
                "a?b" * 33 + "a",
            ]),
            ("abc" * 66 + "ab", [
                "a+b+c+" * 10,
                "c?a+b+c+",
                "a*b*c*d*",
                "d?c*b*a*",
                "abc" * 33 + "a",
                "bca" * 33 + "b",
                "cab" * 33 + "c",
                "a?b?c?" * 16 + "ab",
                "a+c+",
                "c+b+a+",
            ]),
            ("".join("abcdefghijklm"[i % 13] for i in range(200)), [
                "".join("nopqrstuvwxyz"[i % 13] for i in range(100)),
                "".join("nopqrstuvwxyz"[i % 13] + "?" for i in range(50)),
                "".join("nopqrstuvwxyz"[i % 13] + "*" for i in range(50)),
                "".join("nopqrstuvwxyz"[i % 13] + "+" for i in range(50)),
                "a?b?c?d?e?f?g?h?i?j?k?l?m?",
                "a" + "b" + "c" + "d" + "e" + "f" + "g" + "h" + "i" + "j" + "k" + "l" + "m",
                "z?a+b+c+d+e+f+g+h+i+j+k+l+m+",
                "m+a+b+c+",
                "l?m?a?b?",
                "x*y*z*m+",
            ]),
        ]),
    )
    suite.add(
        "04_structured",
        "palindromes",
        format_input([
            (alpha100 + alpha100[::-1], [
                "z+y+x+",
                "a+b+c+",
                "v+w+x+y+z+z+y+x+w+v+",
                "z?z?y+x+",
                "a*b*c*d*",
                "z*y*x*",
                "x?y?z+z+y?x?",
                "a+z+",
                "b+c+d+e+f+",
                "f+e+d+c+b+",
            ]),
            ("abcd" * 50, [
                "a?b?c?d?",
                "b+c+d+a+",
                "c*d*a*b*",
                "d+a+b+c+",
                "abcd" * 25,
                "bcda" * 25,
                "e?a+b+c+d+",
                "a+c+",
                "d+b+",
                "e*f*g*h*",
            ]),
        ]),
    )
    suite.add(
        "04_structured",
        "single_match_late",
        format_input([
            ("a" * 199 + "b", ["b", "b+", "ab", "a+b", "a*b", "a?b", "c?b", "c*b", "a" * 99 + "b", "c+b"]),
            ("a" * 198 + "bc", ["bc", "b+c+", "a?b+c+", "a*b?c+", "a+b*c+", "a" * 98 + "bc", "c+", "b?c", "d?bc", "a+c"]),
        ]),
    )

    backtrack_patterns = [
        "a*" * 49 + "ab",
        "a?" * 49 + "ab",
        "a+" * 49 + "ab",
        "a*" * 49 + "ac",
        "a?" * 49 + "a+",
        "a*" * 49 + "a+",
        "a+" * 49 + "a*",
        "a*" * 49 + "b*",
        "a?" * 49 + "a?",
        "a+" * 49 + "aa",
    ]
    suite.add(
        "05_adversarial",
        "backtrack_blowup",
        format_input([
            ("a" * 200, backtrack_patterns),
            ("a" * 199 + "b", backtrack_patterns),
            ("a" * 198 + "ab", backtrack_patterns),
            ("b" + "a" * 199, backtrack_patterns),
            ("a" * 100 + "b" + "a" * 99, backtrack_patterns),
            ("aa" * 99 + "bb", [
                "a*a?" * 24 + "ac",
                "a+a*" * 24 + "ac",
                "a*a+" * 24 + "bb",
                "a?a*" * 24 + "bb",
                "a*" * 48 + "bbbb",
                "a+" * 48 + "bbbb",
                "a?" * 48 + "bbbb",
                "a*" * 49 + "ba",
                "a+" * 49 + "ba",
                "a?" * 49 + "ba",
            ]),
        ]),
    )

    suite.random_cases(make_random_block, seeds=32)

    suite.exhaustive_cases(make_exhaustive)

    max_input_cases = []
    for index in range(100):
        offset = index % 26
        primary = chr(ord("a") + offset)
        secondary = chr(ord("a") + ((offset + 1) % 26))
        text = primary * 199 + secondary
        patterns = [
            (primary + "*") * 49 + primary + secondary,
            (primary + "+") * 49 + primary + secondary,
            (primary + "?") * 49 + primary + secondary,
            (primary + "*") * 49 + secondary + primary,
            (primary + "+") * 49 + secondary + primary,
            (primary + "?") * 49 + secondary + primary,
            primary * 99 + secondary,
            primary * 100,
            (primary + "*") * 50,
            (primary + "+") * 50,
        ]
        max_input_cases.append((text, patterns))
    suite.add("08_max_input", "max_100x10_adv", format_input(max_input_cases))

    max_input_miss_cases = []
    for index in range(100):
        letter = chr(ord("a") + (index % 25))
        miss = chr(ord("a") + ((index + 1) % 26))
        text = letter * 200
        patterns = [(letter + "*") * 49 + letter + miss for _ in range(10)]
        max_input_miss_cases.append((text, patterns))
    suite.add("08_max_input", "max_100x10_miss", format_input(max_input_miss_cases))

    max_output_cases = []
    for index in range(100):
        letter = chr(ord("a") + (index % 26))
        text = letter * 200
        patterns = [
            letter * split + "+" + letter * (98 - split) + "+"
            for split in range(1, 11)
        ]
        max_output_cases.append((text, patterns))
    suite.add("09_max_output", "max_201kb", format_input(max_output_cases))

    format_text = (
        "\n\n  2  \n\n"
        "  aabbcc  \n"
        "   5   \n\n"
        "  b*c  \n"
        "a?b+c+\n\n"
        "  ab?c\n"
        "b?c?  \n"
        "a?b?c?\n\n"
        "zzzyyyxxx\n\n"
        "  4\n"
        "z+y*\n"
        "  y+x+  \n"
        "a?b?  \n"
        "a+  \n\n"
    )
    suite.add("10_format", "blanks_spaces", format_text, raw=True)

    state_cases = []
    for index in range(100):
        letter = chr(ord("a") + (index % 26))
        other = chr(ord("a") + ((index + 7) % 26))
        if index % 4 == 0:
            text = letter * 200
            patterns = [letter + "+", other + "+", other + "*", other + "?", letter * 100]
        elif index % 4 == 1:
            text = other * 50 + letter * 100 + other * 50
            patterns = [letter + "+", other + "+" + letter + "+", letter + "*", letter + "?" + other + "+", other + "?" + letter + "+"]
        elif index % 4 == 2:
            text = (letter + other) * 100
            patterns = [letter + other + letter + other, other + letter + "+", other + "?" + letter + "+", other + "*" + letter + "?", "z+"]
        else:
            text = letter + other * 198 + letter
            patterns = [letter + other + "+" + letter, letter + other * 5 + other, other + "?", letter + "?", other + "*"]
        state_cases.append((text, patterns))
    suite.add("11_state", "mixed_state_100", format_input(state_cases))

    numeric_cases = [
        ("a", ["a"]),
        ("a" * 200, ["a+", "a*", "a" * 100, "b+", "b*"]),
        ("b" * 199 + "a", ["b+" + "a", "a+", "b*a", "c*a", "c+a", "a?", "b?", "c?", "b" * 99 + "b+", "b" * 99 + "a"]),
        ("z" * 200, ["z" * 99 + "+", "z" * 99 + "*", "z" * 99 + "?", "z" * 50, "a" * 100]),
    ]
    suite.add("12_numeric", "count_extremes", format_input(numeric_cases))

    long_run_cases = []
    for index in range(100):
        first_ch = chr(ord("a") + (index % 26))
        second_ch = chr(ord("a") + ((index + 3) % 26))
        third_ch = chr(ord("a") + ((index + 6) % 26))
        text = first_ch * 66 + second_ch * 67 + third_ch * 67
        patterns = [
            first_ch + "+" + second_ch + "+" + third_ch + "+",
            second_ch + "+" + third_ch + "+",
            third_ch + "+",
            first_ch + "?" + second_ch + "*" + third_ch + "+",
            second_ch + "?" + third_ch + "?",
            first_ch + second_ch * 40 + third_ch,
            (first_ch + "?") * 20 + (second_ch + "+") * 15 + (third_ch + "*") * 15,
            (first_ch + "*") * 25 + (second_ch + "+") * 24 + third_ch,
            (third_ch + "?") * 49 + first_ch + "+",
            (first_ch + "+") * 49 + second_ch + "+",
        ]
        long_run_cases.append((text, patterns))
    suite.add("13_long_run", "hundred_full", format_input(long_run_cases))

    extreme_cases = []
    for index in range(100):
        letter = chr(ord("a") + (index % 24))
        next_letter = chr(ord("a") + ((index + 1) % 26))
        third_letter = chr(ord("a") + ((index + 2) % 26))
        text = letter * 100 + next_letter * 99 + third_letter
        patterns = [
            (letter + "*") * 25 + (next_letter + "+") * 24 + next_letter + third_letter,
            (letter + "+") * 25 + (next_letter + "*") * 24 + next_letter + third_letter,
            (letter + "?") * 25 + (next_letter + "?") * 24 + next_letter + third_letter,
            (letter + "*") * 49 + letter + third_letter,
            (letter + "+") * 49 + letter + third_letter,
            (letter + "?") * 49 + letter + third_letter,
            letter * 99 + "+",
            next_letter * 98 + "+",
            (third_letter + "?") * 50,
            (third_letter + "*") * 49 + letter + next_letter,
        ]
        extreme_cases.append((text, patterns))
    suite.add("14_extreme", "combined_max", format_input(extreme_cases))

    envelope_crlf = (
        "002\r\n"
        "\taabbcc \t\r\n"
        "05\r\n"
        "b*c\t\r\n"
        "a?b+c+\r\n"
        "ab?c \r\n"
        "b?c?\r\n"
        "a?b?c?\r\n"
        "zzzab\r\n"
        "003\r\n"
        "a?b\r\n"
        "c*\r\n"
        "z+ab"
    )
    suite.add("15_envelope", "crlf_tabs_leadzero_eof", envelope_crlf, raw=True)
    suite.add("15_envelope", "no_trailing_nl_max", "01\n" + "a" * 200 + "\n02\n" + "a+" + "\n" + "b*", raw=True)
    suite.add("15_envelope", "mixed_eol_spaces", "1\r\n   xxyyzz   \n\t3\t\r\nx?y+z*\r\n  a?b?\n  z+   ", raw=True)

    suite.skip(
        "16_recursion",
        "no nesting, grouping, or recursion exists because regexes only contain lowercase letters and single-character quantifiers ?, *, +",
    )

    memory_cases = []
    for index in range(100):
        base = "".join(chr(ord("a") + ((index + j) % 26)) for j in range(200))
        patterns = [
            "".join(chr(ord("a") + ((index + j + k) % 26)) for j in range(100))
            for k in range(10)
        ]
        memory_cases.append((base, patterns))
    suite.add("17_memory", "max_literal_tables", format_input(memory_cases))

    suite.skip(
        "18_precision",
        "no floating-point arithmetic, division, rounding, or numeric output appears anywhere; output is only matched substrings or -1",
    )

    collision_cases = [
        ("a" * 200, [
            "a*" * 50,
            "a+" * 50,
            "a?" * 50,
            "a*a+a?" * 16 + "aa",
            "a+a?a*" * 16 + "aa",
            "a?a*a+" * 16 + "aa",
            "a*" * 49 + "ab",
            "a+" * 49 + "ab",
            "a?" * 49 + "ab",
            "a" * 100,
        ]),
        ("ab" * 100, [
            "a*a*a*a*b*b*b*b*",
            "a+b?a+b?a+b?",
            "a*b*a*b*a*b*a*b*c",
            "a+b+a+b+a+b+a+b+c",
            "a?b?a?b?a?b?a?b?c",
            "a?a?b?b?a?a?b?b?",
            "b*b*a*a*b*b*a*a*",
            "a*b+a*b+a*b+a*b+",
            "a+b*a+b*a+b*a+b*",
            "b+a+b+a+b+a+b+a+",
        ]),
        ("aab" * 66 + "aa", [
            "a*a+b*" * 16 + "aa",
            "a+a*b+" * 16 + "aa",
            "a?a+b?" * 16 + "ab",
            "a*a*b?" * 16 + "ac",
            "a+a+b?" * 16 + "ac",
            "a?a?b*" * 16 + "ac",
            "a*b*a*b*" * 12 + "ac",
            "a+b+a+b+" * 12 + "ac",
            "a*a*a*b" * 14 + "aa",
            "a+a*a?b" * 14 + "aa",
        ]),
    ]
    suite.add("19_collision", "clustered_transitions", format_input(collision_cases))

    trap_cases = [
        ("bbaaa", ["a*", "a+", "b?a*", "c?a*", "b*a+", "a?b+a+", "b+a+", "a?a?a?", "b?b?a+", "c*"]),
        ("abacaba", ["a?c?a", "b?c?a", "c?a+", "a*c*a", "b+a+", "c?b?a", "a?b?c?a", "c*a*b*", "a+b?", "c+"]),
        ("aaabb", ["a?b+", "a*b+", "a+b+", "b+", "a?b*", "b?a*", "a?a?b+", "a+b?", "b*a?", "a?a+b?"]),
        ("aabaa", ["a*b?", "a*b*", "a+b*", "b?a*", "a?b+a+", "a*b+a*", "a+b+a+", "b*a+", "a?a?b?", "a*a+b?"]),
        ("xxabc", ["a?b*c?", "a?b+c+", "a*b+c", "b*c", "x?a?b+c+", "c?b?a?", "x*a*b*c*", "y?x?a+b+", "z?a*b*", "a+b+c+"]),
        ("aaaa", ["a*a+a", "a+a*a", "a?a?a", "a?a+a?", "a*a*a*a", "a+a+a+a", "a?a?a?a?a", "a*a*a*a*a", "a+a+a+a+a", "a+a?a"]),
        ("cccaaa", ["b?a*", "b?a+", "c?b?a+", "c*b?a+", "c+a+", "a?c+", "b*c*a*", "b*a*", "c?c?a+", "a?b?c?"]),
        ("zzabbb", ["a?b+", "a*b+", "b*a?", "z?a?b+", "z*b+", "z+a?b+", "a?b*z?", "c?z+b+", "a+b*", "b+"]),
    ]
    suite.add("20_heuristic_trap", "greedy_traps", format_input(trap_cases))
    suite.add(
        "20_heuristic_trap",
        "leftmost_over_longest",
        format_input([
            ("z" + "a" * 100, ["b?a*", "c*a*", "a*", "a+", "z?a+", "a?b?c?"]),
            ("aabbbcccc", ["a?b?c+", "b*c+", "a*b+c?", "a?a?b*", "b+c+", "c*"]),
            ("ababa", ["a?b+a", "b?a+b", "a*b*a*", "c?a+b+a+", "a?b?a?b?a?"]),
            ("dcba", ["a*b*c*d*", "d?c?b?a?", "c?b+a", "b?a+", "a+", "d+"]),
        ]),
    )

    report = suite.write()
    print(f"generated {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    build_suite()
