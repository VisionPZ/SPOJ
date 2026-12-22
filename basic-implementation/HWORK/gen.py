#!/usr/bin/env python3
"""Level-2 challenge suite generator and certificate verifier for SPOJ HWORK."""
from __future__ import annotations

import argparse
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT
while TOOLS != TOOLS.parent and not (TOOLS / "skills" / "spoj" / "tools").is_dir():
    TOOLS = TOOLS.parent
sys.path.insert(0, str(TOOLS / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

SAMPLE_INPUT = """\
1
4 2
aaaa
aaaa
aaaa
bbaaa
"""

MAX_INPUT_TARGET = 6_664_005
MAX_OUTPUT_TARGET = 8_630_000


def format_cases(cases: list[tuple[int, list[str]]]) -> str:
    parts = [str(len(cases))]
    for k, words in cases:
        parts.append(f"{len(words)} {k}")
        parts.extend(words)
    return "\n".join(parts) + "\n"


def parse_input(inp_text: str) -> list[tuple[int, list[str]]]:
    toks = inp_text.split()
    if not toks:
        raise ValueError("empty input")
    it = iter(toks)
    t = int(next(it))
    cases = []
    for _ in range(t):
        n = int(next(it))
        k = int(next(it))
        words = [next(it) for _ in range(n)]
        cases.append((k, words))
    return cases


def baseline_oracle(inp_text: str) -> str:
    cases = parse_input(inp_text)
    out_parts = []
    for tc, (_k, words) in enumerate(cases, 1):
        out_parts.append(f"case {tc} Y")
        out_parts.append("".join(words))
        cur = 1
        for w in words:
            out_parts.append(str(cur))
            cur += len(w)
    return "\n".join(out_parts) + "\n"


def verify_certificate(inp_text: str, out_text: str) -> tuple[int, int, int]:
    cases = parse_input(inp_text)
    otoks = out_text.split()
    oit = iter(otoks)
    total_score = 0
    total_chars = 0
    solved = 0
    for tc, (k, words) in enumerate(cases, 1):
        try:
            hdr = next(oit)
            cnum = int(next(oit))
            flag = next(oit)
        except StopIteration as exc:
            raise AssertionError(f"case {tc}: missing header") from exc
        if hdr != "case" or cnum != tc or flag not in ("Y", "N"):
            raise AssertionError(f"case {tc}: invalid header {hdr!r} {cnum!r} {flag!r}")
        sum_len = sum(len(w) for w in words)
        total_chars += sum_len
        if flag == "N":
            continue
        solved += 1
        try:
            written = next(oit)
        except StopIteration as exc:
            raise AssertionError(f"case {tc}: missing written text") from exc
        length = len(written)
        if length > sum_len:
            raise AssertionError(f"case {tc}: negative score {sum_len - length}")
        for ch in written:
            if ch not in "abcd":
                raise AssertionError(f"case {tc}: invalid char {ch!r}")
        diff = [0] * (length + 1)
        for wi, w in enumerate(words):
            try:
                pos = int(next(oit))
            except StopIteration as exc:
                raise AssertionError(f"case {tc}: missing position for word {wi}") from exc
            wl = len(w)
            if pos < 1 or pos + wl - 1 > length:
                raise AssertionError(
                    f"case {tc} word {wi}: pos {pos} out of range 1..{length}"
                )
            if written[pos - 1 : pos - 1 + wl] != w:
                raise AssertionError(
                    f"case {tc} word {wi}: mismatch {written[pos - 1 : pos - 1 + wl]!r} != {w!r}"
                )
            diff[pos - 1] += 1
            diff[pos - 1 + wl] -= 1
        depth = 0
        for p in range(length):
            depth += diff[p]
            if depth > k:
                raise AssertionError(f"case {tc} pos {p + 1}: depth {depth} > k={k}")
        total_score += sum_len - length
    extra = next(oit, None)
    if extra is not None:
        raise AssertionError(f"unexpected extra output token: {extra!r}")
    return total_score, total_chars, solved


def run_bin(cmd: str, inp_text: str) -> str:
    res = subprocess.run(
        cmd.split(),
        input=inp_text,
        text=True,
        capture_output=True,
        check=True,
    )
    return res.stdout


def known_optimal_checks(cmd: str) -> None:
    checks = [
        ("sample", SAMPLE_INPUT, 7),
        ("single_1_1", "1\n1 1\naaaa\n", 0),
        ("all_same_k1", format_cases([(1, ["aaaa"] * 5)]), 0),
        ("all_same_k2", format_cases([(2, ["aaaa"] * 5)]), 8),
        ("all_same_k5", format_cases([(5, ["aaaa"] * 5)]), 16),
        ("all_same_512_k512", format_cases([(512, ["aaaa"] * 512)]), 2044),
        ("all_same_512_k2", format_cases([(2, ["aaaaaaaaaaaa"] * 512)]), 3072),
        ("chain_k5", format_cases([(5, ["aaaa", "aaab", "aaba", "abaa", "baaa"])]), 12),
        ("contain_exact", format_cases([(2, ["aaaabbbbcccc", "bbbb", "cccc"])]), 8),
        ("contain_bridge_k3", format_cases([(3, ["aaaabbbb", "bbbbcccc", "aabbbbcc"])]), 12),
        ("disjoint_4", format_cases([(2, ["aaaa", "bbbb", "cccc", "dddd"])]), 0),
        ("dup_split_trap", format_cases([(2, ["aaaaaaaa", "aaaaaaaa", "bbaaaaaa", "aaaaaacc"])]), 14),
    ]
    for name, inp, want_score in checks:
        got = run_bin(cmd, inp)
        score, _tot, _solved = verify_certificate(inp, got)
        if score != want_score:
            raise AssertionError(f"{name}: expected optimal score {want_score}, got {score}")
    print(f"optimal checks OK ({len(checks)} cases)")


def verify_directory(cmd: str) -> None:
    in_dir = ROOT / "in"
    files = sorted(in_dir.glob("*.txt"))
    total_score = 0
    total_chars = 0
    for path in files:
        inp = path.read_text(encoding="utf-8")
        got = run_bin(cmd, inp)
        score, chars, _solved = verify_certificate(inp, got)
        total_score += score
        total_chars += chars
    print(
        f"verified {len(files)} cases, total_score={total_score} / {total_chars} "
        f"({100.0 * total_score / total_chars:.2f}%)"
    )


def rand_word(rng: random.Random, lo: int, hi: int, alpha: str = "abcd") -> str:
    return "".join(rng.choices(alpha, k=rng.randint(lo, hi)))


def make_chain_512(k: int) -> tuple[int, list[str]]:
    base = "abcd" * 131
    words = [base[i : i + 12] for i in range(512)]
    return (k, words)


def build_suite() -> None:
    suite = Suite(
        "HWORK",
        baseline_oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "single_min", format_cases([(1, ["aaaa"])]))
    suite.add("02_tiny", "single_max", format_cases([(1, ["abcdabcdabcd"])]))
    suite.add("02_tiny", "pair_k1", format_cases([(1, ["cccc", "cccc"])]))
    suite.add("02_tiny", "pair_k2_same", format_cases([(2, ["cccc", "cccc"])]))
    suite.add("02_tiny", "pair_k2_ov3", format_cases([(2, ["cccc", "cccd"])]))
    suite.add("02_tiny", "pair_k2_disjoint", format_cases([(2, ["cccc", "dddd"])]))

    suite.add("03_boundary", "all_same_k1_512", format_cases([(1, ["a" * 12] * 512)]))
    suite.add("03_boundary", "all_same_k2_512", format_cases([(2, ["a" * 12] * 512)]))
    suite.add("03_boundary", "all_same_k511_512", format_cases([(511, ["a" * 12] * 512)]))
    suite.add("03_boundary", "all_same_k512_512", format_cases([(512, ["a" * 12] * 512)]))
    suite.add("03_boundary", "min_len_512_k2", format_cases([(2, ["abcd"] * 512)]))
    suite.add("03_boundary", "max_len_k_eq_n", format_cases([(12, ["abcd" * 3, "bcda" * 3, "cdab" * 3, "dabc" * 3] * 3)]))

    suite.add("04_structured", "sorted_4_12", format_cases([(3, [
        "abcd"[i % 4] * ln for ln in range(4, 13) for i in range(4)
    ])]))
    suite.add("04_structured", "reverse_12_4", format_cases([(4, [
        "dcba"[i % 4] * ln for ln in range(12, 3, -1) for i in range(4)
    ])]))
    suite.add("04_structured", "alternating_abab", format_cases([(4, [
        ("ab" * 6 if i % 2 == 0 else "ba" * 6) for i in range(64)
    ])]))
    suite.add("04_structured", "dup_blocks_4", format_cases([(4, [
        ("a" * 4 + "b" * 4 + "c" * 4) for _ in range(16)
    ] + [
        ("d" * 4 + "c" * 4 + "b" * 4) for _ in range(16)
    ])]))
    suite.add("04_structured", "nested_substrings", format_cases([(6, [
        "aaaabbbbcccc", "aaaabbbb", "bbbbcccc", "aaaa", "bbbb", "cccc", "aabb", "bbcc", "abbb", "bbbc"
    ])]))

    rng_adv = random.Random(9001)
    suite.add("05_adversarial", "same_prefix_512", format_cases([
        (2, ["a" * 11 + "abcd"[i % 4] for i in range(512)]),
        (12, ["a" * 11 + "abcd"[i % 4] for i in range(512)]),
    ]))
    suite.add("05_adversarial", "same_suffix_512", format_cases([
        (2, ["abcd"[i % 4] + "a" * 11 for i in range(512)]),
        (12, ["abcd"[i % 4] + "a" * 11 for i in range(512)]),
    ]))
    suite.add("05_adversarial", "single_flip_512", format_cases([
        (3, ["a" * (i % 12) + "b" + "a" * (11 - (i % 12)) for i in range(512)]),
        (12, ["a" * (i % 12) + "b" + "a" * (11 - (i % 12)) for i in range(512)]),
    ]))
    suite.add("05_adversarial", "short_long_mix_512", format_cases([
        (rng_adv.choice([2, 3, 4, 8, 12]), [
            rand_word(rng_adv, 4, 4) if i % 2 == 0 else rand_word(rng_adv, 12, 12)
            for i in range(512)
        ]) for _ in range(6)
    ]))
    suite.add("05_adversarial", "binary_alpha_dups", format_cases([
        (k, [rand_word(rng_adv, 4, 12, "ab") for _ in range(512)])
        for k in (2, 3, 4, 12, 64, 512)
    ]))

    def make_random_block(rng: random.Random, _per_seed: int) -> str:
        t = rng.randint(1, 4)
        cases = []
        for _ in range(t):
            n = rng.choice([4, 8, 16, 32, 64, 128, 256, 512])
            k = rng.choice([1, 2, 2, 3, 4, 8, 12, min(n, 64), n])
            alpha = rng.choice(["abcd", "abcd", "aaabcd", "aab", "ab"])
            lo = rng.choice([4, 4, 6, 8, 12])
            hi = rng.choice([lo, 12])
            cases.append((k, [rand_word(rng, lo, hi, alpha) for _ in range(n)]))
        return format_cases(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=1)

    def make_exhaustive():
        items = []
        words_pool = ["aaaa", "aaab", "aaba", "abaa", "baaa", "bbbb"]
        idx = 0
        for i in range(len(words_pool)):
            for j in range(i, len(words_pool)):
                for k in (1, 2):
                    items.append((
                        f"pair{idx:02d}",
                        format_cases([(k, [words_pool[i], words_pool[j]])]),
                    ))
                    idx += 1
        return items

    suite.exhaustive_cases(make_exhaustive)

    rng_max = random.Random(20260808)
    suite.add("08_max_input", "max_1000x512_k512", format_cases([
        (512, [rand_word(rng_max, 12, 12) for _ in range(512)])
        for _ in range(1000)
    ]))

    rng_out = random.Random(20260909)
    suite.add("09_max_output", "max_1000x512_k1", format_cases([
        (1, [rand_word(rng_out, 12, 12) for _ in range(512)])
        for _ in range(1000)
    ]))

    fmt_text = (
        "\n\n  2  \n\n"
        "  4   2  \n\n"
        "  aaaa  \n"
        "\taaaa\n"
        "aaaa\n"
        "  bbaaa\n\n\n"
        "3 3\n"
        "abcd\n"
        "bcda\n"
        "cdab\n\n"
    )
    suite.add("10_format", "spare_spaces_blanks", fmt_text, raw=True)

    rng_st = random.Random(777)
    state_cases = []
    for i in range(40):
        mod = i % 5
        if mod == 0:
            state_cases.append((2, ["aaaa", "aaaa", "aaaa", "bbaaa"]))
        elif mod == 1:
            state_cases.append((1, [rand_word(rng_st, 4, 12) for _ in range(60)]))
        elif mod == 2:
            state_cases.append((512, ["dddd" * 3] * 512))
        elif mod == 3:
            state_cases.append((2, [rand_word(rng_st, 4, 4) for _ in range(80)]))
        else:
            state_cases.append((12, [rand_word(rng_st, 4, 12, "ab") for _ in range(100)]))
    suite.add("11_state", "mixed_40", format_cases(state_cases))

    suite.add("12_numeric", "extreme_k_n_pairs", format_cases([
        (1, ["aaaa"]),
        (1, ["abcd" * 3] * 512),
        (512, ["abcd" * 3] * 512),
        (256, ["aaaa", "bbbb", "cccc", "dddd"] * 128),
        (2, ["aaaa", "bbbb", "cccc", "dddd"] * 128),
    ]))

    rng_long = random.Random(20261313)
    suite.add("13_long_run", "long_1000x512_var", format_cases([
        (rng_long.choice([2, 2, 3, 4, 6, 12, 32, 512]), [
            rand_word(rng_long, 4, 12) for _ in range(512)
        ]) for _ in range(1000)
    ]))

    rng_ext = random.Random(20261414)
    suite.add("14_extreme", "extreme_1000x512_mix", format_cases([
        (rng_ext.choice([2, 3, 4, 10, 50, 512]), [
            rand_word(rng_ext, 4, 12, rng_ext.choice(["abcd", "aaabcd", "aab", "ab"]))
            for _ in range(512)
        ]) for _ in range(1000)
    ]))

    env_text = (
        "00002\r\n"
        "00004\t00002\r\n"
        "aaaa \r\n"
        "aaaa\r\n"
        "aaaa\r\n"
        "bbaaa\r\n"
        "00003\t00003\r\n"
        "aaaabbbb\r\n"
        "bbbbcccc\r\n"
        "aabbbbcc"
    )
    suite.add("15_envelope", "crlf_tabs_zeros_eof", env_text, raw=True)

    suite.add("16_recursion", "deep_merge_chain_512", format_cases([
        make_chain_512(12),
        make_chain_512(2),
    ]))

    rng_mem = random.Random(171717)
    suite.add("17_memory", "distinct_50x512", format_cases([
        (rng_mem.choice([2, 4, 12, 64, 512]), [
            rand_word(rng_mem, 12, 12) for _ in range(512)
        ]) for _ in range(50)
    ]))

    suite.skip(
        "18_precision",
        "All inputs, lengths, positions and scores are exact integers over {a,b,c,d}; there are no floating-point values or rounding boundaries.",
    )

    rng_col = random.Random(191919)
    col_words = ["aaaa" + rand_word(rng_col, 4, 8) for _ in range(256)]
    col_words += [rand_word(rng_col, 4, 8) + "aaaa" for _ in range(256)]
    suite.add("19_collision", "shared_4mer_buckets", format_cases([
        (2, col_words),
        (4, col_words),
        (16, col_words),
        (512, ["a" * 12] * 256 + ["a" * 11 + "b"] * 256),
    ]))

    suite.add("20_heuristic_trap", "dup_split_trap", format_cases([
        (2, ["aaaaaaaa", "aaaaaaaa", "bbaaaaaa", "aaaaaacc"]),
    ]))
    suite.add("20_heuristic_trap", "contain_bridge_k2", format_cases([
        (2, ["aaaabbbb", "bbbbcccc", "aabbbbcc"]),
    ]))
    suite.add("20_heuristic_trap", "contain_bridge_k3", format_cases([
        (3, ["aaaabbbb", "bbbbcccc", "aabbbbcc"]),
    ]))
    suite.add("20_heuristic_trap", "short_junction_trap", format_cases([
        (3, ["aaaabbbb", "bbbbcccc", "ccccdddd", "aabb", "bbcc", "ccdd", "abbb", "bccc", "cddd"]),
    ]))
    suite.add("20_heuristic_trap", "chain_5_k2", format_cases([
        (2, ["aaaa", "aaab", "aaba", "abaa", "baaa"]),
    ]))

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-dir", metavar="BIN", help="Verify all cases using BIN")
    parser.add_argument("--verify-optimal", metavar="BIN", help="Assert optimal on tiny cases")
    parser.add_argument("--verify-pair", nargs=2, metavar=("INP", "OUT"), help="Verify single certificate")
    args = parser.parse_args()
    if args.verify_pair:
        inp_text = Path(args.verify_pair[0]).read_text(encoding="utf-8")
        out_text = Path(args.verify_pair[1]).read_text(encoding="utf-8")
        score, total, solved = verify_certificate(inp_text, out_text)
        print(f"OK score={score} total={total} solved={solved}")
        return 0
    if args.verify_optimal:
        known_optimal_checks(args.verify_optimal)
        return 0
    if args.verify_dir:
        verify_directory(args.verify_dir)
        return 0
    build_suite()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
