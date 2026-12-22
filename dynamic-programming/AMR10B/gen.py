#!/usr/bin/env python3
from collections import deque
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT
while TOOLS != TOOLS.parent and not (TOOLS / "skills" / "spoj" / "tools").is_dir():
    TOOLS = TOOLS.parent
sys.path.insert(0, str(TOOLS / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


class ThompsonNfa:
    def __init__(self):
        self.edges = []
        self.eps = []

    def new_state(self):
        idx = len(self.edges)
        self.edges.append({})
        self.eps.append([])
        return idx

    def parse(self, text):
        pos = [0]

        def build():
            ch = text[pos[0]]
            pos[0] += 1
            if ch in ("a", "b"):
                start = self.new_state()
                end = self.new_state()
                self.edges[start].setdefault(ch, []).append(end)
                return start, end
            s1, e1 = build()
            op = text[pos[0]]
            if op == "*":
                pos[0] += 2
                start = self.new_state()
                end = self.new_state()
                self.eps[start].extend((s1, end))
                self.eps[e1].extend((s1, end))
                return start, end
            if op == "|":
                pos[0] += 1
                s2, e2 = build()
                pos[0] += 1
                start = self.new_state()
                end = self.new_state()
                self.eps[start].extend((s1, s2))
                self.eps[e1].append(end)
                self.eps[e2].append(end)
                return start, end
            s2, e2 = build()
            pos[0] += 1
            self.eps[e1].append(s2)
            return s1, e2

        start, end = build()
        return start, end


def thompson_distance(expr1, expr2):
    nfa1 = ThompsonNfa()
    s1, e1 = nfa1.parse(expr1)
    nfa2 = ThompsonNfa()
    s2, e2 = nfa2.parse(expr2)
    n2 = len(nfa2.edges)
    dist = [-1] * (len(nfa1.edges) * n2)
    start_id = s1 * n2 + s2
    target_id = e1 * n2 + e2
    dist[start_id] = 0
    dq = deque([start_id])
    eps1 = nfa1.eps
    eps2 = nfa2.eps
    ed1 = nfa1.edges
    ed2 = nfa2.edges
    while dq:
        node = dq.popleft()
        cur_d = dist[node]
        if node == target_id:
            return cur_d
        u, v = divmod(node, n2)
        for u2 in eps1[u]:
            nxt = u2 * n2 + v
            if dist[nxt] == -1 or cur_d < dist[nxt]:
                dist[nxt] = cur_d
                dq.appendleft(nxt)
        for v2 in eps2[v]:
            nxt = u * n2 + v2
            if dist[nxt] == -1 or cur_d < dist[nxt]:
                dist[nxt] = cur_d
                dq.appendleft(nxt)
        d1 = ed1[u]
        d2 = ed2[v]
        nxt_d = cur_d + 1
        for c1, targets1 in d1.items():
            for u2 in targets1:
                nxt_del = u2 * n2 + v
                if dist[nxt_del] == -1 or nxt_d < dist[nxt_del]:
                    dist[nxt_del] = nxt_d
                    dq.append(nxt_del)
                for c2, targets2 in d2.items():
                    cost = cur_d if c1 == c2 else nxt_d
                    for v2 in targets2:
                        nxt = u2 * n2 + v2
                        if dist[nxt] == -1 or cost < dist[nxt]:
                            dist[nxt] = cost
                            if cost == cur_d:
                                dq.appendleft(nxt)
                            else:
                                dq.append(nxt)
        for targets2 in d2.values():
            for v2 in targets2:
                nxt_ins = u * n2 + v2
                if dist[nxt_ins] == -1 or nxt_d < dist[nxt_ins]:
                    dist[nxt_ins] = nxt_d
                    dq.append(nxt_ins)
    raise AssertionError("unreachable target")


def assert_valid_regex(expr):
    assert 1 <= len(expr) <= 50
    pos = [0]

    def parse():
        assert pos[0] < len(expr)
        ch = expr[pos[0]]
        pos[0] += 1
        if ch in ("a", "b"):
            return
        assert ch == "("
        parse()
        assert pos[0] < len(expr)
        op = expr[pos[0]]
        if op == "*":
            pos[0] += 1
            assert pos[0] < len(expr) and expr[pos[0]] == ")"
            pos[0] += 1
            return
        if op == "|":
            pos[0] += 1
            parse()
            assert pos[0] < len(expr) and expr[pos[0]] == ")"
            pos[0] += 1
            return
        parse()
        assert pos[0] < len(expr) and expr[pos[0]] == ")"
        pos[0] += 1

    parse()
    assert pos[0] == len(expr)


def oracle(text):
    tokens = text.split()
    case_count = int(tokens[0])
    assert 1 <= case_count <= 100
    assert len(tokens) == 1 + 2 * case_count
    out_lines = []
    idx = 1
    for _ in range(case_count):
        expr1 = tokens[idx]
        expr2 = tokens[idx + 1]
        assert_valid_regex(expr1)
        assert_valid_regex(expr2)
        idx += 2
        out_lines.append(str(thompson_distance(expr1, expr2)))
    return "\n".join(out_lines) + "\n"


def enumerate_finite(expr):
    pos = [0]

    def build():
        ch = expr[pos[0]]
        pos[0] += 1
        if ch in ("a", "b"):
            return {ch}
        left = build()
        op = expr[pos[0]]
        if op == "*":
            raise ValueError("star not finite")
        if op == "|":
            pos[0] += 1
            right = build()
            pos[0] += 1
            return left | right
        right = build()
        pos[0] += 1
        return {a + b for a in left for b in right}

    return build()


def levenshtein(s1, s2):
    m = len(s1)
    n = len(s2)
    dp = list(range(n + 1))
    for i in range(1, m + 1):
        prev = dp[0]
        dp[0] = i
        c1 = s1[i - 1]
        for j in range(1, n + 1):
            cur = dp[j]
            cost = 0 if c1 == s2[j - 1] else 1
            dp[j] = min(dp[j] + 1, dp[j - 1] + 1, prev + cost)
            prev = cur
    return dp[n]


def finite_brute(expr1, expr2):
    lang1 = enumerate_finite(expr1)
    lang2 = enumerate_finite(expr2)
    return min(levenshtein(s1, s2) for s1 in lang1 for s2 in lang2)


def run_oracle_asserts():
    assert thompson_distance("((a|b)*)", "(a(b(aa)))") == 0
    assert thompson_distance("(a((ab)*))", "(a(b(((ab)b)b)))") == 2
    pairs = [
        ("((a|b)(a|b))", "(ab)"),
        ("((ab)|(ba))", "(aa)"),
        ("((a(b|a))(b|a))", "((ba)b)"),
        ("(((a|b)a)|((b|a)b))", "((aa)a)"),
    ]
    for e1, e2 in pairs:
        assert thompson_distance(e1, e2) == finite_brute(e1, e2)


def format_cases(pairs, trailing_blank=True, sep="\n\n", eol="\n", header_prefix=""):
    lines = [f"{header_prefix}{len(pairs)}{eol}"]
    for i, (e1, e2) in enumerate(pairs):
        lines.append(f"{e1}{eol}{e2}{eol}")
        if i + 1 < len(pairs) or trailing_blank:
            lines.append(eol)
    return "".join(lines)


def chain_expr(chars, mode="left"):
    expr = chars[0]
    if mode == "left":
        for ch in chars[1:]:
            expr = f"({expr}{ch})"
    else:
        for ch in reversed(chars[1:]):
            expr = f"({ch}{expr})"
    return expr


def wrap_stars(expr, count):
    for _ in range(count):
        expr = f"({expr}*)"
    return expr


def rand_expr_of_budget(rng, max_len, star_prob=0.25, union_prob=0.35):
    def gen(budget):
        if budget < 4:
            return rng.choice(("a", "b"))
        choices = ["leaf"]
        if budget >= 4:
            choices.append("concat")
            if rng.random() < star_prob * 2:
                choices.append("star")
        if budget >= 5 and rng.random() < union_prob * 2:
            choices.append("union")
        pick = rng.choice(choices)
        if pick == "leaf":
            return rng.choice(("a", "b"))
        if pick == "star":
            inner = gen(budget - 3)
            return f"({inner}*)"
        if pick == "union":
            rem = budget - 3
            if rem < 2:
                return rng.choice(("a", "b"))
            left_budget = rng.randint(1, rem - 1)
            right_budget = rem - left_budget
            return f"({gen(left_budget)}|{gen(right_budget)})"
        rem = budget - 2
        left_budget = rng.randint(1, rem - 1)
        right_budget = rem - left_budget
        return f"({gen(left_budget)}{gen(right_budget)})"

    while True:
        candidate = gen(max_len)
        if 1 <= len(candidate) <= max_len:
            return candidate


def pad_to_exact_50(rng, mode="mixed"):
    def make_exact(length):
        if length == 1:
            return rng.choice(("a", "b"))
        if length == 4:
            if rng.random() < 0.4:
                return f"({rng.choice(('a', 'b'))}*)"
            return f"({rng.choice(('a', 'b'))}{rng.choice(('a', 'b'))})"
        if length == 5:
            return f"({rng.choice(('a', 'b'))}|{rng.choice(('a', 'b'))})"
        if mode == "dense":
            if length == 50:
                a = rng.choice(("a", "b"))
                b = rng.choice(("a", "b"))
                expr = f"({a}|{b})"
                cur = 5
                while cur + 3 <= 50:
                    if rng.random() < 0.55:
                        expr = f"({expr}*)"
                    else:
                        c = rng.choice(("a", "b"))
                        expr = f"({expr}{c})" if rng.random() < 0.5 else f"({c}{expr})"
                    cur += 3
                return expr
        bad = (2, 3, 6)
        options = []
        if length - 3 >= 1 and (length - 3) not in bad:
            options.append("star")
        for l1 in range(1, length - 2):
            l2 = length - 2 - l1
            if l2 >= 1 and l1 not in bad and l2 not in bad:
                options.append(("concat", l1, l2))
        for l1 in range(1, length - 3):
            l2 = length - 3 - l1
            if l2 >= 1 and l1 not in bad and l2 not in bad:
                options.append(("union", l1, l2))
        pick = rng.choice(options)
        if pick == "star":
            return f"({make_exact(length - 3)}*)"
        kind, l1, l2 = pick
        if kind == "concat":
            return f"({make_exact(l1)}{make_exact(l2)})"
        return f"({make_exact(l1)}|{make_exact(l2)})"

    return make_exact(50)


def dense_star_union_50(seed):
    rng = random.Random(seed)
    atom1 = f"({rng.choice(('a', 'b'))}|{rng.choice(('a', 'b'))})"
    atom2 = f"({rng.choice(('a', 'b'))}|{rng.choice(('a', 'b'))})"
    base = f"(({atom1}*)({atom2}*))"
    cur = len(base)
    while cur + 3 <= 50:
        pick = rng.random()
        if pick < 0.45:
            base = f"({base}*)"
        elif pick < 0.72:
            base = f"({base}{rng.choice(('a', 'b'))})"
        else:
            base = f"({rng.choice(('a', 'b'))}{base})"
        cur += 3
    if len(base) == 49:
        base = base.replace(atom1, f"({rng.choice(('a', 'b'))}{rng.choice(('a', 'b'))})", 1)
    while len(base) < 50:
        base = f"({base}*)"
    if len(base) == 50:
        return base
    return pad_to_exact_50(rng, mode="dense")


def dense_union_chain_50(seed):
    rng = random.Random(seed)
    expr = f"({rng.choice(('a', 'b'))}|{rng.choice(('a', 'b'))})"
    while len(expr) + 4 <= 50:
        ch = rng.choice(("a", "b"))
        if rng.random() < 0.5:
            expr = f"({expr}|{ch})"
        else:
            expr = f"({ch}|{expr})"
    while len(expr) + 3 <= 50:
        if rng.random() < 0.65:
            expr = f"({expr}*)"
        else:
            ch = rng.choice(("a", "b"))
            expr = f"({expr}{ch})" if rng.random() < 0.5 else f"({ch}{expr})"
    if len(expr) != 50:
        expr = pad_to_exact_50(rng, mode="mixed")
    return expr


def max_dist_17_pair(rng):
    def build_17(ch):
        expr = ch
        for _ in range(16):
            if rng.random() < 0.5:
                expr = f"({expr}{ch})"
            else:
                expr = f"({ch}{expr})"
        return expr

    if rng.random() < 0.5:
        return build_17("a"), build_17("b")
    return build_17("b"), build_17("a")


def build_all_small_regexes():
    items = ["a", "b"]
    for c1 in ("a", "b"):
        items.append(f"({c1}*)")
        for c2 in ("a", "b"):
            items.append(f"({c1}{c2})")
    for c1 in ("a", "b"):
        for c2 in ("a", "b"):
            items.append(f"({c1}|{c2})")
    return items


def main():
    run_oracle_asserts()
    suite = Suite(
        "AMR10B",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=10304,
        max_output_bytes=300,
    )

    sample_text = "2\n((a|b)*)\n(a(b(aa)))\n\n(a((ab)*))\n(a(b(((ab)b)b)))\n\n\n"
    assert oracle(sample_text) == "0\n2\n"
    suite.add("01_sample", "sample", sample_text, raw=True, expected="0\n2\n")

    tiny_pairs = [
        ("a", "a"),
        ("a", "b"),
        ("b", "a"),
        ("b", "b"),
        ("(a*)", "a"),
        ("(a*)", "b"),
        ("(a*)", "(b*)"),
        ("(a|b)", "a"),
        ("(a|b)", "b"),
        ("(ab)", "(ba)"),
        ("(aa)", "(bb)"),
        ("(a*)", "(aa)"),
    ]
    for i, pair in enumerate(tiny_pairs):
        suite.add("02_tiny", f"t{i:02d}", format_cases([pair]))

    rng_b = random.Random(20261003)
    boundary_cases = [
        [("a", chain_expr("a" * 17, "left"))],
        [("a", chain_expr("b" * 17, "right"))],
        [(wrap_stars("a", 16), wrap_stars("b", 16))],
        [(wrap_stars("a", 16), chain_expr("b" * 17, "left"))],
        [(pad_to_exact_50(rng_b), "b")],
        [(pad_to_exact_50(rng_b), pad_to_exact_50(rng_b))],
        [("a", "a") for _ in range(100)],
        [("a", "b") for _ in range(100)],
    ]
    for i, pairs in enumerate(boundary_cases):
        suite.add("03_boundary", f"b{i:02d}", format_cases(pairs))

    structured_pairs = [
        (chain_expr("a" * 16), chain_expr("a" * 16)),
        (chain_expr("a" * 16), chain_expr("b" * 16)),
        (chain_expr("ab" * 8), chain_expr("ba" * 8)),
        (chain_expr("ab" * 8), chain_expr("ab" * 8)),
        (wrap_stars("(a|b)", 10), wrap_stars("(a|b)", 10)),
        ("(((a|a)|(a|a))|((a|a)|(a|a)))", "(((a|a)|(a|a))|((a|a)|(a|a)))"),
        ("(((a|a)|(a|a))|((a|a)|(a|a)))", "(((b|b)|(b|b))|((b|b)|(b|b)))"),
        (chain_expr("aaaaaaaabbbbbbbb"), chain_expr("bbbbbbbbaaaaaaaa")),
        ("((((a*)*)*)*)", "((((b*)*)*)*)"),
        ("(((ab)*)(a*))", "(((ba)*)(b*))"),
    ]
    suite.add("04_structured", "patterns", format_cases(structured_pairs))

    adv_pairs_1 = [(dense_star_union_50(100 + i), dense_star_union_50(500 + i)) for i in range(100)]
    adv_pairs_2 = [(dense_union_chain_50(900 + i), dense_union_chain_50(1300 + i)) for i in range(100)]
    adv_pairs_3 = [
        (
            "((((((a|b)(a|b))*)((a|b)*))*)((ab)*))",
            "((((((b|a)(b|a))*)((b|a)*))*)((ba)*))",
        )
        for _ in range(100)
    ]
    adv_pairs_4 = [
        (
            "((((a|(a|a))|(a|a))|((a|(a|a))|(a|a)))*)",
            "((((b|(b|b))|(b|b))|((b|(b|b))|(b|b)))*)",
        )
        for _ in range(100)
    ]
    suite.add("05_adversarial", "star_unions", format_cases(adv_pairs_1))
    suite.add("05_adversarial", "union_chains", format_cases(adv_pairs_2))
    suite.add("05_adversarial", "dense_products", format_cases(adv_pairs_3))
    suite.add("05_adversarial", "zero_star_cliques", format_cases(adv_pairs_4))

    def make_random_block(rng, count):
        pairs = []
        for _ in range(count):
            b1 = rng.choice((1, 4, 5, 10, 20, 35, 49, 50))
            b2 = rng.choice((1, 4, 5, 10, 20, 35, 49, 50))
            e1 = pad_to_exact_50(rng) if b1 == 50 else rand_expr_of_budget(rng, b1)
            e2 = pad_to_exact_50(rng) if b2 == 50 else rand_expr_of_budget(rng, b2)
            pairs.append((e1, e2))
        return format_cases(pairs)

    suite.random_cases(make_random_block, seeds=32, per_seed=60)

    small_all = build_all_small_regexes()
    all_pairs = [(e1, e2) for e1 in small_all for e2 in small_all]
    suite.add("07_exhaustive", "part0", format_cases(all_pairs[:72]))
    suite.add("07_exhaustive", "part1", format_cases(all_pairs[72:]))

    rng_max = random.Random(20260808)
    max_in_pairs = [(pad_to_exact_50(rng_max), pad_to_exact_50(rng_max)) for _ in range(100)]
    max_in_text = format_cases(max_in_pairs)
    assert len(max_in_text.encode("utf-8")) == 10304
    suite.add("08_max_input", "len50_x100", max_in_text)

    rng_out = random.Random(20260909)
    max_out_pairs = [max_dist_17_pair(rng_out) for _ in range(100)]
    max_out_text = format_cases(max_out_pairs)
    max_out_ans = oracle(max_out_text)
    assert len(max_out_ans.encode("utf-8")) == 300
    suite.add("09_max_output", "dist17_x100", max_out_text)

    fmt_pairs = [
        ("((a|b)*)", "(a(b(aa)))"),
        ("(a((ab)*))", "(a(b(((ab)b)b)))"),
        ("((aa)*)", "((bb)*)"),
    ]
    suite.add("10_format", "no_trailing_blank", format_cases(fmt_pairs, trailing_blank=False))
    suite.add("10_format", "extra_blank_lines", "3\n\n\n((a|b)*)\n(a(b(aa)))\n\n\n\n(a((ab)*))\n(a(b(((ab)b)b)))\n\n\n((aa)*)\n((bb)*)\n\n\n", raw=True, expected=oracle(format_cases(fmt_pairs)))
    suite.add("10_format", "spaces_around", " 3 \n  ((a|b)*)  \n  (a(b(aa))) \n \n (a((ab)*)) \n (a(b(((ab)b)b))) \n\n ((aa)*) \n ((bb)*) \n", raw=True, expected=oracle(format_cases(fmt_pairs)))

    rng_st = random.Random(20261111)
    state_pairs = []
    for i in range(100):
        if i % 4 == 0:
            state_pairs.append((dense_union_chain_50(2000 + i), dense_star_union_50(3000 + i)))
        elif i % 4 == 1:
            state_pairs.append(("a", "b"))
        elif i % 4 == 2:
            state_pairs.append(max_dist_17_pair(rng_st))
        else:
            state_pairs.append(("(a*)", "(b*)"))
    suite.add("11_state", "alternating_sizes", format_cases(state_pairs))

    numeric_pairs = [
        ("(a*)", "(b*)"),
        ("a", "b"),
        (chain_expr("a" * 9), chain_expr("b" * 9)),
        (chain_expr("a" * 10), chain_expr("b" * 10)),
        (chain_expr("a" * 16), chain_expr("b" * 16)),
        (chain_expr("a" * 17), chain_expr("b" * 17)),
        (chain_expr("a" * 17), "(a*)"),
        (chain_expr("a" * 17), "a"),
    ]
    suite.add("12_numeric", "answer_bounds", format_cases(numeric_pairs))

    long_pairs = [(dense_star_union_50(4000 + i), dense_union_chain_50(5000 + i)) for i in range(100)]
    suite.add("13_long_run", "dense_100", format_cases(long_pairs))

    extreme_pairs = []
    for i in range(100):
        if i < 50:
            extreme_pairs.append((dense_star_union_50(6000 + i), dense_star_union_50(7000 + i)))
        else:
            extreme_pairs.append((wrap_stars("a", 16), chain_expr("b" * 17)))
    suite.add("14_extreme", "combined_maxima", format_cases(extreme_pairs))

    env_pairs = [
        ("((a|b)*)", "(a(b(aa)))"),
        ("(a((ab)*))", "(a(b(((ab)b)b)))"),
        (chain_expr("a" * 17), chain_expr("b" * 17)),
    ]
    env_crlf = format_cases(env_pairs, trailing_blank=False, eol="\r\n", header_prefix="00")
    suite.add("15_envelope", "crlf_leading_zero_eof", env_crlf[:-2], raw=True, expected=oracle(format_cases(env_pairs)))
    env_tabs = "003\t\r\n\t((a|b)*)\t\r\n\t(a(b(aa)))\t\r\n\r\n\t(a((ab)*))\t\r\n\t(a(b(((ab)b)b)))\t\r\n\r\n" + f"\t{chain_expr('a' * 17)}\t\r\n\t{chain_expr('b' * 17)}\t"
    suite.add("15_envelope", "tabs_no_eol", env_tabs, raw=True, expected=oracle(format_cases(env_pairs)))

    rec_pairs = [
        (wrap_stars("a", 16), wrap_stars("b", 16)),
        (wrap_stars("a", 16), chain_expr("a" * 17, "left")),
        (wrap_stars("b", 16), chain_expr("a" * 17, "right")),
        (chain_expr("ab" * 8 + "a", "left"), chain_expr("ba" * 8 + "b", "right")),
        (wrap_stars("(a|b)", 15), chain_expr("b" * 17, "left")),
        (wrap_stars("(ab)", 15), wrap_stars("(ba)", 15)),
    ]
    suite.add("16_recursion", "depth_16", format_cases(rec_pairs))

    mem_pairs = [(dense_union_chain_50(8000 + i), dense_union_chain_50(9000 + i)) for i in range(100)]
    suite.add("17_memory", "max_nfa_closure", format_cases(mem_pairs))

    suite.skip(
        "18_precision",
        "AMR10B computes exact integer edit distances at most 17 over regexes of length at most 50 with no floating-point or large arithmetic.",
    )
    suite.skip(
        "19_collision",
        "AMR10B uses a two-letter alphabet with at most 18 NFA states per expression and performs no hashing or key deduplication.",
    )

    trap_pairs = [
        ("(a((ab)*))", "(a(b(((ab)b)b)))"),
        ("(a((ab)*))", "(((ab)b)(a((ba)*)))"),
        ("(((aa)*)(b(bb)))", "(b(a(aa)))"),
        ("(a(((ba)*)b))", "(b(((ab)*)a))"),
        ("((a|b)(a|b))", "((ab)|(ba))"),
        ("((ab)*)", "((ba)*)"),
        ("(((a*)|b)(a(a(aa))))", "((bb)(a(a(aa))))"),
        ("(((a(ab))*)(bb))", "((b(aa))(b((ba)*)))"),
        ("((b((aa)*))a)", "((a((bb)*))b)"),
        ("((a|((ab)b))((ba)*))", "(((ab)|(ba))(b((ab)*)))"),
    ]
    suite.add("20_heuristic_trap", "greedy_failures", format_cases(trap_pairs))

    suite.write()


if __name__ == "__main__":
    main()
