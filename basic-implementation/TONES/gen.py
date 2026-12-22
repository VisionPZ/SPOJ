#!/usr/bin/env python3
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE
while ROOT != ROOT.parent and not (ROOT / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

NOTES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
NOTE_INDEX = {note: idx for idx, note in enumerate(NOTES)}
NATURAL_NOTES = ["C", "D", "E", "F", "G", "A", "B"]
SHARP_NOTES = ["C#", "D#", "F#", "G#", "A#"]
CHORD_RE = re.compile(r"^([A-G]#?)(.*)$")
SAMPLE = (
    "7 \n"
    "-3 \n"
    "C D E F G A B \n"
    "8 \n"
    "+2 \n"
    "C Am Dm G C Am Dm G \n"
    "4 \n"
    "+4 \n"
    "F#m D A E \n"
    "5\n"
    "+2 \n"
    "Gmaj7 D D#dim7 Em7 C9 \n"
    "0\n"
)
SAMPLE_EXPECTED = (
    "A B C# D E F# G#\n"
    "D Bm Em A D Bm Em A\n"
    "A#m F# C# G#\n"
    "Amaj7 E Fdim7 F#m7 D9\n"
)
SUFFIX_POOL = [
    "",
    "m",
    "7",
    "9",
    "11",
    "13",
    "5",
    "b5",
    "m#5",
    "m#9",
    "Major",
    "Maj7",
    "maj7",
    "dim7",
    "aug7",
    "m7",
    "m9",
    "m7b5",
    "m7#5",
    "m7(b5)",
    "7(b5)(b9)",
    "7(#5)(#9)",
    "7sus4",
    "add9",
    "add#11",
    "maj7#11",
    "m-5",
    "7-9",
    "(add9)b5",
    "7#9b13",
    "ABCDEF",
    "maj7addB",
    "dimA",
    "7(b9)(#11)",
    "Maj13#11",
    "sus2(b5)",
    "7-5-9",
    "mMaj7#5",
    "69add#11",
]
SUFFIX_CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789()#-"
MAX_INPUT_TARGET = 1_600_000
MAX_OUTPUT_TARGET = 1_700_000


def oracle(text):
    tokens = text.split()
    pos = 0
    lines = []
    while pos < len(tokens):
        count = int(tokens[pos])
        pos += 1
        if count == 0:
            break
        shift = int(tokens[pos])
        pos += 1
        ring = NOTES[shift % 12:] + NOTES[:shift % 12]
        transposed = []
        for _ in range(count):
            chord = tokens[pos]
            pos += 1
            match = CHORD_RE.match(chord)
            assert match is not None, f"invalid chord token: {chord}"
            root, suffix = match.group(1), match.group(2)
            assert root in NOTE_INDEX, f"unsupported root: {root}"
            transposed.append(ring[NOTE_INDEX[root]] + suffix)
        lines.append(" ".join(transposed))
    if not lines:
        return ""
    return "\n".join(lines) + "\n"


def format_case(shift_text, chords):
    return f"{len(chords)}\n{shift_text}\n{' '.join(chords)}\n"


def format_shift(shift, mode):
    if mode == 0:
        return f"+{shift}" if shift >= 0 else str(shift)
    if mode == 1:
        return str(shift)
    if shift == 0:
        return "-0"
    return f"+{shift}" if shift > 0 else str(shift)


def build_max_chord(root, target_len, pad_char, idx):
    need = target_len - len(root)
    pattern = f"7(#{idx % 10})(b{(idx * 3) % 10}){pad_char * 15}"
    return root + pattern[:need]


def build_stream(cases):
    return "".join(cases) + "0\n"


def make_expanding_cases(case_count, chord_count, tag):
    pairs = [
        ("C", "+1"),
        ("D", "+1"),
        ("F", "+1"),
        ("G", "+1"),
        ("A", "+1"),
        ("C", "+3"),
        ("D", "+4"),
        ("E", "-2"),
        ("F", "+5"),
        ("G", "+3"),
        ("A", "-1"),
        ("B", "-1"),
    ]
    cases = []
    for case_idx in range(case_count):
        base_root, shift_text = pairs[case_idx % len(pairs)]
        pad = "ABCDEFGHJKLMNPQRSTUVWXYZ"[(case_idx + tag) % 24]
        chords = [
            build_max_chord(base_root, 15, pad, case_idx + chord_idx + tag)
            for chord_idx in range(chord_count)
        ]
        cases.append(format_case(shift_text, chords))
    return build_stream(cases)


def make_contracting_cases(case_count, chord_count, tag):
    pairs = [
        ("C#", "-1"),
        ("D#", "+1"),
        ("F#", "-1"),
        ("G#", "+1"),
        ("A#", "+1"),
        ("C#", "+1"),
        ("D#", "-1"),
        ("F#", "+1"),
        ("G#", "-1"),
        ("A#", "-1"),
    ]
    cases = []
    for case_idx in range(case_count):
        base_root, shift_text = pairs[case_idx % len(pairs)]
        pad = "abcdefghjkmnpqrstuvwxyz"[(case_idx + tag) % 23]
        chords = [
            build_max_chord(base_root, 15, pad, case_idx + chord_idx + tag)
            for chord_idx in range(chord_count)
        ]
        cases.append(format_case(shift_text, chords))
    return build_stream(cases)


def make_random_block(rng, per_seed):
    cases = []
    produced = 0
    while produced < per_seed:
        remaining = per_seed - produced
        count = rng.randint(1, min(25, remaining))
        shift = rng.randint(-12, 12)
        shift_text = format_shift(shift, rng.randint(0, 2))
        chords = []
        for _ in range(count):
            root = rng.choice(NOTES)
            if rng.random() < 0.7:
                max_suf = 15 - len(root)
                candidates = [
                    suf for suf in SUFFIX_POOL
                    if len(suf) <= max_suf and (len(root) == 2 or not suf.startswith("#"))
                ]
                suffix = rng.choice(candidates)
            else:
                suf_len = rng.randint(0, 15 - len(root))
                if suf_len == 0:
                    suffix = ""
                else:
                    first_pool = SUFFIX_CHARS if len(root) == 2 else SUFFIX_CHARS.replace("#", "")
                    suffix = rng.choice(first_pool) + "".join(
                        rng.choice(SUFFIX_CHARS) for _ in range(suf_len - 1)
                    )
            chords.append(root + suffix)
        cases.append(format_case(shift_text, chords))
        produced += count
    return build_stream(cases)


def make_exhaustive_cases():
    items = []
    for shift in range(-12, 13):
        sign = "+" if shift > 0 else ""
        items.append((f"shift_{shift:+d}".replace("+", "p").replace("-", "m"),
                      build_stream([format_case(f"{sign}{shift}", NOTES)])))
    items.append(("all_roots_b5", build_stream([
        format_case("+1", [note + "b5" for note in NOTES]),
        format_case("-1", [note + "m#9" for note in NOTES]),
        format_case("+5", [note + "m-5" for note in NOTES]),
    ])))
    return items


def assert_oracle():
    assert oracle(SAMPLE) == SAMPLE_EXPECTED
    assert oracle("0\n") == ""
    assert oracle("1\n+1\nB\n1\n-1\nC\n0\n") == "C\nB\n"
    assert oracle("2\n-12\nF#m7b5 G7(b5)(b9)\n0\n") == "F#m7b5 G7(b5)(b9)\n"
    assert oracle("1\n+2\nBb5\n0\n") == "C#b5\n"


def main():
    assert_oracle()
    suite = Suite(
        "TONES",
        oracle,
        HERE,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )
    suite.sample(SAMPLE)

    suite.add("02_tiny", "immediate_zero", "0\n")
    suite.add("02_tiny", "single_c_zero", build_stream([format_case("0", ["C"])]))
    suite.add("02_tiny", "single_b_wrap_up", build_stream([format_case("+1", ["B"])]))
    suite.add("02_tiny", "single_c_wrap_down", build_stream([format_case("-1", ["C"])]))
    suite.add("02_tiny", "single_fsharp_neg12", build_stream([format_case("-12", ["F#"])]))

    suite.add("03_boundary", "shift_extremes", build_stream([
        format_case("-12", NOTES),
        format_case("-11", NOTES),
        format_case("-1", NOTES),
        format_case("0", NOTES),
        format_case("+1", NOTES),
        format_case("+11", NOTES),
        format_case("+12", NOTES),
    ]))
    suite.add("03_boundary", "b_followed_by_b5", build_stream([
        format_case("+1", ["B", "Bb5", "Bb9", "Bb5(b9)", "A#b5", "C#b5"]),
        format_case("-1", ["B", "Bb5", "Bb9", "Bb5(b9)", "A#b5", "C#b5"]),
    ]))
    suite.add("03_boundary", "single_case_n1000_max15", build_stream([
        format_case("+12", [
            build_max_chord(NOTES[idx % 12], 15, "X", idx) for idx in range(1000)
        ])
    ]))

    suite.add("04_structured", "ascending_and_descending", build_stream([
        format_case("+3", NOTES),
        format_case("-3", list(reversed(NOTES))),
        format_case("+6", [NOTES[idx % 12] + "Major" for idx in range(24)]),
        format_case("-6", [NOTES[idx % 12] + "m7(b5)" for idx in range(24)]),
    ]))
    suite.add("04_structured", "all_equal_chords", build_stream([
        format_case("+7", ["G7(b5)(b9)"] * 100),
        format_case("-7", ["A#Maj7#11"] * 100),
    ]))
    suite.add("04_structured", "special_suffix_chars", build_stream([
        format_case("+2", [
            "CMajor", "F#Major", "D#Maj7", "A#b5", "G7(b5)(b9)",
            "Cmaj7#11", "G7(#5)(#9)", "D#m7#5", "F#7-9", "E(add9)b5",
            "B7sus4", "Ab5", "Cb5", "F7#9b13", "G#m-5",
        ]),
        format_case("-5", [
            "A#7(#5)(#9)", "C#m7(b5)", "D7-5-9", "E69add#11", "FmMaj7#5",
            "G#dim7", "Bmaj7#11", "C(add9)", "D#sus2(b5)", "F#7#9b13",
        ]),
    ]))

    suite.add("05_adversarial", "suffix_sharps_and_root_letters", build_stream([
        format_case("+1", [
            "C#7#9#11#13", "CABCDEFG", "Gmaj7addB", "D#dimA#5", "Bm7#9#11(b5)",
            "F#ABCDEFG#11", "A#7(#5)(#9)", "E7(b5)(#9)", "D#7#5#9", "G#maj7#11",
        ] * 50),
        format_case("-1", [
            "C#7#9#11#13", "CABCDEFG", "Gmaj7addB", "D#dimA#5", "Bm7#9#11(b5)",
            "F#ABCDEFG#11", "A#7(#5)(#9)", "E7(b5)(#9)", "D#7#5#9", "G#maj7#11",
        ] * 50),
    ]))
    suite.add("05_adversarial", "max_expand_single_case", make_expanding_cases(1, 1000, 3))
    suite.add("05_adversarial", "max_contract_single_case", make_contracting_cases(1, 1000, 5))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive_cases)

    suite.add("08_max_input", "hundred_max_cases", build_stream([
        format_case(
            format_shift((case_idx % 25) - 12, case_idx % 3),
            [
                build_max_chord(NOTES[(case_idx + chord_idx) % 12], 15, "Z", case_idx + chord_idx)
                for chord_idx in range(1000)
            ],
        )
        for case_idx in range(100)
    ]))
    suite.add("09_max_output", "hundred_expanding_cases", make_expanding_cases(100, 1000, 11))

    suite.add("10_format", "blank_lines_and_spaces", (
        "\n\n  7   \n\n  -3  \n\n   C   D   E   F   G   A   B   \n\n"
        "  4 \n +0 \n  F#m   D   A   E  \n\n"
        "  3 \n -0 \n  A#b5   G7(b5)(b9)   C#Maj7  \n\n"
        "  0  \n\n"
    ))
    suite.add("10_format", "crlf_lines", (
        "5\r\n+2\r\nGmaj7 D D#dim7 Em7 C9\r\n"
        "4\r\n-4\r\nA#m F# C# G#\r\n"
        "0\r\n"
    ), raw=True, expected="Amaj7 E Fdim7 F#m7 D9\nF#m D A E\n")

    suite.add("11_state", "repeated_alternating_blocks", build_stream([
        format_case(shift_text, [note + "m7b5" for note in NOTES] * 20)
        for shift_text in ["+12", "-12", "+1", "-1", "+5", "-5", "0", "+11", "-11", "+6", "-6"] * 3
    ]))
    suite.add("12_numeric", "signed_and_leading_zeros", (
        "0004\n+02\nC D#m F#7 B\n"
        "0004\n-03\nC D#m F#7 B\n"
        "0003\n+00\nA#b5 C# G7(b5)(b9)\n"
        "0003\n-00\nA#b5 C# G7(b5)(b9)\n"
        "0012\n+12\n" + " ".join(NOTES) + "\n"
        "0012\n-12\n" + " ".join(NOTES) + "\n"
        "0000\n"
    ))

    suite.add("13_long_run", "two_hundred_varied_n1000", build_stream([
        format_case(
            format_shift(((case_idx * 7) % 25) - 12, case_idx % 2),
            [
                NOTES[(case_idx * 3 + chord_idx) % 12]
                + SUFFIX_POOL[(case_idx + chord_idx) % len(SUFFIX_POOL)]
                for chord_idx in range(1000)
            ],
        )
        for case_idx in range(200)
    ]))
    suite.add("14_extreme", "combined_maxima", build_stream([
        format_case(
            format_shift(1 if case_idx % 2 == 0 else -1, 0),
            [
                build_max_chord(
                    (NATURAL_NOTES if case_idx % 2 == 0 else SHARP_NOTES)[chord_idx % (7 if case_idx % 2 == 0 else 5)],
                    15,
                    "M" if case_idx % 2 == 0 else "N",
                    case_idx * 17 + chord_idx,
                )
                for chord_idx in range(1000)
            ],
        )
        for case_idx in range(100)
    ]))
    suite.add("15_envelope", "no_trailing_newline", (
        "3\n+1\nB C# G#m7\n2\n-1\nC F#b5\n0"
    ), raw=True, expected="C D Am7\nB Fb5\n")
    suite.add("15_envelope", "tabs_crlf_leading_zeros_spaces", (
        "\t  \r\n0003\t \r\n\t+04  \r\n\tC#m\t \tF#7(b5)\tB  \r\n"
        "  \r\n0002\t\r\n-12\t\r\nA#b5\tGmaj7#11\t\r\n"
        "\t0000  "
    ), raw=True, expected="Fm A#7(b5) D#\nA#b5 Gmaj7#11\n")

    suite.skip(
        "16_recursion",
        "Statement defines independent flat chord lists of length n<=1000 with no tree, graph, or recursive structure.",
    )
    suite.add("17_memory", "multi_flush_stream", build_stream([
        format_case(
            format_shift((case_idx % 12) + 1, 0),
            [
                build_max_chord(NOTES[(case_idx * 5 + chord_idx) % 12], 15, "Q", case_idx + chord_idx * 3)
                for chord_idx in range(1000)
            ],
        )
        for case_idx in range(100)
    ]))
    suite.skip(
        "18_precision",
        "Statement uses only discrete integer counts n<=1000, semitone shifts -12<=t<=+12, and symbolic chord strings with no floating-point numbers.",
    )
    suite.skip(
        "19_collision",
        "The 12-note chromatic ring uses a fixed 7-entry letter lookup array and no hash table, dictionary, or dynamic key container exists.",
    )
    suite.skip(
        "20_heuristic_trap",
        "Statement requires an exact deterministic cyclic shift of each chord root modulo 12 with no optimization, greedy, or approximation choice.",
    )

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    main()
