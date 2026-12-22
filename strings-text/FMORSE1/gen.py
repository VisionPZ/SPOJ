#!/usr/bin/env python3
from pathlib import Path
import string
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MORSE = {
    "A": ".-",   "B": "-...", "C": "-.-.", "D": "-..",  "E": ".",
    "F": "..-.", "G": "--.",  "H": "....", "I": "..",   "J": ".---",
    "K": "-.-",  "L": ".-..", "M": "--",   "N": "-.",   "O": "---",
    "P": ".--.", "Q": "--.-", "R": ".-.",  "S": "...",  "T": "-",
    "U": "..-",  "V": "...-", "W": ".--",  "X": "-..-", "Y": "-.--",
    "Z": "--..",
}
TRIGRAPHS = tuple(a + b + c for a in ".-|" for b in ".-|" for c in ".-|")[:26]
LONG_LETTERS = "BCFHJLPQVXYZ"
SHORT_LETTERS = "ET"
ALPHA = string.ascii_uppercase
MAX_CASES = 100
MAX_KEY = 100
MAX_MSG = 200
MAX_INPUT_BYTES = MAX_CASES * (MAX_KEY + 1 + MAX_MSG + 1)
MAX_OUTPUT_BYTES = MAX_CASES * ((MAX_MSG * 5) // 3 + 1)


def encrypt_line(raw_key, plaintext):
    reduced = "".join(dict.fromkeys(raw_key + ALPHA))
    trigraph_map = dict(zip(TRIGRAPHS, reduced))
    stream = "".join(MORSE[ch] + "|" for ch in plaintext)
    usable = len(stream) - (len(stream) % 3)
    return "".join(trigraph_map[stream[pos:pos + 3]] for pos in range(0, usable, 3))


def oracle(text):
    tokens = text.split()
    assert len(tokens) % 2 == 0, f"odd token count: {len(tokens)}"
    lines = [encrypt_line(tokens[idx], tokens[idx + 1]) for idx in range(0, len(tokens), 2)]
    return "\n".join(lines) + "\n" if lines else ""


def self_check():
    assert set(MORSE.keys()) == set(ALPHA)
    assert len(set(MORSE.values())) == 26
    assert all(1 <= len(v) <= 4 and set(v) <= {".", "-"} for v in MORSE.values())
    assert len(TRIGRAPHS) == 26
    assert TRIGRAPHS[0] == "..." and TRIGRAPHS[8] == ".||" and TRIGRAPHS[25] == "||-"
    assert encrypt_line("ROUNDTABLE", "I") == "U"
    assert encrypt_line("ROUNDTABLE", "E") == ""
    assert encrypt_line("ROUNDTABLE", "T") == ""
    assert encrypt_line("ROUNDTABLE", "EE") == "A"
    assert oracle("JIMMORRISON RIDERSONTHESTORMINTOTHISHOUSEWEAREBORN\n") == (
        "OQVNTNMGVXJNQAWKEHMELHKJQQNJWKSJURUSOUCAHOV\n"
    )


def format_pairs(pairs):
    return "\n".join(f"{key} {msg}" for key, msg in pairs) + "\n"


def make_random_block(rng, count):
    lines = []
    mode = rng.randrange(4)
    for _ in range(count):
        if mode == 0:
            key = "".join(rng.choice(ALPHA) for _ in range(rng.randint(1, MAX_KEY)))
            msg = "".join(rng.choice(ALPHA) for _ in range(rng.randint(1, MAX_MSG)))
        elif mode == 1:
            pool = rng.sample(ALPHA, rng.randint(1, 5))
            key = "".join(rng.choice(pool) for _ in range(rng.randint(1, MAX_KEY)))
            msg_pool = rng.sample(ALPHA, rng.randint(1, 6))
            msg = "".join(rng.choice(msg_pool) for _ in range(rng.randint(1, MAX_MSG)))
        elif mode == 2:
            key = "".join(rng.choice(ALPHA) for _ in range(rng.randint(1, 16)))
            msg = "".join(rng.choice(SHORT_LETTERS + "IANM") for _ in range(rng.randint(1, 20)))
        else:
            key = "".join(rng.choice(ALPHA) for _ in range(rng.randint(50, MAX_KEY)))
            msg = "".join(rng.choice(LONG_LETTERS + ALPHA) for _ in range(rng.randint(100, MAX_MSG)))
        lines.append((key, msg))
    return format_pairs(lines)


def build_suite():
    self_check()
    suite = Suite(
        "FMORSE1",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("JIMMORRISON RIDERSONTHESTORMINTOTHISHOUSEWEAREBORN\n")

    suite.add("02_tiny", "empty_e_t", format_pairs([("ROUNDTABLE", "E"), ("ROUNDTABLE", "T")]))
    suite.add("02_tiny", "single_len3", format_pairs([
        ("ROUNDTABLE", "I"),
        ("ROUNDTABLE", "A"),
        ("ROUNDTABLE", "N"),
        ("ROUNDTABLE", "M"),
    ]))
    suite.add("02_tiny", "two_short", format_pairs([
        ("A", "EE"), ("A", "ET"), ("A", "TE"), ("A", "TT"),
        ("Z", "E"), ("Z", "T"), ("Z", "B"), ("Z", "Z"),
    ]))
    suite.add("02_tiny", "min_key_msg", "A E\n")

    suite.add("03_boundary", "all_single_letters", format_pairs([("ROUNDTABLE", ch) for ch in ALPHA]))
    suite.add("03_boundary", "key_len_edges", format_pairs([
        ("A", "A"),
        ("Z", "Z"),
        ("A" * MAX_KEY, "ABCDEFGHIJKLMNOPQRSTUVWXYZ"),
        (ALPHA + "Z" * (MAX_KEY - 26), "ABCDEFGHIJKLMNOPQRSTUVWXYZ"),
        (ALPHA[::-1] + "A" * (MAX_KEY - 26), "ABCDEFGHIJKLMNOPQRSTUVWXYZ"),
    ]))
    suite.add("03_boundary", "msg_len_200_modes", format_pairs([
        ("ROUNDTABLE", "E" * MAX_MSG),
        ("ROUNDTABLE", "T" * MAX_MSG),
        ("ROUNDTABLE", "I" * MAX_MSG),
        ("ROUNDTABLE", "H" * MAX_MSG),
        ("ROUNDTABLE", "O" * MAX_MSG),
    ]))
    suite.add("03_boundary", "mod3_remainders", format_pairs([
        ("KEY", "E"),
        ("KEY", "I"),
        ("KEY", "EE"),
        ("KEY", "EI"),
        ("KEY", "II"),
        ("KEY", "B"),
        ("KEY", "H"),
        ("KEY", "BE"),
        ("KEY", "BT"),
        ("KEY", "TTT"),
    ]))

    suite.add("04_structured", "sorted_and_reverse_keys", format_pairs([
        (ALPHA, ALPHA * 7),
        (ALPHA[::-1], ALPHA[::-1] * 7),
        ("".join(ch * 3 for ch in ALPHA), ALPHA * 5),
        ("".join(ch * 3 for ch in ALPHA[::-1]), ALPHA[::-1] * 5),
    ]))
    suite.add("04_structured", "repeated_keys_and_msgs", format_pairs([
        ("M" * MAX_KEY, "E" * MAX_MSG),
        ("AZ" * 50, "ET" * 100),
        ("AB" * 50, "AN" * 100),
        ("ROUNDTABLE", "SH" * 100),
        ("ROUNDTABLE", "MO" * 100),
    ]))
    suite.add("04_structured", "alternating_morse_len", format_pairs([
        ("ROUNDTABLE", "EB" * 100),
        ("ROUNDTABLE", "TH" * 100),
        ("ZYXWVU", "IA" * 100),
        ("ABCDEF", "QZ" * 100),
    ]))
    suite.add("04_structured", "all_distinct_key_permutations", format_pairs([
        ("QWERTYUIOPASDFGHJKLZXCVBNM", ALPHA),
        ("ZYXWVUTSRQPONMLKJIHGFEDCBA", ALPHA),
        ("ACEGIKMOQSUWYBDFHJLNPRTVXZ", ALPHA),
        ("BDFHJLNPRTVXZACEGIKMOQSUWY", ALPHA),
    ]))

    suite.add("05_adversarial", "all_empty_outputs", format_pairs([
        ("ROUNDTABLE" if idx % 2 == 0 else "ZYXWVU", "E" if idx % 2 == 0 else "T")
        for idx in range(MAX_CASES)
    ]))
    suite.add("05_adversarial", "alternating_empty_and_max", format_pairs([
        ("KEY" + ALPHA[idx % 26], "E" if idx % 2 == 0 else (LONG_LETTERS[idx % len(LONG_LETTERS)] * MAX_MSG))
        for idx in range(MAX_CASES)
    ]))
    suite.add("05_adversarial", "dups_at_key_edges", format_pairs([
        ("A" + "B" * 48 + "A" + "C" * 49 + "Z", ALPHA * 7),
        ("Z" * 50 + ALPHA[::-1][:25] + "Z" * 25, "BCFHJLPQVXYZ" * 16),
        ("M" * 99 + "N", "E" * 199 + "T"),
        ("Q" + "Q" * 98 + "A", "T" * 199 + "E"),
    ]))
    suite.add("05_adversarial", "single_letter_table_probe", format_pairs([
        (ALPHA[idx % 26:] + ALPHA[:idx % 26], ALPHA[idx % 26])
        for idx in range(MAX_CASES)
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=MAX_CASES)

    all_pairs = [(ALPHA[i], ALPHA[j]) for i in range(26) for j in range(26)]
    for chunk_idx in range(0, len(all_pairs), MAX_CASES):
        block = [("ROUNDTABLE", a + b) for a, b in all_pairs[chunk_idx:chunk_idx + MAX_CASES]]
        suite.add("07_exhaustive", f"digrams_{chunk_idx // MAX_CASES:02d}", format_pairs(block))
    suite.add("07_exhaustive", "all_single_letter_keys", format_pairs([(ch, ALPHA) for ch in ALPHA]))
    suite.add("07_exhaustive", "all_single_letter_msgs_revkey", format_pairs([(ALPHA[::-1], ch) for ch in ALPHA]))

    suite.add("08_max_input", "exact_30200b_alpha", format_pairs([
        ((ALPHA * 4)[:MAX_KEY - 1] + ALPHA[idx % 26], (ALPHA * 8)[:MAX_MSG])
        for idx in range(MAX_CASES)
    ]))
    suite.add("08_max_input", "exact_30200b_rotated", format_pairs([
        ("".join(ALPHA[(idx + pos) % 26] for pos in range(MAX_KEY)),
         "".join(ALPHA[(idx * 7 + pos * 3) % 26] for pos in range(MAX_MSG)))
        for idx in range(MAX_CASES)
    ]))

    suite.add("09_max_output", "exact_33400b_long_letters", format_pairs([
        (ALPHA[idx % 26:] + ALPHA[:idx % 26],
         "".join(LONG_LETTERS[(idx + pos) % len(LONG_LETTERS)] for pos in range(MAX_MSG)))
        for idx in range(MAX_CASES)
    ]))
    suite.add("09_max_output", "exact_33400b_repeated_key", format_pairs([
        (ALPHA[idx % 26] * MAX_KEY, LONG_LETTERS[idx % len(LONG_LETTERS)] * MAX_MSG)
        for idx in range(MAX_CASES)
    ]))

    suite.add("10_format", "blank_lines_and_spaces", (
        "\n  JIMMORRISON    RIDERSONTHESTORMINTOTHISHOUSEWEAREBORN  \n\n"
        "\tROUNDTABLE\t\tHELLO\t\n"
        "   KEY   E   \n\n"
    ), raw=True)
    suite.add("10_format", "crlf_lines", (
        "JIMMORRISON RIDERSONTHESTORMINTOTHISHOUSEWEAREBORN\r\n"
        "ROUNDTABLE HELLOWORLD\r\n"
        "ALPHA ZZZZ\r\n"
    ), raw=True)

    suite.add("11_state", "repeated_identical", format_pairs([
        ("JIMMORRISON", "RIDERSONTHESTORMINTOTHISHOUSEWEAREBORN") for _ in range(MAX_CASES)
    ]))
    suite.add("11_state", "alternating_keys_and_rem", format_pairs([
        ("Z" * 100, "E") if idx % 4 == 0 else
        (ALPHA[::-1], "B" * 199 + "E") if idx % 4 == 1 else
        ("ROUNDTABLE", "I") if idx % 4 == 2 else
        (ALPHA, "T" * 199 + "A")
        for idx in range(MAX_CASES)
    ]))

    suite.add("12_numeric", "ascii_bounds_and_base3", format_pairs([
        ("A", "E" * MAX_MSG),
        ("Z", "O" * MAX_MSG),
        ("AZ", "H" * MAX_MSG),
        ("ZA", "M" * MAX_MSG),
        ("A" * 50 + "Z" * 50, "A" * 100 + "Z" * 100),
        ("Z" * 50 + "A" * 50, "S" * 100 + "T" * 100),
    ]))
    suite.add("12_numeric", "all_morse_lengths_1_to_4", format_pairs([
        ("ROUNDTABLE", "E"),
        ("ROUNDTABLE", "I"),
        ("ROUNDTABLE", "R"),
        ("ROUNDTABLE", "B"),
        ("ROUNDTABLE", "ET"),
        ("ROUNDTABLE", "IM"),
        ("ROUNDTABLE", "RU"),
        ("ROUNDTABLE", "BZ"),
    ]))

    for variant in range(3):
        suite.add("13_long_run", f"max_work_{variant:02d}", format_pairs([
            ("".join(ALPHA[(idx + variant + pos * 5) % 26] for pos in range(MAX_KEY)),
             "".join(LONG_LETTERS[(idx * 3 + variant + pos) % len(LONG_LETTERS)] for pos in range(MAX_MSG)))
            for idx in range(MAX_CASES)
        ]))

    suite.add("14_extreme", "max_key_max_msg_max_out", format_pairs([
        ("".join(ALPHA[(pos + idx) % 26] for pos in range(MAX_KEY - 26)) + ALPHA[(idx % 26):] + ALPHA[:(idx % 26)],
         "".join(LONG_LETTERS[(pos * 7 + idx) % len(LONG_LETTERS)] for pos in range(MAX_MSG)))
        for idx in range(MAX_CASES)
    ]))
    suite.add("14_extreme", "max_dups_prefix_max_out", format_pairs([
        (ALPHA[idx % 26] * (MAX_KEY - 26) + ALPHA[::-1],
         LONG_LETTERS[(idx * 5) % len(LONG_LETTERS)] * MAX_MSG)
        for idx in range(MAX_CASES)
    ]))

    suite.add("15_envelope", "no_trailing_newline", "JIMMORRISON RIDERSONTHESTORMINTOTHISHOUSEWEAREBORN", raw=True)
    suite.add("15_envelope", "crlf_no_eof_nl", "ROUNDTABLE ABCDEF\r\nKEY E\r\nZYXWVU BBBBB", raw=True)
    suite.add("15_envelope", "tabs_leading_trailing", "\n\t  " + "A" * MAX_KEY + "\t  \t" + "B" * MAX_MSG + "  \n\n", raw=True)
    suite.add("15_envelope", "max_single_line_no_nl", "Q" * MAX_KEY + " " + "Z" * MAX_MSG, raw=True)

    suite.skip(
        "16_recursion",
        "The Fractionated Morse cipher is a single linear pass over input characters with no tree, graph, or recursive structure defined by the statement.",
    )
    suite.skip(
        "17_memory",
        "Total input is capped at 100 lines of 100-char keys and 200-char plaintexts (30,200 bytes), processed one line at a time in constant fixed buffers.",
    )
    suite.skip(
        "18_precision",
        "The cipher performs exact discrete substitution over uppercase ASCII letters and three Morse symbols with no floating-point values or rounding.",
    )
    suite.skip(
        "19_collision",
        "The keyword alphabet has a fixed domain of 26 uppercase letters tracked by a direct 26-slot boolean array, with no hash table or collision-prone container.",
    )
    suite.skip(
        "20_heuristic_trap",
        "The statement defines a unique deterministic encoding with no optimization objective, greedy decision, or approximate choice.",
    )

    report = suite.write()
    print(
        f"FMORSE1 suite level={report['suite_level']} cases={report['case_count']} "
        f"unique={report['unique_inputs']} seeds={report['random_seed_count']} "
        f"max_in={report['max_input_bytes']} max_out={report['max_output_bytes']}"
    )


if __name__ == "__main__":
    build_suite()
