#!/usr/bin/env python3
from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

SAMPLE_INPUT = "5\n2 4\n3 9\n32 32\n4 10\n5 12\n"
SAMPLE_STMT_OUTPUT = """4
01
01
10
10
9
001
001
001
010
010
010
100
100
100
0
2
0011
0110
6
00011
00101
00110
01110
01101
01011
"""

MUST_BEAT_CASES = {
    "20_heuristic_trap_n17_to_20",
    "20_heuristic_trap_n33_to_40",
    "20_heuristic_trap_n65_to_72",
    "20_heuristic_trap_n129_to_144",
    "20_heuristic_trap_n2049_to_2560",
    "20_heuristic_trap_n4097_to_5120",
    "20_heuristic_trap_n8193_to_10240",
    "20_heuristic_trap_n16385_to_20480",
    "20_heuristic_trap_n32769_to_36864",
}

OPTIMAL_Q_UPPER = (
    (2, 3),
    (4, 5),
    (8, 6),
    (16, 7),
    (20, 8),
    (40, 9),
    (72, 10),
    (144, 11),
    (256, 12),
    (512, 13),
    (1024, 14),
    (2048, 15),
    (2560, 16),
    (5120, 17),
    (10240, 18),
    (20480, 19),
    (36864, 20),
    (65536, 21),
)


def parse_input(text: str) -> list[tuple[int, int]]:
    tokens = text.split()
    if not tokens:
        return []
    t = int(tokens[0])
    cases: list[tuple[int, int]] = []
    idx = 1
    for _ in range(t):
        n = int(tokens[idx])
        m = int(tokens[idx + 1])
        idx += 2
        cases.append((n, m))
    return cases


def hamming_length(n: int) -> int:
    k = 0
    cap = 1
    while cap < n:
        k += 1
        cap <<= 1
    r = 1
    while (1 << r) - 1 < k + r:
        r += 1
    return k + r


def hamming_rows(n: int) -> tuple[int, list[str]]:
    q = hamming_length(n)
    data_pos: list[int] = []
    parity_pos: list[int] = []
    nxt = 1
    for pos in range(1, q + 1):
        if pos == nxt:
            parity_pos.append(pos)
            nxt <<= 1
        else:
            data_pos.append(pos)
    row_bits: dict[int, bytearray] = {}
    for d_idx, d_pos in enumerate(data_pos):
        half = 1 << d_idx
        period = half << 1
        chunk = (b"0" * half) + (b"1" * half)
        reps = (n + period - 1) // period
        buf = bytearray((chunk * reps)[:n])
        row_bits[d_pos] = buf
    for p_pos in parity_pos:
        acc = bytearray(b"\x00" * n)
        for d_pos in data_pos:
            if d_pos & p_pos:
                src = row_bits[d_pos]
                for i in range(n):
                    acc[i] ^= src[i] & 1
        row_bits[p_pos] = bytearray(49 if v else 48 for v in acc)
    rows = [row_bits[pos].decode("ascii") for pos in range(1, q + 1)]
    return q, rows


def oracle(text: str) -> str:
    cases = parse_input(text)
    out_lines: list[str] = []
    for n, _ in cases:
        q, rows = hamming_rows(n)
        out_lines.append(str(q))
        out_lines.extend(rows)
    return "\n".join(out_lines) + "\n" if out_lines else ""


def check_one_case_uniqueness(n: int, q: int, rows: list[str]) -> tuple[bool, str]:
    cols = [0] * n
    for bit_idx, row in enumerate(rows):
        if len(row) != n:
            return False, f"row {bit_idx} length {len(row)} != {n}"
        bit_val = 1 << bit_idx
        for col_idx, ch in enumerate(row):
            if ch == "1":
                cols[col_idx] |= bit_val
            elif ch != "0":
                return False, f"invalid char {ch!r} in row {bit_idx}"
    if q <= 21:
        ball_owner = bytearray(1 << q)
        if n <= 255:
            for idx, word in enumerate(cols):
                tag = idx + 1
                if ball_owner[word]:
                    return False, f"collision at word {word} between {ball_owner[word]} and {tag}"
                ball_owner[word] = tag
                for b in range(q):
                    nb = word ^ (1 << b)
                    prev = ball_owner[nb]
                    if prev:
                        return False, f"ambiguous reply {nb} between {prev} and {tag}"
                    ball_owner[nb] = tag
        else:
            for idx, word in enumerate(cols):
                if ball_owner[word]:
                    return False, f"collision at word {word} (col {idx + 1})"
                ball_owner[word] = 1
                for b in range(q):
                    nb = word ^ (1 << b)
                    if ball_owner[nb]:
                        return False, f"ambiguous reply {nb} (col {idx + 1})"
                    ball_owner[nb] = 1
    else:
        owners: dict[int, int] = {}
        for idx, word in enumerate(cols):
            if word in owners:
                return False, f"collision at word {word} between {owners[word]} and {idx + 1}"
            owners[word] = idx + 1
            for b in range(q):
                nb = word ^ (1 << b)
                if nb in owners:
                    return False, f"ambiguous reply {nb} between {owners[nb]} and {idx + 1}"
                owners[nb] = idx + 1
    if n <= 12 and q <= 10:
        for i in range(n):
            for j in range(i + 1, n):
                diff = cols[i] ^ cols[j]
                if bin(diff).count("1") < 3:
                    return False, f"brute check failed: d({i+1}, {j+1}) < 3"
    return True, "ok"


def verify_certificate(inp_text: str, out_text: str, require_all_valid: bool = True) -> tuple[bool, int, list[int], str]:
    cases = parse_input(inp_text)
    tokens = out_text.split()
    pos = 0
    total_score = 0
    per_case_q: list[int] = []
    for ci, (n, m) in enumerate(cases):
        if pos >= len(tokens):
            return False, 0, per_case_q, f"case {ci}: missing q"
        try:
            q = int(tokens[pos])
        except ValueError:
            return False, 0, per_case_q, f"case {ci}: invalid q token {tokens[pos]!r}"
        pos += 1
        if q < 0 or q > m:
            if require_all_valid:
                return False, 0, per_case_q, f"case {ci}: q={q} out of [0, {m}]"
            total_score += 4 * m * m
            per_case_q.append(q)
            if q > 0:
                pos += q
            continue
        if pos + q > len(tokens):
            return False, 0, per_case_q, f"case {ci}: truncated rows (need {q})"
        rows = tokens[pos:pos + q]
        pos += q
        ok, msg = check_one_case_uniqueness(n, q, rows)
        if not ok:
            if require_all_valid:
                return False, 0, per_case_q, f"case {ci} (n={n}, m={m}, q={q}): {msg}"
            total_score += 4 * m * m
        else:
            total_score += q * q
        per_case_q.append(q)
    if pos != len(tokens):
        return False, 0, per_case_q, f"trailing tokens starting with {tokens[pos]!r}"
    return True, total_score, per_case_q, "ok"


def expected_best_q(n: int) -> int:
    for cap, q in OPTIMAL_Q_UPPER:
        if n <= cap:
            return q
    return hamming_length(n)


def fmt_block(pairs: list[tuple[int, int]]) -> str:
    return f"{len(pairs)}\n" + "\n".join(f"{n} {m}" for n, m in pairs) + "\n"


def min_legal_m(n: int) -> int:
    bits = (n - 1).bit_length()
    return 3 * bits


def build_suite() -> dict:
    max_in_pairs = [(10000 + i, 20000) for i in range(40)]
    max_in_text = fmt_block(max_in_pairs)
    max_out_text = fmt_block([(65536, 48)] * 10)
    max_in_bytes = len(max_in_text.encode("utf-8"))
    max_out_bytes = len(oracle(max_out_text).encode("utf-8"))

    suite = Suite(
        "GUESSN4",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_in_bytes,
        max_output_bytes=max_out_bytes,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "n2_tight_m", fmt_block([(2, 3)]))
    suite.add("02_tiny", "n3_n4_tight", fmt_block([(3, 6), (4, 6)]))
    suite.add("02_tiny", "n2_to_8", fmt_block([(n, min_legal_m(n)) for n in range(2, 9)]))

    boundary_ns = [
        2, 3, 4, 5, 7, 8, 9, 15, 16, 17, 20, 21, 31, 32, 33, 40, 41,
        63, 64, 65, 72, 73, 127, 128, 129, 144, 145, 255, 256, 257,
    ]
    suite.add("03_boundary", "small_and_mid", fmt_block([(n, min_legal_m(n)) for n in boundary_ns]))
    suite.add(
        "03_boundary",
        "large_edges",
        fmt_block([(n, min_legal_m(n)) for n in [512, 1024, 2048, 2049, 2560, 2561, 4096, 4097, 5120, 5121]]),
    )
    suite.add(
        "03_boundary",
        "top_edges",
        fmt_block([(n, min_legal_m(n)) for n in [8192, 8193, 10240, 10241, 16384, 16385, 20480, 20481, 32768, 32769, 36864, 36865, 65535, 65536]]),
    )

    suite.add("04_structured", "all_equal_n20", fmt_block([(20, 15)] * 27))
    suite.add("04_structured", "ascending_2_to_28", fmt_block([(n, min_legal_m(n) + 1) for n in range(2, 29)]))
    suite.add("04_structured", "descending_28_to_2", fmt_block([(n, min_legal_m(n) + 1) for n in range(28, 1, -1)]))
    suite.add("04_structured", "alternating_gaps", fmt_block([(n, min_legal_m(n) + 5) for n in [17, 33, 65, 129] * 6]))

    adv_small = [(n, min_legal_m(n)) for n in list(range(17, 21)) + list(range(33, 41)) + list(range(65, 73))]
    suite.add("05_adversarial", "nonlinear_small", fmt_block(adv_small))
    suite.add("05_adversarial", "nonlinear_129_to_144", fmt_block([(n, min_legal_m(n)) for n in range(129, 145)]))
    suite.add(
        "05_adversarial",
        "nonlinear_large_caps",
        fmt_block([(n, min_legal_m(n)) for n in [2560, 5120, 10240, 20480, 36864]]),
    )

    def make_random(rng, per_seed):
        pairs = []
        mode = rng.randrange(4)
        count = 4 if mode == 0 else (3 if mode == 1 else 2)
        if mode == 0:
            for _ in range(count):
                n = rng.randint(2, 160)
                m = min_legal_m(n) + rng.randint(0, 200)
                pairs.append((n, m))
        elif mode == 1:
            pool = [17, 18, 19, 20, 33, 36, 40, 65, 68, 72, 129, 136, 144]
            for _ in range(count):
                n = rng.choice(pool)
                m = min_legal_m(n) + rng.randint(0, 50)
                pairs.append((n, m))
        elif mode == 2:
            for _ in range(count):
                n = rng.randint(150, 2600)
                m = min_legal_m(n) + rng.randint(0, 1000)
                pairs.append((n, m))
        else:
            n = rng.choice([rng.randint(2049, 2560), rng.randint(4097, 5120), rng.randint(8193, 10240)])
            m = min_legal_m(n) + rng.randint(0, 15000)
            pairs.append((n, m))
        return fmt_block(pairs)

    suite.random_cases(make_random, seeds=36, per_seed=4)

    suite.add("07_exhaustive", "all_2_to_28", fmt_block([(n, min_legal_m(n)) for n in range(2, 29)]))
    suite.add("07_exhaustive", "all_29_to_55", fmt_block([(n, min_legal_m(n)) for n in range(29, 56)]))
    suite.add("07_exhaustive", "all_56_to_82", fmt_block([(n, min_legal_m(n)) for n in range(56, 83)]))

    suite.add("08_max_input", "t40_n10000_m20000", max_in_text)
    suite.add("09_max_output", "t10_n65536_m48", max_out_text)

    suite.add("10_format", "blank_lines_and_spaces", "\n  3  \n\n  17   20 \n   \n  40\t\t30\n\n72    25\n\n")
    suite.add("11_state", "mixed_sizes_reset", fmt_block([
        (2, 3), (2560, 36), (3, 6), (20480, 45), (5, 9), (144, 24), (2, 3),
    ]))
    suite.add("12_numeric", "huge_m_values", fmt_block([
        (2, 1000000), (17, 2000000000), (72, 999999999999), (2560, 1000000000000000),
    ]))
    suite.add("13_long_run", "t27_n4096_m36", fmt_block([(4096, 36)] * 27))
    suite.add("14_extreme", "t10_n65536_m1000000", fmt_block([(65536, 1000000)] * 10))
    suite.add(
        "15_envelope",
        "crlf_tabs_zeros_no_eof_nl",
        "003\r\n  00017\t00099   \r\n00040   00050\r\n00072\t00025",
        expected=oracle("3\n17 99\n40 50\n72 25\n"),
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "non-interactive binary code construction uses flat iterative loops with zero recursion depth",
    )
    suite.add("17_memory", "n65536_and_n36864", fmt_block([(65536, 48), (36864, 48)]))
    suite.skip(
        "18_precision",
        "inputs and outputs are exact integers and binary strings with no floating-point or rounding math",
    )
    suite.skip(
        "19_collision",
        "outputs deterministic binary query strings with no hash tables or untrusted key hashing",
    )

    suite.add("20_heuristic_trap", "n17_to_20", fmt_block([(17, 15), (20, 15)]))
    suite.add("20_heuristic_trap", "n33_to_40", fmt_block([(33, 18), (40, 18)]))
    suite.add("20_heuristic_trap", "n65_to_72", fmt_block([(65, 21), (72, 21)]))
    suite.add("20_heuristic_trap", "n129_to_144", fmt_block([(129, 24), (144, 24)]))
    suite.add("20_heuristic_trap", "n2049_to_2560", fmt_block([(2049, 36), (2560, 36)]))
    suite.add("20_heuristic_trap", "n4097_to_5120", fmt_block([(4097, 39), (5120, 39)]))
    suite.add("20_heuristic_trap", "n8193_to_10240", fmt_block([(8193, 42), (10240, 42)]))
    suite.add("20_heuristic_trap", "n16385_to_20480", fmt_block([(16385, 45), (20480, 45)]))
    suite.add("20_heuristic_trap", "n32769_to_36864", fmt_block([(32769, 48), (36864, 48)]))

    return suite.write()


if __name__ == "__main__":
    ok, stmt_score, _, msg = verify_certificate(SAMPLE_INPUT, SAMPLE_STMT_OUTPUT, require_all_valid=False)
    assert ok and stmt_score == 4629, f"statement sample mismatch: ok={ok} score={stmt_score} msg={msg}"
    report = build_suite()
    print(
        f"generated {report['case_count']} cases "
        f"in={report['total_input_bytes']}B out={report['total_output_bytes']}B "
        f"max_in={report['max_input_bytes']}B max_out={report['max_output_bytes']}B"
    )
