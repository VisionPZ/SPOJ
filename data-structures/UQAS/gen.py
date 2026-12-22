#!/usr/bin/env python3
import random
import string
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT
while TOOLS != TOOLS.parent and not (TOOLS / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    TOOLS = TOOLS.parent
sys.path.insert(0, str(TOOLS / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

SAMPLE_INPUT = """1
flies can fly.
flies are insects.
everything which can fly are animals.
are everything which can fly insects?
are flies animals?
can flies eat?
everything which can fly can eat.
can flies eat?
Bye!
"""

MAX_INPUT_BYTES = 24502504
MAX_OUTPUT_BYTES = 505892
ALPHABET = string.ascii_letters


def bfs_oracle(text):
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    pos = 0
    while pos < len(lines) and not lines[pos].strip():
        pos += 1
    total_cases = int(lines[pos].strip())
    pos += 1
    output_lines = []
    for case_idx in range(1, total_cases + 1):
        adj = {}
        nodes = set()
        answers = []
        while pos < len(lines):
            raw = lines[pos].strip()
            pos += 1
            if not raw:
                continue
            punct = raw[-1]
            if punct == "!":
                break
            tokens = raw[:-1].split()
            if punct == ".":
                if len(tokens) == 3:
                    src = ("N", tokens[0])
                    dst = ("N", tokens[2]) if tokens[1] == "are" else ("V", tokens[2])
                elif len(tokens) == 6:
                    src = ("V", tokens[3])
                    dst = ("V", tokens[5]) if tokens[4] == "can" else ("N", tokens[5])
                else:
                    raise ValueError(f"bad statement: {raw}")
                nodes.add(src)
                nodes.add(dst)
                adj.setdefault(src, set()).add(dst)
            elif punct == "?":
                if len(tokens) == 3:
                    src = ("N", tokens[1])
                    dst = ("N", tokens[2]) if tokens[0] == "are" else ("V", tokens[2])
                elif len(tokens) == 6:
                    src = ("V", tokens[4])
                    dst = ("V", tokens[5]) if tokens[0] == "can" else ("N", tokens[5])
                else:
                    raise ValueError(f"bad question: {raw}")
                if src == dst:
                    answers.append("Y")
                elif src not in nodes or dst not in nodes:
                    answers.append("M")
                else:
                    visited = {src}
                    queue = deque([src])
                    found = False
                    while queue:
                        cur = queue.popleft()
                        for nxt in adj.get(cur, ()):
                            if nxt == dst:
                                found = True
                                break
                            if nxt not in visited:
                                visited.add(nxt)
                                queue.append(nxt)
                        if found:
                            break
                    answers.append("Y" if found else "M")
            else:
                raise ValueError(f"bad line ending: {raw}")
        output_lines.append(f"Case #{case_idx}:")
        output_lines.append("".join(answers))
    return "\n".join(output_lines) + "\n"


def oracle(text):
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    pos = 0
    while pos < len(lines) and not lines[pos].strip():
        pos += 1
    total_cases = int(lines[pos].strip())
    pos += 1
    output_lines = []
    for case_idx in range(1, total_cases + 1):
        ids = {}
        reach = []
        answers = []
        while pos < len(lines):
            raw = lines[pos].strip()
            pos += 1
            if not raw:
                continue
            punct = raw[-1]
            if punct == "!":
                break
            tokens = raw[:-1].split()
            if punct == ".":
                if len(tokens) == 3:
                    src = ("N", tokens[0])
                    dst = ("N", tokens[2]) if tokens[1] == "are" else ("V", tokens[2])
                elif len(tokens) == 6:
                    src = ("V", tokens[3])
                    dst = ("V", tokens[5]) if tokens[4] == "can" else ("N", tokens[5])
                else:
                    raise ValueError(f"bad statement: {raw}")
                u = ids.get(src)
                if u is None:
                    u = len(reach)
                    ids[src] = u
                    reach.append(1 << u)
                v = ids.get(dst)
                if v is None:
                    v = len(reach)
                    ids[dst] = v
                    reach.append(1 << v)
                dst_bit = 1 << v
                if not (reach[u] & dst_bit):
                    src_bit = 1 << u
                    add_mask = reach[v]
                    for idx in range(len(reach)):
                        if reach[idx] & src_bit:
                            reach[idx] |= add_mask
            elif punct == "?":
                if len(tokens) == 3:
                    src = ("N", tokens[1])
                    dst = ("N", tokens[2]) if tokens[0] == "are" else ("V", tokens[2])
                elif len(tokens) == 6:
                    src = ("V", tokens[4])
                    dst = ("V", tokens[5]) if tokens[0] == "can" else ("N", tokens[5])
                else:
                    raise ValueError(f"bad question: {raw}")
                if src == dst:
                    answers.append("Y")
                else:
                    u = ids.get(src)
                    v = ids.get(dst)
                    if u is not None and v is not None and (reach[u] & (1 << v)):
                        answers.append("Y")
                    else:
                        answers.append("M")
            else:
                raise ValueError(f"bad line ending: {raw}")
        output_lines.append(f"Case #{case_idx}:")
        output_lines.append("".join(answers))
    return "\n".join(output_lines) + "\n"


def self_check():
    checks = [
        (SAMPLE_INPUT, "Case #1:\nMYMY\n"),
        (
            "1\nare Ghost Ghost?\ncan everything which can soar soar?\ncan Ghost Ghost?\nBye!\n",
            "Case #1:\nYYM\n",
        ),
        (
            "1\nfish are food.\nflies can fish.\nare flies food?\ncan flies fish?\nfish can fish.\ncan fish fish?\nEnd!\n",
            "Case #1:\nMYY\n",
        ),
        (
            "1\nare are can.\ncan can are.\neverything which can are can can.\n"
            "are are can?\ncan are are?\ncan everything which can are can?\n"
            "are everything which can can are?\ncan everything which can can are?\nDone!\n",
            "Case #1:\nYYYMM\n",
        ),
    ]
    for txt, exp in checks:
        assert bfs_oracle(txt) == exp
        assert oracle(txt) == exp
    rng = random.Random(42)
    for _ in range(20):
        txt = pack([make_random_dialogue(rng, 15, 15, 80, 6, overlap=True)])
        assert oracle(txt) == bfs_oracle(txt)


def fmt_stmt(src, dst):
    sk, sw = src
    dk, dw = dst
    if sk == "N" and dk == "N":
        return f"{sw} are {dw}."
    if sk == "N" and dk == "V":
        return f"{sw} can {dw}."
    if sk == "V" and dk == "V":
        return f"everything which can {sw} can {dw}."
    return f"everything which can {sw} are {dw}."


def fmt_query(src, dst):
    sk, sw = src
    dk, dw = dst
    if sk == "N" and dk == "N":
        return f"are {sw} {dw}?"
    if sk == "N" and dk == "V":
        return f"can {sw} {dw}?"
    if sk == "V" and dk == "V":
        return f"can everything which can {sw} {dw}?"
    return f"are everything which can {sw} {dw}?"


def pack(dialogues, ending="Bye!"):
    parts = [str(len(dialogues))]
    for lines in dialogues:
        parts.extend(lines)
        parts.append(ending)
    return "\n".join(parts) + "\n"


def rand_words(rng, count, min_len=1, max_len=10):
    seen = set()
    out = []
    while len(out) < count:
        ln = rng.randint(min_len, max_len)
        w = "".join(rng.choice(ALPHABET) for _ in range(ln))
        if w not in seen:
            seen.add(w)
            out.append(w)
    return out


def make_word_list(count, length=10, prefix=""):
    words = []
    for i in range(count):
        base = ""
        x = i
        body_len = length - len(prefix)
        for _ in range(body_len):
            base = ALPHABET[x % 52] + base
            x //= 52
        words.append(prefix + base)
    return words


def make_random_dialogue(rng, max_nouns=20, max_verbs=20, line_count=200, max_len=10, overlap=False):
    cap = 52 if max_len == 1 else max(max_nouns, max_verbs)
    n_cnt = rng.randint(1, min(max_nouns, cap))
    v_cnt = rng.randint(1, min(max_verbs, cap))
    nouns = rand_words(rng, n_cnt, 1, max_len)
    if overlap:
        verbs = list(nouns[: min(n_cnt, v_cnt)])
        if len(verbs) < v_cnt:
            extra = rand_words(rng, v_cnt + len(verbs), 1, max_len)
            for w in extra:
                if w not in verbs:
                    verbs.append(w)
                    if len(verbs) == v_cnt:
                        break
    else:
        verbs = rand_words(rng, v_cnt, 1, max_len)
    pool = [("N", w) for w in nouns] + [("V", w) for w in verbs]
    lines = []
    stmt_prob = rng.uniform(0.3, 0.7)
    for _ in range(line_count):
        src = rng.choice(pool)
        dst = rng.choice(pool)
        if rng.random() < stmt_prob:
            lines.append(fmt_stmt(src, dst))
        else:
            lines.append(fmt_query(src, dst))
    return lines


def make_chain_dialogue(n_count, v_count, word_len=4, reverse_queries=True):
    nouns = make_word_list(n_count, word_len, "N" if word_len > 1 else "")
    verbs = make_word_list(v_count, word_len, "V" if word_len > 1 else "")
    if word_len == 1:
        nouns = [ALPHABET[i] for i in range(n_count)]
        verbs = [ALPHABET[i] for i in range(v_count)]
    nodes = []
    for i in range(max(n_count, v_count)):
        if i < n_count:
            nodes.append(("N", nouns[i]))
        if i < v_count:
            nodes.append(("V", verbs[i]))
    lines = []
    for i in range(len(nodes) - 1):
        lines.append(fmt_stmt(nodes[i], nodes[i + 1]))
    for i in range(0, len(nodes), 2):
        lines.append(fmt_query(nodes[0], nodes[i]))
    if reverse_queries:
        for i in range(len(nodes) - 1, 0, -2):
            lines.append(fmt_query(nodes[i], nodes[0]))
    return lines[:1000]


def make_dense_dialogue(case_idx, line_count=1000, word_len=2, query_ratio=0.5):
    rng = random.Random(91000 + case_idx * 131)
    nouns = make_word_list(100, word_len, "")
    verbs = make_word_list(100, word_len, "")
    if word_len >= 4:
        nouns = make_word_list(100, word_len, "A")
        verbs = make_word_list(100, word_len, "B")
    pool = [("N", w) for w in nouns] + [("V", w) for w in verbs]
    lines = []
    edges_added = 0
    for step in range(line_count):
        if step < 199:
            lines.append(fmt_stmt(pool[step], pool[step + 1]))
            edges_added += 1
        elif step == 199 and case_idx % 2 == 0:
            lines.append(fmt_stmt(pool[199], pool[0]))
        elif rng.random() < query_ratio:
            lines.append(fmt_query(rng.choice(pool), rng.choice(pool)))
        else:
            u = rng.randint(0, 199)
            v = rng.randint(0, 199)
            if case_idx % 3 == 0 and step < 400:
                lines.append(fmt_stmt(pool[v], pool[u]))
            else:
                lines.append(fmt_stmt(pool[u], pool[v]))
    return lines


def make_max_input_case():
    verbs = make_word_list(100, 10, "V")
    dialogues = []
    for d in range(500):
        lines = []
        base = d % 100
        for i in range(1000):
            a = verbs[(base + i) % 100]
            b = verbs[(base + i + 1 + (i // 100)) % 100]
            if i % 2 == 0:
                lines.append(f"everything which can {a} can {b}.")
            else:
                lines.append(f"can everything which can {a} {b}?")
        dialogues.append(lines)
    return pack(dialogues, "Bye!")


def make_max_output_case():
    dialogues = []
    for d in range(500):
        if d % 4 == 0:
            lines = ["are a a?"] * 1000
        elif d % 4 == 1:
            lines = ["are a b?"] * 1000
        elif d % 4 == 2:
            lines = ["a are b."] + ["are a b?", "are b a?"] * 499 + ["are a b?"]
        else:
            lines = ["a can b."] + ["can a b?", "can b a?"] * 499 + ["can a b?"]
        dialogues.append(lines)
    return pack(dialogues, "!")


def make_long_run_case():
    dialogues = []
    for d in range(500):
        dialogues.append(make_dense_dialogue(d, line_count=1000, word_len=1 if d % 2 == 0 else 2, query_ratio=0.55) if d % 2 == 1 else
                         _make_fast_dense_nv(d))
    return pack(dialogues, "!")


def _make_fast_dense_nv(case_idx):
    rng = random.Random(82000 + case_idx * 97)
    nouns = make_word_list(100, 2, "")
    verbs = make_word_list(50, 2, "")
    pool = [("N", w) for w in nouns] + [("V", w) for w in verbs]
    lines = []
    for step in range(1000):
        if step < 149:
            lines.append(fmt_stmt(pool[step], pool[step + 1]))
        elif step == 149:
            lines.append(fmt_stmt(pool[149], pool[0]))
        elif step < 450:
            lines.append(fmt_stmt(pool[rng.randint(0, 99)], pool[rng.randint(0, 99)]))
        else:
            lines.append(fmt_query(pool[rng.randint(0, 99)], pool[rng.randint(0, 99)]))
    return lines


def make_extreme_case():
    nouns = make_word_list(100, 10, "N")
    verbs = make_word_list(100, 10, "V")
    pool = [("N", w) for w in nouns] + [("V", w) for w in verbs]
    dialogues = []
    for d in range(500):
        lines = []
        offset = d % 200
        for i in range(99):
            lines.append(f"everything which can {verbs[i]} can {verbs[i + 1]}.")
        lines.append(f"everything which can {verbs[99]} are {nouns[0]}.")
        for i in range(100):
            src = pool[(offset + i) % 200]
            dst = pool[(offset + i + 100) % 200]
            lines.append(fmt_stmt(src, dst))
        for i in range(800):
            u = (offset + i * 7) % 100
            v = (offset + i * 11 + 1) % 100
            if i % 4 == 0:
                lines.append(f"can everything which can {verbs[u]} {verbs[v]}?")
            elif i % 4 == 1:
                lines.append(f"are {nouns[u]} {nouns[v]}?")
            elif i % 4 == 2:
                lines.append(f"can everything which can {verbs[u]} {verbs[u]}?")
            else:
                lines.append(f"can {nouns[v]} {verbs[u]}?")
        dialogues.append(lines)
    return pack(dialogues, "Bye!")


def make_exhaustive_cases():
    cases = []
    words = ["a", "b"]
    nodes = [("N", w) for w in words] + [("V", w) for w in words]
    edges = [(u, v) for u in nodes for v in nodes if u != v]
    idx = 0
    for i in range(4):
        for j in range(i + 1, 4):
            lines = [fmt_stmt(nodes[i], nodes[j])]
            for u in nodes:
                for v in nodes:
                    lines.append(fmt_query(u, v))
            cases.append((f"one_edge_{idx:02d}", pack([lines])))
            idx += 1
    for step in range(8):
        e1 = edges[step]
        e2 = edges[(step * 5 + 3) % len(edges)]
        lines = [fmt_stmt(*e1), fmt_stmt(*e2)]
        for u in nodes:
            for v in nodes:
                lines.append(fmt_query(u, v))
        cases.append((f"two_edge_{step:02d}", pack([lines])))
    return cases


def main():
    self_check()
    suite = Suite(
        "UQAS",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "zero_questions", pack([["a are b."]]))
    suite.add("02_tiny", "single_tautology_noun", pack([["are a a?"]]))
    suite.add("02_tiny", "single_tautology_verb", pack([["can everything which can a a?"]]))
    suite.add("02_tiny", "single_unknown_query", pack([["can a b?"]]))
    suite.add("02_tiny", "single_cross_same_word", pack([["can a a?", "are everything which can a a?"]]))
    suite.add("02_tiny", "self_loop_stmt", pack([["a are a.", "everything which can a can a.", "are a a?", "can everything which can a a?"]]))
    suite.add("02_tiny", "one_char_end_line", pack([["x are y.", "are x y?"]], ending="!"))

    max_n = make_word_list(100, 10, "A")
    max_v = make_word_list(100, 10, "B")
    bnd_lines = []
    for i in range(99):
        bnd_lines.append(fmt_stmt(("N", max_n[i]), ("N", max_n[i + 1])))
        bnd_lines.append(fmt_stmt(("V", max_v[i]), ("V", max_v[i + 1])))
    bnd_lines.append(fmt_stmt(("N", max_n[99]), ("V", max_v[0])))
    bnd_lines.append(fmt_stmt(("V", max_v[99]), ("N", max_n[0])))
    for i in range(100):
        bnd_lines.append(fmt_query(("N", max_n[i]), ("V", max_v[i])))
        bnd_lines.append(fmt_query(("V", max_v[i]), ("N", max_n[i])))
    suite.add("03_boundary", "full_200_cycle_10char", pack([bnd_lines]))
    suite.add("03_boundary", "case_sensitivity", pack([[
        "A are b.", "a are B.", "Are a b?", "are a b?", "are A B?", "are A b?", "are a B?",
        "a can f.", "A can F.", "can a F?", "can A f?", "can a f?", "can A F?"
    ]]))
    bnd_t = [[fmt_stmt(("N", "a"), ("N", "b")), fmt_query(("N", "a"), ("N", "b"))] for _ in range(500)]
    suite.add("03_boundary", "t500_minimal", pack(bnd_t))
    suite.add("03_boundary", "exact_1000_lines", pack([
        [fmt_stmt(("N", max_n[i % 100]), ("N", max_n[(i + 1) % 100])) for i in range(100)]
        + [fmt_query(("N", max_n[i % 100]), ("N", max_n[(i + 50) % 100])) for i in range(900)]
    ]))
    suite.add("03_boundary", "max_len_10_all_z", pack([[
        "ZZZZZZZZZZ are zzzzzzzzzz.",
        "everything which can zzzzzzzzzz can ZZZZZZZZZZ.",
        "zzzzzzzzzz can zzzzzzzzzz.",
        "are ZZZZZZZZZZ zzzzzzzzzz?",
        "can everything which can zzzzzzzzzz ZZZZZZZZZZ?",
        "can ZZZZZZZZZZ ZZZZZZZZZZ?",
        "are everything which can ZZZZZZZZZZ zzzzzzzzzz?"
    ]]))

    suite.add("04_structured", "forward_chain_only", pack([make_chain_dialogue(100, 100, 4, reverse_queries=True)]))
    star_lines = [fmt_stmt(("N", "center"), ("N", max_n[i])) for i in range(1, 100)]
    star_lines += [fmt_stmt(("N", "center"), ("V", max_v[i])) for i in range(100)]
    star_lines += [fmt_query(("N", "center"), ("N", max_n[i])) for i in range(1, 100)]
    star_lines += [fmt_query(("N", max_n[i]), ("N", "center")) for i in range(1, 100)]
    star_lines += [fmt_query(("N", max_n[1]), ("N", max_n[2]))]
    suite.add("04_structured", "star_out", pack([star_lines]))
    in_star = [fmt_stmt(("N", max_n[i]), ("N", "sink")) for i in range(1, 100)]
    in_star += [fmt_stmt(("V", max_v[i]), ("N", "sink")) for i in range(100)]
    in_star += [fmt_query(("V", max_v[i]), ("N", "sink")) for i in range(100)]
    in_star += [fmt_query(("N", "sink"), ("V", max_v[i])) for i in range(100)]
    suite.add("04_structured", "star_in", pack([in_star]))
    bipartite = []
    for i in range(50):
        bipartite.append(fmt_stmt(("N", max_n[i]), ("V", max_v[i])))
        bipartite.append(fmt_stmt(("V", max_v[i]), ("N", max_n[i + 50])))
    for i in range(50):
        bipartite.append(fmt_query(("N", max_n[i]), ("N", max_n[i + 50])))
        bipartite.append(fmt_query(("N", max_n[i]), ("N", max_n[(i + 1) % 50 + 50])))
    suite.add("04_structured", "alternating_nv", pack([bipartite]))
    dup_lines = ["a are b."] * 200 + ["b are c."] * 200 + ["are a c?", "are c a?"] * 100
    suite.add("04_structured", "duplicate_edges", pack([dup_lines]))

    adv_scc = []
    for i in range(99):
        adv_scc.append(fmt_stmt(("N", max_n[i]), ("N", max_n[i + 1])))
        adv_scc.append(fmt_stmt(("V", max_v[i]), ("V", max_v[i + 1])))
    adv_scc.append(fmt_stmt(("N", max_n[99]), ("V", max_v[0])))
    for q in range(100):
        adv_scc.append(fmt_query(("N", max_n[q]), ("V", max_v[99 - q])))
    adv_scc.append(fmt_stmt(("V", max_v[99]), ("N", max_n[0])))
    for q in range(100):
        adv_scc.append(fmt_query(("V", max_v[q]), ("N", max_n[99 - q])))
    suite.add("05_adversarial", "scc_late_merge", pack([adv_scc]))
    adv_interleave = []
    for i in range(100):
        adv_interleave.append(fmt_stmt(("N", max_n[i]), ("V", max_v[i])))
        adv_interleave.append(fmt_query(("N", max_n[0]), ("V", max_v[i])))
        if i > 0:
            adv_interleave.append(fmt_stmt(("V", max_v[i - 1]), ("N", max_n[i])))
            adv_interleave.append(fmt_query(("N", max_n[0]), ("V", max_v[i])))
    suite.add("05_adversarial", "online_chain_merge", pack([adv_interleave]))
    adv_diamonds = []
    for i in range(49):
        a = ("N", max_n[2 * i])
        b = ("V", max_v[2 * i])
        c = ("V", max_v[2 * i + 1])
        d = ("N", max_n[2 * i + 2])
        adv_diamonds.extend([fmt_stmt(a, b), fmt_stmt(a, c), fmt_stmt(b, d), fmt_stmt(c, d)])
    for i in range(0, 98, 2):
        adv_diamonds.append(fmt_query(("N", max_n[0]), ("N", max_n[i])))
        adv_diamonds.append(fmt_query(("N", max_n[i]), ("N", max_n[0])))
    suite.add("05_adversarial", "diamond_chain", pack([adv_diamonds]))
    adv_kw = [
        "are are can.",
        "can are everything.",
        "everything which can everything are which.",
        "which can are.",
        "are are which?",
        "can which are?",
        "can everything which can everything are?",
        "are everything which can are are?",
        "everything which can are can can.",
        "can everything which can are can?",
        "are are are?",
        "can everything which can can can?",
    ]
    suite.add("05_adversarial", "keywords_as_words", pack([adv_kw]))

    def make_rand_block(rng, per_seed):
        dialogues = []
        target_lines = max(per_seed, 200)
        used = 0
        while used < target_lines:
            ln = rng.randint(10, 60)
            dialogues.append(
                make_random_dialogue(
                    rng,
                    max_nouns=rng.choice([3, 10, 30, 100]),
                    max_verbs=rng.choice([3, 10, 30, 100]),
                    line_count=ln,
                    max_len=rng.choice([1, 3, 10]),
                    overlap=rng.random() < 0.5,
                )
            )
            used += ln
        return pack(dialogues, rng.choice(["Bye!", "See you!", "End!", "!"]))

    suite.random_cases(make_rand_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive_cases)

    suite.add("08_max_input", "t500_max_bytes", make_max_input_case())
    suite.add("09_max_output", "t500_max_out", make_max_output_case())

    fmt_text = (
        "1\n"
        "flies can fly.\r\n"
        "flies are insects.\n"
        "everything which can fly are animals.\r\n"
        "are everything which can fly insects?\n"
        "are flies animals?\n"
        "Bye!\r\n"
    )
    suite.add("10_format", "crlf_mixed", fmt_text, raw=True, expected="Case #1:\nMY\n")
    suite.add(
        "10_format",
        "extra_spaces_blank_lines",
        "2\n\n  cat   are   pet.  \n\n\tpet can purr.\n  can cat purr?  \n  Bye!  \n\n\ndog are pet.\n\nare dog pet?\nThank you!\n",
    )
    suite.add("10_format", "multiple_exclamation_words", pack([["a are b.", "are a b?"]], ending="Goodbye my friend!"))

    mixed_state = [
        ["a are b.", "b are c.", "are a c?"],
        ["are a c?", "a are b.", "are a c?", "are b c?"],
        ["a are b.", "b are c.", "are a c?"],
        ["c are d.", "are a d?", "are c d?"],
    ]
    suite.add("11_state", "no_leak_between_cases", pack(mixed_state))
    suite.add("11_state", "empty_after_dense", pack([make_dense_dialogue(7, 250, 3, 0.3), ["are a b?", "can a b?"]]))

    num_lines = [
        "are zzzzzzzzzz ZZZZZZZZZZ?",
        "zzzzzzzzzz are ZZZZZZZZZZ.",
        "are zzzzzzzzzz ZZZZZZZZZZ?",
        "are ZZZZZZZZZZ zzzzzzzzzz?",
        "can everything which can zzzzzzzzzz ZZZZZZZZZZ?",
        "everything which can ZZZZZZZZZZ can zzzzzzzzzz.",
        "can everything which can ZZZZZZZZZZ zzzzzzzzzz?",
        "can everything which can zzzzzzzzzz ZZZZZZZZZZ?",
    ]
    suite.add("12_numeric", "max_alphabet_codes", pack([num_lines]))
    num_t = [["are a a?"] for _ in range(500)]
    suite.add("12_numeric", "t_equals_500_counter", pack(num_t))

    suite.add("13_long_run", "t500_dense_closure", make_long_run_case())
    suite.add("14_extreme", "t500_max_combined", make_extreme_case())

    env_no_nl = "1\na are b.\nare a b?\nBye!"
    suite.add("15_envelope", "no_trailing_newline", env_no_nl, raw=True, expected="Case #1:\nY\n")
    env_leading_zero = "001\r\n  a\tare\tb. \r\n\tare\ta\tb?\r\n\tBye!\r\n"
    suite.add("15_envelope", "leading_zero_tabs_crlf", env_leading_zero, raw=True, expected="Case #1:\nY\n")
    env_space_before_punct = "1\na are b .\nare a b ?\nBye !\n"
    suite.add("15_envelope", "space_before_punct", env_space_before_punct, raw=True, expected="Case #1:\nY\n")
    env_trailing_t_spaces = "  2   \n\na can b.\ncan a b?\n!\n  b are c. \n\nare b c?\n! \n"
    suite.add("15_envelope", "trailing_t_spaces_blank_sep", env_trailing_t_spaces, raw=True, expected="Case #1:\nY\nCase #2:\nY\n")
    env_long_end = "1\naaaaaaaaaa are bbbbbbbbbb.\nare aaaaaaaaaa bbbbbbbbbb?\n" + ("Bye" * 10) + "!\n"
    suite.add("15_envelope", "long_bye_token", env_long_end, raw=True, expected="Case #1:\nY\n")

    suite.add("16_recursion", "depth_200_chain", pack([make_chain_dialogue(100, 100, 6, reverse_queries=True)]))
    suite.add("17_memory", "t50_full_200_dense", pack([make_dense_dialogue(d, 1000, 4, 0.25) for d in range(50)]))
    suite.skip(
        "18_precision",
        "Every input is Latin words, punctuation, and integer T <= 500; every answer is exact boolean Y or M with no floating-point arithmetic.",
    )

    col_words = []
    for i in range(100):
        base = "aaaaaaaaa" if i < 52 else "AAAAAAAAA"
        col_words.append(base + ALPHABET[i % 52])
    col_lines = []
    for i in range(99):
        col_lines.append(fmt_stmt(("N", col_words[i]), ("N", col_words[i + 1])))
        col_lines.append(fmt_stmt(("V", col_words[i]), ("V", col_words[i + 1])))
    col_lines.append(fmt_stmt(("N", col_words[0]), ("V", col_words[50])))
    for i in range(100):
        col_lines.append(fmt_query(("N", col_words[0]), ("N", col_words[i])))
        col_lines.append(fmt_query(("N", col_words[i]), ("N", col_words[0])))
        col_lines.append(fmt_query(("V", col_words[0]), ("N", col_words[i])))
    suite.add("19_collision", "near_identical_and_shared_nv", pack([col_lines]))

    trap_lines = [
        "fish are food.",
        "shark can fish.",
        "are shark food?",
        "can shark fish?",
        "are fish fish?",
        "can fish fish?",
        "everything which can fish are wet.",
        "are shark wet?",
        "are food shark?",
        "run are sprint.",
        "everything which can sprint can move.",
        "are everything which can run move?",
        "can sprint move?",
        "are everything which can run run?",
        "can everything which can run run?",
        "cat are dog.",
        "dog are cat.",
        "are cat dog?",
        "are dog cat?",
        "cat are pet.",
        "are dog pet?",
        "are pet dog?",
    ]
    suite.add("20_heuristic_trap", "namespace_direction_cycle_traps", pack([trap_lines]))

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, total={report['total_input_bytes'] + report['total_output_bytes']}B "
        f"max_in={report['max_input_bytes']}B max_out={report['max_output_bytes']}B"
    )


if __name__ == "__main__":
    main()
