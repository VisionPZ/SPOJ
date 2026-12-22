#!/usr/bin/env python3
import pathlib
import random
import sys

ROOT = pathlib.Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def parse_input(text):
    tokens = text.split()
    pos = 0
    rows = int(tokens[pos]); cols = int(tokens[pos + 1]); pos += 2
    grid = []
    collected = []
    while len(collected) < rows * cols:
        collected.extend(tokens[pos])
        pos += 1
    for r in range(rows):
        grid.append("".join(collected[r * cols:(r + 1) * cols]))
    v = int(tokens[pos]); pos += 1
    verts = []
    for _ in range(v):
        x = int(tokens[pos]); y = int(tokens[pos + 1]); pos += 2
        verts.append((x, y))
    return rows, cols, grid, verts


def polygon_cells(verts):
    min_x = min(x for x, _ in verts)
    max_x = max(x for x, _ in verts)
    min_y = min(y for _, y in verts)
    max_y = max(y for _, y in verts)
    w = max_x - min_x
    h = max_y - min_y
    n = len(verts)
    vedges = []
    for i in range(n):
        x1, y1 = verts[i]
        x2, y2 = verts[(i + 1) % n]
        if x1 == x2 and y1 != y2:
            lo, hi = (y1, y2) if y1 < y2 else (y2, y1)
            vedges.append((x1 - min_x, lo - min_y, hi - min_y))
    row_spans = []
    for py in range(h):
        xs = sorted(x for x, lo, hi in vedges if lo <= py < hi)
        assert len(xs) % 2 == 0
        spans = []
        for k in range(0, len(xs), 2):
            if xs[k] < xs[k + 1]:
                spans.append((xs[k], xs[k + 1]))
        row_spans.append(spans)
    return w, h, row_spans


def brute_oracle(text):
    rows, cols, grid, verts = parse_input(text)
    w, h, row_spans = polygon_cells(verts)
    cells = []
    for py, spans in enumerate(row_spans):
        for l, r in spans:
            for px in range(l, r):
                cells.append((py, px))
    ans = 0
    for dy in range(rows - h + 1):
        for dx in range(cols - w + 1):
            ch = grid[dy + cells[0][0]][dx + cells[0][1]]
            ok = True
            for py, px in cells[1:]:
                if grid[dy + py][dx + px] != ch:
                    ok = False
                    break
            if ok:
                ans += 1
    return f"{ans}\n"


def bitset_oracle(text):
    rows, cols, grid, verts = parse_input(text)
    w, h, row_spans = polygon_cells(verts)
    h_rows = [0] * rows
    v_rows = [0] * (rows - 1) if rows > 1 else []
    for r in range(rows):
        gr = grid[r]
        mask = 0
        for c in range(cols - 1):
            if gr[c] == gr[c + 1]:
                mask |= 1 << c
        h_rows[r] = mask
        if r + 1 < rows:
            gn = grid[r + 1]
            vmask = 0
            for c in range(cols):
                if gr[c] == gn[c]:
                    vmask |= 1 << c
            v_rows[r] = vmask

    def run_mask(base, length):
        if length <= 1:
            return base
        res = base
        rem = length
        shift = 0
        p = base
        k = 1
        while rem > 0:
            if rem & 1:
                res = res & (p >> shift) if shift > 0 else res & p
                shift += k
            rem >>= 1
            if rem > 0:
                p = p & (p >> k)
                k <<= 1
        return res

    h_cache = {}
    h_reqs = []
    for py, spans in enumerate(row_spans):
        for l, r in spans:
            ln = r - l
            if ln >= 2:
                h_reqs.append((py, l, ln - 1))
    v_reqs = []
    for py in range(h - 1):
        s1 = row_spans[py]
        s2 = row_spans[py + 1]
        i = 0
        j = 0
        while i < len(s1) and j < len(s2):
            lo = s1[i][0] if s1[i][0] > s2[j][0] else s2[j][0]
            hi = s1[i][1] if s1[i][1] < s2[j][1] else s2[j][1]
            if lo < hi:
                v_reqs.append((py, lo, hi - lo))
            if s1[i][1] < s2[j][1]:
                i += 1
            elif s2[j][1] < s1[i][1]:
                j += 1
            else:
                i += 1
                j += 1

    def get_run(table, lengths_cache, ln, rows_src):
        if ln not in lengths_cache:
            lengths_cache[ln] = [run_mask(m, ln) for m in rows_src]
        return lengths_cache[ln]

    v_cache = {}
    h_needed = set(ln for _, _, ln in h_reqs)
    v_needed = set(ln for _, _, ln in v_reqs)
    for ln in h_needed:
        get_run(h_rows, h_cache, ln, h_rows)
    for ln in v_needed:
        get_run(v_rows, v_cache, ln, v_rows)

    full = (1 << (cols - w + 1)) - 1
    ans = 0
    for dy in range(rows - h + 1):
        ok = full
        for py, l, ln in h_reqs:
            ok &= h_cache[ln][dy + py] >> l
            if ok == 0:
                break
        if ok == 0:
            continue
        for py, l, ln in v_reqs:
            ok &= v_cache[ln][dy + py] >> l
            if ok == 0:
                break
        if ok:
            ans += ok.bit_count()
    return f"{ans}\n"


def validate_poly(verts, rows, cols):
    n = len(verts)
    assert 4 <= n <= 500, f"bad V={n}"
    for x, y in verts:
        assert 0 <= x <= cols and 0 <= y <= rows, f"oob ({x},{y}) in {cols}x{rows}"
    area2 = 0
    edges = []
    for i in range(n):
        x1, y1 = verts[i]
        x2, y2 = verts[(i + 1) % n]
        assert (x1 == x2) != (y1 == y2), f"non-axis edge {(x1,y1)}->{(x2,y2)}"
        area2 += x1 * y2 - x2 * y1
        edges.append((x1, y1, x2, y2))
    assert area2 > 0, f"not clockwise area2={area2}"
    for i in range(n):
        x1, y1, x2, y2 = edges[i]
        for j in range(i + 1, n):
            if j == i + 1 or (i == 0 and j == n - 1):
                continue
            x3, y3, x4, y4 = edges[j]
            if x1 == x2 and x3 == x4:
                if x1 == x3:
                    a1, b1 = sorted((y1, y2))
                    a2, b2 = sorted((y3, y4))
                    assert b1 < a2 or b2 < a1, f"v-overlap {edges[i]} {edges[j]}"
            elif y1 == y2 and y3 == y4:
                if y1 == y3:
                    a1, b1 = sorted((x1, x2))
                    a2, b2 = sorted((x3, x4))
                    assert b1 < a2 or b2 < a1, f"h-overlap {edges[i]} {edges[j]}"
            else:
                if x1 == x2:
                    vx, vy1, vy2 = x1, min(y1, y2), max(y1, y2)
                    hx1, hx2, hy = min(x3, x4), max(x3, x4), y3
                else:
                    vx, vy1, vy2 = x3, min(y3, y4), max(y3, y4)
                    hx1, hx2, hy = min(x1, x2), max(x1, x2), y1
                assert not (hx1 <= vx <= hx2 and vy1 <= hy <= vy2), f"cross {edges[i]} {edges[j]}"


def fmt_case(grid, verts, validate=True):
    rows = len(grid)
    cols = len(grid[0])
    if validate:
        validate_poly(verts, rows, cols)
    lines = [f"{rows} {cols}"]
    lines.extend(grid)
    lines.append(str(len(verts)))
    lines.extend(f"{x} {y}" for x, y in verts)
    return "\n".join(lines) + "\n"


def rect_poly(x1, y1, x2, y2):
    return [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]


def comb_poly(heights, tooth_w=1, gap_w=1, base_h=1, ox=0, oy=0):
    max_h = max(heights)
    verts = []
    x = 0
    for i, th in enumerate(heights):
        top = max_h - th
        verts.append((ox + x, oy + top))
        verts.append((ox + x + tooth_w, oy + top))
        if i + 1 < len(heights):
            verts.append((ox + x + tooth_w, oy + max_h))
            verts.append((ox + x + tooth_w + gap_w, oy + max_h))
        x += tooth_w + gap_w
    total_w = x - gap_w
    verts.append((ox + total_w, oy + max_h + base_h))
    verts.append((ox + 0, oy + max_h + base_h))
    return verts


def staircase_poly(steps, sw=1, sh=1, thick=2, ox=0, oy=0):
    verts = []
    for i in range(steps):
        verts.append((ox + i * sw, oy + i * sh))
        verts.append((ox + (i + 1) * sw, oy + i * sh))
    for i in range(steps - 1, -1, -1):
        verts.append((ox + (i + 1) * sw, oy + i * sh + thick))
        verts.append((ox + i * sw, oy + i * sh + thick))
    return verts


def mask_to_cw_poly(mask):
    h = len(mask)
    w = len(mask[0])
    edges = {}
    def add_edge(p, q):
        edges.setdefault(p, []).append(q)
    for r in range(h):
        for c in range(w):
            if not mask[r][c]:
                continue
            if r == 0 or not mask[r - 1][c]:
                add_edge((c, r), (c + 1, r))
            if c == w - 1 or not mask[r][c + 1]:
                add_edge((c + 1, r), (c + 1, r + 1))
            if r == h - 1 or not mask[r + 1][c]:
                add_edge((c + 1, r + 1), (c, r + 1))
            if c == 0 or not mask[r][c - 1]:
                add_edge((c, r + 1), (c, r))
    if not edges:
        return None
    for p, qs in edges.items():
        if len(qs) != 1:
            return None
    start = min(edges.keys())
    cur = start
    path = []
    while True:
        path.append(cur)
        nxt = edges[cur][0]
        if nxt == start:
            break
        cur = nxt
    if len(path) != len(edges):
        return None
    verts = []
    m = len(path)
    for i in range(m):
        p0 = path[(i - 1) % m]
        p1 = path[i]
        p2 = path[(i + 1) % m]
        if (p1[0] - p0[0], p1[1] - p0[1]) != (p2[0] - p1[0], p2[1] - p1[1]):
            verts.append(p1)
    return verts


def random_simple_poly(rng, max_w, max_h, target_cells):
    w = max(1, rng.randint(1, max_w))
    h = max(1, rng.randint(1, max_h))
    mask = [[False] * w for _ in range(h)]
    sr = rng.randrange(h)
    sc = rng.randrange(w)
    mask[sr][sc] = True
    frontier = [(sr, sc)]
    count = 1
    while count < target_cells and frontier:
        r, c = rng.choice(frontier)
        dirs = [(0, 1), (1, 0), (0, -1), (-1, 0)]
        rng.shuffle(dirs)
        added = False
        for dr, dc in dirs:
            nr, nc = r + dr, c + dc
            if 0 <= nr < h and 0 <= nc < w and not mask[nr][nc]:
                mask[nr][nc] = True
                verts = mask_to_cw_poly(mask)
                if verts is not None and len(verts) <= 500:
                    frontier.append((nr, nc))
                    count += 1
                    added = True
                    break
                else:
                    mask[nr][nc] = False
        if not added:
            frontier.remove((r, c))
    verts = mask_to_cw_poly(mask)
    return verts


def make_grid(rows, cols, ch="a"):
    return [ch * cols for _ in range(rows)]


def set_cell(grid, r, c, ch):
    s = grid[r]
    grid[r] = s[:c] + ch + s[c + 1:]


def make_random_grid(rng, rows, cols, alphabet):
    return ["".join(rng.choice(alphabet) for _ in range(cols)) for _ in range(rows)]


def snake_spiral_poly(side, ox=0, oy=0):
    mask = [[False] * side for _ in range(side)]
    r, c = 0, 0
    dr, dc = 0, 1
    def inb(rr, cc):
        return 0 <= rr < side and 0 <= cc < side
    def touches_other(rr, cc, pr, pc):
        for ar, ac in ((rr - 1, cc), (rr + 1, cc), (rr, cc - 1), (rr, cc + 1)):
            if (ar, ac) == (pr, pc):
                continue
            if inb(ar, ac) and mask[ar][ac]:
                return True
        return False
    mask[0][0] = True
    while True:
        nr, nc = r + dr, c + dc
        if inb(nr, nc) and not mask[nr][nc] and not touches_other(nr, nc, r, c):
            r, c = nr, nc
            mask[r][c] = True
        else:
            dr, dc = dc, -dr
            nr, nc = r + dr, c + dc
            if inb(nr, nc) and not mask[nr][nc] and not touches_other(nr, nc, r, c):
                r, c = nr, nc
                mask[r][c] = True
            else:
                break
    verts = mask_to_cw_poly(mask)
    if ox or oy:
        verts = [(x + ox, y + oy) for x, y in verts]
    return verts, mask


def oracle(text):
    rows, cols, _, _ = parse_input(text)
    if rows * cols <= 400:
        b = brute_oracle(text)
        f = bitset_oracle(text)
        assert b == f, f"oracle mismatch brute={b.strip()} fast={f.strip()}"
        return b
    return bitset_oracle(text)


def main():
    s1 = "3 3\naaa\naaa\naaa\n4\n2 0\n2 2\n0 2\n0 0\n"
    s2 = "3 3\naaa\naba\naaa\n4\n2 0\n2 2\n0 2\n0 0\n"
    s3 = "5 4\nxyyx\nxyyy\nxxyy\nxxxx\nxxxx\n8\n1 3\n1 2\n0 2\n0 0\n2 0\n2 1\n3 1\n3 3\n"
    assert oracle(s1) == "4\n"
    assert oracle(s2) == "0\n"
    assert oracle(s3) == "2\n"

    max_in_target = 8 + 500 * 501 + 4 + 500 * 8
    max_out_target = len("250000\n")

    suite = Suite(
        "MONO",
        oracle,
        ROOT,
        min_random_seeds=36,
        level=2,
        max_input_bytes=max_in_target,
        max_output_bytes=max_out_target,
    )

    suite.add("01_sample", "s1", s1)
    suite.add("01_sample", "s2", s2)
    suite.add("01_sample", "sample", s3)

    suite.add("02_tiny", "1x1_sq", fmt_case(["a"], rect_poly(0, 0, 1, 1)))
    suite.add("02_tiny", "1x2_same", fmt_case(["aa"], rect_poly(0, 0, 2, 1)))
    suite.add("02_tiny", "1x2_diff", fmt_case(["ab"], rect_poly(0, 0, 2, 1)))
    suite.add("02_tiny", "2x1_same", fmt_case(["z", "z"], rect_poly(0, 0, 1, 2)))
    suite.add("02_tiny", "2x1_diff", fmt_case(["a", "b"], rect_poly(0, 0, 1, 2)))
    l_poly = [(0, 0), (1, 0), (1, 1), (2, 1), (2, 2), (0, 2)]
    suite.add("02_tiny", "2x2_l_all", fmt_case(["cc", "cc"], l_poly))
    suite.add("02_tiny", "2x2_l_notch", fmt_case(["cd", "cc"], l_poly))
    suite.add("02_tiny", "2x2_l_bad", fmt_case(["cc", "dc"], l_poly))

    suite.add("03_boundary", "full_grid_ok", fmt_case(make_grid(10, 12, "m"), rect_poly(0, 0, 12, 10)))
    g_bad = make_grid(10, 12, "m")
    set_cell(g_bad, 9, 11, "n")
    suite.add("03_boundary", "full_grid_bad_corner", fmt_case(g_bad, rect_poly(0, 0, 12, 10)))
    suite.add("03_boundary", "shifted_origin_br", fmt_case(make_grid(5, 5, "c"), rect_poly(3, 3, 5, 5)))
    suite.add("03_boundary", "thin_horiz", fmt_case(["a" * 64 + "b" + "a" * 64], rect_poly(0, 0, 64, 1)))
    suite.add("03_boundary", "thin_vert", fmt_case(["a"] * 64 + ["b"] + ["a"] * 64, rect_poly(0, 0, 1, 64)))
    collinear_rect = [(0, 0), (1, 0), (2, 0), (3, 0), (3, 1), (3, 2), (2, 2), (1, 2), (0, 2), (0, 1)]
    suite.add("03_boundary", "collinear_verts", fmt_case(make_grid(6, 7, "q"), collinear_rect))
    for w_sz in (63, 64, 65):
        gw = make_grid(5, 130, "k")
        set_cell(gw, 2, 64, "z")
        suite.add("03_boundary", f"word_edge_w{w_sz}", fmt_case(gw, rect_poly(0, 0, w_sz, 2)))
    for c_sz in (63, 64, 65, 127, 128, 129, 256, 257):
        g_c = make_grid(4, c_sz, "e")
        set_cell(g_c, 1, c_sz - 1, "f")
        suite.add("03_boundary", f"cols_{c_sz}", fmt_case(g_c, rect_poly(0, 0, min(10, c_sz), 2)))

    g_chk = ["".join("a" if (r + c) % 2 == 0 else "b" for c in range(20)) for r in range(20)]
    suite.add("04_structured", "checker_1x1", fmt_case(g_chk, rect_poly(0, 0, 1, 1)))
    suite.add("04_structured", "checker_1x2", fmt_case(g_chk, rect_poly(0, 0, 2, 1)))
    g_hs = [chr(ord("a") + (r % 26)) * 30 for r in range(30)]
    suite.add("04_structured", "hstripes_1x30", fmt_case(g_hs, rect_poly(0, 0, 30, 1)))
    g_vs = ["".join(chr(ord("a") + (c % 26)) for c in range(30)) for _ in range(30)]
    suite.add("04_structured", "vstripes_30x1", fmt_case(g_vs, rect_poly(0, 0, 1, 30)))
    u_poly = [(0, 0), (1, 0), (1, 2), (3, 2), (3, 0), (4, 0), (4, 3), (0, 3)]
    c_poly = [(0, 0), (3, 0), (3, 1), (1, 1), (1, 2), (3, 2), (3, 3), (0, 3)]
    plus_poly = [(1, 0), (2, 0), (2, 1), (3, 1), (3, 2), (2, 2), (2, 3), (1, 3), (1, 2), (0, 2), (0, 1), (1, 1)]
    suite.add("04_structured", "u_shape", fmt_case(make_grid(15, 15, "u"), u_poly))
    suite.add("04_structured", "c_shape", fmt_case(make_grid(15, 15, "c"), c_poly))
    suite.add("04_structured", "plus_shape", fmt_case(make_grid(15, 15, "p"), plus_poly))
    suite.add("04_structured", "alpha_bands", fmt_case([chr(ord("a") + (r // 2) % 26) * 40 for r in range(52)], plus_poly))

    g_p1 = make_grid(500, 500, "a")
    set_cell(g_p1, 250, 250, "b")
    suite.add("05_adversarial", "center_poison_500", fmt_case(g_p1, rect_poly(0, 0, 500, 500)))
    g_p2 = make_grid(10, 10, "a")
    set_cell(g_p2, 1, 2, "b")
    suite.add("05_adversarial", "notch_poison", fmt_case(g_p2, u_poly))
    comb_even = comb_poly([200] * 125, tooth_w=1, gap_w=1, base_h=1)
    suite.add("05_adversarial", "comb_125_all_a", fmt_case(make_grid(500, 500, "a"), comb_even))
    stagger_h = [((i * 37) % 120) + 1 for i in range(125)]
    comb_stag = comb_poly(stagger_h, tooth_w=1, gap_w=1, base_h=1)
    suite.add("05_adversarial", "staggered_comb_all_a", fmt_case(make_grid(500, 500, "a"), comb_stag))
    stairs_500 = staircase_poly(125, sw=1, sh=1, thick=2)
    suite.add("05_adversarial", "staircase_500_all_a", fmt_case(make_grid(500, 500, "a"), stairs_500))
    comb_nonpow2 = comb_poly([((i * 19) % 100) + 5 for i in range(99)], tooth_w=4, gap_w=1, base_h=5)
    suite.add("05_adversarial", "comb_npow2_all_a", fmt_case(make_grid(500, 500, "a"), comb_nonpow2))
    g_seam = ["aaabbb" for _ in range(6)]
    suite.add("05_adversarial", "seam_mismatch", fmt_case(g_seam, rect_poly(0, 0, 6, 6)))
    g_alt_seam = ["".join("a" if c % 2 == 0 else "b" for c in range(250)) for _ in range(250)]
    suite.add("05_adversarial", "alt_seam_250", fmt_case(g_alt_seam, comb_poly([10] * 50, 1, 1, 1)))

    def make_rand_case(rng, _per_seed):
        mode = rng.randrange(4)
        if mode == 0:
            rows = rng.randint(1, 12)
            cols = rng.randint(1, 12)
            alpha = "ab" if rng.random() < 0.7 else "abc"
            grid = make_random_grid(rng, rows, cols, alpha)
            target = rng.randint(1, min(18, rows * cols))
            verts = random_simple_poly(rng, min(cols, 6), min(rows, 6), target)
        elif mode == 1:
            rows = rng.randint(5, 18)
            cols = rng.randint(5, 18)
            grid = make_grid(rows, cols, rng.choice("abcxyz"))
            flips = rng.randint(0, max(1, (rows * cols) // 15))
            for _ in range(flips):
                set_cell(grid, rng.randrange(rows), rng.randrange(cols), rng.choice("def"))
            verts = random_simple_poly(rng, min(cols, 8), min(rows, 8), rng.randint(1, 20))
        elif mode == 2:
            rows = rng.randint(20, 80)
            cols = rng.randint(20, 80)
            alpha = "ab" if rng.random() < 0.5 else "abcdefghijklmnopqrstuvwxyz"
            grid = make_random_grid(rng, rows, cols, alpha)
            k = rng.randint(2, 12)
            sw = rng.randint(1, 2)
            sh = rng.randint(1, 2)
            verts = staircase_poly(k, sw, sh, sh + rng.randint(1, 3))
            mw = max(x for x, _ in verts)
            mh = max(y for _, y in verts)
            if mw > cols or mh > rows:
                verts = rect_poly(0, 0, rng.randint(1, min(10, cols)), rng.randint(1, min(10, rows)))
        else:
            rows = rng.randint(40, 140)
            cols = rng.randint(40, 140)
            grid = make_grid(rows, cols, "a")
            for _ in range(rng.randint(1, 20)):
                set_cell(grid, rng.randrange(rows), rng.randrange(cols), "b")
            teeth = rng.randint(3, min(20, cols // 2))
            hs = [rng.randint(1, min(20, rows - 2)) for _ in range(teeth)]
            verts = comb_poly(hs, tooth_w=1, gap_w=1, base_h=rng.randint(1, 2))
        mx = max(x for x, _ in verts)
        my = max(y for _, y in verts)
        ox = rng.randint(0, cols - mx)
        oy = rng.randint(0, rows - my)
        verts = [(x + ox, y + oy) for x, y in verts]
        return fmt_case(grid, verts)

    suite.random_cases(make_rand_case, seeds=36, per_seed=1)

    for bits in range(16):
        g = [
            ("b" if (bits & 1) else "a") + ("b" if (bits & 2) else "a"),
            ("b" if (bits & 4) else "a") + ("b" if (bits & 8) else "a"),
        ]
        suite.add("07_exhaustive", f"b{bits:04b}", fmt_case(g, l_poly))

    suite.add("08_max_input", "500x500_v500_comb", fmt_case(make_grid(500, 500, "c"), comb_stag))
    g_max_p = make_grid(500, 500, "d")
    set_cell(g_max_p, 250, 250, "y")
    suite.add("08_max_input", "500x500_v500_poison", fmt_case(g_max_p, comb_stag))
    rng_big = random.Random(20269999)
    suite.add("08_max_input", "500x500_v500_rand2", fmt_case(make_random_grid(rng_big, 500, 500, "ab"), stairs_500))

    suite.add("09_max_output", "500x500_1x1_all_a", fmt_case(make_grid(500, 500, "a"), rect_poly(0, 0, 1, 1)))
    suite.add("09_max_output", "500x500_2x1_all_a", fmt_case(make_grid(500, 500, "a"), rect_poly(0, 0, 2, 1)))
    suite.add("09_max_output", "500x500_1x2_all_a", fmt_case(make_grid(500, 500, "a"), rect_poly(0, 0, 1, 2)))

    suite.add("10_format", "blank_lines_spaces", "\n  5   4  \n\nxyyx  \nxyyy\n\nxxyy\nxxxx\nxxxx\n\n  8  \n1  3\n1  2\n0  2\n0  0\n2  0\n2  1\n3  1\n3  3\n\n")

    suite.add("11_state", "z_rect", fmt_case(make_grid(12, 12, "z"), rect_poly(2, 3, 7, 8)))
    suite.add("11_state", "m_stair", fmt_case(make_grid(12, 12, "m"), staircase_poly(3, 1, 1, 2, 1, 1)))

    suite.add("12_numeric", "gt_u16_257", fmt_case(make_grid(257, 257, "a"), rect_poly(0, 0, 1, 1)))
    suite.add("12_numeric", "max_coord_1x1", fmt_case(make_grid(500, 500, "a"), rect_poly(499, 499, 500, 500)))
    suite.add("12_numeric", "max_bounds_rect", fmt_case(make_grid(500, 500, "b"), rect_poly(0, 0, 500, 500)))

    suite.add("13_long_run", "stair_500_all_a", fmt_case(make_grid(500, 500, "a"), staircase_poly(125, 2, 1, 3)))
    suite.add("13_long_run", "comb_500_wide_all_a", fmt_case(make_grid(500, 500, "a"), comb_poly([250] * 125, 1, 1, 1)))

    g_ext = make_grid(500, 500, "z")
    set_cell(g_ext, 499, 499, "a")
    suite.add("14_extreme", "max_grid_v500_corner", fmt_case(g_ext, comb_poly([250] * 125, 1, 1, 249)))
    suite.add("14_extreme", "npow2_teeth_all_a", fmt_case(make_grid(500, 500, "a"), comb_poly([150 + (i % 41) for i in range(99)], 4, 1, 7)))

    suite.add("15_envelope", "crlf_trailing", "3 3  \r\naaa \r\naaa\r\naaa\r\n4  \r\n2 0\r\n2 2\r\n0 2\r\n0 0\r\n", raw=True, expected="4\n")
    suite.add("15_envelope", "tabs_leading_zeros", "0005\t0004\nxyyx\nxyyy\nxxyy\nxxxx\nxxxx\n0008\n0001\t0003\n0001\t0002\n0000\t0002\n0000\t0000\n0002\t0000\n0002\t0001\n0003\t0001\n0003\t0003\n", raw=True, expected="2\n")
    suite.add("15_envelope", "no_eof_nl", "3 3\naaa\naba\naaa\n4\n2 0\n2 2\n0 2\n0 0", raw=True, expected="0\n")

    sp_verts, sp_mask = snake_spiral_poly(33)
    assert len(sp_verts) <= 500, f"spiral verts {len(sp_verts)}"
    suite.add("16_recursion", "spiral_all_a", fmt_case(make_grid(64, 64, "a"), sp_verts))
    g_sp = make_grid(64, 64, "a")
    set_cell(g_sp, 16, 16, "b")
    suite.add("16_recursion", "spiral_tip_poison", fmt_case(g_sp, sp_verts))

    suite.add("17_memory", "max_st_500", fmt_case(make_grid(500, 500, "a"), rect_poly(1, 1, 400, 400)))
    suite.add("17_memory", "max_st_npow2_399", fmt_case(make_grid(500, 500, "a"), comb_poly([257 + (i % 3) for i in range(50)], 5, 1, 1)))

    suite.skip("18_precision", "Statement asks for an exact integer count of valid translations with no floating point or rounding")
    suite.skip("19_collision", "Statement compares lowercase letters directly with no hashing or key collision mechanics")

    g_t1 = make_grid(5, 5, "a")
    set_cell(g_t1, 2, 2, "b")
    suite.add("20_heuristic_trap", "boundary_only_fails", fmt_case(g_t1, rect_poly(0, 0, 5, 5)))
    g_t2 = make_grid(5, 5, "b")
    for py in range(3):
        for px in range(4):
            if not (py in (0, 1) and px in (1, 2)):
                set_cell(g_t2, 1 + py, px, "a")
    suite.add("20_heuristic_trap", "bbox_only_fails", fmt_case(g_t2, u_poly))
    g_t3 = ["aabb", "aabb", "aabb", "aabb"]
    suite.add("20_heuristic_trap", "missing_seam_fails", fmt_case(g_t3, rect_poly(0, 0, 4, 4)))
    suite.add("20_heuristic_trap", "unshifted_origin", fmt_case(make_grid(6, 6, "a"), rect_poly(3, 3, 5, 5)))
    g_t5 = make_grid(1, 66, "a")
    set_cell(g_t5, 0, 63, "b")
    suite.add("20_heuristic_trap", "bit63_64_boundary", fmt_case(g_t5, rect_poly(0, 0, 2, 1)))

    report = suite.write()
    print(f"MONO generated: {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B, seeds={report['random_seed_count']}")


if __name__ == "__main__":
    main()
