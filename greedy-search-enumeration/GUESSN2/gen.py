#!/usr/bin/env python3
"""Level-2 hard-case suite and interactive adversarial judge for SPOJ GUESSN2."""
import argparse
import math
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_N = 131072
MAX_W = 16
MAX_T = 128
MAX_PRODUCT = 524288
MAX_INPUT_BYTES = 1668
MAX_OUTPUT_BYTES = 128 * 25 + 4


def vol(q, r):
    if r < 0:
        return 0
    if q == 0:
        return 1
    total = 0
    limit = r if r < q else q
    for i in range(limit + 1):
        total += math.comb(q, i)
    return total


def phi(q, cnt):
    total = 0
    for r, c in enumerate(cnt):
        if c:
            total += c * vol(q, r)
    return total


def top_pair_triple_bound(cnt):
    found = 0
    total = 0
    for r in range(len(cnt) - 1, -1, -1):
        take = 3 - found
        if take > cnt[r]:
            take = cnt[r]
        total += r * take
        found += take
        if found == 3:
            break
    if found <= 1:
        return 0
    if found == 2:
        return total + 1
    return total + 2


def min_q_state(cnt):
    alive = sum(cnt)
    if alive <= 1:
        return 0
    if alive == 2:
        return top_pair_triple_bound(cnt)
    q = top_pair_triple_bound(cnt)
    if q < 1:
        q = 1
    while phi(q, cnt) > (1 << q):
        q += 1
    return q


def initial_lb(n, w):
    cnt = [0] * (w + 1)
    cnt[w] = n
    return min_q_state(cnt)


def query_bound(n, w):
    lb = initial_lb(n, w)
    if n <= 3:
        return lb
    if w == 2:
        return lb + 1
    return lb + 6


def parse_games(text):
    tokens = text.split()
    if not tokens:
        raise ValueError("empty input")
    t = int(tokens[0])
    if len(tokens) != 1 + 3 * t:
        raise ValueError(f"expected {1 + 3 * t} tokens, got {len(tokens)}")
    games = []
    for i in range(t):
        n = int(tokens[1 + 3 * i])
        w = int(tokens[2 + 3 * i])
        m = int(tokens[3 + 3 * i])
        assert 2 <= n <= MAX_N, f"n out of range: {n}"
        assert 2 <= w <= MAX_W, f"w out of range: {w}"
        assert w * n <= MAX_PRODUCT, f"w*n out of range: {w}*{n}"
        assert 0 <= m <= 1000, f"m out of range: {m}"
        games.append((n, w, m))
    assert 1 <= t <= MAX_T, f"T out of range: {t}"
    return games


def oracle(text):
    games = parse_games(text)
    lines = [str(len(games))]
    for n, w, m in games:
        lb = initial_lb(n, w)
        ub = query_bound(n, w)
        lines.append(f"{n} {w} {m} lb={lb} ub={ub}")
    return "\n".join(lines) + "\n"


def format_games(games):
    lines = [str(len(games))]
    for n, w, m in games:
        lines.append(f"{n} {w} {m}")
    return "\n".join(lines) + "\n"


def parse_expected(text):
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    t = int(lines[0])
    assert len(lines) == t + 1
    entries = []
    for ln in lines[1:]:
        parts = ln.split()
        n = int(parts[0])
        w = int(parts[1])
        m = int(parts[2])
        lb = int(parts[3].split("=")[1])
        ub = int(parts[4].split("=")[1])
        entries.append((n, w, m, lb, ub))
    return entries


def split_raw_lines(raw_bytes):
    tokens = raw_bytes.split()
    t = int(tokens[0])
    games_raw = []
    for i in range(t):
        n_tok = tokens[1 + 3 * i]
        w_tok = tokens[2 + 3 * i]
        m_tok = tokens[3 + 3 * i]
        games_raw.append((n_tok, w_tok, m_tok))
    return tokens[0], games_raw


def choose_reply_mode(cy, cn, mode, rng_state):
    if mode == "always_yes":
        return True
    if mode == "always_no":
        return False
    qy = min_q_state(cy)
    qn = min_q_state(cn)
    ky = (qy, phi(qy, cy), sum(cy), sum(r * c for r, c in enumerate(cy)))
    kn = (qn, phi(qn, cn), sum(cn), sum(r * c for r, c in enumerate(cn)))
    if mode == "adversarial":
        return ky >= kn
    if mode == "tie_no":
        return ky > kn
    rng_state[0] = (rng_state[0] * 1103515245 + 12345) & 0x7FFFFFFF
    if qy != qn:
        return qy > qn
    return (rng_state[0] & 1) == 0


def judge_case(binary, input_path, expected_path, timeout_s=60.0, mode="adversarial"):
    raw = Path(input_path).read_bytes()
    expected = parse_expected(Path(expected_path).read_text(encoding="utf-8"))
    t_tok, games_raw = split_raw_lines(raw)
    assert len(games_raw) == len(expected), "expected count mismatch"
    has_crlf = b"\r\n" in raw
    sep = b"\r\n" if has_crlf else b"\n"
    proc = subprocess.Popen(
        [str(binary)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        bufsize=0,
    )
    t0 = time.perf_counter()
    total_out = 0
    total_score = 0
    worst_gap = -10**9
    skipped = 0
    solved = 0
    rng_state = [1234567]
    try:
        t_payload = t_tok + (b"\r\n" if has_crlf else (b" " if raw.endswith(b" ") else b"\n"))
        if raw.endswith(b"\n") or raw.endswith(b"\r\n"):
            proc.stdin.write(t_tok + sep)
        else:
            proc.stdin.write(t_payload)
        for idx, ((n, w, m, lb, ub), (n_tok, w_tok, m_tok)) in enumerate(zip(expected, games_raw)):
            if time.perf_counter() - t0 > timeout_s:
                proc.kill()
                raise TimeoutError(f"case exceeded {timeout_s}s at game {idx}")
            line = proc.stdout.readline()
            if not line:
                raise AssertionError(f"EOF waiting for START_GAME on game {idx}")
            total_out += len(line)
            if line != b"START_GAME\n":
                raise AssertionError(f"bad start command {line!r} on game {idx}")
            if idx == len(expected) - 1 and not (raw.endswith(b"\n") or raw.endswith(b"\r\n")):
                param_sep = b"\t" if b"\t" in raw else b" "
                proc.stdin.write(n_tok + param_sep + w_tok + param_sep + m_tok + b"\n")
            else:
                param_sep = b"\t" if b"\t" in raw else b" "
                proc.stdin.write(n_tok + param_sep + w_tok + param_sep + m_tok + sep)
            rem = [w] * (n + 1)
            cnt = [0] * (w + 1)
            cnt[w] = n
            mark = [0] * (n + 1)
            stamp = 0
            used = 0
            while True:
                if time.perf_counter() - t0 > timeout_s:
                    proc.kill()
                    raise TimeoutError(f"case exceeded {timeout_s}s at game {idx} q={used}")
                line = proc.stdout.readline()
                if not line:
                    raise AssertionError(f"EOF waiting for command on game {idx} q={used}")
                total_out += len(line)
                if not line.endswith(b"\n"):
                    raise AssertionError(f"missing newline on game {idx} q={used}")
                parts = line.split()
                if not parts:
                    raise AssertionError(f"empty line on game {idx} q={used}")
                cmd = parts[0]
                if cmd == b"ANSWER":
                    if len(parts) != 2:
                        raise AssertionError(f"bad ANSWER {line!r}")
                    y = int(parts[1])
                    if not (0 <= y <= n):
                        raise AssertionError(f"answer {y} out of range 0..{n}")
                    if used > m:
                        raise AssertionError(f"exceeded m={m}: used={used}")
                    alive_count = cnt[0]
                    for r in range(1, w + 1):
                        alive_count += cnt[r]
                    if y == 0:
                        if m >= ub and mode == "adversarial":
                            raise AssertionError(f"unnecessary skip on ({n},{w},{m}) ub={ub}")
                        skipped += 1
                        total_score += 4 * m * m
                    else:
                        if rem[y] < 0:
                            raise AssertionError(f"dead answer y={y} on ({n},{w},{m})")
                        if alive_count != 1:
                            raise AssertionError(f"ambiguous answer y={y}, alive={alive_count}")
                        if used > ub:
                            raise AssertionError(f"used={used} over bound ub={ub} on ({n},{w},{m})")
                        gap = used - lb
                        if gap > worst_gap:
                            worst_gap = gap
                        solved += 1
                        total_score += used * used
                    break
                if cmd != b"QUERY":
                    raise AssertionError(f"unknown command {cmd!r}")
                if len(parts) < 3:
                    raise AssertionError(f"short QUERY on game {idx}")
                k = int(parts[1])
                if not (1 <= k < n):
                    raise AssertionError(f"invalid k={k} for n={n}")
                if len(parts) != k + 2:
                    raise AssertionError(f"QUERY count mismatch: k={k} got={len(parts)-2}")
                nums = list(map(int, parts[2:]))
                prev = 0
                stamp += 1
                yc = [0] * (w + 1)
                for a in nums:
                    if a <= prev or a > n:
                        raise AssertionError(f"bad query element {a} after {prev} (n={n})")
                    prev = a
                    mark[a] = stamp
                    r = rem[a]
                    if r >= 0:
                        yc[r] += 1
                cy = [0] * (w + 1)
                cn = [0] * (w + 1)
                for r in range(w + 1):
                    stay_y = yc[r]
                    drop_y = cnt[r] - stay_y
                    cy[r] += stay_y
                    cn[r] += drop_y
                    if r > 0:
                        cy[r - 1] += drop_y
                        cn[r - 1] += stay_y
                ans_yes = choose_reply_mode(cy, cn, mode, rng_state)
                cnt = cy if ans_yes else cn
                if ans_yes:
                    for x in range(1, n + 1):
                        if rem[x] >= 0 and mark[x] != stamp:
                            rem[x] -= 1
                else:
                    for a in nums:
                        if rem[a] >= 0:
                            rem[a] -= 1
                used += 1
                if used > m:
                    raise AssertionError(f"exceeded m={m}: used={used}")
                proc.stdin.write(b"YES\n" if ans_yes else b"NO\n")
        rc = proc.wait(timeout=10)
        if rc != 0:
            err = proc.stderr.read().decode(errors="replace")
            raise AssertionError(f"non-zero exit {rc}: {err}")
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
    wall_ms = (time.perf_counter() - t0) * 1000.0
    if worst_gap == -10**9:
        worst_gap = 0
    return {
        "wall_ms": wall_ms,
        "out_bytes": total_out,
        "score": total_score,
        "worst_gap": worst_gap,
        "solved": solved,
        "skipped": skipped,
    }


def make_random_block(rng, _per_seed):
    t = rng.randint(2, 6)
    games = []
    for _ in range(t):
        pick = rng.random()
        if pick < 0.65:
            w = rng.randint(2, 16)
            n = rng.randint(2, 200)
        elif pick < 0.90:
            w = rng.randint(2, 16)
            n = rng.randint(201, 4096)
        else:
            w = rng.randint(2, 16)
            hi = min(MAX_N, MAX_PRODUCT // w)
            n = rng.randint(4097, hi)
        lb = initial_lb(n, w)
        ub = query_bound(n, w)
        if rng.random() < 0.12:
            m = rng.randint(0, max(0, lb - 1))
        else:
            m = rng.randint(ub, ub + 20)
        games.append((n, w, m))
    return format_games(games)


def build_suite():
    suite = Suite(
        "GUESSN2",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(format_games([
        (2, 2, 10),
        (2, 4, 10),
        (12345, 7, 100),
    ]))
    suite.add("02_tiny", "min_exact", format_games([
        (2, 2, 5),
        (2, 2, 10),
        (2, 3, 7),
        (2, 4, 9),
        (2, 16, 33),
        (3, 2, 8),
        (3, 3, 11),
    ]))
    suite.add("02_tiny", "skip_small_m", format_games([
        (2, 2, 0),
        (2, 2, 1),
        (2, 2, 4),
        (2, 4, 8),
        (10, 5, 0),
        (100, 10, 5),
    ]))
    suite.add("02_tiny", "n2_all_w", format_games([
        (2, w, 2 * w + 1) for w in range(2, 17)
    ]))
    suite.add("03_boundary", "m_exact_and_minus_one", format_games([
        (2, 2, 5),
        (2, 2, 4),
        (50, 2, 12),
        (51, 2, 12),
        (51, 2, 11),
        (3, 16, 50),
        (3, 16, 49),
        (4, 16, 50),
    ]))
    suite.add("03_boundary", "range_limits", format_games([
        (2, 16, 40),
        (131072, 2, 30),
        (131072, 4, 40),
        (32768, 16, 80),
    ]))
    suite.add("03_boundary", "tight_ub_all_w", format_games([
        (10, w, query_bound(10, w)) for w in range(2, 17)
    ]))
    suite.add("04_structured", "powers_of_two", format_games([
        (2, 2, 10),
        (4, 2, 12),
        (8, 2, 12),
        (16, 2, 15),
        (32, 2, 15),
        (64, 2, 18),
        (128, 2, 20),
        (256, 2, 20),
        (512, 2, 22),
        (1024, 2, 24),
        (4096, 3, 30),
        (16384, 3, 32),
    ]))
    suite.add("04_structured", "pow2_pm1", format_games([
        (3, 2, 12),
        (7, 2, 15),
        (9, 2, 15),
        (15, 3, 20),
        (17, 3, 20),
        (63, 4, 25),
        (65, 4, 25),
        (255, 5, 32),
        (257, 5, 32),
        (1023, 8, 45),
        (1025, 8, 45),
    ]))
    suite.add("04_structured", "all_w_fixed_n", format_games([
        (100, w, query_bound(100, w) + 2) for w in range(2, 17)
    ]))
    suite.add("04_structured", "w16_pow2_growth", format_games([
        (1 << p, 16, query_bound(1 << p, 16) + 2) for p in range(1, 11)
    ]))
    suite.add("05_adversarial", "tight_w2", format_games([
        (50, 2, 12),
        (51, 2, 13),
        (89, 2, 14),
        (851, 2, 18),
        (4969, 2, 21),
        (9039, 2, 22),
        (16513, 2, 23),
        (30283, 2, 24),
    ]))
    suite.add("05_adversarial", "tight_high_w", format_games([
        (21, 3, 15),
        (94, 3, 18),
        (26, 4, 18),
        (31, 5, 22),
        (26, 8, 30),
        (46, 9, 34),
        (30, 12, 42),
        (63, 14, 49),
        (22, 15, 52),
        (20, 16, 56),
        (50, 16, 58),
    ]))
    suite.add("05_adversarial", "unwinnable_skip", format_games([
        (131072, 4, 32),
        (32768, 16, 64),
        (1000, 16, 55),
    ]))
    suite.add("05_adversarial", "tight_mid_w", format_games([
        (169, 4, 24),
        (769, 4, 27),
        (1295, 4, 28),
        (1321, 5, 31),
        (6155, 5, 34),
    ]))
    suite.random_cases(make_random_block, seeds=32, per_seed=1)
    small_pairs_a = [(n, w, query_bound(n, w) + 2) for n in range(2, 7) for w in range(2, 6)]
    suite.add("07_exhaustive", "n2_6_w2_5", format_games(small_pairs_a))
    small_pairs_b = [(n, w, query_bound(n, w) + 2) for n in range(2, 6) for w in range(6, 11)]
    suite.add("07_exhaustive", "n2_5_w6_10", format_games(small_pairs_b))
    small_pairs_c = [(n, w, query_bound(n, w) + 2) for n in range(2, 5) for w in range(11, 17)]
    suite.add("07_exhaustive", "n2_4_w11_16", format_games(small_pairs_c))
    max_in_games = [(131072, 4, 100), (32768, 16, 100)]
    for i in range(126):
        n = 1000 + (i * 13) % 1000
        w = 10 + (i % 7)
        max_in_games.append((n, w, 100))
    suite.add("08_max_input", "t128_max_bytes", format_games(max_in_games))
    max_out_games = [(1000 + i * 7, 10 + (i % 7), 100) for i in range(128)]
    suite.add("09_max_output", "t128_summary_lines", format_games(max_out_games))
    suite.add(
        "10_format",
        "spaces_and_blanks",
        "  3 \n\n  2   2   10 \n  \n  5   3   15  \n   100   4   25\n",
        raw=True,
    )
    suite.add(
        "10_format",
        "leading_blanks_padded",
        "\n\n   2  \n  4   2   12   \n\n  8   3   20  \n",
        raw=True,
    )
    suite.add("11_state", "mixed_reset", format_games([
        (2, 2, 5),
        (5000, 6, 40),
        (10, 10, 0),
        (2, 16, 33),
        (100, 3, 20),
        (131072, 2, 30),
        (3, 16, 50),
        (2, 2, 10),
        (51, 2, 12),
    ]))
    suite.add("12_numeric", "product_cap", format_games([
        (131072, 4, 40),
        (104857, 5, 45),
        (87381, 6, 50),
        (74898, 7, 50),
        (65536, 8, 55),
        (58254, 9, 58),
        (52428, 10, 60),
        (32768, 16, 80),
    ]))
    suite.add("12_numeric", "m_extremes", format_games([
        (2, 2, 0),
        (2, 2, 1000),
        (1000, 16, 0),
        (1000, 16, 1000),
        (10000, 4, 1000),
    ]))
    suite.add("13_long_run", "t128_repeated", format_games([
        (1024, 16, 80) for _ in range(128)
    ]))
    suite.add("14_extreme", "combined_max", format_games([
        (131072, 4, 100),
        (104857, 5, 100),
        (65536, 8, 100),
        (43690, 12, 100),
        (32768, 16, 100),
    ] + [(10000 + i * 31, 16, 100) for i in range(10)]))
    suite.add(
        "15_envelope",
        "crlf_tabs_zeros_no_eof_nl",
        "003\r\n002\t02\t010  \r\n0005\t003\t015\r\n00010\t004\t020",
        raw=True,
    )
    suite.skip(
        "16_recursion",
        "Problem uses an iterative interactive protocol and the solver uses zero recursion.",
    )
    suite.add("17_memory", "max_wn_array", format_games([
        (131072, 4, 40),
        (32768, 16, 80),
    ]))
    suite.add("18_precision", "over_64bit_volume", format_games([
        (32768, 16, 80),
        (34952, 15, 75),
        (37449, 14, 70),
        (40329, 13, 68),
    ]))
    suite.skip(
        "19_collision",
        "Problem uses integer candidates 1..n indexed directly in arrays with no hashing.",
    )
    suite.add("20_heuristic_trap", "refinement_and_top3", format_games([
        (51, 2, 12),
        (50, 2, 12),
        (6, 2, 9),
        (9, 2, 10),
        (3, 16, 50),
        (4, 16, 50),
        (20, 16, 56),
        (22, 15, 53),
    ]))
    return suite


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--judge", help="path to compiled solver binary")
    parser.add_argument("--input", help="input case file path")
    parser.add_argument("--expected", help="expected summary file path")
    parser.add_argument("--mode", default="adversarial",
                        choices=["adversarial", "tie_no", "always_yes", "always_no", "random"])
    parser.add_argument("--timeout", type=float, default=60.0)
    args = parser.parse_args()
    if args.judge:
        stats = judge_case(args.judge, args.input, args.expected,
                           timeout_s=args.timeout, mode=args.mode)
        print(f"OK ms={stats['wall_ms']:.1f} out={stats['out_bytes']} "
              f"solved={stats['solved']} skipped={stats['skipped']} "
              f"gap={stats['worst_gap']:+d} score={stats['score']}")
        return
    report = build_suite().write()
    print(f"generated {report['case_count']} cases, "
          f"max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    main()
