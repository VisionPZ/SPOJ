#!/usr/bin/env python3
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_ID = (1 << 31) - 1
MAX_N = 100000
MAX_INPUT_BYTES = 3500000
MAX_OUTPUT_BYTES = 200002

SAMPLE = (
    "3 2 4\n"
    "1 2 4\n"
    "1 2\n"
    "1 3\n"
    "3\n"
    "5\n"
    "6\n"
    "7\n"
    "0 0 0\n"
)


def brute_oracle(text):
    tokens = text.split()
    pos = 0
    out = []
    while pos + 2 < len(tokens):
        n = int(tokens[pos])
        t = int(tokens[pos + 1])
        q = int(tokens[pos + 2])
        pos += 3
        if n == 0 and t == 0 and q == 0:
            break
        ids = [int(tokens[pos + i]) for i in range(n)]
        pos += n
        forbidden = set(ids)
        for _ in range(t):
            a = int(tokens[pos])
            b = int(tokens[pos + 1])
            pos += 2
            val = 0
            for idx in range(a - 1, b):
                val ^= ids[idx]
            forbidden.add(val)
        for _ in range(q):
            y = int(tokens[pos])
            pos += 1
            out.append("N" if y in forbidden else "Y")
        out.append("-")
    return "\n".join(out) + ("\n" if out else "")


def oracle(text):
    tokens = text.split()
    pos = 0
    out = []
    check_brute = True
    while pos + 2 < len(tokens):
        n = int(tokens[pos])
        t = int(tokens[pos + 1])
        q = int(tokens[pos + 2])
        pos += 3
        if n == 0 and t == 0 and q == 0:
            break
        if n * t > 4000 or q > 500:
            check_brute = False
        ids = [int(tokens[pos + i]) for i in range(n)]
        pos += n
        prefix = [0] * (n + 1)
        xor_acc = 0
        for i, val in enumerate(ids, 1):
            xor_acc ^= val
            prefix[i] = xor_acc
        forbidden = set(ids)
        for _ in range(t):
            a = int(tokens[pos])
            b = int(tokens[pos + 1])
            pos += 2
            forbidden.add(prefix[b] ^ prefix[a - 1])
        for _ in range(q):
            y = int(tokens[pos])
            pos += 1
            out.append("N" if y in forbidden else "Y")
        out.append("-")
    result = "\n".join(out) + ("\n" if out else "")
    if check_brute:
        brute_result = brute_oracle(text)
        assert result == brute_result, "oracle mismatch against brute_oracle"
    return result


def fmt_case(ids, teams, queries, eol="\n", sep=" "):
    lines = [f"{len(ids)}{sep}{len(teams)}{sep}{len(queries)}"]
    lines.append(sep.join(str(x) for x in ids))
    for a, b in teams:
        lines.append(f"{a}{sep}{b}")
    for y in queries:
        lines.append(str(y))
    return eol.join(lines) + eol


def wrap_cases(cases, eol="\n", term="0 0 0"):
    return "".join(cases) + term + eol


def make_distinct(rng, count, low=0, high=MAX_ID):
    assert high - low + 1 >= count
    if count * 4 <= high - low + 1:
        picked = set()
        while len(picked) < count:
            picked.add(rng.randint(low, high))
        return list(picked)
    pool = list(range(low, high + 1))
    rng.shuffle(pool)
    return pool[:count]


def make_random_block(rng, per_seed):
    blocks = []
    case_count = 3 if per_seed >= 3 else 1
    for _ in range(case_count):
        n = rng.randint(1, 25)
        t = rng.randint(1, 30)
        q = rng.randint(1, 40)
        mode = rng.randint(0, 3)
        if mode == 0:
            ids = make_distinct(rng, n, 0, min(MAX_ID, 31))
            max_q = 31
        elif mode == 1:
            ids = make_distinct(rng, n, 0, MAX_ID)
            max_q = MAX_ID
        elif mode == 2:
            ids = [0] + make_distinct(rng, n - 1, 1, 63) if n > 1 else [0]
            rng.shuffle(ids)
            max_q = 63
        else:
            ids = make_distinct(rng, n, MAX_ID - 60, MAX_ID)
            max_q = MAX_ID
        prefix = [0] * (n + 1)
        for i, val in enumerate(ids, 1):
            prefix[i] = prefix[i - 1] ^ val
        teams = []
        team_xors = []
        for _ in range(t):
            a = rng.randint(1, n)
            b = rng.randint(a, n)
            teams.append((a, b))
            team_xors.append(prefix[b] ^ prefix[a - 1])
        queries = []
        for _ in range(q):
            pick = rng.randint(0, 4)
            if pick == 0:
                queries.append(rng.choice(ids))
            elif pick == 1:
                queries.append(rng.choice(team_xors))
            elif pick == 2:
                queries.append(rng.randint(0, max_q))
            elif pick == 3:
                queries.append(rng.choice([0, 1, MAX_ID - 1, MAX_ID]))
            else:
                base = rng.choice(team_xors)
                delta = rng.choice([-1, 1])
                queries.append(max(0, min(MAX_ID, base + delta)))
        blocks.append(fmt_case(ids, teams, queries))
    return wrap_cases(blocks)


def make_tiny_cases():
    return [
        ("n1_zero_hit", wrap_cases([fmt_case([0], [(1, 1)], [0])])),
        ("n1_zero_miss", wrap_cases([fmt_case([0], [(1, 1)], [1])])),
        ("n1_one_mixed", wrap_cases([fmt_case([1], [(1, 1)], [0, 1, 2])])),
        ("n1_max_id", wrap_cases([fmt_case([MAX_ID], [(1, 1)], [0, MAX_ID - 1, MAX_ID])])),
        ("n2_pair_xor", wrap_cases([fmt_case([5, 6], [(1, 2)], [0, 3, 5, 6])])),
        ("n2_with_zero", wrap_cases([fmt_case([0, 7], [(1, 2)], [0, 7, 8])])),
    ]


def make_boundary_cases():
    ids_5 = [10, 20, 30, 40, 50]
    return [
        ("singletons_ends", wrap_cases([fmt_case(ids_5, [(1, 1), (5, 5)], [9, 10, 11, 20, 49, 50, 51])])),
        ("full_span", wrap_cases([fmt_case(ids_5, [(1, 5)], [10 ^ 20 ^ 30 ^ 40 ^ 50, (10 ^ 20 ^ 30 ^ 40 ^ 50) + 1, 0, 10, 50])])),
        ("excluded_emp_id", wrap_cases([fmt_case([1, 2, 4, 999], [(1, 2), (1, 3)], [999, 1, 2, 4, 3, 7, 8])])),
        ("zero_team_xor", wrap_cases([fmt_case([1, 2, 3, 8], [(1, 3)], [0, 1, 2, 3, 4, 8])])),
        ("zero_allowed", wrap_cases([fmt_case([1, 2, 4, 8], [(1, 2), (2, 3), (3, 4)], [0, 3, 6, 12, 15])])),
        ("near_bounds", wrap_cases([fmt_case([0, 1, MAX_ID - 1, MAX_ID], [(1, 4), (2, 3), (3, 4)], [0, 1, MAX_ID - 1, MAX_ID, 2])])),
    ]


def make_structured_cases():
    inc_ids = list(range(1, 21))
    dec_ids = list(range(20, 0, -1))
    pow2_ids = [1 << k for k in range(20)]
    return [
        ("sorted_inc", wrap_cases([fmt_case(inc_ids, [(i, i + 1) for i in range(1, 20)], list(range(0, 32)))])),
        ("sorted_dec", wrap_cases([fmt_case(dec_ids, [(1, i) for i in range(1, 21)], list(range(0, 32)))])),
        ("powers_of_two", wrap_cases([fmt_case(pow2_ids, [(i, i + 2) for i in range(1, 19)], [0, 1, 7, 14, 28, 1 << 19, (1 << 20) - 1])])),
        ("dup_teams", wrap_cases([fmt_case([3, 5, 9, 17], [(1, 4)] * 25, [3 ^ 5 ^ 9 ^ 17, 3, 5, 9, 17, 0, 1, 2])])),
        ("alternating_yn", wrap_cases([fmt_case([1, 2, 4, 8, 16, 32], [(1, 1), (2, 2), (3, 3), (4, 4), (5, 5), (6, 6)], [1, 3, 2, 5, 4, 6, 8, 9, 16, 17, 32, 33])])),
    ]


def make_adversarial_cases():
    ids_trap = [1 << k for k in range(16)]
    teams_all = [(i, i) for i in range(1, 17)]
    ids_zero_mix = [1, 2, 3, 4, 5, 6, 7, 100, 101, 102]
    return [
        ("all_emp_isolated", wrap_cases([fmt_case([11, 22, 33, 44, 55, 66], [(1, 2), (3, 4)], [11, 22, 33, 44, 55, 66, 11 ^ 22, 33 ^ 44, 77])])),
        ("emp_matches_xor", wrap_cases([fmt_case([1, 2, 3, 4, 7, 8, 15], [(1, 2), (1, 3), (2, 3), (3, 4), (1, 4)], [0, 1, 2, 3, 4, 5, 6, 7, 8, 15])])),
        ("all_singletons", wrap_cases([fmt_case(ids_trap, teams_all, ids_trap + [0, 3, 6, 12, MAX_ID])])),
        ("many_zero_xors", wrap_cases([fmt_case(ids_zero_mix, [(1, 3), (4, 7), (1, 7), (8, 10)], [0, 1, 2, 3, 4, 100, 103, 999])])),
    ]


def make_exhaustive_cases():
    cases = []
    values = [0, 1, 2, 3]
    idx = 0
    for a in range(4):
        for b in range(a + 1, 4):
            for c in range(b + 1, 4):
                ids = [values[a], values[b], values[c]]
                teams = [(1, 2), (2, 3), (1, 3)]
                queries = list(range(5))
                cases.append((f"tri_{idx:02d}", wrap_cases([fmt_case(ids, teams, queries)])))
                idx += 1
    return cases


def make_max_input_case():
    rng = random.Random(2026122208)
    base = 1000000000
    step = 10000
    ids = [base + i * step + (rng.randrange(step)) for i in range(MAX_N)]
    teams = [(rng.randint(10000, 50000), rng.randint(50001, 100000)) for _ in range(MAX_N)]
    prefix = [0] * (MAX_N + 1)
    for i, val in enumerate(ids, 1):
        prefix[i] = prefix[i - 1] ^ val
    queries = []
    for i in range(MAX_N):
        mode = i & 3
        if mode == 0:
            queries.append(ids[rng.randrange(MAX_N)])
        elif mode == 1:
            a, b = teams[rng.randrange(MAX_N)]
            queries.append(prefix[b] ^ prefix[a - 1])
        else:
            queries.append(rng.randint(1000000000, MAX_ID))
    return wrap_cases([fmt_case(ids, teams, queries)])


def make_max_output_case():
    ids = [1000000000 + i for i in range(MAX_N)]
    teams = [(1, i) for i in range(1, MAX_N + 1)]
    queries = [2000000000 + i for i in range(MAX_N)]
    return wrap_cases([fmt_case(ids, teams, queries)])


def make_format_cases():
    c1 = (
        "\n  3   2   4  \n\n"
        "  1\n"
        "    2   4\n\n"
        "1   2\n"
        "  1 3  \n\n"
        "3\n\n5\n6\n7\n\n"
        "2  1  3\n"
        "0  5\n"
        "1  2\n"
        "0\n5\n6\n\n"
        "0   0   0\n\n"
    )
    return [("spaces_blanks", c1)]


def make_state_cases():
    c1 = fmt_case([0, 10, 20, MAX_ID], [(1, 2), (2, 3), (1, 4)], [0, 10, 20, 30, MAX_ID])
    c2 = fmt_case([1, 2, 4], [(1, 2)], [0, 10, 20, 30, MAX_ID])
    c3 = fmt_case([100 + i for i in range(300)], [(1, i) for i in range(1, 301)], [100, 399, 0, 10])
    c4 = fmt_case([7], [(1, 1)], [7, 100, 399, 0, 10])
    return [
        ("forbidden_cleared", wrap_cases([c1, c2])),
        ("large_then_tiny", wrap_cases([c3, c4])),
    ]


def make_numeric_cases():
    ids = [
        0, 1, 2, 3,
        65535, 65536, 65537,
        (1 << 30) - 1, 1 << 30, (1 << 30) + 1,
        MAX_ID - 2, MAX_ID - 1, MAX_ID,
    ]
    teams = [(1, 2), (3, 4), (5, 6), (8, 9), (12, 13), (1, 13), (9, 12)]
    queries = [
        0, 1, 2, 3, 65535, 65536, 65537,
        (1 << 30) - 1, 1 << 30, MAX_ID - 1, MAX_ID,
        ((1 << 30) - 1) ^ (1 << 30),
        (MAX_ID - 1) ^ MAX_ID,
    ]
    return [("bit_boundaries", wrap_cases([fmt_case(ids, teams, queries)]))]


def make_long_run_case():
    rng = random.Random(2026122213)
    blocks = []
    for rep in range(2):
        ids = [1000000 + rep * 200000 + i * 3 for i in range(MAX_N)]
        teams = [(i + 1, min(MAX_N, i + 1 + (i % 50))) for i in range(MAX_N)]
        queries = [1000000 + rng.randrange(400000) for _ in range(MAX_N)]
        blocks.append(fmt_case(ids, teams, queries))
    return wrap_cases(blocks)


def make_extreme_case():
    rng = random.Random(2026122214)
    ids = [0, MAX_ID] + [MAX_ID - 1 - i * 17 for i in range(MAX_N - 2)]
    teams = [(1, MAX_N), (1, 1), (2, 2), (MAX_N, MAX_N)]
    for i in range(MAX_N - 4):
        a = rng.randint(1, MAX_N)
        b = rng.randint(a, MAX_N)
        teams.append((a, b))
    prefix = [0] * (MAX_N + 1)
    for i, val in enumerate(ids, 1):
        prefix[i] = prefix[i - 1] ^ val
    queries = [0, 1, MAX_ID - 1, MAX_ID, prefix[MAX_N]]
    for i in range(MAX_N - 5):
        pick = i % 5
        if pick == 0:
            queries.append(ids[rng.randrange(MAX_N)])
        elif pick == 1:
            a, b = teams[rng.randrange(MAX_N)]
            queries.append(prefix[b] ^ prefix[a - 1])
        else:
            queries.append(rng.randint(0, MAX_ID))
    return wrap_cases([fmt_case(ids, teams, queries)])


def make_envelope_case():
    lines = [
        "00004\t00003\t00006   \r\n",
        "00000\t00001\t00002\t00004   \r\n",
        "00001   00002  \r\n",
        "00002\t00004  \r\n",
        "00001\t00004\r\n",
        "00000\r\n",
        "00001  \r\n",
        "00003\r\n",
        "00006\r\n",
        "00007\r\n",
        "00008\r\n",
        "\r\n",
        "00000\t00000\t00000   \r\n",
    ]
    return "".join(lines)


def make_memory_case():
    ids = [1000000000 + i for i in range(MAX_N)]
    seen = set(ids)
    prefix = [0] * (MAX_N + 1)
    for i, val in enumerate(ids, 1):
        prefix[i] = prefix[i - 1] ^ val
    fixed_teams = []
    for i in range(MAX_N):
        a = i + 1
        b = min(MAX_N, i + 1 + (i % 7) + 1)
        x = prefix[b] ^ prefix[a - 1]
        if x in seen:
            fixed_teams.append((i + 1, i + 1))
        else:
            seen.add(x)
            fixed_teams.append((a, b))
    rng = random.Random(2026122217)
    queries = []
    for i in range(MAX_N):
        if i % 3 == 0:
            queries.append(ids[rng.randrange(MAX_N)])
        elif i % 3 == 1:
            a, b = fixed_teams[rng.randrange(MAX_N)]
            queries.append(prefix[b] ^ prefix[a - 1])
        else:
            queries.append(2000000000 + i)
    return wrap_cases([fmt_case(ids, fixed_teams, queries)])


def make_collision_case():
    ids = [(i + 1) * (1 << 14) for i in range(MAX_N)]
    teams = [(i + 1, min(MAX_N, i + 2)) for i in range(MAX_N)]
    prefix = [0] * (MAX_N + 1)
    for i, val in enumerate(ids, 1):
        prefix[i] = prefix[i - 1] ^ val
    queries = []
    for i in range(MAX_N):
        if i % 4 == 0:
            queries.append(ids[i])
        elif i % 4 == 1:
            a, b = teams[i]
            queries.append(prefix[b] ^ prefix[a - 1])
        else:
            queries.append(((i + 1) * (1 << 14)) ^ 1)
    return wrap_cases([fmt_case(ids, teams, queries)])


def make_heuristic_trap_cases():
    return [
        ("unique_and_indep", wrap_cases([fmt_case([5, 10, 20, 40], [(1, 2)], [40, 40, 99, 99, 15, 15])])),
        ("zero_sentinel", wrap_cases([fmt_case([1, 2, 3, 16, 32], [(1, 3), (4, 5)], [0, 0, 1, 16, 48, 49])])),
        ("off_by_one_range", wrap_cases([fmt_case([2, 4, 8, 16], [(2, 3), (1, 1), (4, 4)], [2, 4, 8, 12, 14, 16, 24])])),
    ]


def build_suite():
    suite = Suite(
        "EXCLSEC",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(SAMPLE)
    suite.add_many("02_tiny", [(k, v, "") for k, v in make_tiny_cases()])
    suite.add_many("03_boundary", [(k, v, "") for k, v in make_boundary_cases()])
    suite.add_many("04_structured", [(k, v, "") for k, v in make_structured_cases()])
    suite.add_many("05_adversarial", [(k, v, "") for k, v in make_adversarial_cases()])
    suite.random_cases(make_random_block, seeds=32, per_seed=3)
    suite.exhaustive_cases(make_exhaustive_cases)
    suite.add("08_max_input", "max_100k", make_max_input_case())
    suite.add("09_max_output", "max_200kb", make_max_output_case())
    suite.add_many("10_format", [(k, v, "") for k, v in make_format_cases()])
    suite.add_many("11_state", [(k, v, "") for k, v in make_state_cases()])
    suite.add_many("12_numeric", [(k, v, "") for k, v in make_numeric_cases()])
    suite.add("13_long_run", "two_max_cases", make_long_run_case())
    suite.add("14_extreme", "all_max_mix", make_extreme_case())
    suite.add("15_envelope", "crlf_tabs_zeros", make_envelope_case(), raw=True)
    suite.skip(
        "16_recursion",
        "Problem is purely iterative over employee arrays and interval queries with no tree, graph, or recursive structure.",
    )
    suite.add("17_memory", "distinct_200k", make_memory_case())
    suite.skip(
        "18_precision",
        "All inputs and outputs are exact 32-bit unsigned bitwise XOR integers and Y/N flags with no floating-point arithmetic.",
    )
    suite.add("19_collision", "aligned_16k_stride", make_collision_case())
    suite.add_many("20_heuristic_trap", [(k, v, "") for k, v in make_heuristic_trap_cases()])
    return suite


def trace_sample():
    tokens = SAMPLE.split()
    n, t, q = int(tokens[0]), int(tokens[1]), int(tokens[2])
    ids = [int(tokens[3 + i]) for i in range(n)]
    pos = 3 + n
    prefix = [0]
    for val in ids:
        prefix.append(prefix[-1] ^ val)
    forbidden = set(ids)
    print(f"N={n} T={t} Q={q} ids={ids}")
    print(f"prefix={prefix}")
    for i in range(t):
        a, b = int(tokens[pos]), int(tokens[pos + 1])
        pos += 2
        val = prefix[b] ^ prefix[a - 1]
        forbidden.add(val)
        print(f"team {i + 1} [{a}, {b}]: {prefix[b]} ^ {prefix[a - 1]} = {val}")
    for i in range(q):
        y = int(tokens[pos])
        pos += 1
        ans = "N" if y in forbidden else "Y"
        print(f"query {y}: forbidden={y in forbidden} -> {ans}")
    print("-")


if __name__ == "__main__":
    if "--trace" in sys.argv[1:]:
        trace_sample()
    else:
        build_suite().write()
