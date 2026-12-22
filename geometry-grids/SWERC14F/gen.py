#!/usr/bin/env python3
import bisect
import pathlib
import random
import sys

ROOT = pathlib.Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_N = 50000
MAX_DIM = 500
INT32_MIN = -2147483648
INT32_MAX = 2147483647
MAX_INPUT_BYTES = 1600006
MAX_OUTPUT_BYTES = 11


class ChunkedIntervals:
    CHUNK_SIZE = 256

    def __init__(self):
        self.chunks = []
        self.max_y1s = []
        self.max_y2s = []

    def _rebuild_meta(self, idx):
        chunk = self.chunks[idx]
        self.max_y1s[idx] = chunk[-1][0]
        self.max_y2s[idx] = max(item[1] for item in chunk)

    def insert(self, y1, y2, stone_id):
        key = (y1, y2, stone_id)
        if not self.chunks:
            self.chunks.append([key])
            self.max_y1s.append(y1)
            self.max_y2s.append(y2)
            return
        idx = bisect.bisect_left(self.max_y1s, y1)
        if idx == len(self.chunks):
            idx -= 1
        chunk = self.chunks[idx]
        pos = bisect.bisect_left(chunk, key)
        chunk.insert(pos, key)
        if len(chunk) > self.CHUNK_SIZE * 2:
            mid = len(chunk) // 2
            right = chunk[mid:]
            del chunk[mid:]
            self.chunks.insert(idx + 1, right)
            self.max_y1s.insert(idx + 1, right[-1][0])
            self.max_y2s.insert(idx + 1, max(item[1] for item in right))
        self._rebuild_meta(idx)

    def remove(self, y1, y2, stone_id):
        key = (y1, y2, stone_id)
        idx = bisect.bisect_left(self.max_y1s, y1)
        while idx < len(self.chunks):
            chunk = self.chunks[idx]
            pos = bisect.bisect_left(chunk, key)
            if pos < len(chunk) and chunk[pos] == key:
                del chunk[pos]
                if not chunk:
                    del self.chunks[idx]
                    del self.max_y1s[idx]
                    del self.max_y2s[idx]
                else:
                    self._rebuild_meta(idx)
                return
            idx += 1
        raise RuntimeError(f"missing active interval {key}")

    def query_overlapping(self, y1, y2):
        hits = []
        for idx, chunk in enumerate(self.chunks):
            if chunk[0][0] > y2:
                break
            if self.max_y2s[idx] < y1:
                continue
            for item_y1, item_y2, stone_id in chunk:
                if item_y1 > y2:
                    break
                if item_y2 >= y1:
                    hits.append(stone_id)
        return hits


def solve_bruteforce(rects):
    count = len(rects)
    parent = list(range(count))
    areas = [rect[2] * rect[3] for rect in rects]

    def find(node):
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    def union(first, second):
        ra = find(first)
        rb = find(second)
        if ra == rb:
            return
        parent[rb] = ra
        areas[ra] += areas[rb]

    for i in range(count):
        xi, yi, wi, hi = rects[i]
        xi2 = xi + wi
        yi2 = yi + hi
        for j in range(i + 1, count):
            xj, yj, wj, hj = rects[j]
            xj2 = xj + wj
            yj2 = yj + hj
            if xi <= xj2 and xj <= xi2 and yi <= yj2 and yj <= yi2:
                assert max(xi, xj) == min(xi2, xj2) or max(yi, yj) == min(yi2, yj2), (
                    f"overlapping rectangles {rects[i]} and {rects[j]}"
                )
                union(i, j)
    return max(areas[i] for i in range(count) if parent[i] == i)


def solve_sweep_active(rects):
    count = len(rects)
    parent = list(range(count))
    areas = [rect[2] * rect[3] for rect in rects]

    def find(node):
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    def union(first, second):
        ra = find(first)
        rb = find(second)
        if ra == rb:
            return
        if areas[ra] < areas[rb]:
            ra, rb = rb, ra
        parent[rb] = ra
        areas[ra] += areas[rb]

    events = []
    for idx, (x, y, w, h) in enumerate(rects):
        events.append((x, 0, y, y + h, idx))
        events.append((x + w, 1, y, y + h, idx))
    events.sort()

    active = ChunkedIntervals()
    for _, kind, y1, y2, idx in events:
        if kind == 0:
            for other in active.query_overlapping(y1, y2):
                union(idx, other)
            active.insert(y1, y2, idx)
        else:
            active.remove(y1, y2, idx)
    return max(areas[i] for i in range(count) if parent[i] == i)


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    rects = []
    pos = 1
    for _ in range(count):
        x = int(tokens[pos])
        y = int(tokens[pos + 1])
        w = int(tokens[pos + 2])
        h = int(tokens[pos + 3])
        pos += 4
        rects.append((x, y, w, h))
    return f"{solve_sweep_active(rects)}\n"


def format_case(rects):
    lines = [str(len(rects))]
    for x, y, w, h in rects:
        lines.append(f"{x} {y} {w} {h}")
    return "\n".join(lines) + "\n"


def check_rects_legal(rects):
    assert 1 <= len(rects) <= MAX_N, f"bad N={len(rects)}"
    for x, y, w, h in rects:
        assert 1 <= w <= MAX_DIM and 1 <= h <= MAX_DIM, f"bad dims {(w, h)}"
        assert INT32_MIN <= x and x + w <= INT32_MAX, f"bad x {(x, w)}"
        assert INT32_MIN <= y and y + h <= INT32_MAX, f"bad y {(y, h)}"


def bsp_split(x, y, w, h, target_count, rng):
    rects = [(x, y, w, h)]
    attempts = 0
    while len(rects) < target_count and attempts < target_count * 4:
        attempts += 1
        idx = rng.randrange(len(rects))
        rx, ry, rw, rh = rects[idx]
        if rw <= 1 and rh <= 1:
            continue
        if rw > 1 and (rh <= 1 or rng.random() < 0.5):
            cut = rng.randint(1, rw - 1)
            rects[idx] = (rx, ry, cut, rh)
            rects.append((rx + cut, ry, rw - cut, rh))
        else:
            cut = rng.randint(1, rh - 1)
            rects[idx] = (rx, ry, rw, cut)
            rects.append((rx, ry + cut, rw, rh - cut))
    return rects


def random_non_overlapping_tiled(rng, count):
    cols = max(1, int(count**0.5) + 2)
    cell_w = rng.choice([2, 3, 5, 10, 50, 200, 500])
    cell_h = rng.choice([2, 3, 5, 10, 50, 200, 500])
    origin_x = rng.randint(-1000000000, 1000000000)
    origin_y = rng.randint(-1000000000, 1000000000)
    mode = rng.randrange(4)
    rects = []
    if mode == 0:
        for i in range(count):
            row = i // cols
            col = i % cols
            bx = origin_x + col * cell_w
            by = origin_y + row * cell_h
            w = rng.randint(1, cell_w)
            h = rng.randint(1, cell_h)
            dx = rng.randint(0, cell_w - w)
            dy = rng.randint(0, cell_h - h)
            rects.append((bx + dx, by + dy, w, h))
    elif mode == 1:
        boxes = bsp_split(origin_x, origin_y, min(500, max(20, count)), min(500, max(20, count)), count, rng)
        drop_rate = rng.uniform(0.0, 0.35)
        kept = [box for box in boxes if rng.random() >= drop_rate]
        rects = kept if kept else [boxes[0]]
    elif mode == 2:
        for i in range(count):
            row = i // cols
            col = i % cols
            if (row + col) % 2 == 0:
                bx = origin_x + col * cell_w
                by = origin_y + row * cell_h
                rects.append((bx, by, cell_w, cell_h))
            else:
                bx = origin_x + col * cell_w
                by = origin_y + row * cell_h
                w = rng.randint(1, max(1, cell_w - 1))
                h = rng.randint(1, max(1, cell_h - 1))
                rects.append((bx, by, w, h))
    else:
        for i in range(count):
            row = i // cols
            col = i % cols
            bx = origin_x + col * cell_w
            by = origin_y + row * cell_h
            if rng.random() < 0.7:
                rects.append((bx, by, cell_w, cell_h))
            else:
                w = rng.randint(1, cell_w)
                h = rng.randint(1, cell_h)
                rects.append((bx, by, w, h))
    rng.shuffle(rects)
    return rects


def build_exact_area_rects(target_area, origin_x, origin_y):
    full_squares = target_area // (MAX_DIM * MAX_DIM)
    remainder = target_area % (MAX_DIM * MAX_DIM)
    rects = []
    cols = 100
    for idx in range(full_squares):
        row = idx // cols
        col = idx % cols
        rects.append((origin_x + col * MAX_DIM, origin_y + row * MAX_DIM, MAX_DIM, MAX_DIM))
    full_rows = full_squares // cols
    tail_col = full_squares % cols
    cur_x = origin_x + tail_col * MAX_DIM
    cur_y = origin_y + full_rows * MAX_DIM
    rem_w = remainder // MAX_DIM
    rem_h = remainder % MAX_DIM
    if rem_w > 0:
        rects.append((cur_x, cur_y, rem_w, MAX_DIM))
        cur_x += rem_w
    if rem_h > 0:
        rects.append((cur_x, cur_y, 1, rem_h))
    return rects


def build_snake(count, width, height, origin_x, origin_y, cols=250):
    rects = []
    for idx in range(count):
        row = idx // cols
        col = idx % cols
        if row % 2 == 1:
            col = cols - 1 - col
        rects.append((origin_x + col * width, origin_y + row * height, width, height))
    return rects


def build_linear_chain(count, width, height, origin_x, origin_y):
    rects = []
    for idx in range(count):
        rects.append((origin_x + idx * width, origin_y, width, height))
    return rects


def build_corner_chain(count, size, origin_x, origin_y):
    rects = []
    for idx in range(count):
        rects.append((origin_x + idx * size, origin_y + idx * size, size, size))
    return rects


def verify_self_checks():
    sample_rects = [
        (14, 1, 2, 2),
        (16, 9, 1, 5),
        (11, 3, 5, 2),
        (3, 4, 2, 5),
        (5, 9, 3, 2),
        (21, 3, 2, 8),
        (13, 2, 1, 1),
        (13, 8, 3, 5),
    ]
    assert solve_bruteforce(sample_rects) == 20
    assert solve_sweep_active(sample_rects) == 20
    assert solve_bruteforce([(0, 0, 10, 10), (10, 10, 5, 5)]) == 125
    assert solve_sweep_active([(0, 0, 10, 10), (10, 10, 5, 5)]) == 125
    assert solve_bruteforce([(0, 0, 10, 10), (11, 10, 5, 5)]) == 100
    assert solve_sweep_active([(0, 0, 10, 10), (11, 10, 5, 5)]) == 100
    rng = random.Random(42)
    for _ in range(25):
        batch = random_non_overlapping_tiled(rng, 40)
        check_rects_legal(batch)
        assert solve_bruteforce(batch) == solve_sweep_active(batch)


def main():
    verify_self_checks()
    suite = Suite(
        "SWERC14F",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample_text = (
        "8\n"
        "14 1 2 2\n"
        "16 9 1 5\n"
        "11 3 5 2\n"
        "3 4 2 5\n"
        "5 9 3 2\n"
        "21 3 2 8\n"
        "13 2 1 1\n"
        "13 8 3 5\n"
    )
    suite.sample(sample_text)

    suite.add("02_tiny", "single_unit", format_case([(-7, 13, 1, 1)]))
    suite.add("02_tiny", "single_max_stone", format_case([(0, 0, 500, 500)]))
    suite.add("02_tiny", "two_disjoint", format_case([(0, 0, 2, 3), (3, 0, 4, 5)]))
    suite.add("02_tiny", "two_edge_touch", format_case([(0, 0, 2, 3), (2, 0, 4, 3)]))
    suite.add("02_tiny", "two_corner_touch", format_case([(0, 0, 2, 3), (2, 3, 4, 5)]))
    suite.add("02_tiny", "four_pinwheel_origin", format_case([(-5, -5, 5, 5), (0, -5, 4, 6), (-3, 0, 3, 7), (0, 0, 2, 2)]))

    suite.add(
        "03_boundary",
        "int32_four_corners",
        format_case([
            (INT32_MIN, INT32_MIN, 500, 500),
            (INT32_MIN + 500, INT32_MIN + 500, 1, 1),
            (INT32_MAX - 500, INT32_MAX - 500, 500, 500),
            (INT32_MAX - 501, INT32_MAX - 501, 1, 1),
            (INT32_MIN, INT32_MAX - 500, 500, 500),
            (INT32_MAX - 500, INT32_MIN, 500, 500),
        ]),
    )
    suite.add(
        "03_boundary",
        "gap_one_vs_zero",
        format_case([
            (0, 0, 500, 500),
            (501, 0, 500, 500),
            (0, 501, 500, 500),
            (501, 501, 500, 500),
            (500, 500, 1, 1),
        ]),
    )
    suite.add(
        "03_boundary",
        "negative_to_positive_cross",
        format_case([
            (-500, -500, 500, 500),
            (0, 0, 500, 500),
            (-1000, 0, 500, 500),
            (500, -500, 500, 500),
        ]),
    )
    suite.add(
        "03_boundary",
        "max_dim_unit_touch",
        format_case([
            (-2147483648, 0, 500, 500),
            (-2147483148, 499, 1, 1),
            (-2147483147, 500, 500, 500),
        ]),
    )

    suite.add("04_structured", "sorted_horizontal", format_case(build_linear_chain(200, 10, 10, 0, 0)))
    suite.add("04_structured", "reverse_horizontal", format_case(list(reversed(build_linear_chain(200, 10, 10, 0, 0)))))
    suite.add("04_structured", "vertical_column", format_case([(0, i * 10, 20, 10) for i in range(200)]))
    suite.add("04_structured", "checkerboard_10x10", format_case([(c * 5, r * 5, 5, 5) for r in range(10) for c in range(10) if (r + c) % 2 == 0]))
    suite.add("04_structured", "disjoint_grid_20x20", format_case([(c * 7, r * 7, 5, 5) for r in range(20) for c in range(20)]))
    suite.add("04_structured", "concentric_rings", format_case(
        [(c * 2, 0, 2, 2) for c in range(20)]
        + [(c * 2, 38, 2, 2) for c in range(20)]
        + [(0, r * 2, 2, 2) for r in range(1, 19)]
        + [(38, r * 2, 2, 2) for r in range(1, 19)]
        + [(10 + c * 2, 10, 2, 2) for c in range(10)]
    ))

    adv_vtjunc = [(0, 0, 500, 500)] + [(500, y, 1, 1) for y in range(500)] + [(501, 499, 400, 500)]
    suite.add("05_adversarial", "vertical_t_junction", format_case(adv_vtjunc))
    adv_htjunc = [(0, 0, 500, 500)] + [(x, 500, 1, 1) for x in range(500)] + [(499, 501, 500, 400)]
    suite.add("05_adversarial", "horizontal_t_junction", format_case(adv_htjunc))
    suite.add("05_adversarial", "diagonal_corner_chain", format_case(build_corner_chain(250, 100, -10000, -10000)))
    suite.add("05_adversarial", "shared_x_interleaved", format_case(
        [(0, i * 2, 500, 2) for i in range(200)] + [(-500, i * 2 + 1, 500, 2) for i in range(199)]
    ))
    suite.add("05_adversarial", "shared_y_interleaved", format_case(
        [(i * 2, 0, 2, 500) for i in range(200)] + [(i * 2 + 1, -500, 2, 500) for i in range(199)]
    ))
    suite.add("05_adversarial", "bridge_two_giants", format_case([
        (0, 0, 500, 500),
        (500, 500, 1, 1),
        (501, 501, 500, 500),
        (2000, 0, 500, 500),
        (2500, 0, 499, 500),
    ]))

    def make_random_block(rng, per_seed):
        rects = random_non_overlapping_tiled(rng, per_seed)
        check_rects_legal(rects)
        return format_case(rects)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        cases = []
        base_cells = [(0, 0), (1, 0), (0, 1), (1, 1)]
        for mask in range(1, 16):
            rects = [(cx, cy, 1, 1) for bit, (cx, cy) in enumerate(base_cells) if (mask >> bit) & 1]
            cases.append((f"mask_{mask:02d}", format_case(rects)))
        return cases

    suite.exhaustive_cases(make_exhaustive)

    max_input_rects = [
        (-2000000000 + (idx % 250) * 501, -2000000000 + (idx // 250) * 501, 500, 500)
        for idx in range(MAX_N)
    ]
    suite.add("08_max_input", "fifty_thousand_disjoint_neg", format_case(max_input_rects))

    max_out_rects = build_exact_area_rects(INT32_MAX, -100000, -100000)
    assert sum(w * h for _, _, w, h in max_out_rects) == INT32_MAX
    suite.add("09_max_output", "exact_int32_max_area", format_case(max_out_rects))

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "  3  \n\n  -5   -5  5   5 \n\n 0  0   3  4\n\n   10  10  2  2  \n",
        raw=True,
    )

    state_rects = [
        (0, 0, 10, 10),
        (10, 10, 5, 5),
        (100, 100, 20, 1),
        (100, 101, 20, 1),
        (500, 500, 10, 10),
        (511, 500, 10, 10),
    ]
    suite.add("11_state", "mixed_components", format_case(state_rects))

    numeric_rects = build_exact_area_rects(INT32_MAX - 1, -2147483648, 0) + [
        (2147483147, -2147483648, 500, 500),
        (2147483147, 2147483147, 500, 500),
    ]
    suite.add("12_numeric", "int32_area_and_bounds", format_case(numeric_rects))

    suite.add("13_long_run", "snake_50k", format_case(build_snake(MAX_N, 100, 100, -1000000, -1000000)))
    suite.add(
        "13_long_run",
        "same_x_strips_50k",
        format_case([(-1000000000, -1000000000 + i, 500, 1) for i in range(MAX_N)]),
    )
    suite.add(
        "13_long_run",
        "same_y_strips_50k",
        format_case([(-1000000000 + i, -1000000000, 1, 500) for i in range(MAX_N)]),
    )
    suite.add(
        "13_long_run",
        "checkerboard_corners_50k",
        format_case([(-1000000000 + (i % 500) * 400 + ((i // 500) % 2) * 200, -1000000000 + (i // 500) * 200, 200, 200) for i in range(MAX_N)]),
    )
    rng_long = random.Random(20261313)
    suite.add("13_long_run", "bsp_50k", format_case(bsp_split(-50000, -50000, 500, 500, MAX_N, rng_long)))

    filler_count = MAX_N - len(max_out_rects)
    extreme_rects = build_exact_area_rects(INT32_MAX, -2000000000, -2000000000) + [
        (-1500000000 + (idx % 250) * 501, -1500000000 + (idx // 250) * 501, 500, 500)
        for idx in range(filler_count)
    ]
    assert len(extreme_rects) == MAX_N
    suite.add("14_extreme", "max_n_neg_and_int32_area", format_case(extreme_rects))

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "2\n0 0 3 4\n3 4 2 5",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "crlf_tabs_leading_zeros_plus",
        "0003\r\n\t+000  -0005  004  005\r\n\r\n004\t+000\t003\t002\r\n-004  -0005  004  001",
        raw=True,
    )

    suite.add("16_recursion", "linear_chain_50k", format_case(build_linear_chain(MAX_N, 1, 1, -25000, 0)))

    suite.add(
        "17_memory",
        "max_events_50k_mixed",
        format_case([(i * 2, i * 2, 2, 2) for i in range(MAX_N)]),
    )

    suite.add(
        "20_heuristic_trap",
        "corners_and_small_beat_big",
        format_case([
            (0, 0, 500, 500),
            (1000, 0, 300, 300),
            (1300, 300, 300, 300),
            (1600, 600, 260, 270),
        ]),
    )

    suite.skip(
        "18_precision",
        "the problem uses exact signed integer coordinates and exact integer rectangle areas with no floating point",
    )
    suite.skip(
        "19_collision",
        "the solution uses radix sort and disjoint-set arrays with no hash table or dictionary container",
    )

    suite.write()


if __name__ == "__main__":
    main()
