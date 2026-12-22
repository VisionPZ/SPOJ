#!/usr/bin/env python3
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_CASES = 4000
MAX_INPUT_BYTES = 648000
MAX_OUTPUT_BYTES = 332000


def parse_pattern_oracle(pat):
    parsed = []
    i = 0
    n = len(pat)
    while i < n:
        ch = pat[i]
        if ch in ("*", "+"):
            if parsed:
                mask, q = parsed[-1]
                if ch == "*":
                    parsed[-1] = (mask, "*")
                elif q == "":
                    parsed[-1] = (mask, "+")
                i += 1
            else:
                parsed.append((frozenset((ord(ch),)), ""))
                i += 1
        elif ch == ".":
            parsed.append((frozenset(range(256)), ""))
            i += 1
        elif ch == "\\":
            if i + 1 < n:
                parsed.append((frozenset((ord(pat[i + 1]),)), ""))
                i += 2
            else:
                parsed.append((frozenset((ord("\\"),)), ""))
                i += 1
        elif ch == "[":
            i += 1
            neg = False
            if i < n and pat[i] == "^":
                neg = True
                i += 1
            allowed = set()
            while i < n and pat[i] != "]":
                if pat[i] == "\\" and i + 1 < n:
                    lo = ord(pat[i + 1])
                    i += 2
                else:
                    lo = ord(pat[i])
                    i += 1
                if i < n and pat[i] == "-" and i + 1 < n and pat[i + 1] != "]":
                    i += 1
                    if pat[i] == "\\" and i + 1 < n:
                        hi = ord(pat[i + 1])
                        i += 2
                    else:
                        hi = ord(pat[i])
                        i += 1
                    if lo <= hi:
                        allowed.update(range(lo, hi + 1))
                else:
                    allowed.add(lo)
            if i < n and pat[i] == "]":
                i += 1
            if neg:
                allowed = set(range(256)) - allowed
            parsed.append((frozenset(allowed), ""))
        else:
            parsed.append((frozenset((ord(ch),)), ""))
            i += 1

    atoms = []
    for allowed, q in parsed:
        if q == "":
            atoms.append((allowed, False))
        elif q == "*":
            atoms.append((allowed, True))
        else:
            atoms.append((allowed, False))
            atoms.append((allowed, True))
    return atoms


def match_oracle(pat, text):
    atoms = parse_pattern_oracle(pat)
    m = len(atoms)
    if m == 0:
        return (0, 0)
    star_bits = 0
    exact_bits = 0
    for j, (_, is_star) in enumerate(atoms):
        if is_star:
            star_bits |= 1 << j
        else:
            exact_bits |= 1 << j
    accept_bit = 1 << m
    eps_cache = {}

    def eps_close(mask):
        cached = eps_cache.get(mask)
        if cached is not None:
            return cached
        cur = mask
        while True:
            nxt = cur | ((cur & star_bits) << 1)
            if nxt == cur:
                break
            cur = nxt
        eps_cache[mask] = cur
        return cur

    codes = [ord(c) for c in text]
    char_match = {}
    for code in set(codes):
        bits = 0
        for j, (allowed, _) in enumerate(atoms):
            if code in allowed:
                bits |= 1 << j
        char_match[code] = bits

    start_state = eps_close(1)
    n = len(codes)
    for left in range(n + 1):
        cur = start_state
        best_r = left if (cur & accept_bit) else -1
        for r in range(left, n):
            active = cur & char_match[codes[r]]
            nxt = (active & star_bits) | ((active & exact_bits) << 1)
            if not nxt:
                break
            cur = eps_close(nxt)
            if cur & accept_bit:
                best_r = r + 1
        if best_r != -1:
            return (left, best_r)
    return None


def oracle(raw_text):
    lines = []
    pos = 0
    total = len(raw_text)
    while pos < total:
        nl = raw_text.find("\n", pos)
        if nl == -1:
            end = total
            nxt = total
        else:
            end = nl
            nxt = nl + 1
        if end > pos and raw_text[end - 1] == "\r":
            end -= 1
        lines.append(raw_text[pos:end])
        pos = nxt

    out_lines = []
    idx = 0
    while idx < len(lines):
        pat = lines[idx]
        idx += 1
        if pat == "end":
            break
        if idx >= len(lines):
            break
        text = lines[idx]
        idx += 1
        span = match_oracle(pat, text)
        if span is None:
            out_lines.append(text)
        else:
            l, r = span
            out_lines.append(text[:l] + "(" + text[l:r] + ")" + text[r:])
    if not out_lines:
        return ""
    return "\n".join(out_lines) + "\n"


def format_pairs(pairs, include_end=True, eol="\n", trailing_eol=True):
    parts = []
    for pat, text in pairs:
        parts.append(pat)
        parts.append(text)
    if include_end:
        parts.append("end")
    body = eol.join(parts)
    if trailing_eol and parts:
        body += eol
    return body


def sanity_check_with_re():
    pairs = [
        (".*", "asdf"),
        ("f.*d.", "sefdfsde"),
        ("[0-9]+", "asd345dsf"),
        (r"[^\*-\*]", "**asdf**fasd"),
        ("b[a-z]*r[s-u]*", "abcdefghijklmnopqrstuvwxyz"),
        ("[T-F]", "dfkgjf"),
        ("a*", "bbb"),
        ("a*", "baaaaa"),
        ("a+", "abaaa"),
        ("a.*b", "aabxaxb"),
        (r"\.+", "ab...cd"),
        (r"\[[0-9]+\]", "x[42]y"),
        ("a*b", "baab"),
        ("", "abc"),
        ("", ""),
    ]
    py_patterns = [
        r".*",
        r"f.*d.",
        r"[0-9]+",
        r"[^*]",
        r"b[a-z]*r[s-u]*",
        r"(?!)",
        r"a*",
        r"a*",
        r"a+",
        r"a.*b",
        r"\.+",
        r"\[[0-9]+\]",
        r"a*b",
        r"",
        r"",
    ]
    for (pat, text), py_pat in zip(pairs, py_patterns):
        got = match_oracle(pat, text)
        m = re.search(py_pat, text)
        exp = None if m is None else m.span()
        assert got == exp, f"mismatch for {pat!r} on {text!r}: got {got}, exp {exp}"


def make_random_atom(rng):
    kind = rng.randint(0, 9)
    alphabet = "abcde0129*+-.[]^\\ "
    if kind <= 3:
        ch = rng.choice("abcde0129 ")
        return ch
    if kind == 4:
        return "."
    if kind == 5:
        ch = rng.choice(alphabet)
        return "\\" + ch
    if kind in (6, 7):
        c1 = rng.choice("abcd0189*+-.\\[]^")
        c2 = rng.choice("abcd0189*+-.\\[]^")
        if c1 in ("\\", "]"):
            c1 = "\\" + c1
        if c2 in ("\\", "]"):
            c2 = "\\" + c2
        prefix = "^" if kind == 7 else ""
        return f"[{prefix}{c1}-{c2}]"
    ch = rng.choice("abcde012")
    return ch


def make_random_pattern(rng, max_len=30):
    parts = []
    cur_len = 0
    count = rng.randint(0, 10)
    for _ in range(count):
        atom = make_random_atom(rng)
        q = rng.choice(["", "", "", "*", "+"])
        piece = atom + q
        if cur_len + len(piece) > max_len:
            break
        parts.append(piece)
        cur_len += len(piece)
    return "".join(parts)


def make_random_text(rng, max_len=40):
    length = rng.randint(0, max_len)
    alphabet = "abcde0129*+-.[]^\\() "
    return "".join(rng.choice(alphabet) for _ in range(length))


def make_random_block(rng, per_seed=35):
    pairs = []
    for _ in range(per_seed):
        pairs.append((make_random_pattern(rng), make_random_text(rng)))
    return format_pairs(pairs)


def make_exhaustive():
    atoms = ["a", "b", "."]
    quants = ["", "*", "+"]
    one_atom = [a + q for a in atoms for q in quants]
    texts = ["", "a", "b", "aa", "ab", "ba", "bb", "aba", "bab"]
    cases = []
    for idx, pat in enumerate(one_atom):
        pairs = [(pat, t) for t in texts]
        cases.append((f"one_{idx:02d}", format_pairs(pairs)))
    two_pairs = []
    for p1 in one_atom:
        for p2 in one_atom:
            pat = p1 + p2
            for t in ("", "a", "b", "ab", "ba", "aba"):
                two_pairs.append((pat, t))
    cases.append(("two_all", format_pairs(two_pairs)))
    return cases


def main():
    sanity_check_with_re()

    sample_in = (
        ".*\n"
        "asdf\n"
        "f.*d.\n"
        "sefdfsde\n"
        "[0-9]+\n"
        "asd345dsf\n"
        "[^\\*-\\*]\n"
        "**asdf**fasd\n"
        "b[a-z]*r[s-u]*\n"
        "abcdefghijklmnopqrstuvwxyz\n"
        "[T-F]\n"
        "dfkgjf\n"
        "end\n"
    )
    sample_expected = (
        "(asdf)\n"
        "se(fdfsde)\n"
        "asd(345)dsf\n"
        "**(a)sdf**fasd\n"
        "a(bcdefghijklmnopqrstu)vwxyz\n"
        "dfkgjf\n"
    )
    assert oracle(sample_in) == sample_expected, f"sample mismatch: {oracle(sample_in)!r}"

    suite = Suite(
        "PATT",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample(sample_in)

    suite.add("02_tiny", "immediate_end", "end\n", raw=True)
    suite.add("02_tiny", "empty_eof", "", raw=True)
    suite.add("02_tiny", "empty_pair", format_pairs([("", ""), ("", "x"), ("a*", ""), ("a+", "")]))
    suite.add("02_tiny", "single_chars", format_pairs([("a", "a"), ("a", "b"), (".", "a"), (".", "")]))
    suite.add("02_tiny", "odd_line_eof", "abc\n", raw=True)
    suite.add("02_tiny", "no_end_eof", "a+\nxxaaayy\n", raw=True)

    suite.add("03_boundary", "len80_exact", format_pairs([
        ("a" * 80, "a" * 80),
        ("a" * 80, "a" * 79),
        (".*" * 40, "z" * 80),
        ("a+" * 40, "a" * 80),
        ("a+" * 40, "a" * 39),
        ("[a-z]" * 16, "0123456789" + "a" * 16 + "9876543210"),
    ]))
    suite.add("03_boundary", "class_edges", format_pairs([
        ("[a-a]", "zzazz"),
        ("[^a-a]", "aaab"),
        ("[T-F]", "ABCDEFG"),
        ("[^T-F]", "ABCDEFG"),
        ("[ -~]+", "hello world 123!"),
        (r"[\[-\]]+", r"ab[\]cd"),
        (r"[\^-\^]+", "ab^^cd"),
        (r"[^^-^]+", "^^abc^^"),
        (r"[a--]", "abc-def"),
        (r"[+-a]+", "0+-aZ"),
        (r"[\--0]+", "a,-./01b"),
        (r"[\*-\*]", "ab*cd"),
        (r"[a-\]]", "AB"),
        (r"[A-\]]+", "Z[\\]a"),
        ("a", "abbbbb"),
        ("b", "aaaaab"),
    ]))

    suite.add("04_structured", "patterns", format_pairs([
        ("a*a*a*", "aaaaaa"),
        ("a+a+a+", "aa"),
        ("a+a+a+", "aaa"),
        ("a+a+a+", "aaaaaa"),
        ("a**", "aaab"),
        ("a*+", "aaab"),
        ("a+*", "bbb"),
        ("a+*", "aaab"),
        ("a++", "a"),
        ("a++", "aaa"),
        ("(ab)+", "(ab)"),
        (r"\(\)\[\]\*\+\\\.\^\-", "()[]*+\\.^-"),
        ("ab", "abababab"),
        ("z*", "zyxwvutsrqponmlkjihgfedcba"),
        ("a*b*c*", "cba"),
    ]))

    adv_pairs = [
        ("a*" * 39 + "b", "a" * 80),
        ("a*" * 39 + "b", "a" * 79 + "b"),
        (".*" * 39 + "x", "a" * 80),
        (".*" * 39 + "x", "a" * 79 + "x"),
        ("[a-z]*" * 11 + "Z", "a" * 80),
        ("[a-z]+" * 11 + "Z", "a" * 80),
        ("c" + "a*" * 38 + "b", "c" + "a" * 79),
        ("a?" * 40, "a" * 80),
        (r"\\*" * 39 + "x", "\\" * 80),
        (".*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*.*y", "x" * 80),
    ]
    suite.add("05_adversarial", "backtracking_traps", format_pairs(adv_pairs))

    suite.random_cases(make_random_block, seeds=36, per_seed=35)

    suite.exhaustive_cases(make_exhaustive)

    max_in_pairs = [
        (("ab" * 40) if i % 4 == 0 else (".*" * 40) if i % 4 == 1 else ("[a-z]*" * 13 + "aa") if i % 4 == 2 else ("a" * 79 + "b"),
         ("a" * 80) if i % 2 == 0 else ("ab" * 40))
        for i in range(MAX_CASES)
    ]
    suite.add("08_max_input", "four_thousand_80", format_pairs(max_in_pairs))

    max_out_pairs = [
        (".*" if i % 2 == 0 else "[a-zA-Z0-9]+",
         ("a" * 79 + str(i % 10)))
        for i in range(MAX_CASES)
    ]
    suite.add("09_max_output", "four_thousand_match", format_pairs(max_out_pairs))

    suite.add("10_format", "spaces_and_end_text", format_pairs([
        ("  a  ", "x  a  y"),
        ("[a-z]+", "end"),
        (r"\end", "the end is near"),
        ("endx", "friendx"),
        (r"\(.*\)", "foo(bar)baz"),
        ("a", " a b "),
        ("   ", "     "),
        ("[^ - ]+", "   abc   "),
    ]) + "should_be_ignored\nmore_ignored\n", raw=True)
    suite.add("10_format", "end_terminates_early", format_pairs([
        ("[a-z]+", "abc"),
        ("end", "the end is near"),
        ("[0-9]+", "123"),
    ]) + "trailing\n", raw=True)

    state_pairs = []
    cycle = [
        ("[T-F]", "abcdef"),
        ("[^T-F]+", "abcdef"),
        ("a*", "bbb"),
        ("a+", "bbb"),
        ("a+", "baaab"),
        (".*" * 40, "x" * 80),
        (r"\*+", "a***b"),
        (r"[^\*-\*]+", "**ok**"),
        ("[0-9]+", "ab12cd34"),
        ("", "keep"),
    ]
    for k in range(120):
        state_pairs.append(cycle[k % len(cycle)])
    suite.add("11_state", "mixed_cycle", format_pairs(state_pairs))

    suite.add("12_numeric", "ascii_and_digits", format_pairs([
        ("[0-9]+", "abc0123456789xyz"),
        ("[^0-9]+", "123abc456"),
        ("[0-0]+", "1100011"),
        ("[0-/]", "0123456789/"),
        ("[ -!]+", "a ! b"),
        ("[}-~]+", "a}~b"),
        ("[\t-\t]+", "a\t\tb"),
        ("[^ -~]+", "abc\tdef"),
        ("[0-9]*" * 8 + "x", "1234567890" * 4 + "x"),
    ]))

    long_run_pairs = [
        ("a*" * 20 + "b" + "c*" * 19, "a" * 39 + "b" + "c" * 40)
        if i % 3 == 0 else
        (".*" * 39 + "Z", "x" * 80)
        if i % 3 == 1 else
        ("[a-m]+" * 13 + "zz", "abcdefghijklm" * 6 + "zz")
        for i in range(MAX_CASES)
    ]
    suite.add("13_long_run", "sustained_nfa", format_pairs(long_run_pairs))

    extreme_pairs = [
        ("[^0-9]*" + "[a-z]+" + r"\*+" + "[^A-Z]*" + "[0-9]+" + r"\.+" + ".*" * 10,
         "ab***cd12..xyz" + "q" * 65)
        if i % 2 == 0 else
        ("[^a-a]*" + "[T-F]" + ".*" * 30,
         "b" * 80)
        for i in range(MAX_CASES)
    ]
    suite.add("14_extreme", "combined_maxima", format_pairs(extreme_pairs))

    crlf_in = format_pairs([
        (".*", "asdf"),
        ("f.*d.", "sefdfsde"),
        ("[0-9]+", "asd345dsf"),
        ("[a-z]+", "end"),
        ("a\t+b", "x\t\t\ta\t\tb"),
    ], include_end=True, eol="\r\n", trailing_eol=True)
    suite.add("15_envelope", "crlf_and_tabs", crlf_in, raw=True)
    suite.add("15_envelope", "no_trailing_nl", "a+\nxxaaayy\nend", raw=True)
    suite.add("15_envelope", "premature_eof_no_nl", "a+\nxxaaayy", raw=True)
    suite.add("15_envelope", "crlf_premature_eof", "a+\r\nxxaaayy\r\n[0-9]+", raw=True)
    suite.add("15_envelope", "leading_trailing_spaces", "  a+  \n  aaa  \nend\n", raw=True)

    suite.skip(
        "16_recursion",
        "Regex syntax has no parentheses or grouping; matching uses iterative DP with zero recursion.",
    )

    mem_pairs = [
        ("a+" * 40 if i % 2 == 0 else ".+" * 40, "a" * 80)
        for i in range(MAX_CASES)
    ]
    suite.add("17_memory", "plus_expansion_peak", format_pairs(mem_pairs))

    suite.skip(
        "18_precision",
        "Pattern matching operates strictly on byte values with zero floating-point arithmetic.",
    )
    suite.skip(
        "19_collision",
        "Matching uses exact 256-bit character masks and linear NFA states with zero hashing.",
    )

    trap_pairs = [
        ("a*", "baaaaa"),
        ("a+", "abaaa"),
        ("a.*b", "aabxaxb"),
        ("f.*d.", "sefdfsde"),
        ("a*b", "baab"),
        ("[a-z]*c", "abcdeczc"),
        ("x*y*", "zxyxy"),
        ("x+y*", "zxyxy"),
        ("[0-9]*5", "55a12345"),
        (".*a", "baabaa"),
    ]
    trap_in = format_pairs(trap_pairs)
    trap_out = oracle(trap_in)
    assert trap_out == (
        "()baaaaa\n"
        "(a)baaa\n"
        "(aabxaxb)\n"
        "se(fdfsde)\n"
        "(b)aab\n"
        "(abcdeczc)\n"
        "()zxyxy\n"
        "z(xy)xy\n"
        "(55)a12345\n"
        "(baabaa)\n"
    ), f"trap mismatch: {trap_out!r}"
    suite.add("20_heuristic_trap", "leftmost_vs_longest", trap_in)

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"max_in={report['max_input_bytes']}B, "
        f"max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
