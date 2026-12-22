#!/usr/bin/env python3
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

SAMPLE_INPUT = (
    "5\n"
    "Alice chats 20 min.\n"
    "Betty is the daughter of Alice and chats 10 min.\n"
    "Chloe is the daughter of Alice and chats 10 min.\n"
    "Marie is the daughter of Chloe and chats 30 min.\n"
    "Suzie is the daughter of Marie and chats 10 min.\n"
)

MAX_TARGET_K = 100000
MAX_INPUT_TARGET = 5300000
MAX_OUTPUT_TARGET = 1199990
MAX_WEIGHT = 1000000


def make_name(idx):
    v = idx
    c4 = chr(97 + (v % 26))
    v //= 26
    c3 = chr(97 + (v % 26))
    v //= 26
    c2 = chr(97 + (v % 26))
    v //= 26
    c1 = chr(97 + (v % 26))
    v //= 26
    c0 = chr(65 + (v % 26))
    return c0 + c1 + c2 + c3 + c4


def format_case(names, parents, weights, sep=" ", line_end="\n", trailing_nl=True, leading_blank=False, extra_spaces=False):
    lines = []
    if leading_blank:
        lines.append("")
    n = len(names)
    lines.append(str(n))
    gap = "  " if extra_spaces else sep
    lines.append(f"{names[0]}{gap}chats{gap}{weights[0]}{gap}min.")
    for i in range(1, n):
        p = parents[i]
        lines.append(
            f"{names[i]}{gap}is{gap}the{gap}daughter{gap}of{gap}{names[p]}"
            f"{gap}and{gap}chats{gap}{weights[i]}{gap}min."
        )
    body = line_end.join(lines)
    if trailing_nl:
        body += line_end
    return body


def make_case(parents, weights, name_offset=0, names=None, **fmt):
    n = len(parents)
    if names is None:
        names = [make_name(name_offset + i) for i in range(n)]
    return format_case(names, parents, weights, **fmt)


def parse_input(text):
    tokens = []
    cur = []
    for ch in text:
        if ch.isalnum():
            cur.append(ch)
        elif cur:
            tokens.append("".join(cur))
            cur.clear()
    if cur:
        tokens.append("".join(cur))
    n = int(tokens[0])
    names = [""] * n
    parents = [-1] * n
    weights = [0] * n
    name_map = {}
    pos = 1
    names[0] = tokens[pos]
    name_map[names[0]] = 0
    weights[0] = int(tokens[pos + 2])
    pos += 4
    for i in range(1, n):
        nm = tokens[pos]
        mom = tokens[pos + 5]
        wt = int(tokens[pos + 8])
        names[i] = nm
        name_map[nm] = i
        parents[i] = name_map[mom]
        weights[i] = wt
        pos += 10
    return n, names, parents, weights, name_map


def parse_output_tokens(text):
    out = []
    cur = []
    for ch in text:
        if ("A" <= ch <= "Z") or ("a" <= ch <= "z"):
            cur.append(ch)
        elif cur:
            out.append("".join(cur))
            cur.clear()
    if cur:
        out.append("".join(cur))
    return out


def build_adj(n, parents):
    adj = [[] for _ in range(n)]
    for i in range(1, n):
        p = parents[i]
        adj[p].append(i)
        adj[i].append(p)
    return adj


def oracle_unweighted_centroid(inp):
    n, names, parents, weights, _ = parse_input(inp)
    if n == 1:
        return names[0] + "\n"
    adj = build_adj(n, parents)
    removed = [False] * n
    comp_par = [-1] * n
    sub_sz = [0] * n
    elim_ch = [[] for _ in range(n)]
    elim_root = -1
    stack = [(0, -1, -1)]
    while stack:
        start, ep, bridge = stack.pop()
        comp = [start]
        comp_par[start] = -1
        idx = 0
        while idx < len(comp):
            u = comp[idx]
            idx += 1
            for v in adj[u]:
                if not removed[v] and v != comp_par[u]:
                    comp_par[v] = u
                    comp.append(v)
        sz = len(comp)
        if sz == 1:
            u = comp[0]
            removed[u] = True
            if ep == -1:
                elim_root = u
            else:
                elim_ch[ep].append((u, bridge))
            continue
        for i in range(sz - 1, -1, -1):
            u = comp[i]
            s = 1
            for v in adj[u]:
                if not removed[v] and v != comp_par[u]:
                    s += sub_sz[v]
            sub_sz[u] = s
        best_u = comp[0]
        best_m = sz + 1
        for u in comp:
            mx = sz - sub_sz[u]
            for v in adj[u]:
                if not removed[v] and v != comp_par[u]:
                    if sub_sz[v] > mx:
                        mx = sub_sz[v]
            if mx < best_m:
                best_m = mx
                best_u = u
        removed[best_u] = True
        if ep == -1:
            elim_root = best_u
        else:
            elim_ch[ep].append((best_u, bridge))
        for v in adj[best_u]:
            if not removed[v]:
                stack.append((v, best_u, v))
    out_tokens = []
    emit = [(elim_root, None)]
    while emit:
        node, ans_tok = emit.pop()
        if ans_tok is not None:
            out_tokens.append(ans_tok)
        out_tokens.append(names[node])
        mom = parents[node]
        for child, br in elim_ch[node]:
            tok = "NEVER" if br == mom else names[br]
            emit.append((child, tok))
    return " ".join(out_tokens) + "\n"


def verify_certificate(inp, out):
    n, names, parents, weights, name_map = parse_input(inp)
    max_w = max(weights)
    tokens = parse_output_tokens(out)
    if not tokens:
        return False, 0, max_w, "empty output"
    if len(tokens) != 2 * n - 1:
        return False, 0, max_w, f"expected {2 * n - 1} tokens, got {len(tokens)}"
    adj = build_adj(n, parents)
    queried = [False] * n
    elim_par = [-1] * n
    elim_dep = [0] * n
    elim_ch = [[] for _ in range(n)]
    ans_to_child = [None] * n
    pos = 0
    root_tok = tokens[pos]
    pos += 1
    if root_tok not in name_map:
        return False, 0, max_w, f"invalid root witch {root_tok}"
    elim_root = name_map[root_tok]
    queried[elim_root] = True
    need = []
    for nb in adj[elim_root]:
        need.append(nb)
    ans_to_child[elim_root] = {}
    stack = [(elim_root, set(need), set())]
    while stack:
        node, expected_ans, seen_ans = stack[-1]
        if len(seen_ans) == len(expected_ans):
            stack.pop()
            continue
        if pos + 2 > len(tokens):
            return False, 0, max_w, "unexpected end of output"
        ans_tok = tokens[pos]
        next_tok = tokens[pos + 1]
        pos += 2
        if ans_tok == "NEVER":
            ans_node = parents[node]
            if ans_node == -1:
                return False, 0, max_w, f"NEVER impossible for root {names[node]}"
        else:
            if ans_tok not in name_map:
                return False, 0, max_w, f"unknown answer token {ans_tok}"
            ans_node = name_map[ans_tok]
            if parents[ans_node] != node:
                return False, 0, max_w, f"answer {ans_tok} is not a daughter of {names[node]} (use NEVER for mother)"
        if ans_node not in expected_ans:
            return False, 0, max_w, f"infeasible answer {ans_tok} for {names[node]}"
        if ans_node in seen_ans:
            return False, 0, max_w, f"duplicate answer {ans_tok} for {names[node]}"
        seen_ans.add(ans_node)
        if next_tok not in name_map:
            return False, 0, max_w, f"unknown witch token {next_tok}"
        child_node = name_map[next_tok]
        if queried[child_node]:
            return False, 0, max_w, f"witch {next_tok} queried more than once"
        queried[child_node] = True
        elim_par[child_node] = node
        elim_dep[child_node] = elim_dep[node] + 1
        elim_ch[node].append(child_node)
        ans_to_child[node][ans_node] = child_node
        child_need = set()
        for nb in adj[child_node]:
            if not queried[nb]:
                child_need.add(nb)
        ans_to_child[child_node] = {}
        stack.append((child_node, child_need, set()))
    if pos != len(tokens):
        return False, 0, max_w, "trailing tokens"
    if not all(queried):
        return False, 0, max_w, "some witch was never queried"
    order_by_dep = sorted(range(n), key=lambda u: elim_dep[u], reverse=True)
    dsu_par = list(range(n))
    active = [False] * n

    def find(x):
        r = x
        while dsu_par[r] != r:
            r = dsu_par[r]
        while dsu_par[x] != r:
            nxt = dsu_par[x]
            dsu_par[x] = r
            x = nxt
        return r

    for u in order_by_dep:
        active[u] = True
        expected_map = ans_to_child[u]
        merged = set()
        for nb in adj[u]:
            if not active[nb]:
                continue
            r = find(nb)
            if r == u:
                return False, 0, max_w, "cycle detected"
            exp_child = expected_map.get(nb)
            if exp_child is None or exp_child != r:
                return False, 0, max_w, f"answer mismatch at {names[u]} via {names[nb]}"
            if r in merged:
                return False, 0, max_w, f"duplicate component merge at {names[u]}"
            merged.add(r)
            dsu_par[r] = u
        if len(merged) != len(elim_ch[u]):
            return False, 0, max_w, f"disconnected elimination subtree under {names[u]}"
    cost = [0] * n
    for u in order_by_dep:
        mx = 0
        for c in elim_ch[u]:
            if cost[c] > mx:
                mx = cost[c]
        cost[u] = weights[u] + mx
    worst_t = cost[elim_root]
    return True, worst_t, max_w, "OK"


def exact_opt_small(n, parents, weights):
    adj = build_adj(n, parents)
    memo = {}

    def solve(mask):
        if mask in memo:
            return memo[mask]
        if mask & (mask - 1) == 0:
            v = mask.bit_length() - 1
            memo[mask] = weights[v]
            return weights[v]
        best = 10**30
        tmp = mask
        while tmp:
            lb = tmp & -tmp
            v = lb.bit_length() - 1
            tmp ^= lb
            rem = mask ^ lb
            mx = 0
            while rem:
                clb = rem & -rem
                st = [clb.bit_length() - 1]
                cm = clb
                rem ^= clb
                while st:
                    x = st.pop()
                    for y in adj[x]:
                        b = 1 << y
                        if rem & b:
                            rem ^= b
                            cm |= b
                            st.append(y)
                val = solve(cm)
                if val > mx:
                    mx = val
                    if weights[v] + mx >= best:
                        break
            if weights[v] + mx < best:
                best = weights[v] + mx
        memo[mask] = best
        return best

    return solve((1 << n) - 1)


def self_check_oracle():
    ok, worst_t, max_w, msg = verify_certificate(
        SAMPLE_INPUT,
        "Chloe Marie Suzie NEVER Marie NEVER Alice Betty Betty\n",
    )
    assert ok and worst_t == 50 and max_w == 30, (ok, worst_t, max_w, msg)
    ok2, _, _, _ = verify_certificate(
        SAMPLE_INPUT,
        "Alice Chloe Betty\n",
    )
    assert not ok2
    sample_out = oracle_unweighted_centroid(SAMPLE_INPUT)
    ok3, worst_t3, max_w3, msg3 = verify_certificate(SAMPLE_INPUT, sample_out)
    assert ok3 and max_w3 == 30, (ok3, worst_t3, max_w3, msg3)
    assert exact_opt_small(5, [-1, 0, 0, 2, 3], [20, 10, 10, 30, 10]) == 50
    tiny_in = make_case([-1], [42])
    assert verify_certificate(tiny_in, oracle_unweighted_centroid(tiny_in))[:3] == (True, 42, 42)


def make_random_tree(rng, n, mode="rand"):
    parents = [-1] * n
    if mode == "path":
        for i in range(1, n):
            parents[i] = i - 1
    elif mode == "star":
        for i in range(1, n):
            parents[i] = 0
    elif mode == "binary":
        for i in range(1, n):
            parents[i] = (i - 1) // 2
    elif mode == "caterpillar":
        spine = max(2, n // 2)
        for i in range(1, spine):
            parents[i] = i - 1
        for i in range(spine, n):
            parents[i] = rng.randrange(spine)
    elif mode == "shallow":
        for i in range(1, n):
            parents[i] = rng.randrange(min(i, max(1, n // 10)))
    elif mode == "deep":
        for i in range(1, n):
            lo = max(0, i - 4)
            parents[i] = rng.randint(lo, i - 1)
    else:
        for i in range(1, n):
            parents[i] = rng.randrange(i)
    return parents


def make_random_weights(rng, n, mode="unif"):
    if mode == "equal":
        v = rng.randint(1, MAX_WEIGHT)
        return [v] * n
    if mode == "small":
        return [rng.randint(1, 20) for _ in range(n)]
    if mode == "exp":
        return [min(MAX_WEIGHT, max(1, int(10 ** rng.uniform(0, 6)))) for _ in range(n)]
    if mode == "bimodal":
        return [MAX_WEIGHT if rng.random() < 0.1 else 1 for _ in range(n)]
    if mode == "alt":
        return [MAX_WEIGHT if i % 2 == 0 else 1 for i in range(n)]
    return [rng.randint(1, MAX_WEIGHT) for _ in range(n)]


def build_suite():
    self_check_oracle()
    suite = Suite(
        "CEBITO",
        oracle_unweighted_centroid,
        HERE,
        level=2,
        min_random_seeds=32,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )
    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "single_min", make_case([-1], [1]))
    suite.add("02_tiny", "single_max", make_case([-1], [MAX_WEIGHT]))
    suite.add("02_tiny", "two_nodes", make_case([-1, 0], [1, 2]))
    suite.add("02_tiny", "three_path", make_case([-1, 0, 1], [100, 1, 100]))
    suite.add("02_tiny", "three_star", make_case([-1, 0, 0], [1, 100, 100]))

    suite.add("03_boundary", "all_min_w_100", make_case([-1] + [i for i in range(99)], [1] * 100))
    suite.add("03_boundary", "all_max_w_100", make_case([-1] + [i for i in range(99)], [MAX_WEIGHT] * 100))
    suite.add("03_boundary", "heavy_root_1000", make_case([-1] + [i for i in range(999)], [MAX_WEIGHT] + [1] * 999))
    suite.add("03_boundary", "heavy_leaf_1000", make_case([-1] + [i for i in range(999)], [1] * 999 + [MAX_WEIGHT]))
    suite.add("03_boundary", "star_max_w_1000", make_case([-1] + [0] * 999, [1] + [MAX_WEIGHT] * 999))

    suite.add("04_structured", "binary_1023", make_case([-1] + [(i - 1) // 2 for i in range(1, 1023)], [10 + (i % 97) for i in range(1023)]))
    suite.add("04_structured", "caterpillar_1000", make_case(make_random_tree(random.Random(401), 1000, "caterpillar"), [1 + (i * 997) % MAX_WEIGHT for i in range(1000)]))
    suite.add("04_structured", "increasing_path_500", make_case([-1] + list(range(499)), [i + 1 for i in range(500)]))
    suite.add("04_structured", "decreasing_path_500", make_case([-1] + list(range(499)), [500 - i for i in range(500)]))
    suite.add("04_structured", "star_500_heavy_center", make_case([-1] + [0] * 499, [MAX_WEIGHT] + [1] * 499))

    suite.add("05_adversarial", "dec_tail_path_2000", make_case([-1] + list(range(1999)), [MAX_WEIGHT] + [2000 - i for i in range(1, 2000)]))
    suite.add("05_adversarial", "alt_extreme_path_2000", make_case([-1] + list(range(1999)), [MAX_WEIGHT if i % 2 == 0 else 1 for i in range(2000)]))
    suite.add("05_adversarial", "exp_step_path_2000", make_case([-1] + list(range(1999)), [min(MAX_WEIGHT, 1 << (i // 100)) for i in range(2000)]))
    suite.add("05_adversarial", "two_heavy_ends_2000", make_case([-1] + list(range(1999)), [MAX_WEIGHT, 1, MAX_WEIGHT] + [1] * 1997))
    suite.add("05_adversarial", "broom_2000", make_case([-1] + list(range(999)) + [999] * 1000, [1] * 999 + [MAX_WEIGHT] + [MAX_WEIGHT if i % 3 == 0 else 1 for i in range(1000)]))

    tree_modes = ["rand", "path", "star", "binary", "caterpillar", "shallow", "deep"]
    weight_modes = ["unif", "small", "exp", "bimodal", "alt", "equal"]
    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        tmode = tree_modes[seed % len(tree_modes)]
        wmode = weight_modes[seed % len(weight_modes)]
        parents = make_random_tree(rng, 200, tmode)
        weights = make_random_weights(rng, 200, wmode)
        suite.add("06_random", f"s{seed:02d}", make_case(parents, weights, name_offset=seed * 250), seed=seed)

    suite.add("07_exhaustive", "all_4_node_trees_eq", make_case([-1, 0, 1, 2], [5, 5, 5, 5]))
    suite.add("07_exhaustive", "p4_heavy_edges", make_case([-1, 0, 1, 2], [100, 1, 1, 100]))
    suite.add("07_exhaustive", "p4_heavy_mid", make_case([-1, 0, 1, 2], [1, 100, 100, 1]))
    suite.add("07_exhaustive", "p4_asym", make_case([-1, 0, 1, 2], [10, 30, 5, 40]))
    suite.add("07_exhaustive", "star4_asym", make_case([-1, 0, 0, 0], [50, 10, 80, 20]))
    suite.add("07_exhaustive", "fork5_asym", make_case([-1, 0, 0, 1, 2], [3, 70, 50, 2, 80]))
    suite.add("07_exhaustive", "p6_bimodal", make_case([-1, 0, 1, 2, 3, 4], [100, 1, 100, 1, 100, 1]))
    suite.add("07_exhaustive", "p7_trap", make_case([-1, 0, 1, 2, 3, 4, 5], [1, 90, 2, 95, 3, 85, 1]))

    rng_big = random.Random(8008)
    suite.add(
        "08_max_input",
        "rand_100k",
        make_case(make_random_tree(rng_big, MAX_TARGET_K, "rand"), [rng_big.randint(100000, MAX_WEIGHT) for _ in range(MAX_TARGET_K)]),
    )
    rng_out = random.Random(9009)
    suite.add(
        "09_max_output",
        "binary_100k",
        make_case([-1] + [(i - 1) // 2 for i in range(1, MAX_TARGET_K)], [rng_out.randint(100000, MAX_WEIGHT) for _ in range(MAX_TARGET_K)]),
    )

    suite.add("10_format", "crlf_extra_spaces", make_case([-1, 0, 0, 2, 3], [20, 10, 10, 30, 10], line_end="\r\n", extra_spaces=True, leading_blank=True), raw=True)
    suite.add("10_format", "tabs_no_trailing_nl", make_case([-1, 0, 1, 1, 3], [15, 25, 35, 5, 45], sep="\t", trailing_nl=False), raw=True)

    suite.add("11_state", "mirror_pair_100", make_case([-1, 0, 0] + [1 + (i % 2) for i in range(97)], [100000 if i % 5 == 0 else 7 for i in range(100)]))
    suite.add("11_state", "high_name_codes", make_case([-1, 0, 0, 1, 2, 3], [12, 34, 56, 78, 90, 11], names=["Zzzzz", "Zzzzy", "Zzzzx", "Zzzzw", "Zzzzv", "Zzzzu"]))

    suite.add("12_numeric", "sum_over_32bit_5000", make_case([-1] + list(range(4999)), [MAX_WEIGHT] * 5000))
    suite.add("12_numeric", "exact_1e6_and_1", make_case([-1] + [i // 2 for i in range(1, 2001)], [MAX_WEIGHT if i % 2 == 0 else 1 for i in range(2001)]))

    suite.add(
        "13_long_run",
        "caterpillar_100k",
        make_case(make_random_tree(random.Random(1313), MAX_TARGET_K, "caterpillar"), [MAX_WEIGHT if i % 3 == 0 else 1 + (i % 50) for i in range(MAX_TARGET_K)]),
    )
    suite.add(
        "14_extreme",
        "alt_chain_100k",
        make_case([-1] + list(range(MAX_TARGET_K - 1)), [MAX_WEIGHT if i % 2 == 0 else 1 for i in range(MAX_TARGET_K)]),
    )
    suite.add(
        "15_envelope",
        "crlf_tabs_no_eof",
        make_case([-1, 0, 1, 2, 3, 2, 5, 6], [MAX_WEIGHT, 1, MAX_WEIGHT, 1, 500000, 1, 999999, 1], sep="\t ", line_end="\r\n", trailing_nl=False),
        raw=True,
    )
    suite.add(
        "16_recursion",
        "deep_path_100k",
        make_case([-1] + list(range(MAX_TARGET_K - 1)), [100000 + (i * 9973) % 900000 for i in range(MAX_TARGET_K)]),
    )
    suite.add(
        "17_memory",
        "star_100k_maxw",
        make_case([-1] + [0] * (MAX_TARGET_K - 1), [MAX_WEIGHT] * MAX_TARGET_K),
    )
    suite.skip(
        "18_precision",
        "All witch chat times and total worst-case strategy times are integers in [1, 10^6] with no floating-point input or output formatting requirements.",
    )
    clustered_names = [f"Aaa{chr(97 + i // 26)}{chr(97 + i % 26)}" for i in range(676)]
    suite.add(
        "19_collision",
        "shared_prefix_676",
        make_case([-1] + [(i - 1) // 3 for i in range(1, 676)], [1 + (i * 1237) % MAX_WEIGHT for i in range(676)], names=clustered_names),
    )
    suite.add(
        "20_heuristic_trap",
        "alt_weighted_path_1000",
        make_case([-1] + list(range(999)), [MAX_WEIGHT if i % 2 == 0 else 1 for i in range(1000)]),
    )
    suite.add(
        "20_heuristic_trap",
        "heavy_pair_plus_tail",
        make_case([-1] + list(range(999)), [MAX_WEIGHT, 1, MAX_WEIGHT] + [1] * 997),
    )
    suite.add(
        "20_heuristic_trap",
        "dec_stair_1000",
        make_case([-1] + list(range(999)), [MAX_WEIGHT] + [1000 - i for i in range(1, 1000)]),
    )

    report = suite.write()
    print(f"generated {report['case_count']} cases total_in={report['total_input_bytes']}B total_out={report['total_output_bytes']}B")


if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "--verify":
        inp = Path(sys.argv[2]).read_text(encoding="utf-8")
        out = Path(sys.argv[3]).read_text(encoding="utf-8")
        ok, worst_t, max_w, msg = verify_certificate(inp, out)
        if not ok:
            print(f"INVALID {msg}")
            raise SystemExit(1)
        score = max_w / worst_t
        print(f"VALID T={worst_t} t={max_w} score={score:.6f}")
    elif len(sys.argv) >= 4 and sys.argv[1] == "--verify-exact":
        inp = Path(sys.argv[2]).read_text(encoding="utf-8")
        out = Path(sys.argv[3]).read_text(encoding="utf-8")
        ok, worst_t, max_w, msg = verify_certificate(inp, out)
        if not ok:
            print(f"INVALID {msg}")
            raise SystemExit(1)
        n, _, parents, weights, _ = parse_input(inp)
        opt = exact_opt_small(n, parents, weights)
        if worst_t != opt:
            print(f"SUBOPTIMAL got={worst_t} opt={opt}")
            raise SystemExit(1)
        print(f"OPTIMAL T={worst_t} opt={opt} score={max_w / worst_t:.6f}")
    else:
        build_suite()
