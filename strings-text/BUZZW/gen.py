#!/usr/bin/env python3
import itertools
import random
import string
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "OTHER MATHEMATICS NOT HERE\nAA\n\n"
SAMPLE_EXPECTED = "4\n3\n3\n2\n2\n\n2\n\n"


def parse_lines(text):
    lines = []
    for raw_line in text.split("\n"):
        letters = "".join(ch for ch in raw_line if "A" <= ch <= "Z")
        if not letters:
            break
        lines.append(letters)
    return lines


def brute_line(text):
    n = len(text)
    if n <= 1:
        return []
    out = []
    for length in range(1, n):
        counts = Counter(text[i:i + length] for i in range(n - length + 1))
        best = max(counts.values())
        if best < 2:
            break
        out.append(best)
    return out


def refine_line(text):
    n = len(text)
    if n <= 1:
        return []
    groups = [list(range(n))]
    out = []
    length = 0
    while groups:
        next_groups = []
        best = 0
        for group in groups:
            buckets = {}
            for pos in group:
                idx = pos + length
                if idx < n:
                    ch = text[idx]
                    bucket = buckets.get(ch)
                    if bucket is None:
                        buckets[ch] = [pos]
                    else:
                        bucket.append(pos)
            for bucket in buckets.values():
                size = len(bucket)
                if size >= 2:
                    next_groups.append(bucket)
                    if size > best:
                        best = size
        if not next_groups:
            break
        out.append(best)
        groups = next_groups
        length += 1
    return out


def oracle(text):
    parts = []
    for line in parse_lines(text):
        for freq in refine_line(line):
            parts.append(f"{freq}\n")
        parts.append("\n")
    return "".join(parts)


def make_doc(lines):
    return "".join(line + "\n" for line in lines) + "\n"


def thue_morse(length, zero="A", one="B"):
    out = []
    for i in range(length):
        out.append(one if (bin(i).count("1") & 1) else zero)
    return "".join(out)


def fib_word(length):
    a, b = "A", "B"
    while len(b) < length:
        a, b = b, b + a
    return b[:length]


def verify_oracles():
    assert oracle(SAMPLE) == SAMPLE_EXPECTED
    check_cases = [
        "A",
        "AA",
        "AB",
        "ABA",
        "AAAA",
        "ABABAB",
        "ABCABCABC",
        "OTHERMATHEMATICSNOTHERE",
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
        "ABCDEFGHIJKLMNOPQRSTUVWXYZA",
        "AAAABAAABAAA",
        thue_morse(64),
        fib_word(64),
    ]
    rng = random.Random(20261222)
    for _ in range(40):
        alpha = string.ascii_uppercase[:rng.randint(1, 26)]
        length = rng.randint(1, 60)
        check_cases.append("".join(rng.choice(alpha) for _ in range(length)))
    for item in check_cases:
        assert refine_line(item) == brute_line(item), item


def make_random_line(rng, max_len=1000, alpha_size=None, space_prob=0.15):
    if alpha_size is None:
        alpha_size = rng.choice([1, 2, 3, 4, 8, 13, 26])
    alpha = string.ascii_uppercase[:alpha_size]
    length = rng.randint(1, max_len)
    chars = []
    has_letter = False
    for _ in range(length):
        if rng.random() < space_prob:
            chars.append(" ")
        else:
            chars.append(rng.choice(alpha))
            has_letter = True
    if not has_letter:
        chars[rng.randrange(length)] = rng.choice(alpha)
    return "".join(chars)


def build_max_input():
    rng = random.Random(20260808)
    lines = []
    for i in range(1000):
        if i % 10 == 0:
            line = "".join(" " if (j % 5 == 4) else rng.choice(string.ascii_uppercase)
                           for j in range(1000))
        elif i % 10 == 5:
            alpha = string.ascii_uppercase[:10]
            line = "".join(rng.choice(alpha) for _ in range(1000))
        else:
            line = "".join(rng.choice(string.ascii_uppercase) for _ in range(1000))
        lines.append(line)
    return make_doc(lines)


def build_max_output():
    lines = []
    for i in range(120):
        ch = string.ascii_uppercase[i % 26]
        lines.append(ch * 1000)
    return make_doc(lines)


def main():
    verify_oracles()
    max_input = build_max_input()
    max_input_expected = oracle(max_input)
    max_output = build_max_output()
    max_output_expected = oracle(max_output)

    suite = Suite(
        "BUZZW",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=len(max_input.encode("utf-8")),
        max_output_bytes=len(max_output_expected.encode("utf-8")),
    )

    suite.sample(SAMPLE)

    suite.add_many("02_tiny", [
        make_doc(["A"]),
        make_doc(["Z"]),
        make_doc(["AA"]),
        make_doc(["AB"]),
        make_doc(["BA"]),
        make_doc(["ABA"]),
        make_doc(["AAA"]),
        make_doc(["A B"]),
        make_doc(["A A"]),
        make_doc(["A", "B", "AA"]),
    ])

    suite.add_many("03_boundary", [
        make_doc(["A" * 1000]),
        make_doc(["Z" * 1000]),
        make_doc(["A" * 999]),
        make_doc([("ABCDEFGHIJKLMNOPQRSTUVWXYZ" * 39)[:1000]]),
        make_doc(["ABCDEFGHIJKLMNOPQRSTUVWXYZ"]),
        make_doc(["ABCDEFGHIJKLMNOPQRSTUVWXYZA"]),
        make_doc(["B" + "A" * 999]),
        make_doc(["A" * 499 + "B" + "A" * 500]),
        make_doc(["A" * 999 + "B"]),
        make_doc(["A " * 500]),
        make_doc([" " * 999 + "A"]),
        make_doc(["A" + " " * 999]),
    ])

    staircase = "".join(ch * (idx + 1) for idx, ch in enumerate(string.ascii_uppercase))
    sorted_alpha = "".join(ch * 38 for ch in string.ascii_uppercase) + "Z" * 12
    reverse_alpha = "".join(ch * 38 for ch in reversed(string.ascii_uppercase)) + "A" * 12
    suite.add_many("04_structured", [
        make_doc([sorted_alpha]),
        make_doc([reverse_alpha]),
        make_doc(["AB" * 500]),
        make_doc(["ABC" * 333 + "A"]),
        make_doc(["ABCDE" * 100 + "EDCBA" * 100]),
        make_doc(["ABCDEFGHIJ" * 50 + "ABCDEFGHIJ" * 50]),
        make_doc([staircase]),
        make_doc([fib_word(1000)]),
    ])

    suite.add_many("05_adversarial", [
        make_doc(["A" * 499 + "B" + "A" * 499]),
        make_doc(["A" * 332 + "B" + "A" * 332 + "B" + "A" * 334]),
        make_doc(["AB" * 250 + "AC" * 250]),
        make_doc(["AAABAAAB" * 125]),
        make_doc(["ABABAC" * 166 + "ABAB"]),
        make_doc(["AAAAB" * 200]),
        make_doc(["AABB" * 250]),
        make_doc(["A" * 250 + "B" * 250 + "A" * 250 + "B" * 250]),
    ])

    def random_block(rng, per_seed):
        count = rng.randint(2, 6)
        lines = [make_random_line(rng, max_len=rng.choice([10, 40, 120, 400, 1000]))
                 for _ in range(count)]
        return make_doc(lines)

    suite.random_cases(random_block, seeds=32, per_seed=10)

    def exhaustive_all():
        words = []
        for length in range(1, 6):
            for tup in itertools.product("AB", repeat=length):
                words.append("".join(tup))
        chunk = 16
        for start in range(0, len(words), chunk):
            yield f"bin_{start:02d}", make_doc(words[start:start + chunk])

    suite.exhaustive_cases(exhaustive_all)

    suite.add("08_max_input", "thousand_lines", max_input, expected=max_input_expected)
    suite.add("09_max_output", "monotone_lines", max_output, expected=max_output_expected)

    suite.add_many("10_format", [
        "   A   A   \n\n",
        "O T H E R   M A T H E M A T I C S   N O T   H E R E\n\n",
        "  AB  AB  \n  CD  CD  \n\n",
        "X" + " " * 20 + "X" + " " * 20 + "X\n\n",
    ])

    suite.add_many("11_state", [
        make_doc(["A" * 1000, "A", "AB", "AA", "OTHER MATHEMATICS NOT HERE", "Z"]),
        make_doc(["AB" * 500, "XYZ", "AA" * 500, "Q", "BBBB"]),
        make_doc([("ABCDEFGHIJKLMNOPQRSTUVWXYZ" * 39)[:1000], "A" * 1000, "BC"]),
    ])

    suite.add_many("12_numeric", [
        make_doc(["D" * 1000, "E" * 999]),
        make_doc(["A" * 100, "A" * 99, "A" * 10, "A" * 9, "A" * 2]),
        make_doc(["B" * 1000, "C" * 500 + "D" * 500]),
    ])

    suite.add_many("13_long_run", [
        make_doc(["OTHER MATHEMATICS NOT HERE"] * 200),
        make_doc(["ABCDEABCDE" * 5] * 200),
    ])

    suite.add("14_extreme", "combined_maxima", make_doc([
        "A" * 1000,
        "AB" * 500,
        "A " * 500,
        thue_morse(1000),
        fib_word(1000),
        "A" * 499 + "B" + "A" * 500,
        ("ABCDEFGHIJKLMNOPQRSTUVWXYZ" * 39)[:1000],
        "Z",
    ]))

    envelope_items = [
        ("crlf_sample", "OTHER MATHEMATICS NOT HERE\r\nAA\r\n\r\n"),
        ("tabs_and_spaces", "\tA\t \tA\t\n\t \n"),
        ("trailing_spaces", "AA   \n   \n"),
        ("eof_no_blank_nl", "AA\n"),
        ("eof_no_newline", "AA"),
        ("empty_all", ""),
        ("empty_nl", "\n"),
        ("empty_crlf", "\r\n"),
    ]
    for label, raw_text in envelope_items:
        suite.add("15_envelope", label, raw_text, raw=True)

    suite.skip(
        "16_recursion",
        "The statement defines flat lines of up to 1000 uppercase letters with no tree, graph, or recursive structure; the solver is strictly iterative.",
    )

    suite.add("17_memory", "repeated_full_lines", make_doc(
        [(string.ascii_uppercase[i % 26] * 10 + string.ascii_uppercase[(i + 1) % 26] * 10) * 50
         for i in range(400)]
    ))

    suite.skip(
        "18_precision",
        "The statement counts exact integer substring frequencies only; there is no floating-point math, rounding, or modular arithmetic.",
    )

    suite.add_many("19_collision", [
        make_doc([thue_morse(1000)]),
        make_doc([thue_morse(500, "A", "B") + thue_morse(500, "B", "A")]),
        make_doc([fib_word(1000)[::-1]]),
        make_doc(["A" * 200 + "B" + "A" * 200 + "C" + "A" * 200 + "B" + "A" * 200]),
    ])

    suite.add_many("20_heuristic_trap", [
        make_doc(["AXAYAZAWABCDEBCDEBCDEBCDE"]),
        make_doc(["AAAA"]),
        make_doc(["ABABAB"]),
        make_doc(["ABCABCA"]),
        make_doc(["XXXXXXABCDEFABCDEFABCDEFABCDEF"]),
    ])

    suite.write()


if __name__ == "__main__":
    main()
