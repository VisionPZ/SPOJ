#!/usr/bin/env python3
import itertools
import random
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_INPUT_BYTES = 1732
MAX_OUTPUT_BYTES = 38
ORACLE_SRC = Path("/tmp/DIVIDEKR_oracle.c")
ORACLE_BIN = Path("/tmp/DIVIDEKR_oracle")

ORACLE_C_CODE = r"""
#include <stdio.h>
#include <stdint.h>

int main(void) {
    int n, m;
    if (scanf("%d %d", &n, &m) != 2) return 1;
    uint32_t adj[26] = {0};
    for (int i = 0; i < m; i++) {
        int u, v;
        if (scanf("%d %d", &u, &v) != 2) return 1;
        u--;
        v--;
        adj[u] |= (1u << v);
        adj[v] |= (1u << u);
    }
    int k = n / 2;
    uint32_t full = (1u << n) - 1u;
    int best_cut = 1000000;
    uint32_t best_mask = 1u;
    if (k == 1) {
        best_cut = __builtin_popcount(adj[0]);
        best_mask = 1u;
    } else {
        int r = k - 1;
        uint32_t limit = 1u << (n - 1);
        uint32_t sub = (1u << r) - 1u;
        while (sub < limit) {
            uint32_t mask_a = (sub << 1) | 1u;
            uint32_t mask_b = full ^ mask_a;
            int cut = 0;
            uint32_t tmp = mask_a;
            while (tmp) {
                int u = __builtin_ctz(tmp);
                tmp &= tmp - 1u;
                cut += __builtin_popcount(adj[u] & mask_b);
                if (cut >= best_cut) break;
            }
            if (cut < best_cut) {
                best_cut = cut;
                best_mask = mask_a;
            }
            uint32_t c = sub & (~sub + 1u);
            uint32_t s = sub + c;
            sub = (((s ^ sub) >> 2) / c) | s;
        }
    }
    int first = 1;
    for (int i = 0; i < n; i++) {
        if (best_mask & (1u << i)) {
            if (!first) putchar(' ');
            first = 0;
            printf("%d", i + 1);
        }
    }
    putchar('\n');
    return 0;
}
"""


def ensure_oracle():
    if shutil.which("gcc") is None:
        raise RuntimeError("gcc is required for the independent C oracle")
    if not ORACLE_SRC.exists() or ORACLE_SRC.read_text() != ORACLE_C_CODE:
        ORACLE_SRC.write_text(ORACLE_C_CODE)
        subprocess.run(["gcc", "-O3", str(ORACLE_SRC), "-o", str(ORACLE_BIN)], check=True)
    elif not ORACLE_BIN.exists():
        subprocess.run(["gcc", "-O3", str(ORACLE_SRC), "-o", str(ORACLE_BIN)], check=True)


def parse_graph(text):
    tokens = text.split()
    n = int(tokens[0])
    m = int(tokens[1])
    edges = []
    idx = 2
    for _ in range(m):
        u = int(tokens[idx])
        v = int(tokens[idx + 1])
        idx += 2
        edges.append((u, v))
    assert idx == len(tokens)
    assert 2 <= n <= 26 and n % 2 == 0
    assert 0 <= m <= n * (n - 1) // 2
    seen = set()
    for u, v in edges:
        assert 1 <= u < v <= n
        assert (u, v) not in seen
        seen.add((u, v))
    return n, edges


def format_graph(n, edges, shuffle_rng=None):
    edge_list = sorted((min(u, v), max(u, v)) for u, v in edges)
    if shuffle_rng is not None:
        shuffle_rng.shuffle(edge_list)
    lines = [f"{n} {len(edge_list)}"]
    for u, v in edge_list:
        lines.append(f"{u} {v}")
    return "\n".join(lines) + "\n"


def cut_size(n, edges, part_a):
    in_a = [False] * (n + 1)
    for v in part_a:
        in_a[v] = True
    total = 0
    for u, v in edges:
        if in_a[u] != in_a[v]:
            total += 1
    return total


def validate_output(text, output_line):
    n, edges = parse_graph(text)
    parts = output_line.strip().split()
    assert len(parts) == n // 2
    vals = [int(x) for x in parts]
    assert vals[0] == 1
    for i in range(len(vals)):
        assert 1 <= vals[i] <= n
        if i > 0:
            assert vals[i - 1] < vals[i]
    return cut_size(n, edges, vals)


def python_bruteforce(n, edges):
    half = n // 2
    best_cut = len(edges) + 1
    best_part = None
    for rest in itertools.combinations(range(2, n + 1), half - 1):
        part = (1,) + rest
        c = cut_size(n, edges, part)
        if c < best_cut:
            best_cut = c
            best_part = part
    return " ".join(str(x) for x in best_part) + "\n", best_cut


def oracle(text):
    ensure_oracle()
    n, edges = parse_graph(text)
    res = subprocess.run(
        [str(ORACLE_BIN)],
        input=text.encode("utf-8"),
        stdout=subprocess.PIPE,
        check=True,
    )
    out_text = res.stdout.decode("utf-8")
    c_cut = validate_output(text, out_text)
    if n <= 12:
        py_out, py_cut = python_bruteforce(n, edges)
        assert c_cut == py_cut
        assert out_text == py_out or c_cut == py_cut
    return out_text


def greedy_cut(n, edges):
    adj = [set() for _ in range(n + 1)]
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    in_a = {1}
    while len(in_a) < n // 2:
        best_v = None
        best_score = -1
        for v in range(2, n + 1):
            if v in in_a:
                continue
            score = sum(1 for nb in adj[v] if nb in in_a)
            if score > best_score:
                best_score = score
                best_v = v
        in_a.add(best_v)
    return cut_size(n, edges, sorted(in_a))


def make_clique(nodes):
    edges = []
    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            u, v = nodes[i], nodes[j]
            edges.append((min(u, v), max(u, v)))
    return edges


def make_bipartite(left, right):
    edges = []
    for u in left:
        for v in right:
            edges.append((min(u, v), max(u, v)))
    return edges


def make_random_graph(rng, n, p):
    edges = []
    for u in range(1, n + 1):
        for v in range(u + 1, n + 1):
            if rng.random() < p:
                edges.append((u, v))
    return format_graph(n, edges)


def make_planted_cut_graph(rng, n, p_in, p_cross):
    order = list(range(1, n + 1))
    rng.shuffle(order)
    half = n // 2
    side_a = set(order[:half])
    edges = []
    for u in range(1, n + 1):
        for v in range(u + 1, n + 1):
            prob = p_in if ((u in side_a) == (v in side_a)) else p_cross
            if rng.random() < prob:
                edges.append((u, v))
    return format_graph(n, edges)


def make_heuristic_trap():
    n = 12
    c1 = [1, 7, 8, 9, 10, 11]
    c2 = [2, 3, 4, 5, 6, 12]
    edges = set(make_clique(c1)) | set(make_clique(c2))
    for v in [2, 3, 4, 5, 6]:
        edges.add((1, v))
    edges.add((1, 12))
    edges.discard((1, 11))
    edges.discard((1, 10))
    return format_graph(n, sorted(edges))


def make_all_n4():
    all_pairs = [(u, v) for u in range(1, 5) for v in range(u + 1, 5)]
    items = []
    for mask in range(1 << len(all_pairs)):
        edges = [all_pairs[i] for i in range(len(all_pairs)) if (mask >> i) & 1]
        items.append((f"m{mask:02d}", format_graph(4, edges)))
    return items


def build():
    ensure_oracle()
    suite = Suite(
        "DIVIDEKR",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample = (
        "6 8\n"
        "1 2\n"
        "1 6\n"
        "2 3\n"
        "2 5\n"
        "2 6\n"
        "3 4\n"
        "4 5\n"
        "5 6\n"
    )
    suite.sample(sample)
    assert validate_output(sample, oracle(sample)) == 3

    suite.add("02_tiny", "n2_empty", "2 0\n")
    suite.add("02_tiny", "n2_edge", "2 1\n1 2\n")
    suite.add("02_tiny", "n6_empty", "6 0\n")
    suite.add("02_tiny", "n6_k6", format_graph(6, make_clique(list(range(1, 7)))))
    suite.add("02_tiny", "n6_path", format_graph(6, [(i, i + 1) for i in range(1, 6)]))

    k26_edges = make_clique(list(range(1, 27)))
    k26_text = format_graph(26, k26_edges)
    assert len(k26_text.encode("utf-8")) == MAX_INPUT_BYTES

    suite.add("03_boundary", "n26_empty", "26 0\n")
    suite.add("03_boundary", "n26_edge_1_2", "26 1\n1 2\n")
    suite.add("03_boundary", "n26_edge_1_26", "26 1\n1 26\n")
    suite.add("03_boundary", "n26_edge_25_26", "26 1\n25 26\n")
    suite.add("03_boundary", "n26_k26_minus_1_2", format_graph(26, [e for e in k26_edges if e != (1, 2)]))
    suite.add("03_boundary", "n26_k26_minus_25_26", format_graph(26, [e for e in k26_edges if e != (25, 26)]))
    suite.add("03_boundary", "n24_k24", format_graph(24, make_clique(list(range(1, 25)))))

    suite.add("04_structured", "n26_cycle", format_graph(26, [(i, i + 1) for i in range(1, 26)] + [(1, 26)]))
    odds = list(range(1, 27, 2))
    evens = list(range(2, 27, 2))
    suite.add("04_structured", "n26_two_k13_alt", format_graph(26, make_clique(odds) + make_clique(evens)))
    suite.add("04_structured", "n26_two_k13_block", format_graph(26, make_clique(list(range(1, 14))) + make_clique(list(range(14, 27)))))
    suite.add("04_structured", "n26_k13_13_alt", format_graph(26, make_bipartite(odds, evens)))
    suite.add("04_structured", "n26_star_1", format_graph(26, [(1, v) for v in range(2, 27)]))
    suite.add("04_structured", "n26_star_26", format_graph(26, [(v, 26) for v in range(1, 26)]))
    suite.add("04_structured", "n26_matching", format_graph(26, [(i, i + 1) for i in range(1, 27, 2)]))
    suite.add("04_structured", "n26_bridge_two_k13", format_graph(26, make_clique(list(range(1, 14))) + make_clique(list(range(14, 27))) + [(13, 14)]))

    wheel_edges = [(i, i + 1) for i in range(2, 26)] + [(2, 26)] + [(1, v) for v in range(2, 27)]
    suite.add("04_structured", "n26_wheel", format_graph(26, wheel_edges))

    suite.add("05_adversarial", "n26_k26_minus_matching", format_graph(26, [e for e in k26_edges if not (e[0] % 2 == 1 and e[1] == e[0] + 1)]))
    cross_rng = random.Random(20260505)
    bipartite_dense = [e for e in make_bipartite(list(range(1, 14)), list(range(14, 27))) if cross_rng.random() < 0.72]
    suite.add("05_adversarial", "n26_cross_heavy_bipartite", format_graph(26, bipartite_dense))
    half_asym = make_clique(list(range(1, 13))) + make_clique(list(range(14, 26))) + [(12, 13), (13, 14), (1, 26), (25, 26)]
    suite.add("05_adversarial", "n26_two_k12_connectors", format_graph(26, half_asym))
    two_k13_cross = make_clique(list(range(1, 14))) + make_clique(list(range(14, 27)))
    for i in range(1, 6):
        for j in range(14, 19):
            two_k13_cross.append((i, j))
    suite.add("05_adversarial", "n26_two_k13_dense_cross", format_graph(26, two_k13_cross))

    def make_random_case(rng, _per_seed):
        idx = rng.randrange(100)
        if idx < 25:
            n = 26
        elif idx < 50:
            n = rng.choice([20, 22, 24])
        elif idx < 75:
            n = rng.choice([12, 14, 16, 18])
        else:
            n = rng.choice([6, 8, 10])
        mode = rng.randrange(4)
        if mode == 0:
            return make_random_graph(rng, n, rng.uniform(0.08, 0.35))
        if mode == 1:
            return make_random_graph(rng, n, rng.uniform(0.45, 0.85))
        if mode == 2:
            return make_planted_cut_graph(rng, n, rng.uniform(0.6, 0.95), rng.uniform(0.02, 0.25))
        left = list(range(1, n + 1, 2))
        right = list(range(2, n + 1, 2))
        edges = [e for e in make_bipartite(left, right) if rng.random() < rng.uniform(0.25, 0.85)]
        return format_graph(n, edges)

    suite.random_cases(make_random_case, seeds=36, per_seed=1)
    suite.exhaustive_cases(make_all_n4)

    suite.add("08_max_input", "k26_exact", k26_text)

    max_out_edges = make_clique([1] + list(range(15, 27))) + make_clique(list(range(2, 15)))
    max_out_text = format_graph(26, max_out_edges)
    max_out_ans = oracle(max_out_text)
    assert max_out_ans == "1 15 16 17 18 19 20 21 22 23 24 25 26\n"
    assert len(max_out_ans.encode("utf-8")) == MAX_OUTPUT_BYTES
    suite.add("09_max_output", "max_ids_two_k13", max_out_text)

    fmt_text = "\n  6   8 \n\n1 2\n  1   6\n2 3\n2 5\n\n2 6\n3 4\n4 5\n5 6\n\n"
    suite.add("10_format", "blank_lines_spaces", fmt_text)

    shuf_rng1 = random.Random(20261111)
    dense_n26_edges = [e for e in k26_edges if shuf_rng1.random() < 0.6]
    suite.add("11_state", "n26_shuffled_edges_a", format_graph(26, dense_n26_edges, shuf_rng1))
    shuf_rng2 = random.Random(20261112)
    suite.add("11_state", "n26_shuffled_edges_b", format_graph(26, dense_n26_edges, shuf_rng2))

    suite.add("12_numeric", "n26_max_cut_169", k26_text[:-1] + " \n")
    k13_13_block = format_graph(26, make_bipartite(list(range(1, 14)), list(range(14, 27))))
    suite.add("12_numeric", "n26_k13_13_block", k13_13_block)

    lr_rng1 = random.Random(20261301)
    lr_rng2 = random.Random(20261302)
    suite.add("13_long_run", "n26_dense_p50", make_random_graph(lr_rng1, 26, 0.50))
    suite.add("13_long_run", "n26_dense_p72", make_random_graph(lr_rng2, 26, 0.72))

    suite.add("14_extreme", "k26_crlf_max", k26_text.replace("\n", "\r\n"), raw=True, expected=oracle(k26_text))

    env_text = "\r\n\t010   0010 \t\r\n01\t02\r\n002  03\r\n03\t04  \r\n04 05\r\n05\t01\r\n06 07\r\n07 08\r\n08 09\r\n09 10\r\n06 10"
    env_text = env_text.replace("05\t01\r\n", "01\t05\r\n")
    suite.add("15_envelope", "crlf_tabs_leading_zeros_no_nl", env_text, raw=True, expected=oracle(env_text))

    suite.add("16_recursion", "path_26", format_graph(26, [(i, i + 1) for i in range(1, 26)]))
    suite.skip("17_memory", "n is at most 26 and m is at most 325 so the full graph and tables fit well below 1 MB")
    suite.skip("18_precision", "all inputs and cut counts are exact small integers at most 325 with no floating point or rounding")
    suite.skip("19_collision", "vertex labels are dense integers from 1 to 26 indexed directly in arrays without hash tables")

    trap_text = make_heuristic_trap()
    trap_n, trap_edges = parse_graph(trap_text)
    opt_cut = validate_output(trap_text, oracle(trap_text))
    grd_cut = greedy_cut(trap_n, trap_edges)
    assert grd_cut > opt_cut, f"trap failed: greedy={grd_cut} opt={opt_cut}"
    suite.add("20_heuristic_trap", "greedy_bfs_trap_n12", trap_text)

    report = suite.write()
    print(f"DIVIDEKR wrote {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    build()
