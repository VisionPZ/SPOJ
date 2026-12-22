#!/usr/bin/env python3
from itertools import pairwise
from operator import lt
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "GUESSN1"
MAX_T = 128
MAX_N = 131072
PELC_EXCEPTIONS = (3, 5, 9, 51, 93, 315, 585, 3855, 7281, 13797, 95325)
ENV_STYLES = ("crlf", "spaces", "tabs", "blank", "split", "zeros", "lower", "nofinal")


def pelc_solvable(budget, zero_count, one_count):
    if zero_count + one_count <= 1:
        return True
    if budget <= 0:
        return False
    capacity = 1 << budget
    if zero_count == 0:
        return one_count <= capacity
    if zero_count * (budget + 1) + one_count > capacity:
        return False
    if zero_count & 1:
        half_zero = zero_count >> 1
        if (half_zero + 1) * budget + half_zero > (capacity >> 1):
            return False
    return True


def optimal_queries(zero_count, one_count=0):
    if zero_count + one_count <= 1:
        return 0
    budget = 1
    while not pelc_solvable(budget, zero_count, one_count):
        budget += 1
    return budget


assert optimal_queries(2) == 3
assert optimal_queries(3) == 5
assert optimal_queries(5) == 6
assert optimal_queries(9) == 7
assert optimal_queries(16) == 7
assert optimal_queries(131072) == 22


def parse_scenario(text):
    tokens = text.split()
    game_count = int(tokens[0])
    pos = 1
    games = []
    for _ in range(game_count):
        n = int(tokens[pos])
        m = int(tokens[pos + 1])
        mode = tokens[pos + 2]
        pos += 3
        style = "plain"
        if mode == "env":
            style = tokens[pos]
            mode = tokens[pos + 1]
            pos += 2
        if mode in ("adv", "trap"):
            games.append((n, m, mode, style, ()))
        elif mode in ("honest", "rand"):
            arg = int(tokens[pos])
            pos += 1
            games.append((n, m, mode, style, (arg,)))
        elif mode == "lie":
            secret = int(tokens[pos])
            lie_query = int(tokens[pos + 1])
            pos += 2
            games.append((n, m, mode, style, (secret, lie_query)))
        else:
            raise ValueError(f"unknown mode {mode}")
    if pos != len(tokens):
        raise ValueError("trailing scenario tokens")
    return games


def verify_sample_transcript():
    samples = [
        (2, 10, [([1], "YES"), ([2], "YES"), ([1], "NO")], 2),
        (2, 10, [([1], "YES"), ([2], "NO")], 1),
        (5, 25, [([1, 3, 5], "YES"), ([2, 4], "YES"), ([1, 2, 3], "YES"), ([1, 2], "NO")], 3),
    ]
    for n, m, steps, answer in samples:
        assert len(steps) <= m
        active0 = set(range(1, n + 1))
        active1 = set()
        for query, reply in steps:
            assert 1 <= len(query) < n
            assert all(map(lt, query, query[1:]))
            qset = set(query)
            y0 = active0 & qset
            y1_from_0 = active0 - y0
            y1_from_1 = active1 & qset
            if reply == "YES":
                active0 = y0
                active1 = y1_from_0 | y1_from_1
            else:
                active1 = y0 | (active1 - y1_from_1)
                active0 = y1_from_0
        assert active0 | active1 == {answer}


verify_sample_transcript()


def oracle(text):
    games = parse_scenario(text)
    lines = []
    for idx, (n, m, mode, _style, _args) in enumerate(games, 1):
        opt = optimal_queries(n)
        assert 2 <= n <= MAX_N
        assert m >= opt
        lines.append(f"OK {idx} {n} {m} {opt} {mode}")
    lines.append(f"TOTAL {len(games)}")
    return "\n".join(lines) + "\n"


def format_line(body, style, is_last=False):
    text = body
    if style == "spaces":
        text = f"  {text}  "
    elif style == "tabs":
        text = "\t" + text.replace(" ", "\t") + "\t"
    elif style == "lower":
        text = text.lower()
    if style == "crlf":
        return text + "\r\n"
    if style == "blank":
        return "\n" + text + "\n\n"
    if style == "nofinal" and is_last:
        return text
    return text + "\n"


def format_number(val, style):
    if style == "zeros":
        return f"000{val}"
    return str(val)


def send_text(pipe, data):
    pipe.write(data.encode("ascii"))
    pipe.flush()


def judge_case(binary, scenario_path, timeout_sec=21):
    games = parse_scenario(Path(scenario_path).read_text(encoding="utf-8"))
    proc = subprocess.Popen(
        [binary],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        bufsize=1 << 20,
    )
    out_lines = []
    total_score = 0
    max_used = 0
    try:
        first_style = games[0][3] if games else "plain"
        send_text(proc.stdin, format_line(format_number(len(games), first_style), first_style))
        for idx, (n, m, mode, style, args) in enumerate(games, 1):
            start_line = proc.stdout.readline()
            if start_line.strip() != b"START_GAME":
                raise AssertionError(f"game {idx}: expected START_GAME, got {start_line!r}")
            n_txt = format_number(n, style)
            m_txt = format_number(m, style)
            if style == "split":
                send_text(proc.stdin, f"{n_txt}\n{m_txt}\n")
            else:
                send_text(proc.stdin, format_line(f"{n_txt} {m_txt}", style))
            active0 = set(range(1, n + 1))
            active1 = set()
            all_active = set(range(1, n + 1))
            queries = 0
            rng = random.Random(args[0]) if mode == "rand" else None
            lie_used = False
            while True:
                raw = proc.stdout.readline()
                if not raw:
                    raise AssertionError(f"game {idx}: unexpected EOF")
                parts = raw.split()
                if not parts:
                    raise AssertionError(f"game {idx}: empty line")
                cmd = parts[0]
                if cmd == b"ANSWER":
                    if len(parts) != 2:
                        raise AssertionError(f"game {idx}: malformed ANSWER")
                    answer = int(parts[1])
                    if not (1 <= answer <= n):
                        raise AssertionError(f"game {idx}: answer {answer} out of range")
                    surviving = active0 | active1
                    if len(surviving) != 1:
                        raise AssertionError(f"game {idx}: guessed with {len(surviving)} candidates left")
                    if answer not in surviving:
                        raise AssertionError(f"game {idx}: wrong answer {answer}")
                    if mode in ("honest", "lie") and answer != args[0]:
                        raise AssertionError(f"game {idx}: expected secret {args[0]}, got {answer}")
                    break
                if cmd != b"QUERY":
                    raise AssertionError(f"game {idx}: unknown command {cmd!r}")
                if len(parts) < 3:
                    raise AssertionError(f"game {idx}: short QUERY")
                k = int(parts[1])
                if not (1 <= k < n) or len(parts) != k + 2:
                    raise AssertionError(f"game {idx}: invalid query size {k} for n={n}")
                nums = list(map(int, parts[2:]))
                if nums[0] < 1 or nums[-1] > n:
                    raise AssertionError(f"game {idx}: query value out of range")
                if not all(map(lt, nums, nums[1:])):
                    raise AssertionError(f"game {idx}: query not strictly increasing")
                qset = set(nums)
                if not (qset <= all_active):
                    raise AssertionError(f"game {idx}: queried eliminated element")
                y0 = active0 & qset
                y1_from_0 = active0 - y0
                y1_from_1 = active1 & qset
                ay = len(y0)
                by = len(y1_from_0) + len(y1_from_1)
                an = len(y1_from_0)
                bn = ay + len(active1) - len(y1_from_1)
                if mode in ("adv", "trap"):
                    qy = optimal_queries(ay, by)
                    qn = optimal_queries(an, bn)
                    score_y = (qy, ay * (qy + 1) + by, ay + by)
                    score_n = (qn, an * (qn + 1) + bn, an + bn)
                    reply = "YES" if score_y >= score_n else "NO"
                elif mode == "honest":
                    reply = "YES" if args[0] in qset else "NO"
                elif mode == "lie":
                    truth = args[0] in qset
                    if queries + 1 == args[1]:
                        reply = "NO" if truth else "YES"
                    else:
                        reply = "YES" if truth else "NO"
                else:
                    if not lie_used and active1 == set() and rng.random() < 0.35:
                        can_y = (ay + by) >= 1
                        can_n = (an + bn) >= 1
                        if can_y and can_n:
                            reply = rng.choice(("YES", "NO"))
                            lie_used = True
                        else:
                            reply = "YES" if can_y else "NO"
                    else:
                        reply = "YES" if (ay + by) >= (an + bn) else "NO"
                if reply == "YES":
                    active0 = y0
                    active1 = y1_from_0 | y1_from_1
                else:
                    active1 = y0 | (active1 - y1_from_1)
                    active0 = y1_from_0
                all_active = active0 | active1
                queries += 1
                if queries > m:
                    raise AssertionError(f"game {idx}: used {queries} > limit {m} (n={n})")
                is_last_reply = (idx == len(games) and len(all_active) == 1)
                send_text(proc.stdin, format_line(reply, style, is_last=is_last_reply))
                if is_last_reply and style == "nofinal":
                    proc.stdin.close()
            opt = optimal_queries(n)
            if mode in ("adv", "trap") and queries != opt:
                raise AssertionError(f"game {idx}: n={n} used {queries} != optimal {opt}")
            total_score += queries * queries
            if queries > max_used:
                max_used = queries
            out_lines.append(f"OK {idx} {n} {m} {opt} {mode}")
        if not proc.stdin.closed:
            proc.stdin.close()
        rc = proc.wait(timeout=timeout_sec)
        if rc != 0:
            err = proc.stderr.read().decode("utf-8", errors="replace")
            raise AssertionError(f"process exited with {rc}: {err}")
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
    out_lines.append(f"TOTAL {len(games)}")
    sys.stdout.write("\n".join(out_lines) + "\n")
    sys.stderr.write(f"score={total_score} max_q={max_used}\n")


def scenario(lines):
    return f"{len(lines)}\n" + "\n".join(lines) + "\n"


def adv_line(n, extra=0):
    return f"{n} {optimal_queries(n) + extra} adv"


def build_suite():
    max_input_lines = [adv_line(MAX_N) for _ in range(MAX_T)]
    max_input_text = scenario(max_input_lines)
    max_output_text = oracle(max_input_text)
    suite = Suite(
        CODE,
        oracle,
        ROOT,
        level=2,
        max_input_bytes=len(max_input_text.encode("utf-8")),
        max_output_bytes=len(max_output_text.encode("utf-8")),
    )

    suite.sample(scenario([
        "2 10 lie 2 1",
        "2 10 honest 1",
        "5 25 lie 3 2",
    ]))

    suite.add("02_tiny", "n2_all", scenario([
        "2 3 honest 1",
        "2 3 honest 2",
        "2 3 lie 1 1",
        "2 3 lie 2 1",
        "2 3 lie 1 2",
        "2 3 lie 2 2",
        "2 3 adv",
    ]))
    suite.add("02_tiny", "n3_all", scenario([
        "3 5 honest 1",
        "3 5 honest 2",
        "3 5 honest 3",
        "3 5 lie 1 1",
        "3 5 lie 2 2",
        "3 5 lie 3 4",
        "3 5 adv",
    ]))

    boundary_values = [2, 3, 4, 5, 7, 8, 9, 15, 16, 17, 31, 32, 33, 63, 64, 65,
                       127, 128, 129, 255, 256, 257, 512, 1024, 2048, 4096,
                       8192, 16384, 32768, 65536, 131071, 131072]
    suite.add("03_boundary", "powers_and_neighbors", scenario([adv_line(n) for n in boundary_values]))
    suite.add("03_boundary", "volume_tight_edges", scenario([
        adv_line(n) for n in (2, 4, 6, 8, 10, 16, 26, 27, 50, 52, 92, 94, 314, 316, 584, 586,
                              3854, 3856, 7280, 7282, 13796, 13798, 95324, 95326)
    ]))

    suite.add("04_structured", "all_honest_seq", scenario([
        f"{n} {optimal_queries(n)} honest {n if n % 2 else 1}"
        for n in (2, 4, 8, 16, 32, 64, 128, 256, 512, 1024)
    ]))
    suite.add("04_structured", "all_lie_first", scenario([
        f"{n} {optimal_queries(n)} lie {n} 1"
        for n in (2, 3, 5, 9, 17, 33, 65, 129, 257, 513, 1025)
    ]))
    suite.add("04_structured", "all_lie_late", scenario([
        f"{n} {optimal_queries(n)} lie {(n // 2) + 1} {max(1, optimal_queries(n) - 1)}"
        for n in (2, 3, 5, 9, 17, 33, 65, 129, 257, 513, 1025)
    ]))
    suite.add("04_structured", "alternating_sizes", scenario([
        adv_line(2 if i % 2 == 0 else 1024) for i in range(20)
    ]))
    suite.add("04_structured", "descending_powers", scenario([
        adv_line(1 << k) for k in range(15, 0, -1)
    ]))

    suite.add("05_adversarial", "pelc_exceptions_tight", scenario([
        adv_line(n) for n in PELC_EXCEPTIONS
    ]))
    suite.add("05_adversarial", "powers_of_two_tight", scenario([
        adv_line(1 << k) for k in range(1, 18)
    ]))
    suite.add("05_adversarial", "mixed_large_adv", scenario([
        adv_line(n) for n in (131072, 131071, 100000, 95325, 65536, 65535, 32768, 13797)
    ]))

    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        lines = []
        for idx in range(8):
            bucket = rng.random()
            if bucket < 0.25:
                n = rng.randint(2, 30)
            elif bucket < 0.55:
                n = rng.randint(31, 400)
            elif bucket < 0.85:
                n = rng.randint(401, 4000)
            else:
                n = rng.randint(4001, 32768)
            opt = optimal_queries(n)
            m = opt + rng.randint(0, 5)
            kind = rng.choice(("adv", "honest", "lie", "rand"))
            if kind == "adv":
                lines.append(f"{n} {m} adv")
            elif kind == "honest":
                lines.append(f"{n} {m} honest {rng.randint(1, n)}")
            elif kind == "lie":
                lines.append(f"{n} {m} lie {rng.randint(1, n)} {rng.randint(1, opt)}")
            else:
                lines.append(f"{n} {m} rand {seed * 100 + idx}")
        suite.add("06_random", f"s{seed:02d}", scenario(lines), seed=seed)

    ex_lines = []
    for n in range(2, 7):
        opt = optimal_queries(n)
        for secret in range(1, n + 1):
            ex_lines.append(f"{n} {opt} honest {secret}")
            ex_lines.append(f"{n} {opt} lie {secret} 1")
            ex_lines.append(f"{n} {opt} lie {secret} {opt}")
    suite.add("07_exhaustive", "n2_to_n6_all", scenario(ex_lines))

    suite.add("08_max_input", "t128_n131072_adv", max_input_text)

    max_out_lines = [
        f"{MAX_N} {optimal_queries(MAX_N)} {'honest 1' if i % 2 == 0 else 'lie 131072 1'}"
        for i in range(MAX_T)
    ]
    suite.add("09_max_output", "t128_n131072_mixed", scenario(max_out_lines))

    for style in ("spaces", "tabs", "blank", "split", "lower"):
        suite.add("10_format", f"style_{style}", scenario([
            f"2 3 env {style} adv",
            f"5 6 env {style} honest 3",
            f"16 7 env {style} lie 9 2",
        ]))

    suite.add("11_state", "alternating_max_min", scenario([
        adv_line(MAX_N) if i % 2 == 0 else f"2 3 honest {1 + (i // 2) % 2}"
        for i in range(32)
    ]))
    suite.add("11_state", "repeated_identical_n", scenario([
        f"64 10 {'adv' if i % 3 == 0 else ('honest 1' if i % 3 == 1 else 'lie 64 3')}"
        for i in range(30)
    ]))

    suite.add("12_numeric", "max_endpoints", scenario([
        f"{MAX_N} 22 honest 1",
        f"{MAX_N} 22 honest {MAX_N}",
        f"{MAX_N} 22 lie 1 1",
        f"{MAX_N} 22 lie {MAX_N} 22",
        f"{MAX_N - 1} 22 honest {MAX_N - 1}",
        f"{MAX_N - 1} 22 adv",
    ]))

    suite.add("13_long_run", "t128_high_n_adv", scenario([
        adv_line(65536 + (i % 8) * 1024) for i in range(MAX_T)
    ]))

    extreme_lines = []
    for i in range(MAX_T):
        if i < len(PELC_EXCEPTIONS):
            n = PELC_EXCEPTIONS[i]
        elif i % 3 == 0:
            n = MAX_N
        elif i % 3 == 1:
            n = MAX_N - 1
        else:
            n = 95325
        mode = "adv" if i % 4 == 0 else ("lie" if i % 4 == 1 else ("honest" if i % 4 == 2 else "rand"))
        opt = optimal_queries(n)
        if mode == "adv":
            extreme_lines.append(f"{n} {opt} adv")
        elif mode == "lie":
            extreme_lines.append(f"{n} {opt} lie {(i % n) + 1} {(i % opt) + 1}")
        elif mode == "honest":
            extreme_lines.append(f"{n} {opt} honest {n - (i % n)}")
        else:
            extreme_lines.append(f"{n} {opt} rand {9000 + i}")
    suite.add("14_extreme", "combined_maxima", scenario(extreme_lines))

    for style in ("crlf", "zeros", "tabs", "spaces", "nofinal"):
        suite.add("15_envelope", f"env_{style}", scenario([
            f"3 5 env {style} adv",
            f"9 7 env {style} lie 5 1",
            f"17 8 env {style} honest 17",
        ]))

    suite.add("17_memory", "growing_to_max", scenario([
        adv_line(n) for n in (2, 16, 256, 4096, 32768, 65536, 131071, 131072, 131072)
    ]))

    suite.add("20_heuristic_trap", "pelc_odd_exceptions", scenario([
        f"{n} {optimal_queries(n)} trap" for n in PELC_EXCEPTIONS
    ]))

    suite.skip("16_recursion", "The solver uses iterative loops and flat arrays with no recursion or tree traversal.")
    suite.skip("18_precision", "All counts, candidate indices, and query budgets are exact 64-bit integers with no floating point.")
    suite.skip("19_collision", "Candidates live in sorted flat integer arrays with no hash map or hash set anywhere.")

    report = suite.write()
    print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes, {report['random_seed_count']} seeds")


if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "--judge":
        judge_case(sys.argv[2], sys.argv[3])
    else:
        build_suite()
