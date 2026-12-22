#!/usr/bin/env python3
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

TOKEN_PATTERN = re.compile(r"([RU])\s*(\d+)|(\d+)")
SAMPLE_INPUT = "3\nR1U0\nU2R1\nR2R0\n4\nR1U0\nR0U1\nR0R1\nU0U1\n0\n"
SAMPLE_OUTPUT = "Y\nN\n"
MAX_INPUT_TARGET = 1_000_000
MAX_OUTPUT_TARGET = 20_000


def parse_cases(text):
    tokens = TOKEN_PATTERN.findall(text)
    cases = []
    pos = 0
    total = len(tokens)
    while pos < total:
        _, _, num_str = tokens[pos]
        if not num_str:
            raise ValueError(f"Expected integer citizen count at token {pos}: {tokens[pos]}")
        citizen_count = int(num_str)
        pos += 1
        if citizen_count == 0:
            break
        clauses = []
        highest = citizen_count - 1
        for _ in range(citizen_count):
            kind1, id1_str, _ = tokens[pos]
            kind2, id2_str, _ = tokens[pos + 1]
            pos += 2
            id1 = int(id1_str)
            id2 = int(id2_str)
            if id1 > highest:
                highest = id1
            if id2 > highest:
                highest = id2
            lit1 = (id1 << 1) | (1 if kind1 == "U" else 0)
            lit2 = (id2 << 1) | (1 if kind2 == "U" else 0)
            clauses.append((lit1, lit2))
        cases.append((highest + 1, clauses))
    return cases


def even_itai_shamir(num_vars, clauses):
    adj = [[] for _ in range(num_vars * 2)]
    for first_lit, second_lit in clauses:
        adj[first_lit ^ 1].append(second_lit)
        adj[second_lit ^ 1].append(first_lit)
    assigned = [-1] * (num_vars * 2)

    def try_assign(start_lit):
        trail = [start_lit]
        assigned[start_lit] = 1
        assigned[start_lit ^ 1] = 0
        idx = 0
        while idx < len(trail):
            curr = trail[idx]
            idx += 1
            for nxt in adj[curr]:
                val = assigned[nxt]
                if val == 0:
                    for lit in trail:
                        assigned[lit] = -1
                        assigned[lit ^ 1] = -1
                    return False
                if val == -1:
                    assigned[nxt] = 1
                    assigned[nxt ^ 1] = 0
                    trail.append(nxt)
        return True

    for var_id in range(num_vars):
        pos_lit = var_id << 1
        if assigned[pos_lit] != -1:
            continue
        if not try_assign(pos_lit):
            if not try_assign(pos_lit ^ 1):
                return False
    return True


def brute_force_sat(num_vars, clauses):
    for mask in range(1 << num_vars):
        ok = True
        for first_lit, second_lit in clauses:
            v1 = (mask >> (first_lit >> 1)) & 1
            if first_lit & 1:
                v1 ^= 1
            v2 = (mask >> (second_lit >> 1)) & 1
            if second_lit & 1:
                v2 ^= 1
            if v1 == 0 and v2 == 0:
                ok = False
                break
        if ok:
            return True
    return False


def oracle(text):
    cases = parse_cases(text)
    return "".join(("Y\n" if even_itai_shamir(n, clauses) else "N\n") for n, clauses in cases)


def fmt_lit(lit):
    return ("U" if (lit & 1) else "R") + str(lit >> 1)


def no_self_reliable(clauses):
    n = len(clauses)
    for i in range(n):
        a, b = clauses[i]
        if (a & 1) == 0 and (a >> 1) == i:
            return False
        if (b & 1) == 0 and (b >> 1) == i:
            return False
    return True


def arrange_legal_order(clauses):
    n = len(clauses)
    if no_self_reliable(clauses):
        return clauses
    result = [None] * n
    bad = []
    for clause in clauses:
        a, b = clause
        f1 = (a >> 1) if (a & 1) == 0 else -1
        f2 = (b >> 1) if (b & 1) == 0 else -1
        placed = False
        for slot in range(n):
            if result[slot] is None and slot != f1 and slot != f2:
                result[slot] = clause
                placed = True
                break
        if not placed:
            bad.append((clause, f1, f2))
    for clause, f1, f2 in bad:
        swapped = False
        for slot in range(n):
            if result[slot] is None:
                for other in range(n):
                    if other == slot or other == f1 or other == f2 or result[other] is None:
                        continue
                    oa, ob = result[other]
                    of1 = (oa >> 1) if (oa & 1) == 0 else -1
                    of2 = (ob >> 1) if (ob & 1) == 0 else -1
                    if slot != of1 and slot != of2:
                        result[slot] = result[other]
                        result[other] = clause
                        swapped = True
                        break
            if swapped:
                break
        if not swapped:
            raise ValueError(f"Could not place clause {clause} without self-R")
    return result


def fmt_case(n, clauses, spaced=True, sep="\n", end="\n", pair_sep=None):
    legal = arrange_legal_order(clauses)
    joiner = pair_sep if pair_sep is not None else (" " if spaced else "")
    lines = [str(n)]
    for a, b in legal:
        lines.append(f"{fmt_lit(a)}{joiner}{fmt_lit(b)}")
    return sep.join(lines) + end


def make_stream(case_texts, terminator="0\n", sep=""):
    return sep.join(case_texts) + terminator


def self_check():
    assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
    assert not even_itai_shamir(3, [(0, 0), (1, 1), (2, 2)])
    assert even_itai_shamir(3, [(1, 3), (3, 5), (5, 1)])
    assert not even_itai_shamir(4, [(0, 2), (1, 3), (2, 1), (3, 0)])
    rng = random.Random(1337)
    for _ in range(250):
        n = rng.randint(3, 6)
        clauses = []
        for citizen in range(n):
            pair = []
            for _ in range(2):
                cand = rng.randrange(n)
                is_u = (cand == citizen) or (rng.random() < 0.5)
                pair.append((cand << 1) | (1 if is_u else 0))
            clauses.append((pair[0], pair[1]))
        assert even_itai_shamir(n, clauses) == brute_force_sat(n, clauses)


def random_clause(rng, citizen, n, unreliab_prob=0.5):
    def pick():
        cand = rng.randrange(n)
        is_u = (cand == citizen) or (rng.random() < unreliab_prob)
        return (cand << 1) | (1 if is_u else 0)
    return (pick(), pick())


def build_sat_case(rng, n, spaced=True):
    truth = [rng.randint(0, 1) for _ in range(n)]
    clauses = []
    for citizen in range(n):
        cands = []
        first_sat = rng.randrange(n)
        if first_sat == citizen and truth[first_sat] == 1:
            first_sat = (first_sat + 1) % n
        lit_sat = (first_sat << 1) | (0 if truth[first_sat] else 1)
        other = rng.randrange(n)
        is_u = (other == citizen) or (rng.random() < 0.5)
        lit_other = (other << 1) | (1 if is_u else 0)
        if rng.random() < 0.5:
            cands = (lit_sat, lit_other)
        else:
            cands = (lit_other, lit_sat)
        clauses.append(cands)
    return fmt_case(n, clauses, spaced=spaced)


def build_chain_sat(n, reverse=False, spaced=True):
    clauses = []
    for i in range(n - 1):
        a = i << 1
        b = (i + 1) << 1
        if reverse:
            clauses.append(((b ^ 1), a))
        else:
            clauses.append(((a ^ 1), b))
    end_lit = ((n - 1) << 1) if not reverse else 0
    clauses.append((end_lit, end_lit))
    return fmt_case(n, clauses, spaced=spaced)


def build_strict_chain_unsat(n, spaced=True):
    clauses = [(0, 0)]
    for i in range(n - 2):
        clauses.append((((i << 1) ^ 1), ((i + 1) << 1)))
    last = n - 2
    clauses.append((((last << 1) ^ 1), ((last << 1) ^ 1)))
    return fmt_case(n, clauses, spaced=spaced)


def build_equiv_cycle(n, flip_last=False, spaced=True):
    clauses = []
    half = n // 2
    for i in range(half):
        u = i
        v = (i + 1) % half
        if flip_last and i == half - 1:
            clauses.append(((u << 1), (v << 1)))
            clauses.append(((u << 1) ^ 1, (v << 1) ^ 1))
        else:
            clauses.append(((u << 1) ^ 1, (v << 1)))
            clauses.append(((u << 1), (v << 1) ^ 1))
    while len(clauses) < n:
        c = len(clauses) % half
        clauses.append(((c << 1) ^ 1, ((c + 1) % half) << 1))
    return fmt_case(n, clauses[:n], spaced=spaced)


def build_nested_scc_trap(n, make_unsat=False):
    half = (n - 2) // 2
    clauses = []
    for i in range(half - 1):
        clauses.append((((i << 1) ^ 1), ((i + 1) << 1)))
    clauses.append(((((half - 1) << 1) ^ 1), 0))
    for i in range(half, 2 * half - 1):
        clauses.append((((i << 1) ^ 1), ((i + 1) << 1)))
    clauses.append(((((2 * half - 1) << 1) ^ 1), (half << 1)))
    clauses.append((0, (half << 1) ^ 1))
    if make_unsat:
        clauses.append((1, (half << 1) ^ 1))
    else:
        clauses.append((((half << 1) ^ 1), 2))
    while len(clauses) < n:
        clauses.append((1, 2))
    return fmt_case(n, clauses[:n], spaced=True)


def build_greedy_trap_sat(n):
    clauses = []
    for i in range(n - 2):
        clauses.append((i << 1, (i + 1) << 1))
    clauses.append((((n - 2) << 1) ^ 1, ((n - 1) << 1) ^ 1))
    clauses.append((((n - 2) << 1) ^ 1, ((n - 2) << 1) ^ 1))
    return fmt_case(n, clauses, spaced=True)


def build_first_lit_trap(n):
    clauses = []
    for i in range(n - 1):
        clauses.append(((i << 1), ((i + 1) << 1) ^ 1))
    clauses.append(((0 << 1) ^ 1, ((n - 1) << 1) ^ 1))
    return fmt_case(n, clauses, spaced=True)


def make_random_stream(rng, per_seed):
    blocks = []
    for idx in range(per_seed):
        if idx % 3 == 0:
            n = rng.randint(3, 8)
        elif idx % 3 == 1:
            n = rng.randint(9, 25)
        else:
            n = rng.randint(26, 50)
        spaced = (idx % 2 == 0)
        if idx % 4 == 0:
            blocks.append(build_sat_case(rng, n, spaced=spaced))
        else:
            prob = rng.uniform(0.25, 0.75)
            clauses = [random_clause(rng, c, n, prob) for c in range(n)]
            blocks.append(fmt_case(n, clauses, spaced=spaced))
    return make_stream(blocks)


def make_exhaustive():
    cases = []
    for a_kind in (0, 1):
        for b_kind in (0, 1):
            for c_kind in (0, 1):
                clauses = [
                    ((1 << 1) | a_kind, (2 << 1) | a_kind),
                    ((0 << 1) | b_kind, (2 << 1) | b_kind),
                    ((0 << 1) | c_kind, (1 << 1) | c_kind),
                ]
                cases.append((f"tri_{a_kind}{b_kind}{c_kind}", make_stream([fmt_case(3, clauses)])))
    patterns = [
        ("u_mixed_pair", [(1, 3), (3, 3), (5, 5)]),
        ("r_zero_clash", [(0, 0), (1, 1), (3, 5)]),
        ("pair_equiv_sat", [(1, 2), (0, 3), (0, 2)]),
        ("pair_equiv_unsat", [(0, 2), (1, 3), (0, 0)]),
        ("two_u_one_r", [(1, 3), (1, 5), (0, 2)]),
        ("compact_pair_unsat", [(1, 2), (0, 3), (0, 2), (1, 3)]),
    ]
    for label, clauses in patterns:
        n = 4 if len(clauses) == 4 else 3
        cases.append((label, make_stream([fmt_case(n, clauses, spaced=(label != "compact_pair_unsat"))])))
    return cases


def main():
    self_check()
    suite = Suite(
        "KING",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "min_all_unreliable", make_stream([fmt_case(3, [(1, 3), (3, 5), (5, 1)])]))
    suite.add("02_tiny", "min_unsat_pair", make_stream([fmt_case(3, [(2, 2), (3, 3), (5, 5)])]))
    suite.add("02_tiny", "min_self_u_sat", make_stream([fmt_case(3, [(1, 1), (3, 3), (5, 5)])]))
    suite.add("02_tiny", "min_dup_clause", make_stream([fmt_case(3, [(2, 5), (0, 5), (0, 5)])]))
    suite.add("02_tiny", "min_no_space", make_stream([fmt_case(3, [(2, 1), (5, 2), (4, 0)], spaced=False)]))

    suite.add("03_boundary", "max_n_all_u", make_stream([fmt_case(1000, [(((i + 1) % 1000) << 1 | 1, (i << 1) | 1) for i in range(1000)])]))
    suite.add("03_boundary", "max_n_all_r_sat", make_stream([fmt_case(1000, [(((i + 1) % 1000) << 1, ((i + 2) % 1000) << 1) for i in range(1000)])]))
    suite.add("03_boundary", "max_n_999_unsat", make_stream([fmt_case(1000, [(1998, 1998), (1999, 1999)] + [((i << 1) | 1, ((i + 1) % 1000) << 1) for i in range(998)])]))
    suite.add("03_boundary", "min_and_max_id_mix", make_stream([fmt_case(1000, [(0, 1998), (1, 1999)] + [((i << 1) | 1, 1998) for i in range(2, 1000)])]))

    suite.add("04_structured", "chain_1000_sat", make_stream([build_chain_sat(1000, reverse=False)]))
    suite.add("04_structured", "chain_1000_rev_sat", make_stream([build_chain_sat(1000, reverse=True)]))
    suite.add("04_structured", "chain_1000_unsat", make_stream([build_strict_chain_unsat(1000)]))
    suite.add("04_structured", "equiv_cycle_sat", make_stream([build_equiv_cycle(1000, flip_last=False)]))
    suite.add("04_structured", "equiv_cycle_unsat", make_stream([build_equiv_cycle(1000, flip_last=True)]))
    suite.add("04_structured", "all_same_pair", make_stream([fmt_case(1000, [(2, 3)] + [(0, 1) for _ in range(999)])]))
    suite.add("04_structured", "all_neg_same_pair", make_stream([fmt_case(1000, [(1, 1) if i % 2 == 0 else (3, 3) for i in range(1000)])]))

    suite.add("05_adversarial", "nested_scc_sat", make_stream([build_nested_scc_trap(1000, make_unsat=False)]))
    suite.add("05_adversarial", "nested_scc_unsat", make_stream([build_nested_scc_trap(1000, make_unsat=True)]))
    suite.add("05_adversarial", "tarjan_cross_edge", make_stream([
        fmt_case(8, [
            (1, 2), (3, 4), (5, 0),
            (7, 8), (9, 10), (11, 6),
            (1, 6), (13, 14),
        ])
    ]))
    suite.add("05_adversarial", "big_cross_edge_sat", make_stream([build_equiv_cycle(998, flip_last=False)]))
    suite.add("05_adversarial", "big_odd_unsat", make_stream([build_equiv_cycle(998, flip_last=True)]))
    rng_adv = random.Random(9001)
    suite.add("05_adversarial", "phase_transition_mix", make_stream([
        fmt_case(1000, [random_clause(rng_adv, c, 1000, 0.5) for c in range(1000)], spaced=(k % 2 == 0))
        for k in range(12)
    ]))

    suite.random_cases(make_random_stream, seeds=32, per_seed=200)

    suite.exhaustive_cases(make_exhaustive)

    rng_max = random.Random(202612)
    max_in_blocks = []
    for k in range(108):
        if k % 4 == 0:
            max_in_blocks.append(build_strict_chain_unsat(1000, spaced=True))
        elif k % 4 == 1:
            max_in_blocks.append(build_chain_sat(1000, reverse=(k % 8 == 1), spaced=True))
        else:
            max_in_blocks.append(fmt_case(1000, [random_clause(rng_max, c, 1000, 0.5) for c in range(1000)], spaced=True))
    suite.add("08_max_input", "hundred_max_cases", make_stream(max_in_blocks))

    rng_out = random.Random(202699)
    max_out_blocks = []
    for k in range(10000):
        if k % 5 == 0:
            max_out_blocks.append(fmt_case(3, [(2, 2), (3, 3), (5, 5)], spaced=False))
        elif k % 5 == 1:
            max_out_blocks.append(fmt_case(3, [(2, 1), (5, 2), (4, 0)], spaced=False))
        else:
            clauses = [random_clause(rng_out, c, 3, 0.5) for c in range(3)]
            max_out_blocks.append(fmt_case(3, clauses, spaced=(k % 2 == 0)))
    suite.add("09_max_output", "ten_thousand_cases", make_stream(max_out_blocks))

    suite.add("10_format", "blank_lines_and_spaces",
              "\n\n  3  \n  R1   U0  \n\n U2 R1\nR2R0\n\n\n4\nR1 U0\nR0 U1\nR0 R1\nU0 U1\n\n 0 \n\n")
    suite.add("10_format", "mixed_compact_spaced",
              "3\nR1U0\nU2 R1\nR2  R0\n3\nR1 U0\nR0U1\nR0   R1\n0\n")

    suite.add("11_state", "shrink_after_max", make_stream([
        build_strict_chain_unsat(1000),
        fmt_case(3, [(1, 3), (3, 5), (5, 1)]),
        build_equiv_cycle(500, flip_last=True),
        fmt_case(3, [(2, 1), (5, 2), (4, 0)], spaced=False),
        build_chain_sat(1000),
        fmt_case(4, [(2, 1), (0, 3), (0, 2), (1, 3)], spaced=False),
    ]))
    suite.add("11_state", "repeat_alternating", make_stream([
        fmt_case(4, [(2, 1), (0, 3), (0, 2), (1, 3)], spaced=False) if k % 2 else
        fmt_case(3, [(2, 1), (5, 2), (4, 0)], spaced=False)
        for k in range(200)
    ]))

    suite.add("12_numeric", "digit_width_edges", make_stream([
        fmt_case(1000, [
            ((i % 1000) << 1 | (i & 1), ((999 - i) % 1000) << 1 | ((i + 1) & 1))
            for i in range(1000)
        ]),
        fmt_case(101, [((i if i != 99 else 100) << 1 | 1, (9 if i % 2 == 0 else 10) << 1) for i in range(101)]),
    ]))

    rng_long = random.Random(77777)
    long_blocks = []
    for k in range(130):
        if k % 3 == 0:
            long_blocks.append(build_nested_scc_trap(1000, make_unsat=(k % 6 == 0)))
        elif k % 3 == 1:
            long_blocks.append(build_equiv_cycle(1000, flip_last=(k % 2 == 1)))
        else:
            long_blocks.append(fmt_case(1000, [random_clause(rng_long, c, 1000, 0.5) for c in range(1000)], spaced=(k % 2 == 0)))
    suite.add("13_long_run", "heavy_scc_130", make_stream(long_blocks))

    rng_ext = random.Random(88888)
    ext_blocks = []
    for k in range(105):
        clauses = []
        for c in range(1000):
            if c == 0:
                clauses.append((1998, 1999 if k % 2 == 0 else 1998))
            elif c == 1 and k % 2 == 1:
                clauses.append((1999, 1999))
            else:
                clauses.append(random_clause(rng_ext, c, 1000, 0.5))
        ext_blocks.append(fmt_case(1000, clauses, spaced=(k % 2 == 0)))
    suite.add("14_extreme", "max_n_max_id_mix", make_stream(ext_blocks))

    suite.add("15_envelope", "crlf_endings",
              "3\r\nR1U0\r\nU2R1\r\nR2R0\r\n4\r\nR1 U0\r\nR0 U1\r\nR0 R1\r\nU0 U1\r\n0\r\n",
              expected="Y\nN\n", raw=True)
    suite.add("15_envelope", "no_trailing_newline",
              "3\nR1U0\nU2R1\nR2R0\n0",
              expected="Y\n", raw=True)
    suite.add("15_envelope", "leading_zeros_and_tabs",
              "003\n\tR001\tU000\t\nU002 R001\nR002R000\n000\n",
              expected="Y\n", raw=True)
    suite.add("15_envelope", "trailing_blank_after_zero",
              "3\nR1 U0\nU2 R1\nR2 R0\n0\n   \n\t\n",
              expected="Y\n", raw=True)

    suite.add("16_recursion", "deep_chain_stack_stress", make_stream([
        build_chain_sat(1000, reverse=(k % 2 == 1)) if k % 3 != 0 else build_strict_chain_unsat(1000)
        for k in range(30)
    ]))

    suite.add("17_memory", "max_graph_buffers", make_stream([
        build_equiv_cycle(1000, flip_last=(k % 2 == 1))
        for k in range(100)
    ]))

    suite.skip(
        "18_precision",
        "KING uses only boolean reliability constraints and integer candidate IDs from 0 to 999 with no floating-point arithmetic, ratios, or rounding.",
    )
    suite.skip(
        "19_collision",
        "KING indexes candidates directly as dense integers from 0 to N-1 in flat arrays and never uses hash tables, dictionaries, or string keys.",
    )

    suite.add("20_heuristic_trap", "all_false_greedy_fails", make_stream([build_greedy_trap_sat(1000)]))
    suite.add("20_heuristic_trap", "pick_first_literal_fails", make_stream([build_first_lit_trap(1000)]))
    suite.add("20_heuristic_trap", "late_contradiction_trap", make_stream([
        fmt_case(6, [
            (0, 2), (1, 4), (3, 6), (5, 8), (7, 10), (9, 11),
        ])
    ]))

    report = suite.write()
    print(f"KING suite ready: cases={report['case_count']} max_in={report['max_input_bytes']}B max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    main()
