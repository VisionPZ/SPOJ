#!/usr/bin/env python3
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

ALPHABET = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ "
WEIGHTS = [0] * 256
for _c in range(ord("a"), ord("z") + 1):
    WEIGHTS[_c] = _c - ord("a") + 1
for _c in range(ord("A"), ord("Z") + 1):
    WEIGHTS[_c] = _c - ord("A") + 51
WEIGHTS[ord(" ")] = 32


def solve_one(sentence, modulus, target):
    w = WEIGHTS
    first = {0: 0}
    cur = 0
    best_i = -1
    best_len = 0
    pos = 0
    for b in sentence.encode("ascii"):
        if b == 13:
            continue
        pos += 1
        cur += w[b]
        if cur >= modulus:
            cur %= modulus
        need = cur - target
        if need < 0:
            need += modulus
        prev = first.get(need)
        if prev is not None:
            span = pos - prev
            if span > best_len:
                best_len = span
                best_i = prev
        if cur not in first:
            first[cur] = pos
    if best_len == 0:
        return "-1"
    return f"{best_i} {best_len}"


def brute_one(sentence, modulus, target):
    vals = [WEIGHTS[b] for b in sentence.encode("ascii") if b != 13]
    n = len(vals)
    best_i = -1
    best_len = 0
    for i in range(n):
        total = 0
        for j in range(i, n):
            total = (total + vals[j]) % modulus
            if total == target:
                span = j - i + 1
                if span > best_len:
                    best_len = span
                    best_i = i
    if best_len == 0:
        return "-1"
    return f"{best_i} {best_len}"


def parse_cases(raw_text):
    normalized = raw_text.replace("\r\n", "\n").replace("\r", "\n")
    lines = normalized.split("\n")
    idx = 0
    while idx < len(lines) and lines[idx].strip() == "":
        idx += 1
    if idx >= len(lines):
        return []
    t = int(lines[idx].strip())
    idx += 1
    cases = []
    for _ in range(t):
        while idx < len(lines) and lines[idx] == "":
            idx += 1
        if idx >= len(lines):
            break
        sentence = lines[idx]
        idx += 1
        while idx < len(lines) and lines[idx].strip() == "":
            idx += 1
        if idx >= len(lines):
            break
        parts = lines[idx].split()
        idx += 1
        m = int(parts[0])
        k = int(parts[1])
        cases.append((sentence, m, k))
    return cases


def oracle(raw_text):
    cases = parse_cases(raw_text)
    out = [solve_one(s, m, k) for s, m, k in cases]
    return "\n".join(out) + ("\n" if out else "")


def format_cases(items):
    parts = [str(len(items))]
    for s, m, k in items:
        parts.append(s)
        parts.append(f"{m} {k}")
    return "\n".join(parts) + "\n"


def rand_str(rng, length, alphabet=ALPHABET):
    return "".join(rng.choices(alphabet, k=length))


def cross_check_brute():
    rng = random.Random(1234567)
    for _ in range(250):
        n = rng.randint(1, 25)
        s = rand_str(rng, n)
        m = rng.randint(2, 100)
        k = rng.randint(0, m - 1)
        got = solve_one(s, m, k)
        exp = brute_one(s, m, k)
        assert got == exp, (s, m, k, got, exp)


def make_exhaustive_blocks():
    blocks = []
    small_alpha = ("a", "b", " ")
    for m in (2, 3):
        for k in range(m):
            items = []
            for ch1 in small_alpha:
                items.append((ch1, m, k))
                for ch2 in small_alpha:
                    items.append((ch1 + ch2, m, k))
                    for ch3 in small_alpha:
                        items.append((ch1 + ch2 + ch3, m, k))
            for s, mod, target in items:
                assert solve_one(s, mod, target) == brute_one(s, mod, target)
            blocks.append((f"ab_space_m{m}_k{k}", format_cases(items)))
    mixed_alpha = ("a", "A")
    for m in (2, 5):
        items = []
        for length in range(1, 5):
            for mask in range(1 << length):
                s = "".join(mixed_alpha[(mask >> b) & 1] for b in range(length))
                for k in range(m):
                    assert solve_one(s, m, k) == brute_one(s, m, k)
                    items.append((s, m, k))
        blocks.append((f"aA_len4_m{m}", format_cases(items)))
    return blocks


def main():
    cross_check_brute()
    suite = Suite(
        "MYQ2",
        oracle,
        HERE,
        level=2,
        min_random_seeds=32,
        max_input_bytes=1000019,
        max_output_bytes=1400,
    )

    suite.sample("1\nHello World\n10 7\n")

    suite.add("02_tiny", "n1_a_match", format_cases([("a", 2, 1)]))
    suite.add("02_tiny", "n1_a_nomatch", format_cases([("a", 2, 0)]))
    suite.add("02_tiny", "n1_space_zero", format_cases([(" ", 32, 0)]))
    suite.add("02_tiny", "n1_space_mod10", format_cases([(" ", 10, 2)]))
    suite.add("02_tiny", "n1_upper_A", format_cases([("A", 51, 0)]))
    suite.add("02_tiny", "n1_upper_Z_zero", format_cases([("Z", 76, 0)]))
    suite.add("02_tiny", "n1_upper_Z_rem", format_cases([("Z", 77, 76)]))
    suite.add("02_tiny", "n1_lower_z", format_cases([("z", 26, 0)]))
    suite.add("02_tiny", "all_spaces_5", format_cases([("     ", 10, 4)]))
    suite.add("02_tiny", "two_chars_tie", format_cases([("aa", 10, 1)]))
    suite.add("02_tiny", "two_chars_full", format_cases([("aZ", 100, 77)]))

    boundary_items = [
        ("aZ bC dE", 2, 0),
        ("aZ bC dE", 2, 1),
        ("aZ bC dE", 1000007, 0),
        ("aZ bC dE", 1000007, 1000006),
        ("ZZZZZ", 75, 1),
        ("ZZZZZ", 76, 0),
        ("ZZZZZ", 77, 76),
        ("   ", 32, 0),
        ("AAA", 51, 0),
        (ALPHABET, 1000007, 2000),
        ("abcd", 100, 4),
        ("abcd", 100, 10),
        ("abcd", 100, 99),
    ]
    suite.add("03_boundary", "bounds_pack", format_cases(boundary_items))
    suite.add("03_boundary", "mod_thresholds", format_cases([
        (ALPHABET * 4, m, k)
        for m, k in ((2, 0), (2, 1), (26, 0), (27, 26), (32, 0), (33, 32), (50, 1), (51, 0), (76, 0), (77, 76))
    ]))

    structured_items = [
        ("a" * 500, 100, 99),
        ("Z" * 500, 100, 52),
        (" " * 500, 100, 96),
        (ALPHABET * 20, 97, 0),
        (ALPHABET[::-1] * 20, 97, 50),
        ("aZ" * 250, 1000, 770),
        (" a" * 250, 1000, 330),
        ("ab" * 100, 3, 0),
        ("a" * 20 + "b" * 20 + "c" * 20, 10, 0),
        ("abcdeedcba" * 30, 17, 11),
    ]
    suite.add("04_structured", "patterns", format_cases(structured_items))
    suite.add("04_structured", "equal_ties", format_cases([
        ("a" * 200, 10, k) for k in range(10)
    ]))

    rng_adv = random.Random(9001)
    suite.add("05_adversarial", "k0_nomatch", format_cases([("a" * 10000, 1000007, 0)]))
    suite.add("05_adversarial", "tie_overwrite", format_cases([
        ("bc" * 2000, 5, 0),
        ("bc" * 2000, 5, 2),
        ("a" * 5000 + "Z" + "a" * 5000, 1000007, 76),
    ]))
    suite.add("05_adversarial", "spaces_matter", format_cases([
        ("   abc   ", 1000, 32 * 3 + 1 + 2 + 3),
        (" " * 1000, 1000007, 32000),
        (" " * 1000, 32, 0),
        ("  a  ", 100, 64),
    ]))
    suite.add("05_adversarial", "small_m_max_char", format_cases([
        ("Z" * 10000, m, m - 1) for m in (2, 3, 5, 7, 13, 19, 31, 75, 76)
    ]))
    suite.add("05_adversarial", "wrap_heavy", format_cases([
        (rand_str(rng_adv, 50000), 997, 500),
        (rand_str(rng_adv, 50000), 1009, 1008),
    ]))

    def make_random_block(rng, _per_seed):
        count = rng.randint(2, 12)
        items = []
        for _ in range(count):
            n = rng.choice((1, 2, 5, 17, 50, 120, 400, 900))
            if rng.random() < 0.15:
                pool = "abc "
            elif rng.random() < 0.15:
                pool = "XYZ "
            else:
                pool = ALPHABET
            s = rand_str(rng, n, pool)
            m = rng.choice((2, 3, 10, 32, 51, 76, 77, 997, 1000007)) if rng.random() < 0.5 else rng.randint(2, 1000007)
            k = rng.choice((0, 1, m - 1)) if rng.random() < 0.4 else rng.randint(0, m - 1)
            items.append((s, m, k))
        return format_cases(items)

    suite.random_cases(make_random_block, seeds=32, per_seed=1)

    suite.exhaustive_cases(make_exhaustive_blocks)

    rng_max = random.Random(20260808)
    s_1m = rand_str(rng_max, 1000000)
    suite.add("08_max_input", "single_1m_rand", format_cases([(s_1m, 1000007, 1000006)]))
    suite.add("08_max_input", "single_1m_all_a", format_cases([("a" * 1000000, 1000007, 1000000)]))

    max_out_items = [
        ("c" * (100000 + idx) + "b" * 100000, 1000007, 200000)
        for idx in range(100)
    ]
    max_out_text = format_cases(max_out_items)
    max_out_expected = "".join(f"{100000 + idx} 100000\n" for idx in range(100))
    suite.add("09_max_output", "t100_1400b", max_out_text, expected=max_out_expected)

    fmt_text = (
        "   3   \n"
        "\n"
        "Hello World\n"
        "  10\t7  \n"
        "\n"
        "\n"
        "   \n"
        "32\t0\n"
        " a \n"
        "   100   65   \n"
    )
    suite.add("10_format", "blanks_tabs_spaces", fmt_text)

    state_items = []
    rng_st = random.Random(20261111)
    for i in range(100):
        if i == 0:
            state_items.append((rand_str(rng_st, 50000), 1000007, 0))
        elif i % 3 == 0:
            state_items.append(("Z" * 10, 1000007, 760))
        elif i % 3 == 1:
            state_items.append(("a" * 5, 2, 1))
        else:
            state_items.append((rand_str(rng_st, 30), 1000007, 999999))
    suite.add("11_state", "stamp_and_reset_100", format_cases(state_items))

    suite.add("12_numeric", "large_sum_wraps", format_cases([
        ("Z" * 1000000, 1000007, 0),
        ("Z" * 1000, 1000007, 1000006),
        ("a" * 100, 1000006, 1000005),
        (" " * 1000, 1000003, 1000002),
        ("A" * 1000, 999983, 999982),
    ]))

    rng_lr = random.Random(20261313)
    long_run_items = [
        (rand_str(rng_lr, 100000), 1000007 if i % 2 == 0 else 997, (i * 10007) % (1000007 if i % 2 == 0 else 997))
        for i in range(100)
    ]
    suite.add("13_long_run", "t100_100k", format_cases(long_run_items))
    long_run_small = [
        (rand_str(rng_lr, 10000), 1000007 if i % 2 == 0 else 2, 0 if i % 2 == 0 else 1)
        for i in range(100)
    ]
    suite.add("13_long_run", "t100_10k_alt_m", format_cases(long_run_small))

    suite.add("14_extreme", "all_Z_1m_max_mk", format_cases([("Z" * 1000000, 1000007, 1000006)]))
    rng_ext = random.Random(20261414)
    ext_10m = [
        (rand_str(rng_ext, 1000000), 1000007, 500003 + i)
        for i in range(5)
    ]
    suite.add("14_extreme", "t5_1m_max_m", format_cases(ext_10m))

    env_text = (
        "004  \r\n"
        "\r\n"
        "Hello World\r\n"
        "0010\t0007  \r\n"
        " Hello \r\n"
        "0100\t0064\r\n"
        "   \r\n"
        "0032 0000\r\n"
        "abcd\r\n"
        "0005 0000"
    )
    suite.add("15_envelope", "crlf_leading_zeros_eof", env_text, raw=True, expected=oracle(env_text))

    suite.skip(
        "16_recursion",
        "Iterative prefix-sum scan uses no recursion or tree/graph structure in MYQ2.",
    )

    rng_mem = random.Random(20261717)
    suite.add("17_memory", "t2_1m_full_table", format_cases([
        (rand_str(rng_mem, 1000000), 1000007, 123456),
        (rand_str(rng_mem, 1000000), 1000006, 654321),
    ]))

    suite.skip(
        "18_precision",
        "MYQ2 uses exact integer sums modulo m in 2..1000007 with no floating-point math.",
    )

    coll_items = [
        ("a" * 50000 + "Z" * 50000, 1000007, 0),
        ("aZ" * 50000, 77, 0),
        (" " * 50000 + "b" * 50000, 32, 0),
        ("c" * 10000 + "d" * 10000, 7, 3),
    ]
    suite.add("19_collision", "heavy_rem_clusters", format_cases(coll_items))

    trap_items = [
        ("aaabaaaa", 10, 4),
        ("abaaaba", 10, 3),
        ("z" + "a" * 20 + "z", 26, 0),
        ("abcdefgh", 100, 0),
        ("   a   ", 100, 1),
        (" " * 10 + "a", 1000, 321),
    ]
    suite.add("20_heuristic_trap", "greedy_traps", format_cases(trap_items))

    for check_case in suite.cases:
        if check_case["class"] in ("01_sample", "02_tiny", "04_structured", "20_heuristic_trap"):
            for s, m, k in parse_cases(check_case["text"]):
                if len(s) <= 200:
                    assert solve_one(s, m, k) == brute_one(s, m, k)

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"in={report['total_input_bytes']}B, out={report['total_output_bytes']}B, "
        f"max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
