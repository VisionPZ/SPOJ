#!/usr/bin/env python3
"""Level-2 hard-case suite generator for SPOJ CDC12_F (Forbidden Machine)."""
from __future__ import annotations

import string
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_T = 100
MAX_N = 100
MAX_S = 100
MAX_LEN = 1000
MAX_INPUT_BYTES = 10_500_000
MAX_OUTPUT_BYTES = 10_101_292

PRINTABLE_ASCII = [chr(c) for c in range(33, 127)]

SAMPLE_INPUT = """\
2
4 8 1 0
0
0 1 a
1 0 a
1 2 b
2 1 b
0 3 b
3 0 b
3 2 a
2 3 a
3
ababbaa
abababab
aaaabbbb
6 8 2 0
2
5
0 0 a
0 1 a
1 1 b
1 2 c
1 3 c
3 4 d
4 4 d
4 5 d
5
aaabcccc
aabbbbcdc
abbcdddcc
acdddddd
abc
"""

SAMPLE_EXPECTED = """\
Scenario #1:
ababbaa Rejected
abababab Accepted
aaaabbbb Accepted
Scenario #2:
aaabcccc Rejected
aabbbbcdc Rejected
abbcdddcc Rejected
acdddddd Accepted
abc Accepted
"""


def naive_set_eval(q: int, finals: set[int], trans: dict[tuple[int, str], list[int]], word: str) -> bool:
    cur = {q}
    for ch in word:
        nxt: set[int] = set()
        for st in cur:
            for dst in trans.get((st, ch), ()):
                nxt.add(dst)
        if not nxt:
            return False
        cur = nxt
    return any(st in finals for st in cur)


def solve_case_bitmask(
    q: int, finals: list[int], edges: list[tuple[int, int, str]], words: list[str]
) -> list[str]:
    final_mask = 0
    for f in finals:
        final_mask |= 1 << f
    trans: dict[str, dict[int, int]] = {}
    for src, dst, ch in edges:
        cmap = trans.get(ch)
        if cmap is None:
            cmap = {}
            trans[ch] = cmap
        cmap[src] = cmap.get(src, 0) | (1 << dst)

    memo: dict[tuple[str, int], int] = {}
    start_mask = 1 << q
    out: list[str] = []
    for w in words:
        cur = start_mask
        if final_mask == 0:
            out.append(f"{w} Rejected")
            continue
        for ch in w:
            key = (ch, cur)
            nxt = memo.get(key)
            if nxt is None:
                cmap = trans.get(ch)
                if cmap is None:
                    nxt = 0
                else:
                    nxt = 0
                    tmp = cur
                    while tmp:
                        lsb = tmp & -tmp
                        st = lsb.bit_length() - 1
                        nxt |= cmap.get(st, 0)
                        tmp ^= lsb
                if len(memo) < 20000:
                    memo[key] = nxt
            cur = nxt
            if cur == 0:
                break
        if cur & final_mask:
            out.append(f"{w} Accepted")
        else:
            out.append(f"{w} Rejected")
    return out


def oracle(text: str) -> str:
    tokens = text.split()
    if not tokens:
        return ""
    pos = 0
    t_count = int(tokens[pos])
    pos += 1
    lines: list[str] = []
    for case_idx in range(1, t_count + 1):
        _n = int(tokens[pos])
        m = int(tokens[pos + 1])
        f_count = int(tokens[pos + 2])
        q = int(tokens[pos + 3])
        pos += 4
        finals = [int(tokens[pos + i]) for i in range(f_count)]
        pos += f_count
        edges: list[tuple[int, int, str]] = []
        for _ in range(m):
            src = int(tokens[pos])
            dst = int(tokens[pos + 1])
            ch = tokens[pos + 2]
            pos += 3
            edges.append((src, dst, ch))
        s_count = int(tokens[pos])
        pos += 1
        words = tokens[pos : pos + s_count]
        pos += s_count
        lines.append(f"Scenario #{case_idx}:")
        lines.extend(solve_case_bitmask(q, finals, edges, words))
    return "\n".join(lines) + ("\n" if lines else "")


def verify_oracle() -> None:
    assert oracle(SAMPLE_INPUT) == SAMPLE_EXPECTED, "sample oracle mismatch"
    edges = [(0, 0, "a"), (0, 1, "a"), (1, 1, "b"), (1, 2, "c"), (1, 3, "c"), (3, 4, "d"), (4, 4, "d"), (4, 5, "d")]
    trans_map: dict[tuple[int, str], list[int]] = {}
    for src, dst, ch in edges:
        trans_map.setdefault((src, ch), []).append(dst)
    finals = {2, 5}
    words = ["a", "ac", "abc", "aaabbbccc", "acdd", "acddd", "acd", "zz", "abbcdddcc"]
    got = solve_case_bitmask(0, [2, 5], edges, words)
    for w, line in zip(words, got):
        exp = "Accepted" if naive_set_eval(0, finals, trans_map, w) else "Rejected"
        assert line == f"{w} {exp}", f"cross-check failed for {w}: {line} vs {exp}"


def fmt_case(
    n: int,
    q: int,
    finals: list[int],
    edges: list[tuple[int, int, str]],
    words: list[str],
) -> str:
    parts = [f"{n} {len(edges)} {len(finals)} {q}"]
    parts.extend(str(f) for f in finals)
    parts.extend(f"{u} {v} {c}" for u, v, c in edges)
    parts.append(str(len(words)))
    parts.extend(words)
    return "\n".join(parts)


def fmt_suite(cases: list[tuple[int, int, list[int], list[tuple[int, int, str]], list[str]]]) -> str:
    parts = [str(len(cases))]
    for n, q, finals, edges, words in cases:
        parts.append(fmt_case(n, q, finals, edges, words))
    return "\n".join(parts) + "\n"


def make_random_block(rng, per_seed: int) -> str:
    t_count = rng.randint(1, 5)
    cases = []
    for _ in range(t_count):
        base = rng.choice((0, 1))
        n = rng.choice((1, 2, 4, 8, 16, 32, 63, 64, 65, 99, 100)) if rng.random() < 0.4 else rng.randint(1, MAX_N)
        states = list(range(base, base + n))
        q = rng.choice(states)
        f_count = rng.randint(1, min(n, 20))
        finals = [rng.choice(states) for _ in range(f_count)]
        alpha_pool = rng.choice((
            list("ab"),
            list("abcd"),
            list(string.ascii_lowercase),
            list(string.ascii_letters + string.digits),
            PRINTABLE_ASCII,
        ))
        alpha_size = rng.randint(1, min(len(alpha_pool), 12))
        alpha = rng.sample(alpha_pool, alpha_size)
        m = rng.randint(0, min(per_seed * 4, n * 6))
        edges: list[tuple[int, int, str]] = []
        adj: dict[int, list[tuple[int, str]]] = {}
        for _ in range(m):
            u = rng.choice(states)
            v = rng.choice(states)
            c = rng.choice(alpha)
            edges.append((u, v, c))
            adj.setdefault(u, []).append((v, c))
        if m > 0 and rng.random() < 0.3:
            edges.append(rng.choice(edges))
        s_count = rng.randint(1, min(20, per_seed))
        words: list[str] = []
        for _ in range(s_count):
            mode = rng.random()
            if mode < 0.5 and adj:
                target_len = rng.randint(1, 40)
                cur = q
                chars = []
                for _ in range(target_len):
                    outs = adj.get(cur)
                    if not outs:
                        break
                    nxt, ch = rng.choice(outs)
                    chars.append(ch)
                    cur = nxt
                if not chars:
                    chars.append(rng.choice(alpha))
                words.append("".join(chars))
            elif mode < 0.85:
                length = rng.randint(1, 40)
                words.append("".join(rng.choice(alpha) for _ in range(length)))
            else:
                length = rng.randint(1, 40)
                extra = rng.choice(PRINTABLE_ASCII)
                w = [rng.choice(alpha) for _ in range(length)]
                w[rng.randrange(length)] = extra
                words.append("".join(w))
        cases.append((n, q, finals, edges, words))
    return fmt_suite(cases)


def build_suite() -> Suite:
    verify_oracle()
    suite = Suite(
        "CDC12_F",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "n1_no_edges", fmt_suite([(1, 0, [0], [], ["a", "b"])]))
    suite.add("02_tiny", "n1_self_loop_zero", fmt_suite([(1, 0, [0], [(0, 0, "a")], ["a", "aa", "b", "ab"])]))
    suite.add("02_tiny", "n1_self_loop_one", fmt_suite([(1, 1, [1], [(1, 1, "z")], ["z", "zzz", "y"])]))
    suite.add("02_tiny", "n2_dead_final", fmt_suite([(2, 0, [1], [(0, 0, "a")], ["a", "aa", "b"])]))

    bnd_0_edges = [(i, i + 1, "a") for i in range(99)] + [(63, 64, "b"), (64, 65, "c")]
    bnd_0_words = [
        "a" * 99,
        "a" * 98,
        "a" * 100,
        "a" * 63 + "b" + "c" + "a" * 34,
        "a",
        "a" * 1000,
    ]
    suite.add("03_boundary", "n100_0indexed_chain", fmt_suite([(100, 0, [99], bnd_0_edges, bnd_0_words)]))

    bnd_1_edges = [(i, i + 1, "x") for i in range(1, 100)] + [(63, 64, "y"), (64, 65, "z")]
    bnd_1_words = [
        "x" * 99,
        "x" * 62 + "y" + "z" + "x" * 35,
        "x" * 98,
        "x" * 100,
        "x",
        "x" * 1000,
    ]
    suite.add("03_boundary", "n100_1indexed_chain", fmt_suite([(100, 1, [100], bnd_1_edges, bnd_1_words)]))

    all_final_edges = [(0, i, "a") for i in range(100)] + [(i, i, "a") for i in range(100)]
    suite.add(
        "03_boundary",
        "f100_q0_all_final",
        fmt_suite([(100, 0, list(range(100)), all_final_edges, ["a", "a" * 1000, "b"])]),
    )
    suite.add(
        "03_boundary",
        "s100_len1000_single",
        fmt_suite([(1, 1, [1], [(1, 1, "q")], ["q" * 1000 if i % 2 == 0 else "q" * 999 + "r" for i in range(100)])]),
    )

    sorted_edges = [(i, i + 1, chr(ord("a") + (i % 26))) for i in range(25)]
    sorted_words = ["".join(chr(ord("a") + (i % 26)) for i in range(25)), "abc", "a"]
    suite.add("04_structured", "sorted_chain", fmt_suite([(26, 0, [25], sorted_edges, sorted_words)]))

    rev_edges = [(i, i - 1, chr(ord("a") + ((25 - i) % 26))) for i in range(25, 0, -1)]
    rev_words = ["".join(chr(ord("a") + ((25 - i) % 26)) for i in range(25, 0, -1)), "zyx"]
    suite.add("04_structured", "reverse_chain", fmt_suite([(26, 25, [0], rev_edges, rev_words)]))

    dup_edges = [(0, 1, "a")] * 50 + [(1, 2, "b")] * 50 + [(2, 2, "b")] * 50
    suite.add("04_structured", "duplicate_edges", fmt_suite([(3, 0, [2], dup_edges, ["ab", "abbb", "aab", "a"])]))

    alt_edges = [(i, (i + 1) % 20, "a") for i in range(20)] + [(i, (i + 19) % 20, "b") for i in range(20)]
    alt_words = ["ab" * 50, "a" * 20, "b" * 20, "a" * 19, "b" * 19, "aba" * 33]
    suite.add("04_structured", "alternating_cycle", fmt_suite([(20, 0, [0, 10], alt_edges, alt_words)]))

    clique_edges = [(i, j, "k") for i in range(20) for j in range(20)]
    suite.add(
        "04_structured",
        "complete_graph_20",
        fmt_suite([(20, 0, [19], clique_edges, ["k", "k" * 50, "k" * 1000, "k" * 50 + "x"])]),
    )

    blow_edges_100 = [(0, 0, "a"), (0, 0, "b"), (0, 1, "a")]
    blow_edges_100.extend((i, i + 1, "a") for i in range(1, 99))
    blow_edges_100.extend((i, i + 1, "b") for i in range(1, 99))
    blow_words_100 = [
        "ab" * 400 + "a" + "b" * 99,
        "ab" * 400 + "b" * 100,
        "a" * 1000,
        "b" * 999 + "a",
        "a" * 99,
        "b" + "a" * 98,
    ]
    suite.add("05_adversarial", "subset_blowup_n100", fmt_suite([(100, 0, [99], blow_edges_100, blow_words_100)]))

    exp_edges = []
    for i in range(100):
        exp_edges.append((i, (i + 1) % 100, "a"))
        exp_edges.append((i, (i + 7) % 100, "a"))
        exp_edges.append((i, (i + 3) % 100, "b"))
        exp_edges.append((i, (i + 11) % 100, "b"))
    exp_words = ["ab" * 500, "ba" * 500, "a" * 1000, "b" * 1000, "a" * 999 + "c"] * 10
    suite.add("05_adversarial", "dense_expander_n100", fmt_suite([(100, 0, [99], exp_edges, exp_words)]))

    last_rej_edges = [(0, 0, "a"), (0, 1, "b")]
    last_rej_words = ["a" * 999 + "b", "a" * 1000, "a" * 999 + "c", "a" * 500 + "b" + "a" * 499]
    suite.add("05_adversarial", "last_char_decision", fmt_suite([(2, 0, [1], last_rej_edges, last_rej_words)]))

    unreach_edges = [(0, 1, "a"), (1, 0, "a"), (50, 51, "b"), (51, 99, "a")]
    suite.add(
        "05_adversarial",
        "unreachable_final",
        fmt_suite([(100, 0, [99], unreach_edges, ["a" * 1000, "a" * 10 + "b" + "a", "b"])]),
    )

    suite.random_cases(make_random_block, seeds=32, per_seed=30)

    bin_words = []
    for length in range(1, 6):
        for mask in range(1 << length):
            bin_words.append("".join("a" if (mask >> k) & 1 else "b" for k in range(length)))
    sub_ab_edges = [(0, 0, "a"), (0, 0, "b"), (0, 1, "a"), (1, 2, "b"), (2, 2, "a"), (2, 2, "b")]
    suite.add("07_exhaustive", "contains_ab_len1_5", fmt_suite([(3, 0, [2], sub_ab_edges, bin_words)]))

    even_a_odd_b = [
        (0, 2, "a"), (2, 0, "a"), (1, 3, "a"), (3, 1, "a"),
        (0, 1, "b"), (1, 0, "b"), (2, 3, "b"), (3, 2, "b"),
    ]
    suite.add("07_exhaustive", "parity_even_a_odd_b_len1_5", fmt_suite([(4, 0, [1], even_a_odd_b, bin_words)]))

    max_in_cases = []
    for t in range(MAX_T):
        c1 = chr(ord("a") + (t % 26))
        c2 = chr(ord("a") + ((t + 13) % 26))
        base = 0 if t % 2 == 0 else 1
        edges = []
        for i in range(MAX_N):
            u = base + i
            edges.append((u, base + ((i + 1) % MAX_N), c1))
            edges.append((u, base + ((i + 7) % MAX_N), c1))
            edges.append((u, base + ((i + 3) % MAX_N), c2))
            edges.append((u, base + ((i + 11) % MAX_N), c2))
        finals = [base + i for i in range(0, MAX_N, 2)]
        q = base + (t % MAX_N)
        w1 = (c1 + c2) * 500
        w2 = (c2 + c1) * 500
        w3 = c1 * 999 + chr(ord("0") + (t % 10))
        words = [w1 if s % 3 == 0 else (w2 if s % 3 == 1 else w3) for s in range(MAX_S)]
        max_in_cases.append((MAX_N, q, finals, edges, words))
    suite.add("08_max_input", "max_t100_n100_s100_len1000_all_active", fmt_suite(max_in_cases))

    max_out_cases = []
    for t in range(MAX_T):
        c = chr(ord("a") + (t % 26))
        edges = [(i, (i + 1) % MAX_N, c) for i in range(MAX_N)]
        finals = list(range(MAX_N))
        words = [c * MAX_LEN for _ in range(MAX_S)]
        max_out_cases.append((MAX_N, 0, finals, edges, words))
    suite.add("09_max_output", "max_t100_s100_len1000_accepted", fmt_suite(max_out_cases))

    fmt_text = (
        "\n   2  \n\n"
        "  4\t8   1\t0  \n\n"
        "  0  \n"
        "0  1  a\n1\t0\ta\n1 2 b\n2 1 b\n0 3 b\n3 0 b\n3 2 a\n2 3 a\n\n"
        "  2  \n"
        "  ababbaa  \n\n\tabababab\t\n\n"
        "  2   1   1   1  \n"
        "  1  \n"
        "  1   1   z  \n"
        "  2  \n"
        "  zzz  \n"
        "  zyx  "
    )
    suite.add("10_format", "blank_lines_tabs_spaces", fmt_text)

    fmt_digits = "1\n2 2 1 0\n1\n0 1 9\n1 1 0\n3\n9000\n09\n9\n"
    suite.add("10_format", "digit_transition_chars", fmt_digits)

    state_cases = []
    for t in range(50):
        base = t % 2
        n = 100 if t % 2 == 0 else 5
        c_ok = chr(ord("a") + (t % 26))
        c_prev = chr(ord("a") + ((t + 25) % 26))
        edges = [(base, base + 1, c_ok), (base + 1, base + 1, c_ok)]
        finals = [base + 1]
        words = [c_ok * 5, c_prev * 5, c_ok + c_prev, c_ok * 20]
        state_cases.append((n, base, finals, edges, words))
    suite.add("11_state", "alternating_index_and_char_leak", fmt_suite(state_cases))

    state_shrink = [
        (100, 0, [99], [(i, i + 1, "a") for i in range(99)], ["a" * 99, "a" * 5]),
        (3, 0, [2], [(0, 1, "b"), (1, 2, "b")], ["bb", "a" * 99, "b"]),
        (100, 1, [100], [(100, 100, "c")], ["c"]),
        (1, 0, [0], [(0, 0, "d")], ["c", "d", "dd"]),
    ]
    suite.add("11_state", "shrinking_n_and_stale_chunks", fmt_suite(state_shrink))

    key_states = [0, 1, 7, 8, 15, 16, 31, 32, 55, 56, 63, 64, 65, 95, 96, 99]
    num_edges = []
    for idx in range(len(key_states) - 1):
        num_edges.append((key_states[idx], key_states[idx + 1], "a"))
    num_edges.append((99, 0, "b"))
    suite.add(
        "12_numeric",
        "uint64_and_byte_boundaries_0idx",
        fmt_suite([(100, 0, [63, 64, 65, 99], num_edges, ["a" * 11, "a" * 12, "a" * 13, "a" * 15, "a" * 15 + "b", "a" * 15 + "ba" * 11])]),
    )

    ascii_edges = [(i, (i + 1) % 94, PRINTABLE_ASCII[i]) for i in range(94)]
    ascii_word_ok = "".join(PRINTABLE_ASCII)
    ascii_word_bad = "".join(reversed(PRINTABLE_ASCII))
    suite.add(
        "12_numeric",
        "all_printable_ascii_33_126",
        fmt_suite([(94, 0, [0, 93], ascii_edges, [ascii_word_ok, ascii_word_ok[:-1], ascii_word_bad, "!", "~", "09AZaz"])]),
    )

    long_run_cases = []
    for t in range(MAX_T):
        c1 = chr(ord("a") + (t % 26))
        c2 = chr(ord("a") + ((t + 5) % 26))
        edges = [(i, (i + 1) % 100, c1) for i in range(100)] + [(i, (i + 17) % 100, c2) for i in range(100)]
        edges.append((0, 50, c1))
        edges.append((50, 0, c2))
        words = [(c1 + c2) * 500 if s % 2 == 0 else c1 * 1000 for s in range(10)]
        long_run_cases.append((100, 0, [0, 50, 99], edges, words))
    suite.add("13_long_run", "t100_n100_s10_len1000", fmt_suite(long_run_cases))

    ext_cases = []
    for t in range(10):
        base = 0 if t % 2 == 0 else 1
        alpha = PRINTABLE_ASCII[t * 5 : t * 5 + 25]
        edges = []
        for idx, ch in enumerate(alpha):
            for k in range(20):
                u = base + ((idx * 13 + k * 5) % 100)
                v = base + ((idx * 17 + k * 7 + 1) % 100)
                edges.append((u, v, ch))
        finals = [base + i for i in range(100)]
        words = ["".join(alpha[(s + j) % len(alpha)] for j in range(MAX_LEN)) for s in range(MAX_S)]
        ext_cases.append((100, base, finals, edges, words))
    suite.add("14_extreme", "t10_n100_m5000_f100_s100_len1000", fmt_suite(ext_cases))

    env_raw = (
        "002\r\n"
        "004\t008   001\t000  \r\n"
        "000\r\n"
        "000 001 a\r\n"
        "001 000 a\r\n"
        "001 002 b\r\n"
        "002 001 b\r\n"
        "000 003 b\r\n"
        "003 000 b\r\n"
        "003 002 a\r\n"
        "002 003 a\r\n"
        "003\r\n"
        "ababbaa  \r\n"
        "\tabababab\t\r\n"
        "aaaabbbb\r\n"
        "\r\n"
        "001\t001\t001\t001\r\n"
        "001\r\n"
        "001 001 !\r\n"
        "002\r\n"
        "!!!  \r\n"
        "!!?"
    )
    env_exp = (
        "Scenario #1:\n"
        "ababbaa Rejected\n"
        "abababab Accepted\n"
        "aaaabbbb Accepted\n"
        "Scenario #2:\n"
        "!!! Accepted\n"
        "!!? Rejected\n"
    )
    suite.add("15_envelope", "crlf_leading_zeros_tabs_eof", env_raw, expected=env_exp, raw=True)

    suite.skip(
        "16_recursion",
        "NFA simulation is strictly iterative over input characters with zero recursion or graph search.",
    )

    mem_edges = []
    for ch_idx, ch in enumerate(PRINTABLE_ASCII):
        for byte_idx in range(13):
            st = min(99, byte_idx * 8 + (ch_idx % 8))
            dst = (st + ch_idx + 1) % 100
            mem_edges.append((st, dst, ch))
    mem_words = ["".join(PRINTABLE_ASCII) * 10, "".join(reversed(PRINTABLE_ASCII)) * 10]
    suite.add("17_memory", "all_94_chars_all_13_bytes_n100", fmt_suite([(100, 0, [0, 50, 99], mem_edges, mem_words)]))

    suite.skip(
        "18_precision",
        "Boolean NFA reachability uses exact 128-bit integer bitmasks with no floating-point arithmetic.",
    )

    suite.skip(
        "19_collision",
        "States and characters are indexed directly by fixed arrays and 128-bit bitmasks with no hash tables.",
    )

    trap_edges = [(0, i, "a") for i in range(1, 99)] + [(i, i, "a") for i in range(1, 98)]
    trap_edges.append((98, 99, "b"))
    suite.add(
        "20_heuristic_trap",
        "backtrack_blowup_98_dead_branches",
        fmt_suite([(100, 0, [99], trap_edges, ["a" * 999 + "b", "a" * 1000, "ab", "b"])]),
    )

    trap2_edges = [(0, 0, "a"), (0, 1, "a"), (1, 0, "a"), (1, 2, "a"), (2, 1, "a"), (2, 3, "b")]
    suite.add(
        "20_heuristic_trap",
        "greedy_dfs_cycle_trap",
        fmt_suite([(4, 0, [3], trap2_edges, ["a" * 999 + "b", "a" * 1000, "aaab", "aab", "ab"])]),
    )

    return suite


def main() -> None:
    suite = build_suite()
    report = suite.write()
    total = report["total_input_bytes"] + report["total_output_bytes"]
    print(
        f"CDC12_F suite: cases={report['case_count']} "
        f"seeds={report['random_seed_count']} "
        f"in={report['total_input_bytes']}B "
        f"out={report['total_output_bytes']}B "
        f"total={total}B"
    )


if __name__ == "__main__":
    main()
