#!/usr/bin/env python3
"""Level-2 hard-case suite generator for SPOJ CDC12_B (Basic Routines)."""
import itertools
import string
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


ALPHABET = string.ascii_letters + string.digits + "_-"


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    pos = 0
    t = int(tokens[pos])
    pos += 1
    out = []
    for tc in range(1, t + 1):
        if pos >= len(tokens):
            break
        n = int(tokens[pos])
        e = int(tokens[pos + 1])
        pos += 2
        items = []
        for _ in range(n):
            name = tokens[pos]
            val = int(tokens[pos + 1])
            pos += 2
            items.append((val, name))
        items.sort()
        energy = e
        chosen = []
        for k, (val, name) in enumerate(items, 1):
            energy = energy - val + k
            if energy < 0:
                break
            chosen.append(name)
        chosen.sort()
        out.append(f"Scenario #{tc}: {len(chosen)}\n")
        if chosen:
            out.append(" ".join(chosen) + " \n")
        else:
            out.append("\n")
    return "".join(out)


def brute_oracle_case(n, e, pairs):
    best_k = -1
    best_cost = None
    best_names = None
    for k in range(n, -1, -1):
        found_any = False
        for comb in itertools.combinations(range(n), k):
            ordered = sorted((pairs[i] for i in comb), key=lambda x: (x[1], x[0]))
            energy = e
            ok = True
            for step, (name, val) in enumerate(ordered, 1):
                energy = energy - val + step
                if energy < 0:
                    ok = False
                    break
            if not ok:
                continue
            found_any = True
            cost = sum(val for _, val in ordered)
            names = tuple(sorted(name for name, _ in ordered))
            if best_k < k or (best_k == k and (cost < best_cost or (cost == best_cost and names < best_names))):
                best_k = k
                best_cost = cost
                best_names = names
        if found_any:
            break
    if best_k <= 0:
        return "Scenario #1: 0\n\n"
    return f"Scenario #1: {best_k}\n" + " ".join(best_names) + " \n"


def fmt_case(n, e, pairs):
    lines = [f"{n} {e}"]
    lines.extend(f"{name} {val}" for name, val in pairs)
    return "\n".join(lines)


def fmt_multi(cases):
    lines = [str(len(cases))]
    for n, e, pairs in cases:
        lines.append(fmt_case(n, e, pairs))
    return "\n".join(lines) + "\n"


def make_name_suffix(idx, length):
    chars = []
    x = idx
    base = len(ALPHABET)
    for _ in range(length):
        chars.append(ALPHABET[x % base])
        x //= base
    chars.reverse()
    return "".join(chars)


def verify_small_against_brute(cases):
    for label, (n, e, pairs) in cases:
        text = fmt_multi([(n, e, pairs)])
        got = oracle(text)
        exp = brute_oracle_case(n, e, pairs)
        assert got == exp, f"oracle mismatch on {label}:\ngot={got!r}\nexp={exp!r}"


def main():
    suite = Suite(
        "CDC12_B",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=10_000_000,
        max_output_bytes=10_000_000,
    )

    sample = (
        "2\n"
        "5 80\n"
        "CleanClothes 45\n"
        "MakeFood 40\n"
        "Shower 10\n"
        "EatFood 20\n"
        "WatchTv 5\n"
        "4 80\n"
        "Gaming 20\n"
        "TVShow 30\n"
        "ScoreSomeCoke 20\n"
        "DrinkCoke 10\n"
    )
    suite.sample(sample)
    assert oracle(sample) == (
        "Scenario #1: 4\n"
        "EatFood MakeFood Shower WatchTv \n"
        "Scenario #2: 4\n"
        "DrinkCoke Gaming ScoreSomeCoke TVShow \n"
    )

    small_checks = [
        ("n1_pass_exact", (1, 1, [("a", 2)])),
        ("n1_fail", (1, 1, [("a", 3)])),
        ("n1_v100_pass", (1, 99, [("Z", 100)])),
        ("n1_v100_fail", (1, 98, [("Z", 100)])),
        ("n2_zero_mid", (2, 4, [("b", 5), ("a", 2)])),
        ("n2_tie_name", (2, 4, [("z", 5), ("a", 5)])),
    ]
    verify_small_against_brute(small_checks)

    suite.add("02_tiny", "n1_exact_zero", fmt_multi([(1, 1, [("a", 2)])]))
    suite.add("02_tiny", "n1_impossible", fmt_multi([(1, 1, [("a", 3)])]))
    suite.add("02_tiny", "n1_v1_e1", fmt_multi([(1, 1, [("A", 1)])]))
    suite.add("02_tiny", "n1_v100_exact", fmt_multi([(1, 99, [("Z", 100)])]))
    suite.add("02_tiny", "n1_v100_fail", fmt_multi([(1, 98, [("Z", 100)])]))
    suite.add("02_tiny", "n2_both_pass", fmt_multi([(2, 1, [("b", 2), ("a", 3)])]))
    suite.add("02_tiny", "n2_only_one", fmt_multi([(2, 3, [("beta", 4), ("alpha", 4)])]))

    suite.add("03_boundary", "e1_v1_all", fmt_multi([(10, 1, [(f"act{i}", 1) for i in range(10)])]))
    suite.add("03_boundary", "e1_v2_all", fmt_multi([(10, 1, [(f"act{i}", 2) for i in range(10)])]))
    suite.add("03_boundary", "len1_and_len100", fmt_multi([(4, 500, [("a", 10), ("A" * 100, 20), ("z", 30), ("Z" * 100, 40)])]))
    suite.add("03_boundary", "exact_dip_v100_pass", fmt_multi([(100, 4950, [(f"k{i:03d}", 100) for i in range(100)])]))
    suite.add("03_boundary", "exact_dip_v100_fail", fmt_multi([(100, 4949, [(f"k{i:03d}", 100) for i in range(100)])]))
    suite.add("03_boundary", "exact_dip_v50_pass", fmt_multi([(60, 1225, [(f"m{i:02d}", 50) for i in range(60)])]))
    suite.add("03_boundary", "exact_dip_v50_fail", fmt_multi([(60, 1224, [(f"m{i:02d}", 50) for i in range(60)])]))
    suite.add("03_boundary", "e_max_v100", fmt_multi([(100, 1_000_000, [(f"x{i:03d}", 100) for i in range(100)])]))

    n_struct = 200
    suite.add("04_structured", "sorted_names", fmt_multi([(n_struct, 5000, [(f"s{i:05d}", 50) for i in range(n_struct)])]))
    suite.add("04_structured", "reverse_names", fmt_multi([(n_struct, 5000, [(f"s{n_struct - 1 - i:05d}", 50) for i in range(n_struct)])]))
    suite.add("04_structured", "all_equal_names", fmt_multi([(n_struct, 5000, [("sameName", (i % 100) + 1) for i in range(n_struct)])]))
    suite.add("04_structured", "all_equal_name_and_cost", fmt_multi([(n_struct, 1200, [("dup", 50) for _ in range(n_struct)])]))
    suite.add("04_structured", "alternating_cost", fmt_multi([(n_struct, 1000, [(f"alt{i:04d}", 1 if i % 2 == 0 else 100) for i in range(n_struct)])]))
    suite.add("04_structured", "dup_mixed_cost", fmt_multi([(10, 50, [("x", 80), ("x", 10), ("x", 10), ("y", 10), ("a", 10), ("a", 90), ("b", 5), ("b", 50), ("z", 1), ("a", 10)])]))

    prefix95 = "P" * 95
    suite.add(
        "05_adversarial",
        "prefix95_partial_tie",
        fmt_multi([(1000, 1225, [(prefix95 + make_name_suffix(999 - i, 5), 50) for i in range(1000)])]),
    )
    suite.add(
        "05_adversarial",
        "prefix95_all_selected_unsorted",
        fmt_multi([(1000, 50000, [(prefix95 + make_name_suffix((i * 733) % 1000, 5), 100) for i in range(1000)])]),
    )
    suite.add(
        "05_adversarial",
        "equal_prefix_lengths",
        fmt_multi([(100, 10000, [("a" * (i + 1), (i % 100) + 1) for i in range(100)])]),
    )
    suite.add(
        "05_adversarial",
        "equal_cost_huge_select_half",
        fmt_multi([(5000, 4949, [(f"tie{((i * 1999) % 5000):05d}", 100) for i in range(5000)])]),
    )
    suite.add(
        "05_adversarial",
        "organ_pipe_names",
        fmt_multi([(
            4000,
            1_000_000,
            [(f"w{(i if i < 2000 else 3999 - i):05d}", (i % 100) + 1) for i in range(4000)],
        )]),
    )
    suite.add(
        "05_adversarial",
        "case_sensitivity_order",
        fmt_multi([(
            52,
            1000,
            [(ch, 10) for ch in (string.ascii_lowercase + string.ascii_uppercase)],
        )]),
    )

    def make_random(rng, _per_seed):
        tc = rng.randint(1, 5)
        blocks = []
        for _ in range(tc):
            n = rng.randint(1, 120)
            e = rng.choice([rng.randint(1, 20), rng.randint(1, 500), rng.randint(1, 5000), rng.randint(1, 1_000_000)])
            mode = rng.randint(0, 4)
            pairs = []
            for _ in range(n):
                if mode == 0:
                    ln = rng.randint(1, 12)
                    name = "".join(rng.choice(ALPHABET) for _ in range(ln))
                    val = rng.randint(1, 100)
                elif mode == 1:
                    name = "pre" * 3 + "".join(rng.choice("abAB01") for _ in range(rng.randint(1, 8)))
                    val = rng.randint(45, 55)
                elif mode == 2:
                    name = "".join(rng.choice("abcXYZ") for _ in range(rng.randint(1, 6)))
                    val = rng.choice([1, 2, 10, 50, 99, 100])
                elif mode == 3:
                    name = "".join(rng.choice("a") for _ in range(rng.randint(1, 25)))
                    val = rng.randint(1, 100)
                else:
                    ln = rng.randint(1, 100)
                    name = "".join(rng.choice(ALPHABET) for _ in range(ln))
                    val = rng.randint(1, 100)
                pairs.append((name, val))
            blocks.append((n, e, pairs))
        return fmt_multi(blocks)

    suite.random_cases(make_random, seeds=32, per_seed=1)

    def make_exhaustive():
        items = []
        for e in (1, 2, 3, 4, 5):
            for v1 in (1, 2, 5):
                for v2 in (1, 3, 5):
                    pairs = [("b", v1), ("a", v2), ("c", 4)]
                    verify_small_against_brute([(f"e{e}_{v1}_{v2}", (3, e, pairs))])
                    items.append((f"n3_e{e}_v{v1}_{v2}", fmt_multi([(3, e, pairs)])))
        return items

    suite.exhaustive_cases(make_exhaustive)

    max_n = 100_000
    suite.add(
        "08_max_input",
        "max_n_len100_e1",
        fmt_multi([(max_n, 1, [(("M" * 95) + make_name_suffix(i, 5), 100) for i in range(max_n)])]),
    )
    suite.add(
        "09_max_output",
        "max_n_len100_all_done",
        fmt_multi([(max_n, 1_000_000, [(make_name_suffix((i * 48271) % (64 ** 5), 100), (i % 100) + 1) for i in range(max_n)])]),
    )

    fmt_text = (
        "\n"
        "  2  \n\n"
        "\t3\t10\n"
        "  Beta   5  \n"
        "Alpha\t4\n"
        "\n"
        "Gamma   6\n"
        "   2   1   \n"
        "One 2\n"
        "Two 10\n\n"
    )
    suite.add("10_format", "blank_lines_and_tabs", fmt_text, raw=True, expected=oracle(fmt_text))

    state_cases = []
    for i in range(100):
        if i % 4 == 0:
            state_cases.append((1, 1, [(f"fail{i}", 100)]))
        elif i % 4 == 1:
            state_cases.append((5, 1_000_000, [(f"ok{i}_{j}", (j * 17) % 100 + 1) for j in range(5)]))
        elif i % 4 == 2:
            state_cases.append((20, 100, [(f"mid{i}_{19 - j:02d}", 30) for j in range(20)]))
        else:
            state_cases.append((10, 1, [(f"z{i}_{j}", 1) for j in range(10)]))
    suite.add("11_state", "t100_mixed_states", fmt_multi(state_cases))

    suite.add("12_numeric", "int32_energy_overflow", fmt_multi([(100_000, 1_000_000, [(f"n{i:05d}", 1) for i in range(100_000)])]))
    suite.add("12_numeric", "exact_v99_4851", fmt_multi([(100, 4851, [(f"q{i:02d}", 99) for i in range(100)])]))
    suite.add("12_numeric", "exact_v99_4850", fmt_multi([(100, 4850, [(f"q{i:02d}", 99) for i in range(100)])]))
    suite.add("12_numeric", "bucket_cliff_pass", fmt_multi([(150, 4950, [(f"a{i:03d}", 1) for i in range(50)] + [(f"b{i:03d}", 100) for i in range(100)])]))
    suite.add("12_numeric", "bucket_cliff_fail", fmt_multi([(150, 1224, [(f"a{i:03d}", 1) for i in range(50)] + [(f"b{i:03d}", 100) for i in range(100)])]))

    long_cases = []
    for i in range(100):
        n = 80
        e = 500 + i * 50
        pairs = [(("L" * 10) + make_name_suffix((i * 131 + j * 97) % 100000, 6), ((i + j * 7) % 100) + 1) for j in range(n)]
        long_cases.append((n, e, pairs))
    suite.add("13_long_run", "t100_n80", fmt_multi(long_cases))

    ext_prefix = "X" * 95
    suite.add(
        "14_extreme",
        "max_n_len100_prefix95_all_v100",
        fmt_multi([(max_n, 1_000_000, [(ext_prefix + make_name_suffix((i * 99991) % max_n, 5), 100) for i in range(max_n)])]),
    )

    env_text = (
        "\r\n0002\t 0003   0005\r\n"
        "  Zeta\t004  \r\n"
        "\r\n"
        "Alpha   001\r\n"
        "Mid\t006\r\n"
        "0001\t0001\r\n"
        "Only 0002"
    )
    suite.add("15_envelope", "crlf_leading_zeros_no_eof_nl", env_text, raw=True, expected=oracle(env_text))

    suite.skip(
        "16_recursion",
        "Input is a flat independent list of activity name-cost pairs with no tree, graph, or recursive structure.",
    )

    suite.add(
        "17_memory",
        "namebuf_growth_n25000_len100",
        fmt_multi([(25_000, 1, [("R" * 95 + make_name_suffix(i, 5), 100) for i in range(25_000)])]),
    )

    suite.skip(
        "18_precision",
        "All energies, costs, counts, and tie-breaks use exact integers and byte strings with no floating-point math.",
    )

    coll_pairs = []
    for base_len in (8, 16, 24, 32, 64, 96):
        bp = "C" * base_len
        for k in range(20):
            coll_pairs.append((bp + make_name_suffix(19 - k, 100 - base_len), 50))
    suite.add("19_collision", "word_aligned_prefixes", fmt_multi([(len(coll_pairs), 1225, coll_pairs)]))

    suite.add(
        "20_heuristic_trap",
        "needs_recovery_before_check",
        fmt_multi([(3, 10, [("a", 11), ("b", 2), ("c", 12)])]),
    )
    suite.add(
        "20_heuristic_trap",
        "cost_beats_lex_name",
        fmt_multi([(2, 5, [("AAA", 10), ("ZZZ", 5)])]),
    )
    suite.add(
        "20_heuristic_trap",
        "resort_after_cost_pick",
        fmt_multi([(4, 20, [("z", 1), ("a", 5), ("m", 2), ("b", 100)])]),
    )
    suite.add(
        "20_heuristic_trap",
        "partial_threshold_lex_tie",
        fmt_multi([(6, 15, [("c", 20), ("a", 20), ("d", 20), ("b", 20), ("m", 1), ("z", 1)])]),
    )
    suite.add(
        "20_heuristic_trap",
        "zero_energy_survives_v1",
        fmt_multi([(5, 1, [("e", 2), ("d", 1), ("c", 1), ("b", 1), ("a", 1)])]),
    )
    suite.add(
        "03_boundary",
        "defensive_v0_and_threshold",
        fmt_multi([
            (4, 1, [("z0", 0), ("a0", 0), ("mid", 10), ("big", 20)]),
            (3, 1, [("only0", 0), ("p", 1), ("q", 2)]),
        ]),
    )
    suite.add(
        "03_boundary",
        "defensive_v_over_100",
        fmt_multi([
            (5, 500, [("d", 200), ("b", 200), ("c", 200), ("a", 200), ("low", 10)]),
            (3, 100, [("x", 150), ("y", 101), ("z", 100)]),
        ]),
    )
    suite.add(
        "03_boundary",
        "defensive_e0_and_n0",
        fmt_multi([
            (0, 10, []),
            (3, 0, [("b", 1), ("a", 1), ("c", 2)]),
            (2, 0, [("p", 2), ("q", 3)]),
        ]),
    )
    suite.add(
        "03_boundary",
        "defensive_len_over_100",
        fmt_multi([
            (4, 1000, [("A" * 160 + "z", 50), ("A" * 160 + "a", 50), ("A" * 160, 50), ("B" * 200, 10)]),
        ]),
    )

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"in={report['total_input_bytes']}B out={report['total_output_bytes']}B "
        f"max_in={report['max_input_bytes']}B max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
