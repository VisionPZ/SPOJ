#!/usr/bin/env python3
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_INPUT_BYTES = 4096
MAX_GROWTH_LIMIT = 100000


def build_task1_rules():
    return [
        ("()", "a"),
        ("(a)", "a"),
        ("aa", "a"),
        ("aw", "w"),
        ("wa", "w"),
        ("ww", "w"),
        ("(", "w"),
        (")", "w"),
        ("w", "WRONG"),
        ("a", "RIGHT"),
    ]


def build_task2_rules():
    rules = []
    processed = "abcdefghij"
    for ch in processed + "0123456789+":
        rules.append(("u" + ch, ch + "u"))
    rules.append(("u@", "@U"))
    for ch in processed + "0123456789+":
        rules.append(("q" + ch, ch + "q"))
    rules.append(("q@", "@Q"))
    rules.extend([
        ("QQ", "Q"),
        ("Uk", "kU"),
        ("Qk", "kQ"),
        ("UQ", "QU"),
        ("Uy", "yU"),
        ("Qy", "QU"),
        ("U" * 10, "k"),
    ])
    for idx, ch in enumerate(processed):
        rules.append((ch + "r", "r" + str(idx)))
    rules.extend([("+r", "r+"), ("r", ""), ("=?", "t@")])
    for ch in processed:
        rules.append((ch + "t", "t" + ch))
    for idx in range(10):
        rules.append((str(idx) + "t", "s" + processed[idx] + "q" + "u" * idx))
    rules.append(("+t", "t+"))
    for idx in range(10):
        rules.append((str(idx) + "s", "s" + str(idx)))
    rules.extend([("+s", "t+"), ("t", ""), ("s", "")])
    for idx in range(9, -1, -1):
        rules.append(("Q" + "U" * idx, "w" + str(idx)))
    rules.extend([("@kw", "t@y"), ("@w", "t@"), ("@y", "r=1"), ("@", "r=")])
    return rules


def build_task3_rules():
    rules = []
    decode_rules = []
    for idx in range(26):
        letter = chr(ord("A") + idx)
        d0 = idx % 3
        d1 = (idx // 3) % 3
        d2 = (idx // 9) % 3
        rules.append((letter + "e", f"e{d2}{d1}{d0}"))
        decode_rules.append(("d" + "xyz"[d0] + "xyz"[d1] + "xyz"[d2], letter + "d"))
    rules.extend([("?", "e|"), ("e", "")])
    for carry in "abc":
        for out_ch in "xyz":
            rules.append((carry + out_ch, out_ch + carry))
    for idx, carry in enumerate("abc"):
        rules.append((carry, "xyz"[idx]))
    for idx, digit in enumerate("012"):
        rules.append((digit + "|", "|" + "abc"[idx]))
    rules.append(("|", "d"))
    rules.extend(decode_rules)
    rules.append(("d", ""))
    return rules


def build_task4_rules():
    return [("z0", "0zz"), ("z1", "1zz"), ("1", "z"), ("0", "")]


def build_task5_rules():
    rules = []
    for high_idx in range(1, 26):
        high_char = chr(ord("A") + high_idx)
        for low_idx in range(high_idx):
            low_char = chr(ord("A") + low_idx)
            rules.append((high_char + low_char, low_char + high_char))
    rules.append(("?", ""))
    return rules


def build_task6_rules():
    rules = [("u@", "@u"), ("v@", "@v"), ("@", "!")]
    for digit in range(10):
        doubled = 2 * digit
        rules.append((str(digit) + "D", ("A" if doubled >= 10 else "D") + str(doubled % 10)))
    for digit in range(10):
        doubled = 2 * digit + 1
        rules.append((str(digit) + "A", ("A" if doubled >= 10 else "D") + str(doubled % 10)))
    rules.extend([("D", ""), ("A", "1"), ("!u", "D!"), ("!v", "A!"), ("!", "")])

    rules.append(("=?", "p:,"))
    for digit in range(10):
        rules.append(("e" + str(digit), str(digit // 2) + ("o" if digit % 2 else "e")))
    for digit in range(10):
        shifted = digit + 10
        rules.append(("o" + str(digit), str(shifted // 2) + ("o" if shifted % 2 else "e")))
    rules.extend([("e:", "p:u"), ("o:", "p:v")])
    for digit in range(10):
        rules.append((str(digit) + "p", "p" + str(digit)))
    rules.extend([("_p", "_z"), ("p", "z"), ("z0", "z"), ("_z:", "p:#"), ("z:", ""), ("z", "e")])

    rules.extend([("Bu", "B"), ("Bv", "B"), ("Ba", "B"), ("Bb", "B"), ("B;", "C"), ("CK", "uC"), ("C", "@")])

    rules.extend([("aS", "Sa"), ("bS", "Sb"), ("uS", "Pa"), ("vS", "Tb")])
    for ch in "uv":
        rules.append((ch + "P", "P" + ch))
        rules.append((ch + "T", "T" + ch))
    rules.extend([("WP", "fW"), ("WT", "iW"), ("XP", "iW"), ("XT", "lW")])
    for ch in "ab":
        rules.append((ch + "f", "f" + ch))
        rules.append((ch + "i", "i" + ch))
        rules.append((ch + "l", "l" + ch))
    rules.extend([
        ("uf", "da"), ("vf", "db"),
        ("ui", "rb"), ("vi", "da"),
        ("ul", "ra"), ("vl", "rb"),
    ])
    for ch in "ab":
        rules.append(("d" + ch, ch + "d"))
        rules.append(("r" + ch, ch + "r"))
    rules.extend([("dWS", "WS"), ("rWS", "iWS"), ("dW", "WJ"), ("rW", "XJ"), ("XS", "iWS")])
    for ch in "uvab":
        rules.append(("J" + ch, ch + "J"))
    rules.extend([
        ("J;", "S;"), ("WS", "U_O"),
        ("Oa", "uO"), ("Ob", "vO"), ("O;", ";"),
        ("aU", "Uu"), ("bU", "Uv"), ("uU", "Uu"), ("vU", "Uv"),
        ("U", "Z"), ("Zu", "Z"), ("Z", ""),
    ])

    rules.extend([("ha", "uh"), ("hb", "vh"), ("hu", "uh"), ("hv", "vh"), ("h;", "|;")])
    rules.extend([("uH", "HM"), ("vH", "HN")])
    for ch in "uv":
        rules.append(("M" + ch, ch + "M"))
        rules.append(("N" + ch, ch + "N"))
    rules.extend([("M|", "|u"), ("N|", "|v"), ("Fu", "uF"), ("Fv", "vF"), ("F|", "_"), ("H", "F")])

    rules.extend([("ac", "ca"), ("bc", "cb"), ("uc", "ma"), ("vc", "nb")])
    for ch in "uv":
        rules.append((ch + "m", "m" + ch))
        rules.append((ch + "n", "n" + ch))
    for sep in "ELG":
        rules.append((sep + "m", "%" + sep))
        rules.append((sep + "n", "&" + sep))
    for ch in "ab":
        rules.append((ch + "%", "%" + ch))
        rules.append((ch + "&", "&" + ch))
    rules.extend([("u%", "ax"), ("v&", "bx"), ("u&", "ay"), ("v%", "bw"), ("%", "k"), ("&", "k")])
    rules.extend([("ka", "uk"), ("kb", "vk"), ("ku", "uk"), ("kv", "vk")])
    for sep in "ELG":
        rules.append(("k" + sep, "Hh"))
    for ch in "ab":
        rules.append(("x" + ch, ch + "x"))
        rules.append(("y" + ch, ch + "y"))
        rules.append(("w" + ch, ch + "w"))
    for sep in "ELG":
        rules.append(("x" + sep, sep + "Y"))
        rules.append(("y" + sep, "LY"))
        rules.append(("w" + sep, "GY"))
    for ch in "uvab":
        rules.append(("Y" + ch, ch + "Y"))
    rules.append(("Y;", "c;"))
    for sep in "ELG":
        rules.append((sep + "c", "q" + sep))
    rules.extend([("aq", "qa"), ("bq", "qb"), ("uq", "uV"), ("vq", "vV"), ("Va", "uV"), ("Vb", "vV")])
    for sep in "ELG":
        rules.append(("V" + sep, "Wg"))
    rules.extend([
        ("ga", "ug"), ("gb", "vg"), ("gu", "ug"), ("gv", "vg"), ("g;", "S;"),
        ("q", "Q"), ("Qa", "uQ"), ("Qb", "vQ"),
        ("QE", "B"), ("QL", "Hh"), ("QG", "Wg"),
    ])

    rules.extend([("#", "_"), (",", ";")])

    rules.extend([
        ("u$", "$u"), ("v$", "$v"), ("_$", "E"),
        ("us", "su"), ("vs", "sv"), ("u_s", "_t"), ("v_s", "v_"),
        ("tu", "ut"), ("tv", "vt"), ("t;", ";K"),
        ("u;", "s;"), ("u_", "_"), ("v;", "$vc;"),
    ])
    return rules


def format_certificate():
    tasks = [
        build_task1_rules(),
        build_task2_rules(),
        build_task3_rules(),
        build_task4_rules(),
        build_task5_rules(),
        build_task6_rules(),
    ]
    lines = []
    for rules in tasks:
        lines.append(str(len(rules)))
        for lhs, rhs in rules:
            lines.append(f"{lhs}->{rhs}")
    return "\n".join(lines) + "\n"


def parse_certificate(out_text):
    if not out_text:
        raise ValueError("empty certificate output")
    lines = out_text.splitlines()
    pos = 0
    tasks = []
    for task_idx in range(1, 7):
        if pos >= len(lines):
            raise ValueError(f"missing rule count for task {task_idx}")
        count_line = lines[pos]
        pos += 1
        if not count_line.isdigit():
            raise ValueError(f"invalid rule count {count_line!r} for task {task_idx}")
        rule_count = int(count_line)
        if rule_count < 0:
            raise ValueError(f"negative rule count for task {task_idx}")
        rules = []
        for rule_idx in range(rule_count):
            if pos >= len(lines):
                raise ValueError(f"truncated rules in task {task_idx} at rule {rule_idx}")
            raw_line = lines[pos]
            pos += 1
            if raw_line.count("->") != 1:
                raise ValueError(f"task {task_idx} rule {rule_idx} bad arrow: {raw_line!r}")
            lhs, rhs = raw_line.split("->", 1)
            if not lhs:
                raise ValueError(f"task {task_idx} rule {rule_idx} empty LHS: {raw_line!r}")
            if lhs == rhs:
                raise ValueError(f"task {task_idx} rule {rule_idx} identity rule: {raw_line!r}")
            if any(ord(ch) < 33 or ord(ch) > 126 for ch in lhs + rhs):
                raise ValueError(f"task {task_idx} rule {rule_idx} invalid char: {raw_line!r}")
            rules.append((lhs, rhs))
        tasks.append(rules)
    if pos != len(lines):
        raise ValueError(f"trailing lines after task 6: {lines[pos:pos + 3]!r}")
    return tasks


def run_markov(rules, initial, max_steps=2_000_000, max_growth=MAX_GROWTH_LIMIT):
    text = initial
    base_len = len(initial)
    peak_growth = 0
    for step in range(max_steps):
        for lhs, rhs in rules:
            idx = text.find(lhs)
            if idx != -1:
                updated = text[:idx] + rhs + text[idx + len(lhs):]
                if updated == text:
                    return updated, step, peak_growth
                text = updated
                growth = len(text) - base_len
                if growth > peak_growth:
                    peak_growth = growth
                if growth > max_growth:
                    raise ValueError(f"growth {growth} exceeded {max_growth} on {initial[:40]!r}")
                break
        else:
            return text, step, peak_growth
    raise ValueError(f"exceeded {max_steps} steps on {initial[:40]!r}")


def check_brackets(text):
    depth = 0
    for ch in text:
        depth += 1 if ch == "(" else -1
        if depth < 0:
            return "WRONG"
    return "RIGHT" if depth == 0 else "WRONG"


def verify_certificate(inp, out):
    _ = inp
    tasks = parse_certificate(out)
    rng = random.Random(20260401)
    score = 0.0
    counts = [len(rules) for rules in tasks]

    r1 = tasks[0]
    if r1:
        t1_cases = [
            "()", ")(", "(", ")", "((", "))",
            "()((())())", "(()", "()()()", "((()))", "(()()())", ")(()",
            "(" * 50 + ")" * 50,
            "(" * 50 + ")" * 49,
            "()" * 40,
        ]
        for _ in range(120):
            length = rng.randint(1, 30)
            t1_cases.append("".join(rng.choice("()") for _ in range(length)))
        for case in t1_cases:
            got, _, _ = run_markov(r1, case)
            exp = check_brackets(case)
            if got != exp:
                raise AssertionError(f"task 1 failed on {case!r}: got {got!r}, expected {exp!r}")
        score += 1.0 + 1.0 / len(r1)

    r2 = tasks[1]
    if r2:
        t2_cases = [
            (2, 2), (25, 76), (1, 1), (9, 1), (1, 9), (99, 1),
            (1, 99999), (10000, 5), (9999, 9999),
            (10 ** 100 - 1, 1), (1, 10 ** 100 - 1),
            (10 ** 100 - 1, 10 ** 100 - 1),
            (10 ** 99, 10 ** 99),
        ]
        for _ in range(50):
            d1 = rng.randint(1, 30)
            d2 = rng.randint(1, 30)
            t2_cases.append((rng.randint(1, 10 ** d1), rng.randint(1, 10 ** d2)))
        for left, right in t2_cases:
            inp_str = f"{left}+{right}=?"
            exp = f"{left}+{right}={left + right}"
            got, _, _ = run_markov(r2, inp_str)
            if got != exp:
                raise AssertionError(f"task 2 failed on {inp_str!r}: got {got!r}, expected {exp!r}")
        score += 1.0 + 1.0 / len(r2)

    r3 = tasks[2]
    if r3:
        t3_cases = ["ABBCD", "A", "Z", "AZ", "ZA", "AAABBB", "ABCDEFGHIJKLMNOPQRSTUVWXYZ"]
        for _ in range(60):
            length = rng.randint(1, 35)
            t3_cases.append("".join(rng.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ") for _ in range(length)))
        for case in t3_cases:
            got, _, _ = run_markov(r3, case + "?")
            exp = case[::-1]
            if got != exp:
                raise AssertionError(f"task 3 failed on {case!r}: got {got!r}, expected {exp!r}")
        score += 1.0 + 1.0 / len(r3)

    r4 = tasks[3]
    if r4:
        t4_cases = ["0", "1", "10", "11", "110", "101", "1000", "1111", "1010101", "00110", "10000000000"]
        for _ in range(40):
            val = rng.randint(1, 2048)
            t4_cases.append(bin(val)[2:])
        for case in t4_cases:
            got, _, _ = run_markov(r4, case)
            exp = "z" * int(case, 2)
            if got != exp:
                raise AssertionError(f"task 4 failed on {case!r}: len {len(got)} vs {len(exp)}")
        score += 1.0 + 1.0 / len(r4)

    r5 = tasks[4]
    if r5:
        t5_cases = ["DFAAS", "A", "Z", "ZA", "ZYXWVUTSRQPONMLKJIHGFEDCBA", "AAAA", "ABC"]
        for _ in range(60):
            length = rng.randint(1, 45)
            t5_cases.append("".join(rng.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ") for _ in range(length)))
        for case in t5_cases:
            got, _, _ = run_markov(r5, case + "?")
            exp = "".join(sorted(case))
            if got != exp:
                raise AssertionError(f"task 5 failed on {case!r}: got {got!r}, expected {exp!r}")
        score += 1.0 + 1.0 / len(r5)

    r6 = tasks[5]
    if r6:
        t6_cases = [
            (30, 42), (1, 1), (1, 2), (2, 1), (2, 2), (4, 6), (6, 4),
            (12, 18), (18, 12), (15, 25), (17, 13), (100, 100),
            (1024, 512), (1024, 768), (1024, 1023),
            (32768, 98304), (65536, 65536), (123456, 789012),
            (1000000, 1), (1, 1000000), (1000000, 2), (2, 1000001),
            (121393, 196418), (142298, 230243),
            (99999999, 99999998), (99999999, 33333333), (33333333, 99999999),
            (123456789, 987654321),
        ]
        for _ in range(80):
            t6_cases.append((rng.randint(1, 2000), rng.randint(1, 2000)))
        for a, b in t6_cases:
            inp_str = f"{a}_{b}=?"
            exp = str(math.gcd(a, b))
            got, _, _ = run_markov(r6, inp_str)
            if got != exp:
                raise AssertionError(f"task 6 failed on {inp_str!r}: got {got!r}, expected {exp!r}")
        score += 1.0 + 1.0 / len(r6)

    return score, counts


CANONICAL_OUTPUT = format_certificate()


def oracle(inp):
    _ = inp
    return CANONICAL_OUTPUT


def build_suite():
    expected_output_bytes = len(CANONICAL_OUTPUT.encode("utf-8"))
    suite = Suite(
        "MAR",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=expected_output_bytes,
    )
    suite.add("01_sample", "empty_no_input", "", raw=True)
    suite.add("02_tiny", "single_space", " ", raw=True)
    suite.add("02_tiny", "single_newline", "\n", raw=True)
    suite.add("02_tiny", "single_char", "x", raw=True)
    suite.add("03_boundary", "zero_line", "0\n")
    suite.add("03_boundary", "max_dec_pair", "9" * 100 + "+" + "9" * 100 + "=?\n")
    suite.add("03_boundary", "bracket_pair", "()\n")
    suite.add("04_structured", "sorted_alpha", "ABCDEFGHIJKLMNOPQRSTUVWXYZ?\n")
    suite.add("04_structured", "reverse_alpha", "ZYXWVUTSRQPONMLKJIHGFEDCBA?\n")
    suite.add("04_structured", "all_zeros", "0" * 64 + "\n")
    suite.add("04_structured", "all_ones", "1" * 64 + "\n")
    suite.add("04_structured", "alternating_brackets", "()" * 32 + "\n")
    suite.add("05_adversarial", "nested_brackets", "(" * 100 + ")" * 100 + "\n")
    suite.add("05_adversarial", "fake_rule_arrow", "a->b\nc->d\n")
    suite.add("05_adversarial", "gcd_fib_text", "14930352_24157817=?\n")
    suite.add("05_adversarial", "huge_binary_text", "1" * 200 + "\n")
    suite.random_cases(
        lambda rng, _: "".join(
            rng.choice("0123456789ABCDEF()+-_=? \n") for _ in range(rng.randint(10, 120))
        ) + "\n",
        seeds=32,
    )
    suite.add("07_exhaustive", "empty_brackets_q", "()?\n")
    suite.add("07_exhaustive", "len1_a", "A?\n")
    suite.add("07_exhaustive", "len1_z", "Z?\n")
    suite.add("07_exhaustive", "bin_110", "110\n")
    suite.add("07_exhaustive", "gcd_sample", "30_42=?\n")
    suite.add("08_max_input", "ignored_4k", ("MAR_IGNORED_INPUT\n" * 250)[:MAX_INPUT_BYTES], raw=True)
    suite.add("09_max_output", "full_ruleset", "check_output_length\n")
    suite.add("10_format", "blank_lines", "\n\n\n\n", raw=True)
    suite.add("10_format", "spare_spaces", "   \t   \t   \n", raw=True)
    suite.add("11_state", "repeated_samples", "()\n2+2=?\nABBCD?\n110\nDFAAS?\n30_42=?\n")
    suite.add("11_state", "repeated_twice", "30_42=?\n30_42=?\n30_42=?\n")
    suite.add("12_numeric", "int64_max_text", str(2 ** 63 - 1) + "\n")
    suite.add("12_numeric", "uint64_max_text", str(2 ** 64 - 1) + "\n")
    suite.add("13_long_run", "many_lines", "0\n" * 1800, raw=True)
    suite.add("14_extreme", "full_mixed_4k", ("()25+76=?ABBCD?110DFAAS?30_42=?\n" * 130)[:MAX_INPUT_BYTES], raw=True)
    suite.add("15_envelope", "crlf_tail", "sample\r\n\r\n  \t", raw=True)
    suite.add("15_envelope", "no_trailing_nl", "no_newline_at_eof", raw=True)
    suite.add("15_envelope", "leading_zeros_tabs", "\t0000001\r\n0000002\t\r\n", raw=True)
    suite.skip("16_recursion", "MAR has no input data and emits static Markov rule sets with no recursion.")
    suite.skip("17_memory", "MAR has no input data and outputs fixed rules under 6 KB with constant buffer.")
    suite.skip("18_precision", "MAR uses exact symbolic string rewrite rules and zero floating-point math.")
    suite.skip("19_collision", "MAR has no hash tables, keys, or input-dependent lookup structures.")
    suite.skip("20_heuristic_trap", "MAR emits fixed exact Markov rule sets verified by an independent simulator.")
    return suite


def main():
    if len(sys.argv) >= 2 and sys.argv[1] == "--verify":
        cert_path = Path(sys.argv[2])
        score, counts = verify_certificate("", cert_path.read_text(encoding="utf-8"))
        print(f"certificate OK score={score:.4f} counts={counts}")
        return
    if len(sys.argv) >= 2 and sys.argv[1] == "--print-canonical":
        sys.stdout.write(CANONICAL_OUTPUT)
        return
    score, counts = verify_certificate("", CANONICAL_OUTPUT)
    suite = build_suite()
    report = suite.write()
    print(f"generated {report['case_count']} cases, out={len(CANONICAL_OUTPUT)}B, score={score:.4f}, counts={counts}")


if __name__ == "__main__":
    main()
