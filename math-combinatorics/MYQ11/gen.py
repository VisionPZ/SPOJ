#!/usr/bin/env python3
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT
while TOOLS != TOOLS.parent and not (TOOLS / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    TOOLS = TOOLS.parent
sys.path.insert(0, str(TOOLS / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


def brute_simulate(height, width, obstacles, length):
    if height <= 1 or length >= width or length <= 0:
        return 0
    obs = set(obstacles)

    def is_blocked(x, y):
        if x >= height or y < 0 or y >= width:
            return True
        if x < 0:
            return False
        return (x, y) in obs

    best = 0
    for left in range(width - length + 1):
        right = left + length
        for start_y in range(left, right):
            for start_dy in (-1, 1):
                x, y, dx, dy = 0, start_y, 1, start_dy
                dist = 0
                seen = set()
                while True:
                    state = (x, y, dx, dy)
                    if state in seen:
                        score = 0
                        break
                    seen.add(state)
                    if x == 0 and dx == -1:
                        if left <= y < right:
                            dx = 1
                            if y + dy < 0 or y + dy >= width:
                                dy = -dy
                            continue
                        score = dist
                        break
                    bv = is_blocked(x + dx, y)
                    bh = is_blocked(x, y + dy)
                    if bv and bh:
                        dx = -dx
                        dy = -dy
                    elif bv:
                        dx = -dx
                    elif bh:
                        dy = -dy
                    elif (x + dx, y + dy) in obs:
                        dx = -dx
                        dy = -dy
                    else:
                        x += dx
                        y += dy
                        dist += 1
                if score > best:
                    best = score
    return best


def empty_grid_answers(height, width):
    ans = [0] * (width + 1)
    if height <= 1 or width <= 1:
        return ans
    step = 2 * (height - 1)
    period = 2 * (width - 1)
    stride = width + 1
    rect = [0] * (stride * stride)
    g = math.gcd(step, period)
    cyc_len = period // g
    max_col = width - 1
    cols = [u if u <= max_col else period - u for u in range(period)]
    adv = [0] * period
    cur_step = step % period
    for u in range(period):
        nxt = u + cur_step
        if nxt >= period:
            nxt -= period
        adv[u] = nxt
    for u0 in range(period):
        lo = hi = cols[u0]
        u = u0
        dist = 0
        for _ in range(cyc_len):
            u = adv[u]
            dist += step
            c = cols[u]
            if c < lo:
                l_lo = hi - lo + 1
                l_hi = max_col - c
                idx = l_lo * stride + l_hi
                if dist > rect[idx]:
                    rect[idx] = dist
                lo = c
            elif c > hi:
                l_lo = hi - lo + 1
                l_hi = c
                idx = l_lo * stride + l_hi
                if dist > rect[idx]:
                    rect[idx] = dist
                hi = c
    for l_lo in range(1, width):
        row_max = 0
        row_off = l_lo * stride
        for l_hi in range(width - 1, l_lo - 1, -1):
            v = rect[row_off + l_hi]
            if v > row_max:
                row_max = v
            if row_max > ans[l_hi]:
                ans[l_hi] = row_max
    return ans


def parse_input(text):
    tokens = text.split()
    if not tokens:
        return None
    it = iter(tokens)
    height = int(next(it))
    width = int(next(it))
    obs_count = int(next(it))
    obstacles = []
    for _ in range(obs_count):
        obstacles.append((int(next(it)), int(next(it))))
    query_count = int(next(it))
    queries = [int(next(it)) for _ in range(query_count)]
    return height, width, obstacles, queries


def oracle(text):
    parsed = parse_input(text)
    if parsed is None:
        return ""
    height, width, obstacles, queries = parsed
    if height <= 1 or width <= 1:
        return "\n".join("0" for _ in queries) + "\n"
    if not obstacles:
        ans = empty_grid_answers(height, width)
        out = [str(ans[q] if 1 <= q < width else 0) for q in queries]
        return "\n".join(out) + "\n"
    row1 = {y for x, y in obstacles if x == 1 and 0 <= y < width}
    if len(row1) == width:
        return "\n".join("0" for _ in queries) + "\n"
    cache = {}
    out = []
    for q in queries:
        if q < 1 or q >= width:
            out.append("0")
        else:
            if q not in cache:
                cache[q] = brute_simulate(height, width, obstacles, q)
            out.append(str(cache[q]))
    return "\n".join(out) + "\n"


def format_case(height, width, obstacles, queries):
    lines = [f"{height} {width}", str(len(obstacles))]
    for x, y in obstacles:
        lines.append(f"{x} {y}")
    lines.append(str(len(queries)))
    for q in queries:
        lines.append(str(q))
    return "\n".join(lines) + "\n"


def format_full_grid(height, width, queries, reverse=False, keep_fn=None):
    parts = [f"{height} {width}"]
    obs_lines = []
    xs = range(height - 1, 0, -1) if reverse else range(1, height)
    for x in xs:
        if keep_fn is None:
            for y in range(width):
                obs_lines.append(f"{x} {y}")
        else:
            for y in range(width):
                if keep_fn(x, y):
                    obs_lines.append(f"{x} {y}")
    parts.append(str(len(obs_lines)))
    parts.extend(obs_lines)
    parts.append(str(len(queries)))
    parts.extend(str(q) for q in queries)
    return "\n".join(parts) + "\n"


def check_assertions():
    assert brute_simulate(3, 4, [(2, 3)], 3) == 6
    assert brute_simulate(3, 4, [], 1) == 8
    assert brute_simulate(1, 5, [], 1) == 0
    assert brute_simulate(5, 5, [], 1) == 0
    for h in range(1, 8):
        for w in range(1, 8):
            fast = empty_grid_answers(h, w)
            for length in range(1, w + 1):
                assert fast[length] == brute_simulate(h, w, [], length)


def trace_worked_example():
    height, width, obs, length = 3, 4, {(2, 3)}, 3
    left, right = 0, 3
    x, y, dx, dy = 0, 1, 1, 1
    dist = 0
    lines = ["start (0, 1) dir (+1, +1) reflector [0, 2]"]
    for _ in range(12):
        if x == 0 and dx == -1:
            if left <= y < right:
                dx = 1
                if y + dy < 0 or y + dy >= width:
                    dy = -dy
                lines.append(f"reflect bottom ({x}, {y}) -> dir ({dx:+d}, {dy:+d}) dist={dist}")
                continue
            lines.append(f"finish ({x}, {y}) outside [0, 2] score={dist}")
            break
        bv = (x + dx >= height) or ((x + dx, y) in obs)
        bh = (y + dy < 0 or y + dy >= width) or ((x, y + dy) in obs)
        if bv and bh:
            dx, dy = -dx, -dy
            lines.append(f"bounce corner ({x}, {y}) -> dir ({dx:+d}, {dy:+d}) dist={dist}")
        elif bv:
            dx = -dx
            lines.append(f"bounce top ({x}, {y}) -> dir ({dx:+d}, {dy:+d}) dist={dist}")
        elif bh:
            dy = -dy
            lines.append(f"bounce side ({x}, {y}) -> dir ({dx:+d}, {dy:+d}) dist={dist}")
        elif (x + dx, y + dy) in obs:
            ox, oy = x + dx, y + dy
            dx, dy = -dx, -dy
            lines.append(f"bounce obs ({ox}, {oy}) at ({x}, {y}) -> dir ({dx:+d}, {dy:+d}) dist={dist}")
        else:
            x += dx
            y += dy
            dist += 1
            lines.append(f"step {dist}: ({x}, {y}) dir ({dx:+d}, {dy:+d})")
    return "\n".join(lines)


def build_suite():
    check_assertions()
    suite = Suite(
        "MYQ11",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=7778025,
        max_output_bytes=8000,
    )

    suite.sample("3 4\n1\n2 3\n1\n3\n")

    suite.add("02_tiny", "1x1", format_case(1, 1, [], [1]))
    suite.add("02_tiny", "1x5", format_case(1, 5, [], [1, 2, 3, 4, 5]))
    suite.add("02_tiny", "5x1", format_case(5, 1, [(1, 0), (3, 0)], [1, 2]))
    suite.add("02_tiny", "2x2_empty", format_case(2, 2, [], [1, 2]))
    suite.add("02_tiny", "2x2_blocked", format_case(2, 2, [(1, 0), (1, 1)], [1, 2]))
    suite.add("02_tiny", "2x3_single", format_case(2, 3, [(1, 0)], [1, 2]))
    suite.add("02_tiny", "3x2_single", format_case(3, 2, [(2, 0)], [1, 2]))

    suite.add("03_boundary", "sample_mirror", format_case(3, 4, [(2, 0)], [1, 2, 3, 4]))
    suite.add("03_boundary", "sample_all_l", format_case(3, 4, [(2, 3)], [1, 2, 3, 4, 5]))
    suite.add("03_boundary", "obs_row1_left", format_case(4, 5, [(1, 0)], [1, 2, 3, 4, 5]))
    suite.add("03_boundary", "obs_row1_right", format_case(4, 5, [(1, 4)], [1, 2, 3, 4, 5]))
    suite.add("03_boundary", "obs_top_left", format_case(5, 6, [(4, 0)], [1, 2, 3, 4, 5, 6]))
    suite.add("03_boundary", "obs_top_right", format_case(5, 6, [(4, 5)], [1, 2, 3, 4, 5, 6]))
    suite.add("03_boundary", "tall_1000x2", format_case(1000, 2, [], [1, 2]))
    suite.add("03_boundary", "wide_2x1000", format_case(2, 1000, [], list(range(1, 1001))))
    suite.add("03_boundary", "square_empty_1000", format_case(1000, 1000, [], list(range(1, 1001))))

    suite.add("04_structured", "vert_wall", format_case(6, 7, [(x, 3) for x in range(1, 6)], list(range(1, 8))))
    suite.add("04_structured", "horiz_wall_gap", format_case(6, 7, [(3, y) for y in range(7) if y != 3], list(range(1, 8))))
    suite.add("04_structured", "horiz_wall_full", format_case(6, 7, [(2, y) for y in range(7)], list(range(1, 8))))
    suite.add("04_structured", "diagonal", format_case(6, 6, [(i, i) for i in range(1, 6)], list(range(1, 7))))
    suite.add("04_structured", "checkerboard", format_case(6, 7, [(x, y) for x in range(1, 6) for y in range(7) if (x + y) % 2 == 0], list(range(1, 8))))
    suite.add("04_structured", "alt_cols", format_case(6, 8, [(x, y) for x in range(1, 6) for y in range(0, 8, 2)], list(range(1, 9))))
    suite.add("04_structured", "duplicates", format_case(5, 6, [(2, 2), (2, 2), (3, 4), (3, 4), (4, 1)], list(range(1, 7))))
    suite.add("04_structured", "symmetric", format_case(6, 7, [(2, 1), (2, 5), (4, 2), (4, 4)], list(range(1, 8))))

    suite.add("05_adversarial", "empty_1000x999", format_case(1000, 999, [], list(range(1, 1000))))
    suite.add("05_adversarial", "empty_999x1000", format_case(999, 1000, [], list(range(1, 1001))))
    suite.add("05_adversarial", "corner_bounce_trap", format_case(5, 6, [(1, 1), (1, 3), (1, 5)], list(range(1, 7))))
    suite.add("05_adversarial", "inplace_cycle_box", format_case(5, 6, [(1, 0), (1, 2), (2, 1), (3, 0), (3, 2)], list(range(1, 7))))
    suite.add("05_adversarial", "interior_cavity", format_case(7, 7, [(2, 2), (2, 3), (2, 4), (3, 2), (3, 4), (4, 2), (4, 3), (4, 4)], list(range(1, 8))))
    suite.add("05_adversarial", "merge_rays", format_case(6, 7, [(3, 2), (3, 4), (4, 3)], list(range(1, 8))))
    suite.add("05_adversarial", "row1_blocked_1000", format_case(1000, 1000, [(1, y) for y in range(1000)], list(range(1, 1001))))

    def make_random_case(rng, _per_seed):
        height = rng.randint(2, 9)
        width = rng.randint(2, 9)
        cells = [(x, y) for x in range(1, height) for y in range(width)]
        count = rng.randint(0, len(cells))
        obs = rng.sample(cells, count)
        queries = list(range(1, width + 2))
        rng.shuffle(queries)
        return format_case(height, width, obs, queries)

    suite.random_cases(make_random_case, seeds=32, per_seed=1)

    for mask in range(1, 8):
        obs = [(1, y) for y in range(3) if (mask >> y) & 1]
        suite.add("07_exhaustive", f"2x3_m{mask}", format_case(2, 3, obs, [1, 2, 3]))
    for mask in range(8):
        obs = [(2, y) for y in range(3) if (mask >> y) & 1]
        suite.add("07_exhaustive", f"3x3_top_m{mask}", format_case(3, 3, obs, [1, 2, 3]))

    suite.add("08_max_input", "full_999k", format_full_grid(1000, 1000, list(range(1, 1001))))

    suite.add("09_max_output", "empty_999x1000_q1000_l997", format_case(999, 1000, [], [997] * 1000))

    suite.add(
        "10_format",
        "extra_whitespace",
        "\n  3   4 \n\n  1 \n\n 2    3  \n\n  3 \n 1\n  2 \n   3 \n\n",
    )
    suite.add(
        "10_format",
        "single_line",
        "3 4 1 2 3 4 1 2 3 4\n",
    )

    state_queries = []
    for k in range(250):
        state_queries.extend([1, 998, 2, 997])
    suite.add("11_state", "interleaved_1000", format_case(999, 1000, [], state_queries))

    suite.add(
        "12_numeric",
        "huge_l",
        format_case(4, 5, [(2, 3)], [1, 2, 3, 4, 5, 1000, 1000000, 2147483647, 9999999999999999999, 10**30]),
    )

    suite.add("13_long_run", "empty_1000x999_all", format_case(1000, 999, [], list(range(1, 1000)) + [1]))

    suite.add("14_extreme", "full_999k_rev_l1", format_full_grid(1000, 1000, [1] * 1000, reverse=True))

    suite.add(
        "15_envelope",
        "crlf_tabs_leading_zeros_no_eof_nl",
        "003\t004  \r\n001\r\n 02\t03 \r\n003\r\n01\r\n02\r\n03",
        expected="6\n6\n6\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "no_trailing_nl",
        "3 4\n1\n2 3\n1\n3",
        expected="6\n",
        raw=True,
    )

    suite.add("16_recursion", "empty_997x998_deep_chain", format_case(997, 998, [], list(range(1, 999))))

    suite.add(
        "17_memory",
        "half_grid_row1_full",
        format_full_grid(1000, 1000, list(range(1, 1001)), keep_fn=lambda x, y: x == 1 or ((x + y) & 1) == 0),
    )

    suite.skip(
        "18_precision",
        "MYQ11 uses exact integer pixel counts with no division, fractions, or floating-point rounding.",
    )
    suite.skip(
        "19_collision",
        "MYQ11 indexes dense grid and launch arrays directly without hash tables or keyed buckets.",
    )

    suite.add("20_heuristic_trap", "short_bounce_then_long", format_case(5, 8, [(1, 2), (2, 7), (4, 1)], list(range(1, 9))))
    suite.add("20_heuristic_trap", "greedy_col_trapped", format_case(6, 7, [(1, 0), (1, 1), (1, 2), (1, 5), (3, 3), (4, 6)], list(range(1, 8))))

    suite.write()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--trace":
        print(trace_worked_example())
    else:
        build_suite()
