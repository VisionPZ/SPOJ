#!/usr/bin/env python3
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT.parent.parent / "skills" / "spoj" / "tools"
sys.path.insert(0, str(TOOLS))

from spoj_hardcases import Suite

MAX_INPUT_BYTES = 4 + 500 * (17 + 50 * 51)
MAX_OUTPUT_BYTES = sum(len(f"city {i} Y\n") for i in range(1, 501)) + 500 * 251

SAMPLE_INPUT = """5
3 2 9 1 1
bgg
bbg
bbf
4 2 8 3 1
bbbb
bgwg
fwgg
gbbb
4 3 15 2 1
bbbb
bbbb
bbbb
fbbb
4 3 15 2 1
bbbf
bbbb
bbbb
fbbb
4 3 15 2 1
bbbf
bbbb
bbbb
fbbb
"""


def parse_input(text):
    tokens = text.split()
    pos = 0
    city_count = int(tokens[pos])
    pos += 1
    cities = []
    for _ in range(city_count):
        dim = int(tokens[pos])
        bombs = int(tokens[pos + 1])
        horizon = int(tokens[pos + 2])
        sx = int(tokens[pos + 3])
        sy = int(tokens[pos + 4])
        pos += 5
        rows = tokens[pos:pos + dim]
        pos += dim
        if len(rows) != dim or any(len(row) != dim for row in rows):
            raise ValueError("malformed grid dimensions")
        cities.append((dim, bombs, horizon, sx, sy, rows))
    if pos != len(tokens):
        raise ValueError("trailing tokens in input")
    return cities


def simulate_city_minute_by_minute(dim, bombs, horizon, sx, sy, rows, actions):
    if len(actions) != horizon:
        raise ValueError(f"expected {horizon} actions, got {len(actions)}")
    grid = [list(row) for row in rows]
    burn_start = [[0] * dim for _ in range(dim)]
    fires_at = [[] for _ in range(horizon + 3)]
    for row in range(dim):
        for col in range(dim):
            if grid[row][col] == "f":
                burn_start[row][col] = 1
                fires_at[1].append((row, col))
    cur_x = sx - 1
    cur_y = sy - 1
    if not (0 <= cur_x < dim and 0 <= cur_y < dim):
        raise ValueError("start out of bounds")
    used_bombs = 0
    for minute in range(1, horizon + 1):
        if minute >= 3:
            for src_r, src_c in fires_at[minute - 2]:
                if grid[src_r][src_c] != "f" or burn_start[src_r][src_c] != minute - 2:
                    continue
                if src_r > 0 and grid[src_r - 1][src_c] in ("b", "g"):
                    grid[src_r - 1][src_c] = "f"
                    burn_start[src_r - 1][src_c] = minute
                    fires_at[minute].append((src_r - 1, src_c))
                if src_r + 1 < dim and grid[src_r + 1][src_c] in ("b", "g"):
                    grid[src_r + 1][src_c] = "f"
                    burn_start[src_r + 1][src_c] = minute
                    fires_at[minute].append((src_r + 1, src_c))
                if src_c > 0 and grid[src_r][src_c - 1] in ("b", "g"):
                    grid[src_r][src_c - 1] = "f"
                    burn_start[src_r][src_c - 1] = minute
                    fires_at[minute].append((src_r, src_c - 1))
                if src_c + 1 < dim and grid[src_r][src_c + 1] in ("b", "g"):
                    grid[src_r][src_c + 1] = "f"
                    burn_start[src_r][src_c + 1] = minute
                    fires_at[minute].append((src_r, src_c + 1))
        act = actions[minute - 1]
        if act == "N":
            cur_y -= 1
        elif act == "S":
            cur_y += 1
        elif act == "W":
            cur_x -= 1
        elif act == "E":
            cur_x += 1
        elif act == "+":
            used_bombs += 1
            if used_bombs > bombs:
                raise ValueError(f"bomb count {used_bombs} exceeds {bombs}")
            grid[cur_y][cur_x] = "w"
            burn_start[cur_y][cur_x] = 0
        elif act == "-":
            pass
        else:
            raise ValueError(f"illegal action {act!r}")
        if not (0 <= cur_x < dim and 0 <= cur_y < dim):
            raise ValueError(f"out of bounds at minute {minute}: ({cur_x + 1}, {cur_y + 1})")
    saved = 0
    for row in range(dim):
        for col in range(dim):
            if grid[row][col] == "b":
                saved += 1
    return saved


def verify_certificate(inp, out):
    cities = parse_input(inp)
    lines = out.splitlines()
    line_pos = 0
    total_saved = 0
    scores = []
    for city_idx, city in enumerate(cities, 1):
        dim, bombs, horizon, sx, sy, rows = city
        if line_pos >= len(lines):
            raise ValueError(f"missing header for city {city_idx}")
        header = lines[line_pos]
        line_pos += 1
        expected_yes = f"city {city_idx} Y"
        expected_no = f"city {city_idx} N"
        if header == expected_no:
            scores.append(0)
            continue
        if header != expected_yes:
            raise ValueError(f"bad header {header!r} for city {city_idx}")
        if line_pos >= len(lines):
            if horizon == 0:
                acts = ""
            else:
                raise ValueError(f"missing action line for city {city_idx}")
        else:
            acts = lines[line_pos]
            line_pos += 1
        saved = simulate_city_minute_by_minute(dim, bombs, horizon, sx, sy, rows, acts)
        total_saved += saved
        scores.append(saved)
    if line_pos != len(lines):
        raise ValueError(f"unexpected extra output lines: {line_pos} vs {len(lines)}")
    return total_saved, scores


def reference_oracle(inp):
    cities = parse_input(inp)
    out_lines = []
    for city_idx, (dim, bombs, horizon, sx, sy, rows) in enumerate(cities, 1):
        out_lines.append(f"city {city_idx} Y")
        out_lines.append("-" * horizon)
    return "\n".join(out_lines) + "\n"


def check_oracle_constants():
    s1 = simulate_city_minute_by_minute(3, 2, 9, 1, 1, ["bgg", "bbg", "bbf"], "S+E---N+-")
    assert s1 == 1, f"sample city 1 expected 1, got {s1}"
    s2 = simulate_city_minute_by_minute(4, 2, 8, 3, 1, ["bbbb", "bgwg", "fwgg", "gbbb"], "W+SSS+--")
    assert s2 == 4, f"sample city 2 expected 4, got {s2}"
    s0 = simulate_city_minute_by_minute(1, 0, 0, 1, 1, ["b"], "")
    assert s0 == 1, f"zero horizon expected 1, got {s0}"
    s_block = simulate_city_minute_by_minute(1, 1, 1, 1, 1, ["b"], "+")
    assert s_block == 0, f"self bomb expected 0, got {s_block}"


def exact_tiny_optimum(dim, bombs, horizon, sx, sy, rows):
    max_wave = (horizon - 1) // 2 if horizon > 0 else 0
    grid = [list(row) for row in rows]
    cands = [(r, c) for r in range(dim) for c in range(dim) if grid[r][c] != "w"]
    if max_wave == 0 or bombs == 0:
        return simulate_city_minute_by_minute(dim, bombs, horizon, sx, sy, rows, "-" * horizon)
    best = simulate_city_minute_by_minute(dim, bombs, horizon, sx, sy, rows, "-" * horizon)

    def build_actions(seq):
        cur_r, cur_c = sy - 1, sx - 1
        acts = []
        for tgt_r, tgt_c in seq:
            while cur_r > tgt_r:
                acts.append("N")
                cur_r -= 1
            while cur_r < tgt_r:
                acts.append("S")
                cur_r += 1
            while cur_c > tgt_c:
                acts.append("W")
                cur_c -= 1
            while cur_c < tgt_c:
                acts.append("E")
                cur_c += 1
            acts.append("+")
        while len(acts) < horizon:
            acts.append("-")
        return "".join(acts)

    def dfs(seq, cur_r, cur_c, cur_t, used):
        nonlocal best
        if seq:
            val = simulate_city_minute_by_minute(dim, bombs, horizon, sx, sy, rows, build_actions(seq))
            if val > best:
                best = val
        if len(seq) == bombs:
            return
        for r, c in cands:
            if (r, c) in used:
                continue
            arr = cur_t + abs(r - cur_r) + abs(c - cur_c) + 1
            if arr <= horizon and (arr + 1) // 2 <= max_wave:
                used.add((r, c))
                seq.append((r, c))
                dfs(seq, r, c, arr, used)
                seq.pop()
                used.remove((r, c))

    dfs([], sy - 1, sx - 1, 0, set())
    return best


def format_case(cities):
    lines = [str(len(cities))]
    for dim, bombs, horizon, sx, sy, rows in cities:
        lines.append(f"{dim} {bombs} {horizon} {sx} {sy}")
        lines.extend(rows)
    return "\n".join(lines) + "\n"


def make_grid(rng, dim, p_b, p_g, p_w, fire_count, sx=None, sy=None):
    rows = []
    for _ in range(dim):
        chars = []
        for _ in range(dim):
            val = rng.random()
            if val < p_b:
                chars.append("b")
            elif val < p_b + p_g:
                chars.append("g")
            else:
                chars.append("w")
        rows.append(chars)
    for _ in range(fire_count):
        rows[rng.randrange(dim)][rng.randrange(dim)] = "f"
    if sx is None:
        sx = rng.randint(1, dim)
    if sy is None:
        sy = rng.randint(1, dim)
    return dim, rows, sx, sy


def rows_to_str(rows):
    return ["".join(row) for row in rows]


def build_suite():
    check_oracle_constants()
    suite = Suite(
        "BURNCITY",
        reference_oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "single_building_h0", format_case([(1, 0, 0, 1, 1, ["b"])]))
    suite.add("02_tiny", "single_building_h1", format_case([(1, 1, 1, 1, 1, ["b"])]))
    suite.add("02_tiny", "single_fire", format_case([(1, 1, 5, 1, 1, ["f"])]))
    suite.add("02_tiny", "single_water", format_case([(1, 0, 5, 1, 1, ["w"])]))
    suite.add("02_tiny", "single_grass", format_case([(1, 1, 5, 1, 1, ["g"])]))
    suite.add("02_tiny", "two_by_two_all", format_case([
        (2, 0, 0, 1, 1, ["fb", "bb"]),
        (2, 1, 2, 1, 1, ["fb", "bb"]),
        (2, 1, 3, 2, 2, ["fb", "bb"]),
        (2, 2, 4, 2, 1, ["fb", "gb"]),
        (2, 1, 10, 1, 2, ["wf", "bw"]),
    ]))

    suite.add("03_boundary", "zero_bombs_and_horizons", format_case([
        (5, 0, 0, 1, 1, ["bbbbb", "bfbbb", "bbbbb", "bbbbb", "bbbbb"]),
        (5, 0, 1, 5, 5, ["bbbbb", "bfbbb", "bbbbb", "bbbbb", "bbbbb"]),
        (5, 0, 2, 3, 3, ["bbbbb", "bfbbb", "bbbbb", "bbbbb", "bbbbb"]),
        (5, 0, 3, 3, 3, ["bbbbb", "bfbbb", "bbbbb", "bbbbb", "bbbbb"]),
        (5, 0, 25, 1, 5, ["bbbbb", "bfbbb", "bbbbb", "bbbbb", "bbbbb"]),
        (5, 25, 25, 5, 1, ["bbbbb", "bbbbb", "bbbbb", "bbbbb", "fbbbb"]),
        (5, 25, 25, 1, 1, ["fbbbb", "bbbbb", "bbbbb", "bbbbb", "bbbbb"]),
    ]))
    suite.add("03_boundary", "parity_edges", format_case([
        (4, 1, 3, 2, 1, ["fbbb", "bbbb", "bbbb", "bbbb"]),
        (4, 1, 4, 2, 1, ["fbbb", "bbbb", "bbbb", "bbbb"]),
        (4, 1, 5, 2, 1, ["fbbb", "bbbb", "bbbb", "bbbb"]),
        (4, 1, 6, 2, 1, ["fbbb", "bbbb", "bbbb", "bbbb"]),
        (4, 2, 7, 2, 2, ["fbgg", "gbbg", "ggbg", "gggb"]),
        (4, 2, 8, 2, 2, ["fbgg", "gbbg", "ggbg", "gggb"]),
        (50, 0, 250, 1, 1, ["b" * 50] * 49 + ["f" + "b" * 49]),
        (50, 250, 250, 50, 50, ["b" * 50] * 50),
    ]))

    suite.add("04_structured", "all_water", format_case([
        (10, 5, 20, 5, 5, ["w" * 10] * 10),
        (10, 10, 50, 1, 1, ["w" * 10] * 10),
    ]))
    suite.add("04_structured", "all_fire", format_case([
        (8, 10, 40, 4, 4, ["f" * 8] * 8),
        (20, 50, 100, 10, 10, ["f" * 20] * 20),
    ]))
    suite.add("04_structured", "checkerboard_water", format_case([
        (12, 6, 30, 1, 1, ["".join("w" if (r + c) % 2 == 0 else ("f" if (r, c) == (11, 10) else "b") for c in range(12)) for r in range(12)]),
        (15, 10, 40, 8, 8, ["".join("w" if (r % 2 == 0 and c % 2 == 0) else ("f" if (r, c) == (1, 1) else "b") for c in range(15)) for r in range(15)]),
    ]))
    suite.add("04_structured", "islands_and_bridges", format_case([
        (11, 3, 40, 6, 6, ["".join("w" if (c == 5 and r not in (2, 5, 8)) else ("f" if (r, c) == (5, 0) else ("g" if c == 5 else "b")) for c in range(11)) for r in range(11)]),
        (15, 2, 50, 1, 1, ["".join("w" if (r == 7 and c != 7) else ("f" if (r, c) == (0, 14) else ("g" if r == 7 else "b")) for c in range(15)) for r in range(15)]),
    ]))
    suite.add("04_structured", "no_fire_buildings", format_case([
        (25, 10, 50, 12, 12, ["b" * 25] * 25),
        (30, 0, 150, 1, 30, ["b" * 30] * 30),
    ]))

    suite.add("05_adversarial", "diagonal_barrier_only", format_case([
        (20, 20, 100, 1, 1, ["".join("f" if (r == 19 and c == 19) else "b" for c in range(20)) for r in range(20)]),
        (30, 15, 120, 15, 15, ["".join("f" if (r == 0 and c == 0) else ("w" if r == 14 and c < 15 else "b") for c in range(30)) for r in range(30)]),
    ]))
    suite.add("05_adversarial", "many_fires_peninsula", format_case([
        (20, 4, 80, 10, 10, ["".join("f" if (r == 0 or c == 0) else ("w" if (r == 10 and c > 12) or (c == 12 and r > 10) else "b") for c in range(20)) for r in range(20)]),
        (25, 6, 100, 13, 13, ["".join("f" if ((r + c) == 4) else ("w" if (r == 15 and c >= 10) else "b") for c in range(25)) for r in range(25)]),
    ]))
    suite.add("05_adversarial", "tight_timing_single_fire", format_case([
        (16, 4, 40, 8, 1, ["".join("f" if (r, c) == (8, 7) else "b" for c in range(16)) for r in range(16)]),
        (25, 25, 60, 1, 1, ["".join("f" if (r, c) == (24, 24) else "b" for c in range(25)) for r in range(25)]),
    ]))

    def make_random_block(rng, per_seed):
        cities = []
        for idx in range(per_seed):
            dim = rng.randint(3, 11)
            horizon = rng.randint(0, 5 * dim)
            bombs = rng.randint(0, horizon)
            p_b = rng.uniform(0.2, 0.9)
            p_g = rng.uniform(0.0, 1.0 - p_b)
            p_w = 1.0 - p_b - p_g
            fires = 0 if idx % 17 == 0 else rng.randint(1, max(1, min(6, dim)))
            d, rows, sx, sy = make_grid(rng, dim, p_b, p_g, p_w, fires)
            cities.append((d, bombs, horizon, sx, sy, rows_to_str(rows)))
        return format_case(cities)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        items = []
        for h in range(0, 7):
            for c in range(0, min(h, 2) + 1):
                label = f"n2_h{h}_c{c}"
                cities = []
                for mask in range(16):
                    g = [["b", "b"], ["b", "b"]]
                    if mask & 1:
                        g[0][0] = "f"
                    if mask & 2:
                        g[0][1] = "w"
                    if mask & 4:
                        g[1][0] = "g"
                    if mask & 8:
                        g[1][1] = "f"
                    cities.append((2, c, h, 1, 1, rows_to_str(g)))
                items.append((label, format_case(cities)))
        return items

    suite.exhaustive_cases(make_exhaustive)

    rng_max = random.Random(20260808)
    max_in_cities = []
    for ci in range(500):
        dim, bombs, horizon = 50, 250, 250
        p_b = 0.72 if ci % 2 == 0 else 0.55
        p_g = 0.16 if ci % 2 == 0 else 0.25
        p_w = 1.0 - p_b - p_g
        fires = 1 if ci % 3 == 0 else rng_max.randint(2, 5)
        d, rows, sx, sy = make_grid(rng_max, dim, p_b, p_g, p_w, fires, 50, 50)
        max_in_cities.append((d, bombs, horizon, sx, sy, rows_to_str(rows)))
    suite.add("08_max_input", "t500_n50_mixed", format_case(max_in_cities))

    rng_out = random.Random(20260909)
    max_out_cities = []
    for ci in range(500):
        dim, bombs, horizon = 50, 250, 250
        d, rows, sx, sy = make_grid(rng_out, dim, 0.9, 0.05, 0.05, 1, 50, 50)
        rows[0][0] = "b"
        rows[0][1] = "w"
        rows[1][0] = "w"
        max_out_cities.append((d, bombs, horizon, sx, sy, rows_to_str(rows)))
    suite.add("09_max_output", "t500_n50_full_out", format_case(max_out_cities))

    fmt_text = (
        "\r\n3\r\n\r\n"
        "  3   2   9   1   1  \r\n"
        "bgg\r\nbbg\r\nbbf\r\n\r\n"
        "4 2 8 3 1\r\nbbbb\r\nbgwg\r\nfwgg\r\ngbbb\r\n\r\n"
        "4 3 15 2 1\r\nbbbb\r\nbbbb\r\nbbbb\r\nfbbb\r\n"
    )
    suite.add("10_format", "crlf_blank_spaces", fmt_text, raw=True)

    rep_city = (8, 3, 24, 4, 4, [
        "bbbgbbbb",
        "bwbgbwbb",
        "bbbgbbbb",
        "bbbgbbbb",
        "bbbgbbfb",
        "bwbbbbbb",
        "bbbbwbbb",
        "fbbbbbbb",
    ])
    alt_city = (6, 2, 18, 1, 1, [
        "bbbbbb",
        "bwwbbb",
        "bwbbbb",
        "bbbgbb",
        "bbbbgb",
        "bbbbbf",
    ])
    suite.add("11_state", "repeated_and_mixed", format_case([rep_city, alt_city] * 25))

    suite.add("12_numeric", "max_horizon_and_counts", format_case([
        (50, 250, 250, 1, 1, ["b" * 50] * 50),
        (50, 250, 250, 50, 50, ["f" + "b" * 49] + ["b" * 50] * 49),
        (50, 250, 250, 25, 25, ["b" * 50] * 24 + ["b" * 24 + "f" + "b" * 25] + ["b" * 50] * 25),
        (50, 0, 250, 1, 50, ["f" * 50] + ["b" * 50] * 49),
        (1, 0, 0, 1, 1, ["b"]),
    ]))

    rng_lr = random.Random(20261313)
    long_run_cities = []
    for ci in range(500):
        dim, bombs, horizon = 50, 250, 250
        if ci % 3 == 0:
            rows = [["b"] * dim for _ in range(dim)]
            rows[rng_lr.randrange(dim)][rng_lr.randrange(dim)] = "f"
            sx, sy = rng_lr.randint(1, dim), rng_lr.randint(1, dim)
        elif ci % 3 == 1:
            _, rows, sx, sy = make_grid(rng_lr, dim, 0.85, 0.1, 0.05, rng_lr.randint(1, 3))
        else:
            _, rows, sx, sy = make_grid(rng_lr, dim, 0.65, 0.2, 0.15, rng_lr.randint(2, 8))
        long_run_cities.append((dim, bombs, horizon, sx, sy, rows_to_str(rows)))
    suite.add("13_long_run", "t500_n50_hard_active", format_case(long_run_cities))

    rng_ext = random.Random(20261414)
    extreme_cities = []
    for ci in range(500):
        dim, bombs, horizon = 50, 250, 250
        _, rows, sx, sy = make_grid(rng_ext, dim, 0.8, 0.1, 0.1, rng_ext.randint(1, 6), 50, 50)
        rows[0][0] = "b"
        rows[0][1] = "w"
        rows[1][0] = "w"
        extreme_cities.append((dim, bombs, horizon, sx, sy, rows_to_str(rows)))
    suite.add("14_extreme", "t500_n50_combined_max", format_case(extreme_cities))

    env_text = (
        "02\r\n"
        "03\t02\t09\t01\t01   \r\n"
        "bgg\t\r\n"
        "bbg  \r\n"
        "bbf\r\n\r\n"
        "04\t02\t08\t03\t01\r\n"
        "bbbb\r\nbgwg\r\nfwgg\r\ngbbb"
    )
    suite.add("15_envelope", "leading_zeros_tabs_no_eol", env_text, raw=True)

    snake = [["w"] * 50 for _ in range(50)]
    for r in range(50):
        if r % 2 == 0:
            for c in range(50):
                snake[r][c] = "b"
        else:
            c = 49 if (r // 2) % 2 == 0 else 0
            snake[r][c] = "b"
    snake[0][0] = "f"
    suite.add("16_recursion", "snake_corridor_50x50", format_case([(50, 5, 250, 25, 25, rows_to_str(snake))]))

    mem_cities = []
    rng_mem = random.Random(20261717)
    for _ in range(500):
        _, rows, sx, sy = make_grid(rng_mem, 50, 0.9, 0.08, 0.02, 1, 25, 25)
        mem_cities.append((50, 250, 250, sx, sy, rows_to_str(rows)))
    suite.add("17_memory", "t500_n50_full_allocation", format_case(mem_cities))

    suite.skip(
        "18_precision",
        "Problem uses only exact integer grid coordinates, discrete minutes, and integer building counts with no floating-point arithmetic.",
    )
    suite.skip(
        "19_collision",
        "Grid cells are indexed directly by bounded integer coordinates on a fixed 50x50 board with no hash containers or arbitrary string keys.",
    )

    trap_diag = [["b"] * 12 for _ in range(12)]
    trap_diag[11][11] = "f"
    for k in range(12):
        if k not in (3, 4, 5):
            r = 10 - k
            c = k
            if 0 <= r < 12 and 0 <= c < 12:
                trap_diag[r][c] = "w"
    trap_gap = [["b"] * 15 for _ in range(15)]
    trap_gap[0][0] = "f"
    for r in range(15):
        if r not in (7,):
            trap_gap[r][7] = "w"
    trap_gap[7][7] = "g"
    trap_extinguish = [
        "bwbb",
        "bggb",
        "bfgb",
        "bbbb",
    ]
    suite.add("20_heuristic_trap", "water_gap_and_diagonal_traps", format_case([
        (12, 3, 40, 6, 6, rows_to_str(trap_diag)),
        (15, 1, 40, 8, 1, rows_to_str(trap_gap)),
        (4, 2, 10, 3, 2, trap_extinguish),
    ]))

    suite.write()


def verify_dir(cmd_str):
    cmd = cmd_str.split()
    in_dir = ROOT / "in"
    total_all = 0
    count = 0
    for in_path in sorted(in_dir.glob("*.txt")):
        inp = in_path.read_text(encoding="utf-8")
        proc = subprocess.run(cmd, input=inp, text=True, capture_output=True, check=True)
        saved, _ = verify_certificate(inp, proc.stdout)
        total_all += saved
        count += 1
    print(f"certificate verification OK ({count} cases, total_saved={total_all})")


def verify_optimal(cmd_str):
    cmd = cmd_str.split()
    proc = subprocess.run(cmd, input=SAMPLE_INPUT, text=True, capture_output=True, check=True)
    total, scores = verify_certificate(SAMPLE_INPUT, proc.stdout)
    cities = parse_input(SAMPLE_INPUT)
    for idx, city in enumerate(cities):
        opt = exact_tiny_optimum(*city)
        if scores[idx] < opt:
            raise AssertionError(f"sample city {idx + 1}: got {scores[idx]}, opt {opt}")
    tiny_cases = [
        (3, 1, 5, 1, 1, ["fbg", "bbb", "bbb"]),
        (3, 2, 6, 3, 1, ["bbw", "bfb", "bbg"]),
        (3, 1, 4, 2, 2, ["fbb", "wbg", "bbb"]),
        (2, 1, 3, 1, 1, ["fb", "bb"]),
        (1, 0, 0, 1, 1, ["b"]),
    ]
    tiny_inp = format_case(tiny_cases)
    proc_t = subprocess.run(cmd, input=tiny_inp, text=True, capture_output=True, check=True)
    _, tiny_scores = verify_certificate(tiny_inp, proc_t.stdout)
    for idx, city in enumerate(tiny_cases):
        opt = exact_tiny_optimum(*city)
        if tiny_scores[idx] < opt:
            raise AssertionError(f"tiny city {idx + 1}: got {tiny_scores[idx]}, opt {opt}")
    print(f"optimal check OK (sample={total}, scores={scores}, tiny={tiny_scores})")


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "--verify-dir":
        verify_dir(sys.argv[2])
    elif len(sys.argv) >= 3 and sys.argv[1] == "--verify-optimal":
        verify_optimal(sys.argv[2])
    else:
        build_suite()
