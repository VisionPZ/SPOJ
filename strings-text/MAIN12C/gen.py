#!/usr/bin/env python3
from pathlib import Path
import re
import string
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

ALNUM = string.ascii_letters + string.digits
USER_CHARS = ALNUM + "._"
PUNCT = "~!#$%^&*()<>?,."
ALL_CHARS = ALNUM + PUNCT + "_@ "
VALID_SUFFIXES = (".com", ".org", ".edu", ".co.in")
DECOY_SUFFIXES = (".net", ".co", ".co.i", ".co.uk", ".in", ".cm", ".or", ".ed", "edu", ".COM", ".ORG", ".EDU", ".CO.IN", ".info")

NON_USER_RE = re.compile(r"[^A-Za-z0-9._]")
USER_MATCH_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._]{4,}\Z")
SITE_MATCH_RE = re.compile(r"[A-Za-z0-9]+(?:\.com|\.org|\.edu|\.co\.in)")


def extract_emails_oracle(line):
    parts = line.split("@")
    if len(parts) < 2:
        return []
    found = []
    consumed = 0
    for idx in range(len(parts) - 1):
        site_match = SITE_MATCH_RE.match(parts[idx + 1])
        if site_match is None:
            consumed = 0
            continue
        left_slice = parts[idx][consumed:]
        tail_run = NON_USER_RE.split(left_slice)[-1]
        user_match = USER_MATCH_RE.search(tail_run)
        if user_match is not None:
            found.append(user_match.group(0) + "@" + site_match.group(0))
            consumed = site_match.end()
        else:
            consumed = 0
    return found


def oracle(text):
    raw_lines = text.split("\n")
    idx = 0
    while idx < len(raw_lines) and raw_lines[idx].strip() == "":
        idx += 1
    if idx >= len(raw_lines):
        return ""
    test_count = int(raw_lines[idx].strip().split()[0])
    idx += 1
    out_lines = []
    for case_num in range(1, test_count + 1):
        line = raw_lines[idx].rstrip("\r") if idx < len(raw_lines) else ""
        idx += 1
        emails = extract_emails_oracle(line)
        out_lines.append(f"Case #{case_num}: {len(emails)}")
        out_lines.extend(emails)
    return "\n".join(out_lines) + "\n"


def format_cases(lines):
    return f"{len(lines)}\n" + "\n".join(lines) + "\n"


def random_token(rng):
    choice = rng.random()
    if choice < 0.28:
        prefix = "".join(rng.choice("._") for _ in range(rng.randint(0, 2)))
        user_first = rng.choice(ALNUM)
        user_rest = "".join(rng.choice(USER_CHARS) for _ in range(rng.randint(4, 10)))
        site_prefix = "".join(rng.choice(ALNUM) for _ in range(rng.randint(1, 8)))
        suffix = rng.choice(VALID_SUFFIXES)
        return prefix + user_first + user_rest + "@" + site_prefix + suffix
    if choice < 0.50:
        user = "".join(rng.choice(USER_CHARS) for _ in range(rng.randint(0, 8)))
        site = "".join(rng.choice(ALNUM + "._") for _ in range(rng.randint(0, 6)))
        suffix = rng.choice(DECOY_SUFFIXES + VALID_SUFFIXES)
        return user + "@" + site + suffix
    if choice < 0.72:
        return "".join(rng.choice(ALL_CHARS) for _ in range(rng.randint(1, 8)))
    if choice < 0.86:
        return rng.choice((".", "_", "@", " ", ",", "!", "(", ")", ".com", ".co.in", ".org", ".edu"))
    return "".join(rng.choice(ALNUM) for _ in range(rng.randint(1, 6)))


def make_random_block(rng, per_seed):
    line_count = rng.randint(6, 15)
    lines = []
    tokens_left = per_seed
    for line_idx in range(line_count):
        if line_idx == line_count - 1:
            count = max(1, tokens_left)
        else:
            count = max(0, rng.randint(1, max(2, per_seed // line_count + 4)))
            tokens_left -= count
        pieces = []
        total_len = 0
        for _ in range(count):
            tok = random_token(rng)
            sep = rng.choice(("", " ", " ", ",", "!", ".", "@", "_"))
            piece = tok + sep
            if total_len + len(piece) > 10000:
                break
            pieces.append(piece)
            total_len += len(piece)
        lines.append("".join(pieces)[:10000])
    return format_cases(lines)


def make_exhaustive_cases():
    cases = []
    lead_chars = ("a", ".", "_", "!")
    body_lens = (3, 4, 5)
    site_prefixes = ("", "g", "a_b", "a.b")
    suffixes = (".com", ".org", ".edu", ".co.in", ".net", ".co", "edu", ".COM")
    batch_lines = []
    batch_idx = 0
    for lead in lead_chars:
        for body_len in body_lens:
            user = lead + ("x" * body_len)
            for prefix in site_prefixes:
                for suffix in suffixes:
                    batch_lines.append(user + "@" + prefix + suffix)
                    if len(batch_lines) >= 64:
                        cases.append((f"grid{batch_idx}", format_cases(batch_lines)))
                        batch_lines = []
                        batch_idx += 1
    if batch_lines:
        cases.append((f"grid{batch_idx}", format_cases(batch_lines)))
    tiny_alphabet = ("a", ".", "@")
    short_lines = []
    for c1 in tiny_alphabet:
        for c2 in tiny_alphabet:
            for c3 in tiny_alphabet:
                short_lines.append(c1 + c2 + c3 + "bcde@x.com")
    cases.append(("prefix_triples", format_cases(short_lines)))
    return cases


def build_suite():
    assert extract_emails_oracle("svm11@gmail.com") == ["svm11@gmail.com"]
    assert extract_emails_oracle("..abcde@bad.net@gmail.co.in") == ["bad.net@gmail.co.in"]
    assert extract_emails_oracle("abcd@gmail.com _abcd@gmail.com _abcde@gmail.edu") == ["abcde@gmail.edu"]
    assert extract_emails_oracle("abcde@a.com@fghij@b.org") == ["abcde@a.com", "fghij@b.org"]

    max_input_target = 1000104
    max_output_target = 1092392
    suite = Suite(
        "MAIN12C",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_input_target,
        max_output_bytes=max_output_target,
    )

    suite.sample("2\nsvm11@gmail.com\nsvm11@gmail.com svm12@gmail.co.in\n")

    suite.add("02_tiny", "empty_line", "1\n\n")
    suite.add("02_tiny", "single_chars", format_cases(["@", "a", ".", "_", " ", "!", "a@b", "a@.com"]))
    suite.add("02_tiny", "minimal_valid", format_cases(["abcde@a.com", "12345@9.org", "ZZZZZ@Z.edu", "a0.1_@x.co.in"]))

    suite.add("03_boundary", "username_lengths", format_cases([
        "abcd@gmail.com",
        "abcde@gmail.com",
        "abcdef@gmail.com",
        ".abcd@gmail.com",
        ".abcde@gmail.com",
        "_abcd@gmail.com",
        "_abcde@gmail.com",
        "...._abcd@gmail.com",
        "...._abcde@gmail.com",
    ]))
    suite.add("03_boundary", "site_and_suffix", format_cases([
        "abcde@.com",
        "abcde@.org",
        "abcde@.edu",
        "abcde@.co.in",
        "abcde@a.com",
        "abcde@9.org",
        "abcde@Z.edu",
        "abcde@x.co.in",
        "abcde@a.COM",
        "abcde@a.Org",
        "abcde@a.EDU",
        "abcde@a.CO.IN",
        "abcde@a.co",
        "abcde@a.co.i",
        "abcde@aedu",
        "abcde@a.net",
        "abcde@a.co.uk",
        "abcde@a_b.com",
        "abcde@a.b.com",
    ]))

    suite.add("04_structured", "all_suffixes_and_punct", format_cases([
        "user1@site.com, user2@site.org! (user3@site.edu)? <user4@site.co.in>",
        "abcde@a.comabcde@b.orgabcde@c.eduabcde@d.co.in",
        "a....@b.com a____@b.org a._._@b.edu .....abcde@b.co.in",
        "12345@a.com 12345@a.com 12345@a.com",
        "abcde@a.com!bad@x.com!fghij@y.org!no@z.edu!klmno@w.co.in",
    ]))
    suite.add("04_structured", "chained_at_signs", format_cases([
        "abcde@bad.net@gmail.com",
        "a@b@c@d@efghi@j.org",
        "abcde@foo.com@bar.org",
        "abcde@f.com@ghijk@m.edu",
        "ab.cd@ef.gh@ij.kl.co.in",
        "ab@cdefg.hij@klmno.edu",
    ]))

    suite.add("05_adversarial", "all_at_signs", format_cases(["@" * 10000]))
    suite.add("05_adversarial", "all_letters_no_at", format_cases(["a" * 10000]))
    suite.add("05_adversarial", "single_max_email", format_cases(["a" * 9993 + "@b.com"]))
    suite.add("05_adversarial", "long_failing_prefix", format_cases(["abcde@" + ("z" * 9990) + ".net"]))
    suite.add("05_adversarial", "leading_dots_max", format_cases(["." * 9989 + "abcde@b.com"]))
    suite.add("05_adversarial", "suffix_overlap_traps", format_cases([
        "abcde@a.co.in.com.org.edu",
        "abcde@gmail.com12345@yahoo.co.in",
        "abcde@a.co" + " " + "abcde@a.co.in",
        "abcde@a.comxyzabcde@b.org",
        ("abcd@x.net@" * 900) + "abcde@y.co.in",
        ("abcde@x.co@" * 900) + "abcde@y.co.in",
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive_cases)

    max_in_lines = []
    for line_idx in range(100):
        if line_idx % 5 == 0:
            line = ("abcde@gmail.co.in " * 555) + ("x" * 10)
        elif line_idx % 5 == 1:
            line = ("a.b_1@s9.com!z@" * 666) + ("a" * 10)
        elif line_idx % 5 == 2:
            line = ("bad@n.net,ok123@u.edu." * 454) + ("#" * 12)
        elif line_idx % 5 == 3:
            line = ("._" * 200) + ("m" * 9594) + "@v.org"
        else:
            line = ("qwe@r.co@" * 1111) + "!"
        assert len(line) == 10000
        max_in_lines.append(line)
    suite.add("08_max_input", "hundred_max_lines", format_cases(max_in_lines))

    max_out_line = "abcde@a.com" * 908 + "abcdef@a.com"
    assert len(max_out_line) == 10000
    suite.add("09_max_output", "max_packed_emails", format_cases([max_out_line] * 100))

    suite.add(
        "10_format",
        "crlf_and_spaces",
        "  4  \r\nsvm11@gmail.com\r\n\r\n   \t  \r\n(abc_1@x.edu),def_2@y.co.in\r\n",
        raw=True,
    )
    suite.add(
        "10_format",
        "blank_lines_between",
        format_cases(["", "abcde@a.com", "", "fghij@b.org", "", ""]),
    )

    state_lines = []
    for line_idx in range(50):
        kind = line_idx % 5
        if kind == 0:
            state_lines.append("")
        elif kind == 1:
            state_lines.append("no emails here! just abcd@x.com and a@.org")
        elif kind == 2:
            state_lines.append(f"user{line_idx:02d}@site{line_idx}.com")
        elif kind == 3:
            state_lines.append(" ".join(f"u{line_idx:02d}x{j}@d{j}.co.in" for j in range(15)))
        else:
            state_lines.append(("a" * 500) + "@z.edu")
    suite.add("11_state", "mixed_state_transitions", format_cases(state_lines))

    suite.add("12_numeric", "single_case_min_t", "1\n12345@67890.com\n")
    suite.add("12_numeric", "hundred_empty_cases", format_cases([""] * 100))
    suite.add("12_numeric", "digits_only_and_high_k", format_cases([
        "00000@0.co.in 99999@9.com 12345@67890.org 54321@09876.edu",
        "12345@0.com" * 909,
    ]))

    long_run_lines = []
    for line_idx in range(100):
        if line_idx % 2 == 0:
            long_run_lines.append(("abcd@" * 1998) + "abcde@a.co")
        else:
            long_run_lines.append("abcde@" + ("z" * 9990) + ".net")
    suite.add("13_long_run", "worst_scan_hundred", format_cases(long_run_lines))

    long_copy_lines = [("a" * 9992) + "@b.co.in" for _ in range(100)]
    suite.add("13_long_run", "max_copy_hundred", format_cases(long_copy_lines))

    extreme_lines = []
    for line_idx in range(100):
        if line_idx < 50:
            extreme_lines.append(("abcde@a.com" * 908) + "abcdef@a.com")
        elif line_idx < 75:
            extreme_lines.append(("a" * 9992) + "@b.co.in")
        else:
            extreme_lines.append(("abcde@bad.net@" * 713) + "fghij@g.co.in" + ("!" * 5))
        assert len(extreme_lines[-1]) == 10000
    suite.add("14_extreme", "combined_max_all", format_cases(extreme_lines))

    suite.add("15_envelope", "no_trailing_newline", "1\nsvm11@gmail.com", raw=True)
    suite.add("15_envelope", "leading_zeros_t", "003\n\tabcde@a.com\t\n  fghij@b.org  \n00000@c.edu\n")
    suite.add(
        "15_envelope",
        "crlf_no_eof_nl_tabs",
        " 002 \t\r\n\t..abcde@a.co.in \r\n\txyz12@b.org\t",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "huge_single_token",
        format_cases([("x" * 4994) + "a@b.com" + ("x" * 4999)]),
    )

    suite.skip(
        "16_recursion",
        "MAIN12C processes independent flat lines of text with no graph, tree, or recursive grammar structure in the statement.",
    )

    memory_lines = [("m" * 9992) + "@z.co.in" for _ in range(100)]
    suite.add("17_memory", "max_buffer_pressure", format_cases(memory_lines))

    suite.skip(
        "18_precision",
        "MAIN12C matches ASCII email substrings only and performs zero floating-point, rounding, or fractional arithmetic.",
    )
    suite.skip(
        "19_collision",
        "MAIN12C extracts substrings left to right without any hash table, dictionary, map, or key-lookup container in the problem.",
    )

    suite.add("20_heuristic_trap", "parser_traps", format_cases([
        "abcde@foo.net@bar.com",
        "svm11@gmail.co.in.com",
        "svm11@gmail.com.co.in",
        ".....abcde@gmail.com",
        "a....abcde@gmail.com",
        "abcde@a.b.com",
        "a_b_c@d.org",
        "abcde@d_e.org",
        "abcde@gmail.edu",
        "abcde@gmail.co.in",
        "abcde@gmail.co.inabcde@gmail.com",
    ]))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    build_suite()
