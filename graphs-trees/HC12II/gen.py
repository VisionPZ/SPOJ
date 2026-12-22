#!/usr/bin/env python3
from collections import deque
from itertools import permutations
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

SAMPLE = """5
2
abcd
c?ab
3
ab?c?c
ac?c??
3
ab?c?c
aabbdd
2
aa
bb
2
abcd
cdab
"""

ALPHABET = "abcdef"
MAX_INPUT_BYTES = 3 + 20 * (3 + 101 + 101)
MAX_OUTPUT_BYTES = sum(len(f"Case #{i}: " + "a" * 100 + "\n") for i in range(1, 21))


def has_perfect_matching_dinic(sec_count, adj):
    src = 2 * sec_count
    sink = src + 1
    total = sink + 1
    graph = [[] for _ in range(total)]

    def add_edge(u, v):
        graph[u].append([v, 1, len(graph[v])])
        graph[v].append([u, 0, len(graph[u]) - 1])

    for left_idx in range(sec_count):
        add_edge(src, left_idx)
        for right_idx in adj[left_idx]:
            add_edge(left_idx, sec_count + right_idx)
    for right_idx in range(sec_count):
        add_edge(sec_count + right_idx, sink)

    flow = 0
    while True:
        level = [-1] * total
        level[src] = 0
        queue = deque([src])
        while queue:
            u = queue.popleft()
            for v, cap, _ in graph[u]:
                if cap > 0 and level[v] < 0:
                    level[v] = level[u] + 1
                    queue.append(v)
        if level[sink] < 0:
            break
        ptr = [0] * total

        def push(u):
            if u == sink:
                return 1
            while ptr[u] < len(graph[u]):
                edge = graph[u][ptr[u]]
                v, cap, rev = edge
                if cap > 0 and level[v] == level[u] + 1:
                    if push(v):
                        edge[1] -= 1
                        graph[v][rev][1] += 1
                        return 1
                ptr[u] += 1
            return 0

        while push(src):
            flow += 1
    return flow == sec_count


def can_match_from_scratch(sec_count, k1_chars, k2_str):
    sec_len = len(k2_str) // sec_count
    adj = []
    for left_idx in range(sec_count):
        lb = left_idx * sec_len
        row = []
        for right_idx in range(sec_count):
            rb = right_idx * sec_len
            ok = True
            for off in range(sec_len):
                c1 = k1_chars[lb + off]
                c2 = k2_str[rb + off]
                if c1 != "?" and c2 != "?" and c1 != c2:
                    ok = False
                    break
            if ok:
                row.append(right_idx)
        if not row:
            return False
        adj.append(row)
    return has_perfect_matching_dinic(sec_count, adj)


def solve_single_oracle(sec_count, k1, k2):
    chars = list(k1)
    if not can_match_from_scratch(sec_count, chars, k2):
        return "IMPOSSIBLE"
    for pos in range(len(chars)):
        if chars[pos] != "?":
            continue
        chosen = None
        for ch in ALPHABET:
            chars[pos] = ch
            if can_match_from_scratch(sec_count, chars, k2):
                chosen = ch
                break
        assert chosen is not None
        chars[pos] = chosen
    return "".join(chars)


def brute_single(sec_count, k1, k2):
    sec_len = len(k1) // sec_count
    s1 = [k1[i * sec_len : (i + 1) * sec_len] for i in range(sec_count)]
    s2 = [k2[i * sec_len : (i + 1) * sec_len] for i in range(sec_count)]
    best = None
    for perm in permutations(range(sec_count)):
        built = []
        ok = True
        for i in range(sec_count):
            p = perm[i]
            part = []
            for j in range(sec_len):
                a = s1[i][j]
                b = s2[p][j]
                if a != "?" and b != "?" and a != b:
                    ok = False
                    break
                if a == "?" and b == "?":
                    part.append("a")
                elif a == "?":
                    part.append(b)
                else:
                    part.append(a)
            if not ok:
                break
            built.append("".join(part))
        if ok:
            cand = "".join(built)
            if best is None or cand < best:
                best = cand
    return "IMPOSSIBLE" if best is None else best


def oracle(text):
    tokens = text.split()
    test_count = int(tokens[0])
    pos = 1
    lines = []
    for case_num in range(1, test_count + 1):
        sec_count = int(tokens[pos])
        k1 = tokens[pos + 1]
        k2 = tokens[pos + 2]
        pos += 3
        ans = solve_single_oracle(sec_count, k1, k2)
        lines.append(f"Case #{case_num}: {ans}")
    return "\n".join(lines) + "\n"


def format_cases(cases):
    out = [str(len(cases))]
    for sec_count, k1, k2 in cases:
        out.append(str(sec_count))
        out.append(k1)
        out.append(k2)
    return "\n".join(out) + "\n"


def check_oracle():
    expected_sample = (
        "Case #1: abcd\n"
        "Case #2: abacac\n"
        "Case #3: IMPOSSIBLE\n"
        "Case #4: IMPOSSIBLE\n"
        "Case #5: abcd\n"
    )
    assert oracle(SAMPLE) == expected_sample
    assert solve_single_oracle(1, "?", "?") == "a"
    assert solve_single_oracle(2, "??", "ba") == brute_single(2, "??", "ba")
    assert solve_single_oracle(3, "?b?c?a", "c?a?b?") == brute_single(3, "?b?c?a", "c?a?b?")
    assert solve_single_oracle(3, "a?b?c?", "??b??a") == brute_single(3, "a?b?c?", "??b??a")


def build_random_case(rng, mode):
    if mode == "small":
        sec_count = rng.randint(1, 5)
        max_len = max(1, min(100, sec_count * rng.randint(1, 4)))
        sec_len = max_len // sec_count
    elif mode == "dense":
        sec_count = rng.choice([2, 4, 5, 10, 20, 25, 50])
        sec_len = rng.randint(1, 100 // sec_count)
    else:
        divisors = []
        length = rng.randint(1, 100)
        for d in range(1, min(50, length) + 1):
            if length % d == 0:
                divisors.append(d)
        sec_count = rng.choice(divisors)
        sec_len = length // sec_count
    length = sec_count * sec_len
    if rng.random() < 0.7:
        base = [rng.choice(ALPHABET) for _ in range(length)]
        secs = ["".join(base[i * sec_len : (i + 1) * sec_len]) for i in range(sec_count)]
        perm = list(range(sec_count))
        rng.shuffle(perm)
        perm_secs = [secs[p] for p in perm]
        q1 = rng.uniform(0.0, 0.85)
        q2 = rng.uniform(0.0, 0.85)
        k1 = "".join("?" if rng.random() < q1 else ch for ch in "".join(secs))
        k2 = "".join("?" if rng.random() < q2 else ch for ch in "".join(perm_secs))
        if rng.random() < 0.15:
            flip_pos = rng.randrange(length)
            cur = k2[flip_pos]
            if cur != "?":
                alt = rng.choice([c for c in ALPHABET if c != cur])
                k2 = k2[:flip_pos] + alt + k2[flip_pos + 1 :]
    else:
        q1 = rng.uniform(0.1, 0.9)
        q2 = rng.uniform(0.1, 0.9)
        k1 = "".join("?" if rng.random() < q1 else rng.choice(ALPHABET) for _ in range(length))
        k2 = "".join("?" if rng.random() < q2 else rng.choice(ALPHABET) for _ in range(length))
    return (sec_count, k1, k2)


def make_random_block(rng, per_seed):
    modes = ["small", "dense", "mixed"]
    cases = [build_random_case(rng, modes[i % 3]) for i in range(per_seed)]
    return format_cases(cases)


def make_exhaustive_cases():
    pool = ["a", "b", "?"]
    all_pairs = []
    for k1_0 in pool:
        for k1_1 in pool:
            for k2_0 in pool:
                for k2_1 in pool:
                    all_pairs.append((2, k1_0 + k1_1, k2_0 + k2_1))
    chunks = []
    chunk_size = 20
    for idx in range(0, len(all_pairs), chunk_size):
        chunks.append((f"m2_l1_part{idx // chunk_size:02d}", format_cases(all_pairs[idx : idx + chunk_size])))
    return chunks


def make_max_input_case():
    cases = []
    for i in range(20):
        k1 = "?" * 100 if i % 2 == 0 else "".join(ALPHABET[(j + i) % 6] for j in range(100))
        k2 = "?" * 100 if i % 2 == 0 else "".join(ALPHABET[(j + i + 2) % 6] for j in range(100))
        cases.append((50, k1, k2))
    return format_cases(cases)


def make_max_output_case():
    cases = []
    for i in range(20):
        if i % 3 == 0:
            k1 = "?" * 100
            k2 = "?" * 100
        elif i % 3 == 1:
            k1 = "".join("?" if j % 2 == 0 else ALPHABET[j % 6] for j in range(100))
            secs = [k1[s * 2 : s * 2 + 2] for s in range(50)]
            secs = secs[1:] + secs[:1]
            k2 = "".join(secs)
        else:
            k1 = "".join(ALPHABET[(j + i) % 6] for j in range(100))
            secs = [k1[s * 2 : s * 2 + 2] for s in range(50)]
            secs.reverse()
            k2 = "".join(secs)
        cases.append((50, k1, k2))
    return format_cases(cases)


def make_adversarial_hall_chain(sec_count):
    alpha = "abcdef"
    s1 = []
    s2 = []
    for i in range(sec_count):
        c1 = alpha[i % 6]
        c2 = alpha[(i + 1) % 6]
        if i == 0:
            s1.append("??")
        else:
            s1.append("?" + c1)
        if i == sec_count - 1:
            s2.append(alpha[i % 6] + alpha[(i + 1) % 6])
        else:
            s2.append("?" + c2)
    return (sec_count, "".join(s1), "".join(s2))


def make_dense_reaugment_case(sec_count, reverse_k2=False):
    k1 = "?" * (2 * sec_count)
    parts = []
    for i in range(sec_count):
        first = ALPHABET[i % 6]
        second = ALPHABET[(i * 5 + 1) % 6]
        if i % 2 == 0:
            parts.append(first + second)
        else:
            parts.append("?" + second)
    if reverse_k2:
        parts.reverse()
    return (sec_count, k1, "".join(parts))


def make_forced_chain_m50():
    secs1 = []
    secs2 = []
    for i in range(50):
        hi = ALPHABET[i // 9]
        lo = ALPHABET[i % 6]
        if i == 0:
            secs1.append("??")
        else:
            secs1.append(hi + "?")
        if i < 49:
            nhi = ALPHABET[(i + 1) // 9]
            secs2.append(hi + lo)
            if i == 25:
                secs2[-1] = nhi + lo
        else:
            secs2.append("?" + "f")
    k1 = "".join(secs1)
    k2 = "".join(secs2)
    if solve_single_oracle(50, k1, k2) == "IMPOSSIBLE":
        secs1 = ["??" if i % 2 == 0 else ALPHABET[i % 6] + "?" for i in range(50)]
        secs2 = [secs1[49 - i] for i in range(50)]
        k1 = "".join(secs1)
        k2 = "".join(secs2)
    return (50, k1, k2)


def make_greedy_trap_cases():
    return [
        (3, "??b???", "abbccb"),
        (3, "??" + "a?" + "b?", "acabba"),
        (4, "????????", "afbecdda"),
        (4, "a?b?c???", "??cdab??"),
        (5, "??" * 5, "fbecadbfec"),
        (6, "??" * 6, "fafbecdcdeab"),
        (2, "??" + "??", "bfaf"),
        (2, "a?" + "??", "afba"),
        (3, "??" * 3, "bcacba"),
        (5, "a?b?c?d?e?", "f?e?d?c?b?"),
    ]


def make_staircase_50():
    sec_count = 50
    secs_k1 = []
    secs_k2 = []
    for i in range(sec_count):
        if i < 49:
            secs_k1.append("??")
            secs_k2.append(ALPHABET[(i + 1) % 6] + ALPHABET[(i + 2) % 6])
        else:
            secs_k1.append("f?")
            secs_k2.append("ff")
    secs_k2_rot = secs_k2[1:] + secs_k2[:1]
    return (sec_count, "".join(secs_k1), "".join(secs_k2_rot))


def make_all_distinct_m50():
    secs = []
    for i in range(50):
        c0 = ALPHABET[(i // 6) % 6]
        c1 = ALPHABET[i % 6]
        secs.append(c0 + c1)
    k1 = "".join(secs)
    perm = [(i * 7 + 13) % 50 for i in range(50)]
    k2 = "".join(secs[p] for p in perm)
    return (50, k1, k2)


def build_suite():
    check_oracle()
    suite = Suite(
        "HC12II",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(SAMPLE)

    suite.add("02_tiny", "min_1x1_q", format_cases([(1, "?", "?")]))
    suite.add("02_tiny", "min_1x1_match", format_cases([(1, "a", "a"), (1, "f", "f"), (1, "c", "?"), (1, "?", "d")]))
    suite.add("02_tiny", "min_1x1_fail", format_cases([(1, "a", "b"), (1, "e", "f")]))
    suite.add("02_tiny", "small_m2", format_cases([(2, "??", "ab"), (2, "a?", "?b"), (2, "aa", "a?"), (2, "ab", "cd")]))

    suite.add("03_boundary", "m1_len100", format_cases([
        (1, "?" * 100, "?" * 100),
        (1, "?" * 100, "f" * 100),
        (1, "a" * 99 + "?", "a" * 99 + "f"),
        (1, "a" * 99 + "b", "a" * 99 + "c"),
    ]))
    suite.add("03_boundary", "m50_len50", format_cases([
        (50, "?" * 50, "?" * 50),
        (50, "abcdef" * 8 + "ab", "fedcba" * 8 + "ba"),
        (50, "a" * 49 + "b", "a" * 50),
    ]))
    suite.add("03_boundary", "m50_len100_extremes", format_cases([
        (50, "?" * 100, "f" * 100),
        (50, "a" * 100, "?" * 100),
        (50, "a" * 98 + "bc", "a" * 98 + "bd"),
        (25, "ab" * 25 + "cd" * 25, "cd" * 25 + "ab" * 25),
    ]))
    suite.add("03_boundary", "divisors_of_100", format_cases([
        (1, "abcdef" * 16 + "abcd", "?" * 100),
        (2, "ab" * 50, "ba" * 50),
        (4, "a" * 25 + "b" * 25 + "c" * 25 + "d" * 25, "d" * 25 + "c" * 25 + "b" * 25 + "a" * 25),
        (5, ("?" * 19 + "f") * 5, ("f" + "?" * 19) * 5),
        (10, ("?" * 10) * 10, ("abcdeabcde") * 10),
        (20, ("a?" * 2 + "b") * 20, ("ab" + "?a" + "b") * 20),
        (25, "????" * 25, "feed" * 25),
        (50, "??" * 50, "fe" * 50),
    ]))

    suite.add("04_structured", "all_equal", format_cases([
        (10, "a" * 100, "a" * 100),
        (50, "f" * 100, "f" * 100),
        (10, "?" * 100, "b" * 100),
        (10, "c" * 100, "?" * 100),
    ]))
    suite.add("04_structured", "cyclic_shifts", format_cases([
        (10, "".join(ALPHABET[i % 6] * 10 for i in range(10)),
         "".join(ALPHABET[((i + 3) % 10) % 6] * 10 for i in range(10))),
        (50, "".join(ALPHABET[i % 6] + ALPHABET[(i + 1) % 6] for i in range(50)),
         "".join(ALPHABET[(i + 1) % 6] + ALPHABET[(i + 2) % 6] for i in range(50))),
    ]))
    suite.add("04_structured", "alternating_q", format_cases([
        (50, "a?" * 50, "?f" * 50),
        (50, "?a" * 50, "f?" * 50),
        (25, "a?b?" * 25, "?c?d" * 25),
    ]))
    suite.add("04_structured", "duplicate_sections_impossible", format_cases([
        (4, "aa" + "aa" + "bb" + "cc", "aa" + "bb" + "bb" + "cc"),
        (6, "ab" * 3 + "cd" * 3, "ab" * 4 + "cd" * 2),
        (50, "ab" * 49 + "aa", "ab" * 50),
    ]))

    suite.add("05_adversarial", "hall_chains", format_cases([
        make_adversarial_hall_chain(10),
        make_adversarial_hall_chain(25),
        make_adversarial_hall_chain(50),
        make_staircase_50(),
        make_forced_chain_m50(),
    ]))
    suite.add("05_adversarial", "dense_reaugment", format_cases([
        make_dense_reaugment_case(20, False),
        make_dense_reaugment_case(20, True),
        make_dense_reaugment_case(50, False),
        make_dense_reaugment_case(50, True),
        make_all_distinct_m50(),
    ]))
    suite.add("05_adversarial", "late_failure_cases", format_cases([
        (50, "??" * 49 + "aa", "??" * 49 + "bb"),
        (50, "a" * 98 + "??", "a" * 98 + "ff"),
        (50, "?" * 99 + "e", "a" * 98 + "bb"),
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=20)

    suite.exhaustive_cases(make_exhaustive_cases)

    suite.add("08_max_input", "t20_m50_len100", make_max_input_case())

    suite.add("09_max_output", "t20_m50_all_valid", make_max_output_case())

    suite.add("10_format", "blank_lines_and_spaces",
              "\n  3  \n\n  2 \n  ab?d  \n  c?ab \n\n  3\n\nab?c?c\nac?c??\n   1\n ?\n a \n\n")
    suite.add("10_format", "crlf_line_endings",
              "3\r\n2\r\nabcd\r\nc?ab\r\n2\r\naa\r\nbb\r\n1\r\n?f\r\ne?\r\n", raw=True)

    suite.add("11_state", "alternating_valid_impossible", format_cases([
        (50, "?" * 100, "?" * 100),
        (50, "a" * 100, "b" * 100),
        (1, "?", "f"),
        (50, "f" * 100, "f" * 100),
        (2, "ab", "cd"),
        (3, "ab?c?c", "ac?c??"),
        (50, "a" * 98 + "bb", "a" * 98 + "cc"),
        (50, "a" * 98 + "??", "a" * 98 + "cd"),
    ]))
    suite.add("11_state", "repeated_identical_blocks", format_cases([
        (5, "a?b?c?d?e?", "??e?d?c?b?"),
    ] * 10))

    suite.add("12_numeric", "max_counts_and_divisors", format_cases([
        (50, "?" * 100, "a" * 100),
        (1, "a" * 100, "a" * 100),
        (2, "a" * 50 + "b" * 50, "b" * 50 + "a" * 50),
        (20, "abcde" * 20, "edcba" * 20),
        (50, "ff" * 50, "??" * 50),
    ]))

    long_cases = []
    for i in range(20):
        if i % 4 == 0:
            long_cases.append(make_dense_reaugment_case(50, i % 8 == 0))
        elif i % 4 == 1:
            long_cases.append(make_staircase_50())
        elif i % 4 == 2:
            long_cases.append((50, "?" * 100, "".join(ALPHABET[(j * 3 + i) % 6] if j % 2 == 0 else "?" for j in range(100))))
        else:
            secs = [ALPHABET[(s + i) % 6] + ALPHABET[(s * 2 + i) % 6] for s in range(50)]
            secs_k2 = secs[17:] + secs[:17]
            long_cases.append((50, "??" * 50, "".join(secs_k2)))
    suite.add("13_long_run", "twenty_worst_m50", format_cases(long_cases))

    extreme_cases = []
    for i in range(20):
        if i == 0:
            extreme_cases.append((50, "?" * 100, "?" * 100))
        elif i % 2 == 1:
            extreme_cases.append(make_dense_reaugment_case(50, True))
        else:
            extreme_cases.append(make_adversarial_hall_chain(50))
    suite.add("14_extreme", "max_t_m_len_output", format_cases(extreme_cases))

    suite.add("15_envelope", "no_trailing_newline",
              "2\n2\nabcd\nc?ab\n1\n???\na?c", raw=True)
    suite.add("15_envelope", "leading_zeros_and_tabs",
              "\t003\r\n\t02\t\n\tab?d\t\n\tc?ab\r\n001\n\t?\t\n\te\t\n002\n\tab\n\tba\n", raw=True)
    suite.add("15_envelope", "crlf_no_eof_newline",
              "2\r\n002\r\n??cd\r\ncdab\r\n001\r\n?\r\nf", raw=True)

    chain_50_k1 = []
    chain_50_k2 = []
    for i in range(50):
        c_cur = ALPHABET[i % 6]
        c_nxt = ALPHABET[(i + 1) % 6]
        chain_50_k1.append("?" + c_cur if i > 0 else "??")
        chain_50_k2.append("?" + c_nxt if i < 49 else "f" + c_cur)
    suite.add("16_recursion", "m50_augment_chain", format_cases([
        (50, "".join(chain_50_k1), "".join(chain_50_k2)),
        make_dense_reaugment_case(50, True),
        make_adversarial_hall_chain(50),
    ]))

    suite.add("17_memory", "max_table_and_strings", format_cases([
        (50, "?" * 100, "abcdefabcdefabcdefabcdefabcdefabcdefabcdefabcdefabcdefabcdefabcdefabcdefabcdefabcdefabcdefabcdefabcd")
    ] * 20))

    suite.skip(
        "18_precision",
        "The statement uses only lowercase letters a through f and ? with exact equality and no floating-point arithmetic.",
    )
    suite.skip(
        "19_collision",
        "The statement bounds section count m <= 50, so matching uses fixed 50x50 arrays with no hash container.",
    )

    suite.add("20_heuristic_trap", "greedy_without_recheck", format_cases(make_greedy_trap_cases()))

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"seeds={report['random_seed_count']}, "
        f"max_in={report['max_input_bytes']}/{report['max_input_target']}, "
        f"max_out={report['max_output_bytes']}/{report['max_output_target']}"
    )


if __name__ == "__main__":
    build_suite()
