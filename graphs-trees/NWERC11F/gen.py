#!/usr/bin/env python3
from collections import deque
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def brute_solve(width, height, dig_cost, fill_cost, boundary_cost, grid):
    base = 0
    interior = []
    for r in range(height):
        for c in range(width):
            if r == 0 or r == height - 1 or c == 0 or c == width - 1:
                if grid[r][c] == ".":
                    base += fill_cost
            else:
                interior.append((r, c))
    count = len(interior)
    best = None
    for mask in range(1 << count):
        state = [[0] * width for _ in range(height)]
        cost = base
        for idx, (r, c) in enumerate(interior):
            is_hole = (mask >> idx) & 1
            state[r][c] = is_hole
            if is_hole and grid[r][c] == "#":
                cost += dig_cost
            elif not is_hole and grid[r][c] == ".":
                cost += fill_cost
        for r in range(height):
            for c in range(width):
                if r + 1 < height and state[r][c] != state[r + 1][c]:
                    cost += boundary_cost
                if c + 1 < width and state[r][c] != state[r][c + 1]:
                    cost += boundary_cost
        if best is None or cost < best:
            best = cost
    return best


def push_relabel_min_cut(num_nodes, source, sink, edges):
    adj = [[] for _ in range(num_nodes)]
    for u, v, cap_uv, cap_vu in edges:
        iu = len(adj[u])
        iv = len(adj[v])
        adj[u].append([v, cap_uv, iv])
        adj[v].append([u, cap_vu, iu])

    height = [0] * num_nodes
    height[source] = num_nodes
    excess = [0] * num_nodes
    cnt = [0] * (2 * num_nodes + 2)
    cnt[0] = num_nodes - 1
    cnt[num_nodes] = 1
    ptr = [0] * num_nodes

    buckets = [[] for _ in range(num_nodes * 2 + 1)]
    in_queue = [False] * num_nodes
    in_queue[source] = True
    in_queue[sink] = True
    max_h = 0

    for edge in adj[source]:
        v, cap, rev = edge
        if cap > 0:
            edge[1] = 0
            adj[v][rev][1] += cap
            excess[source] -= cap
            excess[v] += cap
            if not in_queue[v]:
                in_queue[v] = True
                buckets[height[v]].append(v)

    def global_relabel():
        for i in range(num_nodes):
            height[i] = num_nodes
        height[sink] = 0
        q = deque([sink])
        while q:
            u = q.popleft()
            next_h = height[u] + 1
            for v, cap, rev in adj[u]:
                if adj[v][rev][1] > 0 and height[v] == num_nodes:
                    height[v] = next_h
                    q.append(v)
        for i in range(len(cnt)):
            cnt[i] = 0
        for i in range(num_nodes):
            cnt[height[i]] += 1
        for i in range(len(buckets)):
            buckets[i].clear()
        nonlocal max_h
        max_h = 0
        for i in range(num_nodes):
            if i != source and i != sink and excess[i] > 0 and height[i] < num_nodes:
                in_queue[i] = True
                buckets[height[i]].append(i)
                if height[i] > max_h:
                    max_h = height[i]
            elif i != source and i != sink:
                in_queue[i] = False
        height[source] = num_nodes

    relabel_work = 0
    relabel_threshold = 4 * num_nodes + 2 * len(edges)

    while max_h >= 0:
        if not buckets[max_h]:
            max_h -= 1
            continue
        u = buckets[max_h].pop()
        in_queue[u] = False
        if height[u] != max_h or excess[u] <= 0:
            continue
        while excess[u] > 0:
            if ptr[u] == len(adj[u]):
                old_h = height[u]
                min_h = 2 * num_nodes
                for v, cap, _ in adj[u]:
                    if cap > 0 and height[v] < min_h:
                        min_h = height[v]
                if min_h >= num_nodes:
                    cnt[old_h] -= 1
                    height[u] = num_nodes
                    cnt[num_nodes] += 1
                    break
                cnt[old_h] -= 1
                if cnt[old_h] == 0 and 0 < old_h < num_nodes:
                    for node in range(num_nodes):
                        if node != source and node != sink and old_h < height[node] < num_nodes:
                            cnt[height[node]] -= 1
                            height[node] = num_nodes
                            cnt[num_nodes] += 1
                height[u] = min_h + 1
                cnt[height[u]] += 1
                ptr[u] = 0
                relabel_work += 1
                if relabel_work >= relabel_threshold:
                    relabel_work = 0
                    global_relabel()
                    break
                continue
            edge = adj[u][ptr[u]]
            v, cap, rev = edge
            if cap > 0 and height[u] == height[v] + 1:
                pushed = excess[u] if excess[u] < cap else cap
                edge[1] -= pushed
                adj[v][rev][1] += pushed
                excess[u] -= pushed
                excess[v] += pushed
                if v != source and v != sink and not in_queue[v] and excess[v] > 0 and height[v] < num_nodes:
                    in_queue[v] = True
                    buckets[height[v]].append(v)
                    if height[v] > max_h:
                        max_h = height[v]
            else:
                ptr[u] += 1
        if excess[u] > 0 and height[u] < num_nodes and not in_queue[u]:
            in_queue[u] = True
            buckets[height[u]].append(u)
            if height[u] > max_h:
                max_h = height[u]

    return excess[sink]


def solve_case(width, height, dig_cost, fill_cost, boundary_cost, grid):
    base = 0
    for r in range(height):
        for c in range(width):
            if (r == 0 or r == height - 1 or c == 0 or c == width - 1) and grid[r][c] == ".":
                base += fill_cost
    iw = width - 2
    ih = height - 2
    if iw <= 0 or ih <= 0:
        return base
    source = iw * ih
    sink = source + 1
    edges = []
    for r in range(1, height - 1):
        for c in range(1, width - 1):
            node = (r - 1) * iw + (c - 1)
            hole_pen = dig_cost if grid[r][c] == "#" else 0
            grass_pen = fill_cost if grid[r][c] == "." else 0
            if r == 1:
                hole_pen += boundary_cost
            if r == height - 2:
                hole_pen += boundary_cost
            if c == 1:
                hole_pen += boundary_cost
            if c == width - 2:
                hole_pen += boundary_cost
            if hole_pen > 0:
                edges.append((source, node, hole_pen, 0))
            if grass_pen > 0:
                edges.append((node, sink, grass_pen, 0))
            if c + 1 < width - 1:
                edges.append((node, node + 1, boundary_cost, boundary_cost))
            if r + 1 < height - 1:
                edges.append((node, node + iw, boundary_cost, boundary_cost))
    return base + push_relabel_min_cut(sink + 1, source, sink, edges)


def oracle_checks():
    assert solve_case(3, 3, 5, 5, 1, ["#.#", "#.#", "###"]) == 9
    assert solve_case(5, 4, 1, 8, 1, ["#..##", "##.##", "#.#.#", "#####"]) == 27
    assert solve_case(2, 2, 27, 11, 11, ["#.", ".#"]) == 22
    assert solve_case(4, 4, 3, 5, 2, ["#..#", ".#.#", "..#.", "#.##"]) == brute_solve(
        4, 4, 3, 5, 2, ["#..#", ".#.#", "..#.", "#.##"]
    )
    rng = random.Random(12345)
    for _ in range(25):
        w = rng.randint(2, 5)
        h = rng.randint(2, 5)
        d = rng.randint(1, 30)
        f = rng.randint(1, 30)
        b = rng.randint(1, 30)
        g = ["".join(rng.choice(".#") for _ in range(w)) for _ in range(h)]
        assert solve_case(w, h, d, f, b, g) == brute_solve(w, h, d, f, b, g)


def parse_and_solve(text):
    tokens = text.split()
    pos = 0
    t = int(tokens[pos])
    pos += 1
    out_lines = []
    for _ in range(t):
        w = int(tokens[pos])
        h = int(tokens[pos + 1])
        d = int(tokens[pos + 2])
        f = int(tokens[pos + 3])
        b = int(tokens[pos + 4])
        pos += 5
        grid = []
        raw_chars = []
        while len(raw_chars) < w * h:
            tok = tokens[pos]
            pos += 1
            for ch in tok:
                if ch == "." or ch == "#":
                    raw_chars.append(ch)
        for r in range(h):
            grid.append("".join(raw_chars[r * w : (r + 1) * w]))
        out_lines.append(str(solve_case(w, h, d, f, b, grid)))
    return "\n".join(out_lines) + "\n"


def format_cases(cases):
    lines = [str(len(cases))]
    for w, h, d, f, b, grid in cases:
        lines.append(f"{w} {h}")
        lines.append(f"{d} {f} {b}")
        lines.extend(grid)
    return "\n".join(lines) + "\n"


def grid_all(w, h, ch):
    return [ch * w for _ in range(h)]


def grid_checker(w, h, phase=0):
    return ["".join("." if (r + c + phase) % 2 == 0 else "#" for c in range(w)) for r in range(h)]


def grid_hstripes(w, h, phase=0):
    return [("." if (r + phase) % 2 == 0 else "#") * w for r in range(h)]


def grid_vstripes(w, h, phase=0):
    return ["".join("." if (c + phase) % 2 == 0 else "#" for c in range(w)) for _ in range(h)]


def grid_rings(w, h):
    out = []
    for r in range(h):
        row = []
        for c in range(w):
            dist = min(r, c, h - 1 - r, w - 1 - c)
            row.append("." if dist % 2 == 1 else "#")
        out.append("".join(row))
    return out


def grid_cross(w, h):
    out = []
    for r in range(h):
        row = []
        for c in range(w):
            row.append("." if (r == c or r + c == w - 1 or r == h // 2 or c == w // 2) else "#")
        out.append("".join(row))
    return out


def grid_spiral(w, h):
    g = [["#"] * w for _ in range(h)]
    top, bottom, left, right = 1, h - 2, 1, w - 2
    while top <= bottom and left <= right:
        for c in range(left, right + 1):
            g[top][c] = "."
        for r in range(top, bottom + 1):
            g[r][right] = "."
        if top < bottom:
            for c in range(right, left - 1, -1):
                g[bottom][c] = "."
        if left < right:
            for r in range(bottom, top + 1, -1):
                g[r][left] = "."
        top += 2
        bottom -= 2
        left += 2
        right -= 2
    return ["".join(row) for row in g]


def grid_snake(w, h):
    g = [["#"] * w for _ in range(h)]
    r = 1
    go_right = True
    while r <= h - 2:
        for c in range(1, w - 1):
            g[r][c] = "."
        if r + 1 <= h - 2:
            if go_right:
                g[r + 1][w - 2] = "."
            else:
                g[r + 1][1] = "."
        r += 2
        go_right = not go_right
    return ["".join(row) for row in g]


def grid_random(rng, w, h, p_hole=0.5):
    return ["".join("." if rng.random() < p_hole else "#" for _ in range(w)) for _ in range(h)]


def main():
    oracle_checks()
    suite = Suite(
        "NWERC11F",
        parse_and_solve,
        ROOT,
        level=2,
        max_input_bytes=4 + 100 * (6 + 18 + 50 * 51),
        max_output_bytes=100 * 9,
    )

    sample = (
        "3\n"
        "3 3\n"
        "5 5 1\n"
        "#.#\n"
        "#.#\n"
        "###\n"
        "5 4\n"
        "1 8 1\n"
        "#..##\n"
        "##.##\n"
        "#.#.#\n"
        "#####\n"
        "2 2\n"
        "27 11 11\n"
        "#.\n"
        ".#\n"
    )
    suite.sample(sample)

    tiny_cases = [
        (2, 2, 1, 1, 1, ["##", "##"]),
        (2, 2, 1, 1, 1, ["..", ".."]),
        (2, 2, 10000, 1, 10000, [".#", "##"]),
        (2, 2, 1, 10000, 1, ["..", ".."]),
        (2, 3, 5, 7, 11, ["##", "..", "#."]),
        (3, 2, 5, 7, 11, [".#.", "..#"]),
        (3, 3, 5, 5, 1, grid_all(3, 3, "#")),
        (3, 3, 5, 5, 1, ["###", "#.#", "###"]),
        (3, 3, 5, 5, 1, grid_all(3, 3, ".")),
        (3, 3, 1, 10, 2, ["###", "#.#", "###"]),
        (3, 3, 10, 1, 2, ["###", "#.#", "###"]),
        (2, 50, 1, 10000, 5000, grid_checker(2, 50, 0)),
        (50, 2, 1, 10000, 5000, grid_checker(50, 2, 1)),
    ]
    suite.add("02_tiny", "min_dims", format_cases(tiny_cases))
    tiny_strips = [
        (2, 2, 10000, 10000, 10000, [".#", "#."]),
        (2, 3, 1, 10000, 1, ["..", "..", ".."]),
        (3, 2, 10000, 1, 1, ["...", "..."]),
        (3, 3, 1, 1, 10000, ["###", "#.#", "###"]),
        (2, 50, 500, 500, 500, grid_all(2, 50, ".")),
        (50, 2, 500, 500, 500, grid_all(50, 2, ".")),
    ]
    suite.add("02_tiny", "min_strips", format_cases(tiny_strips))

    boundary_cases = [
        (3, 3, 1, 1, 1, ["###", "#.#", "###"]),
        (3, 3, 10000, 1, 1, ["###", "#.#", "###"]),
        (3, 3, 1, 10000, 1, ["###", "#.#", "###"]),
        (3, 3, 1, 1, 10000, ["###", "#.#", "###"]),
        (3, 3, 10000, 10000, 1, ["###", "#.#", "###"]),
        (3, 3, 10000, 10000, 10000, ["###", "#.#", "###"]),
        (3, 50, 1, 10000, 2500, grid_checker(3, 50, 0)),
        (50, 3, 10000, 1, 2500, grid_checker(50, 3, 1)),
        (50, 50, 1, 1, 1, grid_all(50, 50, "#")),
        (50, 50, 1, 1, 1, grid_all(50, 50, ".")),
        (50, 50, 10000, 10000, 1, grid_all(50, 50, ".")),
        (50, 50, 1, 10000, 10000, grid_all(50, 50, ".")),
    ]
    suite.add("03_boundary", "minmax_params", format_cases(boundary_cases))
    boundary_strips = [
        (3, 50, 10000, 10000, 10000, grid_all(3, 50, ".")),
        (50, 3, 10000, 10000, 10000, grid_all(50, 3, ".")),
        (3, 50, 1, 1, 1, grid_all(3, 50, "#")),
        (50, 3, 1, 1, 1, grid_all(50, 3, "#")),
        (50, 50, 10000, 1, 1, grid_all(50, 50, "#")),
        (50, 50, 1, 10000, 1, grid_all(50, 50, "#")),
    ]
    suite.add("03_boundary", "edge_strips", format_cases(boundary_strips))

    interior_only_holes = [
        "#" * 20 if r in (0, 19) else "#" + "." * 18 + "#" for r in range(20)
    ]
    border_only_holes = [
        "." * 20 if r in (0, 19) else "." + "#" * 18 + "." for r in range(20)
    ]
    block_pools = [
        "".join("." if (1 <= r <= 18 and 1 <= c <= 18 and (r // 3 + c // 3) % 2 == 0) else "#" for c in range(20))
        for r in range(20)
    ]
    structured_cases = [
        (20, 20, 50, 50, 10, grid_checker(20, 20, 0)),
        (20, 20, 50, 50, 100, grid_checker(20, 20, 1)),
        (20, 20, 20, 80, 15, grid_hstripes(20, 20, 0)),
        (20, 20, 80, 20, 15, grid_vstripes(20, 20, 0)),
        (20, 20, 30, 30, 12, grid_rings(20, 20)),
        (21, 21, 15, 40, 10, grid_cross(21, 21)),
        (20, 20, 10, 100, 1, interior_only_holes),
        (20, 20, 100, 10, 1, border_only_holes),
        (20, 20, 25, 25, 8, block_pools),
        (19, 23, 7, 7, 3, grid_spiral(19, 23)),
    ]
    suite.add("04_structured", "patterns", format_cases(structured_cases))
    structured_more = [
        (25, 25, 10, 10, 3, grid_rings(25, 25)),
        (25, 25, 10, 10, 5, grid_hstripes(25, 25, 1)),
        (25, 25, 10, 10, 5, grid_vstripes(25, 25, 1)),
        (25, 25, 10, 10, 2, grid_cross(25, 25)),
        (25, 25, 10, 10, 2, grid_snake(25, 25)),
    ]
    suite.add("04_structured", "symmetries", format_cases(structured_more))

    rng_adv = random.Random(9001)
    adv_cases = [
        (50, 50, 10000, 10000, 10000, grid_checker(50, 50, 0)),
        (50, 50, 10000, 10000, 1, grid_checker(50, 50, 1)),
        (50, 50, 1, 10000, 10000, grid_checker(50, 50, 0)),
        (50, 50, 10000, 1, 10000, grid_checker(50, 50, 1)),
        (50, 50, 5000, 5000, 2500, grid_checker(50, 50, 0)),
        (50, 50, 4000, 4000, 1000, grid_rings(50, 50)),
        (50, 50, 2500, 2500, 1250, grid_hstripes(50, 50, 0)),
        (50, 50, 2500, 2500, 1250, grid_vstripes(50, 50, 1)),
        (50, 50, 1000, 1000, 1000, grid_random(rng_adv, 50, 50, 0.5)),
        (50, 50, 10000, 9999, 5000, grid_random(rng_adv, 50, 50, 0.5)),
    ]
    suite.add("05_adversarial", "dinic_hard", format_cases(adv_cases))
    adv_ties = [
        (50, 50, 4000, 4000, 2000, grid_checker(50, 50, 0)),
        (50, 50, 2000, 2000, 500, grid_checker(50, 50, 1)),
        (50, 50, 3000, 3000, 1000, grid_snake(50, 50)),
        (50, 50, 3000, 3000, 1000, grid_spiral(50, 50)),
        (50, 50, 2000, 8000, 1500, grid_rings(50, 50)),
    ]
    suite.add("05_adversarial", "cost_ties", format_cases(adv_ties))

    def make_random_block(rng, per_seed):
        count = min(per_seed, 100)
        batch = []
        for idx in range(count):
            if idx < 10:
                w = rng.randint(2, 6)
                h = rng.randint(2, 6)
            elif idx < 80:
                w = rng.randint(5, 18)
                h = rng.randint(5, 18)
            else:
                w = rng.randint(18, 30)
                h = rng.randint(18, 30)
            if idx % 3 == 0:
                d = rng.randint(1, 20)
                f = rng.randint(1, 20)
                b = rng.randint(1, 20)
            elif idx % 3 == 1:
                d = rng.randint(1, 10000)
                f = rng.randint(1, 10000)
                b = rng.randint(1, 10000)
            else:
                base_c = rng.randint(10, 5000)
                d = rng.randint(1, base_c * 2)
                f = rng.randint(1, base_c * 2)
                b = max(1, rng.randint(1, base_c))
            p_hole = rng.choice([0.1, 0.3, 0.5, 0.7, 0.9])
            batch.append((w, h, d, f, b, grid_random(rng, w, h, p_hole)))
        return format_cases(batch)

    suite.random_cases(make_random_block, seeds=32, per_seed=100)

    def make_exhaustive():
        items = []
        two_by_two = []
        for mask in range(16):
            g = [
                "".join("." if (mask >> (r * 2 + c)) & 1 else "#" for c in range(2))
                for r in range(2)
            ]
            two_by_two.append((2, 2, 7, 5, 3, g))
        items.append(("all_2x2", format_cases(two_by_two)))

        three_by_three = []
        for mask in range(512):
            g = [
                "".join("." if (mask >> (r * 3 + c)) & 1 else "#" for c in range(3))
                for r in range(3)
            ]
            three_by_three.append((3, 3, 5, 7, 2, g))
        for start in range(0, len(three_by_three), 100):
            chunk = three_by_three[start : start + 100]
            items.append((f"all_3x3_{start // 100}", format_cases(chunk)))

        four_by_four = []
        for mask in range(16):
            g = [["#"] * 4 for _ in range(4)]
            g[0][1] = "."
            g[3][2] = "."
            for bit, (r, c) in enumerate(((1, 1), (1, 2), (2, 1), (2, 2))):
                if (mask >> bit) & 1:
                    g[r][c] = "."
            four_by_four.append((4, 4, 3, 4, 2, ["".join(row) for row in g]))
        items.append(("all_4x4_interior", format_cases(four_by_four)))
        return items

    suite.exhaustive_cases(make_exhaustive)

    max_in_cases = [
        (50, 50, 10000, 10000, 10000, grid_hstripes(50, 50, i % 2))
        for i in range(100)
    ]
    suite.add("08_max_input", "full_100x50x50", format_cases(max_in_cases))

    max_out_cases = [
        (50, 50, 10000, 10000, 10000, grid_checker(50, 50, i % 2))
        for i in range(100)
    ]
    suite.add("09_max_output", "checker_100x50x50", format_cases(max_out_cases))

    format_text = (
        "\r\n  4  \r\n\r\n"
        " 3   3 \r\n"
        "5\t5\t1\r\n"
        "  #.#  \r\n"
        "  #.#\t\r\n"
        "###  \r\n\r\n"
        "5 4\r\n"
        "1 8 1\r\n"
        "#..##\r\n"
        "##.##\r\n"
        "#.#.#\r\n"
        "#####\r\n"
        "   2 2   \r\n"
        "27 11 11\r\n"
        "#.\r\n"
        ".#\r\n\r\n"
        "3 3\r\n"
        "5 5 1\r\n"
        "#.#\r\n"
        "#.#\r\n"
        "###\r\n"
    )
    suite.add("10_format", "crlf_spaces_blanks", format_text)
    format_extra = (
        "\n\n2\n\n"
        " 4 4 \n"
        "3 5 2\n"
        "####\n\n"
        "#..#\n"
        "#.##\n"
        "####\n\n\n"
        "2  2\n"
        "10   20   30\n"
        "..\n"
        "##\n\n"
    )
    suite.add("10_format", "blank_separators", format_extra)

    state_cases = []
    for i in range(50):
        if i % 5 == 0:
            state_cases.append((50, 50, 10000, 10000, 10000, grid_all(50, 50, ".")))
        elif i % 5 == 1:
            state_cases.append((2, 2, 1, 1, 1, ["##", "##"]))
        elif i % 5 == 2:
            state_cases.append((3, 3, 5, 5, 1, ["#.#", "#.#", "###"]))
        elif i % 5 == 3:
            state_cases.append((50, 50, 2000, 3000, 1500, grid_checker(50, 50, i % 2)))
        else:
            state_cases.append((2, 50, 100, 200, 50, grid_vstripes(2, 50, 0)))
    suite.add("11_state", "mixed_reset_check", format_cases(state_cases))
    state_more = [
        (50, 50, 10000, 10000, 1, grid_checker(50, 50, 0)),
        (2, 2, 10000, 10000, 10000, ["..", ".."]),
        (50, 50, 1, 1, 10000, grid_all(50, 50, "#")),
        (3, 3, 1, 100, 20, ["###", "#.#", "###"]),
        (50, 50, 10000, 1, 5000, grid_all(50, 50, ".")),
    ]
    suite.add("11_state", "size_jumps", format_cases(state_more))

    numeric_cases = [
        (50, 50, 10000, 10000, 10000, grid_all(50, 50, ".")),
        (50, 50, 10000, 10000, 10000, grid_all(50, 50, "#")),
        (50, 50, 10000, 10000, 10000, grid_checker(50, 50, 0)),
        (50, 50, 10000, 1, 10000, grid_all(50, 50, ".")),
        (50, 50, 1, 10000, 10000, grid_all(50, 50, "#")),
        (3, 3, 4, 4, 1, ["###", "#.#", "###"]),
        (3, 3, 4, 3, 1, ["###", "#.#", "###"]),
        (3, 3, 4, 5, 1, ["###", "#.#", "###"]),
        (4, 4, 2, 2, 1, ["####", "#..#", "#..#", "####"]),
        (4, 4, 10000, 10000, 10000, ["####", "#..#", "#.##", "####"]),
    ]
    suite.add("12_numeric", "cost_extremes", format_cases(numeric_cases))
    numeric_ties = [
        (3, 3, 1, 4, 1, ["###", "#.#", "###"]),
        (3, 3, 1, 3, 1, ["###", "#.#", "###"]),
        (3, 3, 1, 5, 1, ["###", "#.#", "###"]),
        (5, 3, 2, 6, 1, ["#####", "#.#.#", "#####"]),
        (5, 3, 3, 6, 1, ["#####", "#.#.#", "#####"]),
        (50, 50, 10000, 10000, 2500, grid_checker(50, 50, 1)),
    ]
    suite.add("12_numeric", "exact_ties", format_cases(numeric_ties))

    rng_long = random.Random(77777)
    long_run_rand = [
        (
            50,
            50,
            rng_long.randint(1000, 10000),
            rng_long.randint(1000, 10000),
            rng_long.randint(500, 5000),
            grid_random(rng_long, 50, 50, 0.5),
        )
        for _ in range(100)
    ]
    suite.add("13_long_run", "rand_100x50x50", format_cases(long_run_rand))

    long_run_adv = []
    for i in range(100):
        if i % 4 == 0:
            long_run_adv.append((50, 50, 3000, 3000, 1500, grid_spiral(50, 50)))
        elif i % 4 == 1:
            long_run_adv.append((50, 50, 5000, 5000, 2500, grid_rings(50, 50)))
        elif i % 4 == 2:
            long_run_adv.append((50, 50, 4000, 4000, 2000, grid_snake(50, 50)))
        else:
            long_run_adv.append((50, 50, 2000, 2000, 1000, grid_cross(50, 50)))
    suite.add("13_long_run", "shapes_100x50x50", format_cases(long_run_adv))

    extreme_cases = []
    for i in range(100):
        g = grid_checker(50, 50, i % 2)
        if i >= 2:
            rows = [list(row) for row in g]
            rr = 1 + (i // 48)
            cc = 1 + (i % 48)
            rows[rr][cc] = "." if rows[rr][cc] == "#" else "#"
            g = ["".join(row) for row in rows]
        extreme_cases.append((50, 50, 10000, 10000, 10000, g))
    suite.add("14_extreme", "max_all_combined", format_cases(extreme_cases))

    envelope_text = (
        "0003\r\n"
        " \t \r\n"
        "0003\t0003\r\n"
        "00005\t00005 00001\r\n"
        "#.#\t\r\n"
        "\r\n"
        " #.# \r\n"
        "###\r\n"
        "0005 0004\r\n"
        "0001 0008 0001\r\n"
        "#..##\r\n"
        "##.##\r\n"
        "#.#.#\r\n"
        "#####\r\n"
        "0002 0002\r\n"
        "0027 0011 0011\r\n"
        "#.\r\n"
        ".#"
    )
    suite.add(
        "15_envelope",
        "no_eof_nl_zeros_tabs_crlf",
        envelope_text,
        expected=parse_and_solve(envelope_text),
        raw=True,
    )

    rec_cases = [
        (50, 50, 1, 10000, 1000, grid_snake(50, 50)),
        (50, 50, 500, 500, 500, grid_snake(50, 50)),
        (50, 50, 1000, 1000, 1000, grid_spiral(50, 50)),
        (50, 50, 100, 10000, 10000, grid_spiral(50, 50)),
    ]
    suite.add("16_recursion", "deep_snake_spiral", format_cases(rec_cases))

    mem_cases = [
        (50, 50, 10000, 10000, 10000, grid_random(random.Random(31415 + i), 50, 50, 0.5))
        for i in range(100)
    ]
    suite.add("17_memory", "max_graph_alloc", format_cases(mem_cases))

    suite.skip(
        "18_precision",
        "NWERC11F uses only exact integer grid costs d, f, and b (1..10000) with no floating point, division, or rounding.",
    )
    suite.skip(
        "19_collision",
        "NWERC11F has fixed 50x50 grid coordinates indexed directly in flat arrays and needs no hash tables or dynamic keys.",
    )

    bridge_grid = [
        "#" * 11,
        "#.#.#.#.#.#",
        "#" * 11,
    ]
    peninsula_grid = [
        "########",
        "#......#",
        "#.#..#.#",
        "#.#..#.#",
        "#......#",
        "########",
    ]
    trap_cases = [
        (11, 3, 1, 10, 1, bridge_grid),
        (11, 3, 2, 10, 1, bridge_grid),
        (11, 3, 3, 10, 1, bridge_grid),
        (8, 6, 10, 3, 2, peninsula_grid),
        (8, 6, 10, 5, 2, peninsula_grid),
        (5, 4, 1, 8, 1, ["#..##", "##.##", "#.#.#", "#####"]),
        (7, 5, 1, 6, 1, ["#######", "#.#.#.#", "##.#.##", "#.#.#.#", "#######"]),
    ]
    suite.add("20_heuristic_trap", "bridge_and_peninsula", format_cases(trap_cases))

    report = suite.write()
    print(
        f"generated {report['case_count']} cases, "
        f"max_in={report['max_input_bytes']}/{report['max_input_target']}, "
        f"max_out={report['max_output_bytes']}/{report['max_output_target']}"
    )


if __name__ == "__main__":
    main()
