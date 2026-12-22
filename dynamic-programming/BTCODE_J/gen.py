#!/usr/bin/env python3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MOD = 1_000_000_007

TILE_SHAPES = (
    ((0, 0), (0, 1), (1, 0), (1, 1)),
    ((0, 0), (0, 1)),
    ((0, 0), (1, 0)),
    ((0, 0), (0, 1), (1, 0)),
    ((0, 0), (0, 1), (1, 1)),
    ((0, 0), (1, 0), (1, 1)),
    ((0, 0), (1, -1), (1, 0)),
    ((0, 0),),
)


def is_valid_coloring(cols, grid):
    seen = [[False] * cols for _ in range(2)]
    for start_r in range(2):
        for start_c in range(cols):
            if seen[start_r][start_c]:
                continue
            color = grid[start_r][start_c]
            stack = [(start_r, start_c)]
            seen[start_r][start_c] = True
            min_c = start_c
            max_c = start_c
            while stack:
                cr, cc = stack.pop()
                if cc < min_c:
                    min_c = cc
                if cc > max_c:
                    max_c = cc
                if max_c - min_c > 1:
                    return False
                for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nr = cr + dr
                    nc = cc + dc
                    if 0 <= nr < 2 and 0 <= nc < cols and not seen[nr][nc] and grid[nr][nc] == color:
                        seen[nr][nc] = True
                        stack.append((nr, nc))
    return True


def brute_component_count(cols, colors):
    total = colors ** (2 * cols)
    grid = [[0] * cols for _ in range(2)]
    count = 0
    for code in range(total):
        x = code
        for c in range(cols):
            grid[0][c] = x % colors
            x //= colors
            grid[1][c] = x % colors
            x //= colors
        if is_valid_coloring(cols, grid):
            count += 1
    return count % MOD


def canonical_state(c0, c1, f0, f1):
    mapping = {}
    nxt = 0
    out = []
    for color in (c0, c1):
        if color is None:
            out.append(None)
        else:
            if color not in mapping:
                mapping[color] = nxt
                nxt += 1
            out.append(mapping[color])
    return (out[0], out[1], f0, f1)


def mul_mat(left, right):
    size = len(left)
    prod = [[0] * size for _ in range(size)]
    for i in range(size):
        li = left[i]
        pi = prod[i]
        for p in range(size):
            lip = li[p]
            if lip:
                rp = right[p]
                for j in range(size):
                    pi[j] = (pi[j] + lip * rp[j]) % MOD
    return prod


def build_powers_for_k(colors):
    states = {}
    state_list = []

    def get_id(st):
        if st not in states:
            states[st] = len(state_list)
            state_list.append(st)
        return states[st]

    get_id((None, None, False, False))
    rows = []
    idx = 0
    while idx < len(state_list):
        c0, c1, f0, f1 = state_list[idx]
        grid = [
            [c0 if not f0 else -9, c0 if f0 else -1, -1, -1],
            [c1 if not f1 else -9, c1 if f1 else -1, -1, -1],
        ]
        edge = {}

        def dfs(weight):
            if weight == 0:
                return
            row = -1
            if grid[0][1] == -1:
                row = 0
            elif grid[1][1] == -1:
                row = 1
            if row == -1:
                nf0 = grid[0][2] != -1
                nf1 = grid[1][2] != -1
                nc0 = grid[0][2] if nf0 else grid[0][1]
                nc1 = grid[1][2] if nf1 else grid[1][1]
                nxt_state = canonical_state(nc0, nc1, nf0, nf1)
                nxt_id = get_id(nxt_state)
                edge[nxt_id] = (edge.get(nxt_id, 0) + weight) % MOD
                return
            for shape in TILE_SHAPES:
                cells = []
                valid = True
                for dc, dr in shape:
                    nc = 1 + dc
                    nr = row + dr
                    if nr < 0 or nr >= 2 or nc < 1 or nc >= 4 or grid[nr][nc] != -1:
                        valid = False
                        break
                    cells.append((nr, nc))
                if not valid:
                    continue
                cell_set = set(cells)
                forbid = set()
                for nr, nc in cells:
                    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        ar = nr + dr
                        ac = nc + dc
                        if 0 <= ar < 2 and 0 <= ac < 4 and (ar, ac) not in cell_set:
                            val = grid[ar][ac]
                            if val is not None and val >= 0:
                                forbid.add(val)
                visible = set()
                for gr in range(2):
                    for gc in range(4):
                        val = grid[gr][gc]
                        if val is not None and val >= 0:
                            visible.add(val)
                for col_id in visible:
                    if col_id in forbid:
                        continue
                    for nr, nc in cells:
                        grid[nr][nc] = col_id
                    dfs(weight)
                    for nr, nc in cells:
                        grid[nr][nc] = -1
                new_choices = colors - len(visible)
                if new_choices > 0:
                    fresh = 0
                    while fresh in visible:
                        fresh += 1
                    for nr, nc in cells:
                        grid[nr][nc] = fresh
                    dfs((weight * new_choices) % MOD)
                    for nr, nc in cells:
                        grid[nr][nc] = -1

        dfs(1)
        rows.append(edge)
        idx += 1

    size = len(state_list)
    mat = [[0] * size for _ in range(size)]
    for i, edge in enumerate(rows):
        for j, w in edge.items():
            mat[i][j] = w
    accept = [i for i, (_, _, f0, f1) in enumerate(state_list) if not f0 and not f1]
    powers = [mat]
    for _ in range(30):
        powers.append(mul_mat(powers[-1], powers[-1]))
    return accept, powers


POW_CACHE = {}


def solve_pair(cols, colors):
    if cols == 0:
        return 0
    if colors == 1:
        return 1 if cols <= 2 else 0
    if colors not in POW_CACHE:
        POW_CACHE[colors] = build_powers_for_k(colors)
    accept, powers = POW_CACHE[colors]
    size = len(powers[0])
    vec = [0] * size
    vec[0] = 1
    exp = cols
    bit = 0
    while exp > 0:
        if exp & 1:
            mat = powers[bit]
            nxt = [0] * size
            for i in range(size):
                vi = vec[i]
                if vi:
                    ri = mat[i]
                    for j in range(size):
                        nxt[j] = (nxt[j] + vi * ri[j]) % MOD
            vec = nxt
        exp >>= 1
        bit += 1
    total = 0
    for idx in accept:
        total = (total + vec[idx]) % MOD
    return total


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    test_count = int(tokens[0])
    lines = []
    pos = 1
    for _ in range(test_count):
        if pos + 1 >= len(tokens):
            break
        cols = int(tokens[pos])
        colors = int(tokens[pos + 1])
        pos += 2
        lines.append(str(solve_pair(cols, colors)))
    return "\n".join(lines) + ("\n" if lines else "")


def fmt_cases(pairs):
    return f"{len(pairs)}\n" + "\n".join(f"{n} {k}" for n, k in pairs) + "\n"


def sanity_check_oracle():
    assert solve_pair(1, 1) == 1
    assert solve_pair(1, 2) == 4
    assert solve_pair(2, 1) == 1
    assert solve_pair(3, 1) == 0
    for cols in range(1, 6):
        for colors in range(1, 4):
            assert solve_pair(cols, colors) == brute_component_count(cols, colors)
    for cols in range(1, 5):
        assert solve_pair(cols, 4) == brute_component_count(cols, 4)


def main():
    sanity_check_oracle()
    suite = Suite(
        "BTCODE_J",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=5 + 1000 * 16,
        max_output_bytes=1000 * 11,
    )

    suite.sample("2\n1 1\n1 2\n")

    suite.add("02_tiny", "t1_n1_k1", fmt_cases([(1, 1)]))
    suite.add("02_tiny", "t1_n1_k2", fmt_cases([(1, 2)]))
    suite.add("02_tiny", "t1_n2_k1", fmt_cases([(2, 1)]))
    suite.add("02_tiny", "t1_n3_k1", fmt_cases([(3, 1)]))
    suite.add("02_tiny", "t1_n1_k1000", fmt_cases([(1, 1000)]))
    suite.add("02_tiny", "t1_n2_k1000", fmt_cases([(2, 1000)]))
    suite.add("02_tiny", "t1_n3_k2", fmt_cases([(3, 2)]))

    b_small = [(n, k) for n in (1, 2, 3, 4, 5) for k in (1, 2, 3, 999, 1000)]
    suite.add("03_boundary", "small_nk_edges", fmt_cases(b_small))
    b_large = [(n, k) for n in (999999998, 999999999, 1000000000) for k in (1, 2, 3, 999, 1000)]
    suite.add("03_boundary", "large_n_edges", fmt_cases(b_large))
    pow2 = []
    for p in range(1, 30):
        base = 1 << p
        for d in (-1, 0, 1):
            val = base + d
            if 1 <= val <= 1_000_000_000:
                pow2.append((val, 2 + (p % 999)))
    suite.add("03_boundary", "powers_of_two", fmt_cases(pow2))
    suite.add("03_boundary", "k_transitions", fmt_cases([(100, k) for k in (1, 2, 3, 4, 5, 10, 50, 998, 999, 1000)]))

    suite.add("04_structured", "all_equal_max", fmt_cases([(1000000000, 1000)] * 200))
    suite.add("04_structured", "sorted_n_inc", fmt_cases([(i * 1000000, i + 1) for i in range(1, 1000)]))
    suite.add("04_structured", "sorted_n_dec", fmt_cases([(1000000000 - i * 999999, 1000 - i) for i in range(1000)]))
    suite.add("04_structured", "alternating_k", fmt_cases([(100000000 + i, 1 if i % 2 == 0 else 1000) for i in range(500)]))
    suite.add("04_structured", "fixed_n_all_k", fmt_cases([(123456789, k) for k in range(1, 1001)]))

    suite.add("05_adversarial", "distinct_k_all_ones_29", fmt_cases([((1 << 29) - 1, k) for k in range(1, 1001)]))
    suite.add("05_adversarial", "distinct_k_999999999", fmt_cases([(999999999, k) for k in range(1, 1001)]))
    suite.add("05_adversarial", "distinct_k_999999937", fmt_cases([(999999937, k) for k in range(1, 1001)]))

    def make_random(rng, per_seed):
        pairs = []
        for idx in range(per_seed):
            bucket = idx % 4
            if bucket == 0:
                n = rng.randint(1, 30)
                k = rng.randint(1, 10)
            elif bucket == 1:
                n = rng.randint(1, 10000)
                k = rng.randint(1, 1000)
            elif bucket == 2:
                n = rng.randint(100000, 1_000_000_000)
                k = rng.randint(2, 1000)
            else:
                n = rng.randint(1, 1_000_000_000)
                k = rng.choice([1, 2, 3, rng.randint(4, 997), 998, 999, 1000])
            pairs.append((n, k))
        return fmt_cases(pairs)

    suite.random_cases(make_random, seeds=32, per_seed=60)

    exh_all = [(n, k) for n in range(1, 11) for k in range(1, 11)]
    suite.add("07_exhaustive", "grid_10x10", fmt_cases(exh_all))
    exh_tiny = [(n, k) for n in range(1, 7) for k in range(1, 7)]
    suite.add("07_exhaustive", "grid_6x6", fmt_cases(exh_tiny))

    max_in_pairs = [(1_000_000_000 - i, 1000) for i in range(1000)]
    suite.add("08_max_input", "t1000_max_width", fmt_cases(max_in_pairs))

    max_out_pairs = []
    cand_n = 900_000_000
    cand_k = 1000
    while len(max_out_pairs) < 1000:
        if solve_pair(cand_n, cand_k) >= 100_000_000:
            max_out_pairs.append((cand_n, cand_k))
        cand_n += 1
        if cand_n > 999_999_999:
            cand_n = 800_000_000
            cand_k -= 1
    suite.add("09_max_output", "t1000_wide_answers", fmt_cases(max_out_pairs))

    suite.add("10_format", "blank_lines_spaces", "\n  4  \n\n  1   1 \n\n  2\t2\n\n  3   3  \n\n  1000000000\t1000  \n\n", raw=True)
    suite.add("10_format", "crlf_spacing", "3\r\n  1 1\r\n\r\n  5   2\r\n  10\t\t3\r\n", raw=True)

    state_pairs = [(1, 1), (1000000000, 1000), (3, 1), (2, 1), (999999999, 2), (1, 1000), (4, 3), (1000000000, 1000)] * 20
    suite.add("11_state", "interleaved_repeats", fmt_cases(state_pairs))
    rev_state = list(reversed(state_pairs))
    suite.add("11_state", "interleaved_reversed", fmt_cases(rev_state))

    num_pairs = [(1, 1000), (2, 1000), (3, 1000), (1000000000, 998), (1000000000, 999), (1000000000, 1000),
                 ((1 << 29) - 1, 1000), (1 << 29, 1000), ((1 << 29) + 1, 1000), (999999937, 1000),
                 (1000000000, 2), (1000000000, 3), (999999999, 1)]
    suite.add("12_numeric", "mod_and_high_k", fmt_cases(num_pairs))
    suite.add("12_numeric", "small_n_large_k", fmt_cases([(n, 1000) for n in range(1, 51)]))

    suite.add("13_long_run", "t1000_n1e9_k_cycle", fmt_cases([(1_000_000_000, (i % 1000) + 1) for i in range(1000)]))
    suite.add("13_long_run", "t1000_n_prime_k_seq", fmt_cases([(999_999_937 - i, i + 1) for i in range(1000)]))
    suite.add("13_long_run", "t1000_all_ones_exp", fmt_cases([((1 << 29) - 1, 1000 - i) for i in range(1000)]))

    suite.add("14_extreme", "all_max_1000", fmt_cases([(1_000_000_000, 1000)] * 1000))
    suite.add("14_extreme", "max_n_distinct_k", fmt_cases([(1_000_000_000, 1000 - i) for i in range(1000)]))

    env1 = "0003\n0000000001\t0002\n0000000003   0001\n0000000004\t0003   "
    suite.add("15_envelope", "leading_zeros_no_nl", env1, expected=oracle(env1), raw=True)
    env2 = "\t\r\n0004\r\n\t0000000002\t0002   \r\n0000000005  0003\t\r\n0000000010   0004\r\n001000000000\t001000"
    suite.add("15_envelope", "tabs_crlf_eof", env2, expected=oracle(env2), raw=True)

    suite.skip("16_recursion", "Grid height is fixed at 2 and every tile has width at most 2, so the matrix DP is iterative with fixed 6 states and no recursion exists.")
    suite.skip("17_memory", "Constraints t <= 1000, n <= 10^9, k <= 1000 use only fixed-size 6x6 arrays and constant I/O buffers with zero dynamic allocations.")

    prec_pairs = [(n, 1000) for n in range(1, 101)] + [(1_000_000_000 - i * 1000000, 999 - (i % 50)) for i in range(100)]
    suite.add("18_precision", "mod_accumulation_chain", fmt_cases(prec_pairs))
    suite.add("18_precision", "k_near_max_powers", fmt_cases([(1 << p, k) for p in range(1, 30) for k in (997, 998, 999, 1000)]))

    suite.skip("19_collision", "Each query is an independent integer pair (n, k) processed without hash tables, sets, or key-dependent buckets that can collide.")

    trap_k1 = [(n, 1) for n in range(1, 21)]
    suite.add("20_heuristic_trap", "k1_and_n_gt_2", fmt_cases(trap_k1))
    trap_n34 = [(n, k) for n in (3, 4, 5) for k in range(2, 16)] + [(n, 2) for n in range(1, 31)]
    suite.add("20_heuristic_trap", "n3_to_5_and_k2", fmt_cases(trap_n34))

    suite.write()


if __name__ == "__main__":
    main()
