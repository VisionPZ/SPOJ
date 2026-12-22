#!/usr/bin/env python3
import heapq
import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

DIRS = (
    (-1, -1), (-1, 0), (-1, 1),
    (0, -1),           (0, 1),
    (1, -1),  (1, 0),  (1, 1),
)
TUNNELS = [chr(ord("E") + offset) for offset in range(22)]
MAX_INPUT_BYTES = 3 + 15 * (6 + 20 * 21)
MAX_OUTPUT_BYTES = 9 * 19 + 6 * 20

SAMPLE_INPUT = """2
5 6
C..E#.
.D....
F..E..
.D..A.
.B.D.F
4 4
C.D#
.FDD
A..E
.B.F
"""


def parse_cases(raw_text):
    tokens = raw_text.split()
    pos = 0
    test_count = int(tokens[pos])
    pos += 1
    cases = []
    for _ in range(test_count):
        height = int(tokens[pos])
        width = int(tokens[pos + 1])
        pos += 2
        cells = []
        while len(cells) < height * width:
            cells.extend(tokens[pos])
            pos += 1
        assert len(cells) == height * width
        grid = ["".join(cells[row * width:(row + 1) * width]) for row in range(height)]
        cases.append((height, width, grid))
    return cases


def dijkstra_single(height, width, grid, start_pos):
    total = height * width
    hub_base = total
    inf = 10**9
    dist = [inf] * (total + 26)
    start_node = start_pos[0] * width + start_pos[1]
    dist[start_node] = 0
    heap = [(0, start_node)]
    while heap:
        cur_dist, node = heapq.heappop(heap)
        if cur_dist != dist[node]:
            continue
        if node >= hub_base:
            letter = chr(ord("A") + (node - hub_base))
            for row in range(height):
                row_data = grid[row]
                for col in range(width):
                    if row_data[col] == letter:
                        target = row * width + col
                        if cur_dist < dist[target]:
                            dist[target] = cur_dist
                            heapq.heappush(heap, (cur_dist, target))
            continue
        row, col = divmod(node, width)
        ch = grid[row][col]
        if ch == "#":
            return cur_dist
        for dr, dc in DIRS:
            nr = row + dr
            nc = col + dc
            if 0 <= nr < height and 0 <= nc < width and grid[nr][nc] != "D":
                target = nr * width + nc
                next_dist = cur_dist + 1
                if next_dist < dist[target]:
                    dist[target] = next_dist
                    heapq.heappush(heap, (next_dist, target))
        if "E" <= ch <= "Z":
            hub_node = hub_base + (ord(ch) - ord("A"))
            next_dist = cur_dist + 1
            if next_dist < dist[hub_node]:
                dist[hub_node] = next_dist
                heapq.heappush(heap, (next_dist, hub_node))
    return -1


def oracle_case(height, width, grid):
    starts = {}
    has_safe = False
    for row in range(height):
        for col in range(width):
            ch = grid[row][col]
            if ch in ("A", "B", "C"):
                starts[ch] = (row, col)
            elif ch == "#":
                has_safe = True
    if not has_safe or len(starts) < 3:
        return -1
    worst = 0
    for friend in ("A", "B", "C"):
        steps = dijkstra_single(height, width, grid, starts[friend])
        if steps < 0:
            return -1
        if steps > worst:
            worst = steps
    return worst


def oracle(raw_text):
    lines = []
    for case_index, (height, width, grid) in enumerate(parse_cases(raw_text), 1):
        ans = oracle_case(height, width, grid)
        if ans < 0:
            lines.append(f"Case {case_index}: impossible")
        else:
            lines.append(f"Case {case_index}: {ans}")
    return "\n".join(lines) + ("\n" if lines else "")


def format_cases(cases, eol="\n", sep=" ", lead="", trail="", blank_between=False, zero_pad=False):
    out = [f"{lead}{'0' if zero_pad else ''}{len(cases)}{trail}"]
    for height, width, grid in cases:
        if blank_between:
            out.append("")
        h_str = f"0{height}" if zero_pad and height < 10 else str(height)
        w_str = f"0{width}" if zero_pad and width < 10 else str(width)
        out.append(f"{lead}{h_str}{sep}{w_str}{trail}")
        for row in grid:
            out.append(f"{lead}{row}{trail}")
    return eol.join(out) + eol


def make_grid(height, width, fill="."):
    return [[fill for _ in range(width)] for _ in range(height)]


def finalize(cells):
    return ["".join(row) for row in cells]


def place_basic(cells, a_pos, b_pos, c_pos, safes):
    cells[a_pos[0]][a_pos[1]] = "A"
    cells[b_pos[0]][b_pos[1]] = "B"
    cells[c_pos[0]][c_pos[1]] = "C"
    for row, col in safes:
        cells[row][col] = "#"


def build_serpentine(height, width, wrap_with_d=True, safe_at_end=True):
    cells = make_grid(height, width, "D" if wrap_with_d else ".")
    path = []
    for row in range(0, height, 2):
        if (row // 2) % 2 == 0:
            for col in range(width):
                path.append((row, col))
            if row + 1 < height:
                path.append((row + 1, width - 1))
        else:
            for col in range(width - 1, -1, -1):
                path.append((row, col))
            if row + 1 < height:
                path.append((row + 1, 0))
    for row, col in path:
        cells[row][col] = "."
    if len(path) >= 4:
        cells[path[0][0]][path[0][1]] = "A"
        cells[path[1][0]][path[1][1]] = "B"
        cells[path[2][0]][path[2][1]] = "C"
        if safe_at_end:
            cells[path[-1][0]][path[-1][1]] = "#"
    return height, width, finalize(cells)


def build_max_serpentine_no_diag(height=20, width=20):
    cells = make_grid(height, width, "D")
    row = 0
    direction = 1
    while row < height:
        for col in range(width):
            cells[row][col] = "."
        if row + 1 < height:
            wall_col = width - 1 if direction == 1 else 0
            cells[row + 1][wall_col] = "."
        row += 2
        direction = -direction
    cells[0][0] = "A"
    cells[0][1] = "B"
    cells[0][2] = "C"
    last_row = height - 1 if (height % 2 == 1) else height - 2
    if (last_row // 2) % 2 == 0:
        cells[last_row][width - 1] = "#"
    else:
        cells[last_row][0] = "#"
    return height, width, finalize(cells)


def build_tunnel_clique(height=20, width=20, tunnel_char="E", reachable=True):
    cells = make_grid(height, width, tunnel_char)
    cells[0][0] = "A"
    cells[0][1] = "B"
    cells[0][2] = "C"
    if reachable:
        cells[height - 1][width - 1] = "#"
    else:
        cells[height - 1][width - 1] = "#"
        cells[height - 2][width - 1] = "D"
        cells[height - 1][width - 2] = "D"
        cells[height - 2][width - 2] = "D"
    return height, width, finalize(cells)


def build_tunnel_chain(height=20, width=20, reachable=True):
    cells = make_grid(height, width, "D")
    cells[0][0] = "A"
    cells[0][1] = "B"
    cells[0][2] = "C"
    cur_r, cur_c = 0, 3
    for idx, ch in enumerate(TUNNELS):
        cells[cur_r][cur_c] = ch
        dest_r = 18 - (idx % 16)
        dest_c = (idx * 3 + 2) % width
        while cells[dest_r][dest_c] != "D" or (abs(dest_r - cur_r) <= 1 and abs(dest_c - cur_c) <= 1):
            dest_c = (dest_c + 1) % width
            if dest_c == 0:
                dest_r = (dest_r + 2) % height
        cells[dest_r][dest_c] = ch
        next_r = dest_r
        next_c = dest_c + 1 if dest_c + 1 < width else dest_c - 1
        if idx < len(TUNNELS) - 1:
            if cells[next_r][next_c] == "D":
                cells[next_r][next_c] = "."
            cur_r, cur_c = next_r, next_c
        else:
            if reachable:
                cells[next_r][next_c] = "#"
            else:
                cells[height - 1][width - 1] = "#"
    return height, width, finalize(cells)


def build_random_case(rng):
    height = rng.randint(1, 20)
    width = rng.randint(1, 20)
    while height * width < 4:
        height = rng.randint(1, 20)
        width = rng.randint(1, 20)
    cells = make_grid(height, width, ".")
    danger_prob = rng.uniform(0.0, 0.55)
    tunnel_prob = rng.uniform(0.0, 0.35)
    alpha_size = rng.randint(1, 22)
    active_tunnels = TUNNELS[:alpha_size]
    for row in range(height):
        for col in range(width):
            pick = rng.random()
            if pick < danger_prob:
                cells[row][col] = "D"
            elif pick < danger_prob + tunnel_prob:
                cells[row][col] = rng.choice(active_tunnels)
    coords = [(r, c) for r in range(height) for c in range(width)]
    rng.shuffle(coords)
    safe_count = rng.randint(1, min(6, len(coords) - 3))
    place_basic(cells, coords[0], coords[1], coords[2], coords[3:3 + safe_count])
    return height, width, finalize(cells)


def verify_oracle_constants():
    assert oracle(SAMPLE_INPUT) == "Case 1: 4\nCase 2: impossible\n"
    diag_trap = format_cases([(3, 2, ["AD", "D#", "BC"])])
    assert oracle(diag_trap) == "Case 1: 1\n"
    single_tunnel = format_cases([(1, 5, ["AECB#"])])
    assert oracle(single_tunnel) == "Case 1: 4\n"
    no_safe = format_cases([(2, 2, ["AB", "C."])])
    assert oracle(no_safe) == "Case 1: impossible\n"


def build_suite():
    verify_oracle_constants()
    suite = Suite(
        code="HIPPO",
        oracle=oracle,
        root=ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "2x2_all_adj", format_cases([(2, 2, ["AB", "C#"])]))
    suite.add("02_tiny", "1x4_row", format_cases([(1, 4, ["ABC#"])]))
    suite.add("02_tiny", "1x4_mid_safe", format_cases([(1, 4, ["A#BC"])]))
    suite.add("02_tiny", "4x1_col", format_cases([(4, 1, ["A", "B", "C", "#"])]))
    suite.add("02_tiny", "2x2_tunnels", format_cases([(2, 2, ["AB", "C#"]), (2, 3, ["A.D", "B#C"]), (1, 5, ["A.D#B"])]))
    suite.add("02_tiny", "2x3_blocked", format_cases([(2, 3, ["AD#", "BCD"])]))

    h1w20_open = "A" + "." * 16 + "BC#"
    h1w20_tunnel = "AE" + "D" * 14 + "EB#C"
    h20w1_open = ["A"] + ["."] * 16 + ["B", "C", "#"]
    h20w1_tunnel = ["A", "E"] + ["D"] * 14 + ["E", "B", "#", "C"]
    suite.add("03_boundary", "1x20_open_and_tunnel", format_cases([
        (1, 20, [h1w20_open]),
        (1, 20, [h1w20_tunnel]),
    ]))
    suite.add("03_boundary", "20x1_open_and_tunnel", format_cases([
        (20, 1, h20w1_open),
        (20, 1, h20w1_tunnel),
    ]))
    suite.add("03_boundary", "no_safe_and_multi_safe", format_cases([
        (2, 2, ["AB", "C."]),
        (3, 3, ["#..", ".A.", "B#C"]),
        (4, 4, ["A.D#", ".D..", "B.D.", "C..#"]),
    ]))
    one_blocked = make_grid(5, 5, ".")
    place_basic(one_blocked, (0, 0), (0, 4), (4, 0), [(4, 4)])
    one_blocked[3][0] = "D"
    one_blocked[3][1] = "D"
    one_blocked[4][1] = "D"
    two_blocked = make_grid(5, 5, ".")
    place_basic(two_blocked, (0, 0), (0, 4), (4, 0), [(4, 4)])
    two_blocked[0][1] = "D"
    two_blocked[1][0] = "D"
    two_blocked[1][1] = "D"
    two_blocked[0][3] = "D"
    two_blocked[1][3] = "D"
    two_blocked[1][4] = "D"
    suite.add("03_boundary", "partial_reach", format_cases([
        (5, 5, finalize(one_blocked)),
        (5, 5, finalize(two_blocked)),
    ]))
    single_letters = make_grid(5, 6, ".")
    place_basic(single_letters, (0, 0), (4, 0), (0, 5), [(4, 5)])
    idx = 0
    for row in range(1, 4):
        for col in range(1, 5):
            single_letters[row][col] = TUNNELS[idx]
            idx += 1
    suite.add("03_boundary", "single_occurrence_tunnels", format_cases([
        (5, 6, finalize(single_letters)),
    ]))

    diag_only = make_grid(10, 10, "D")
    for k in range(10):
        diag_only[k][k] = "."
    diag_only[0][0] = "A"
    diag_only[1][1] = "B"
    diag_only[2][2] = "C"
    diag_only[9][9] = "#"
    checker = make_grid(10, 10, ".")
    for row in range(10):
        for col in range(10):
            if (row + col) % 2 == 1:
                checker[row][col] = "D"
    checker[0][0] = "A"
    checker[0][2] = "B"
    checker[2][0] = "C"
    checker[8][8] = "#"
    double_wall = make_grid(7, 7, ".")
    for k in range(7):
        double_wall[3][k] = "D"
        if k > 0:
            double_wall[k][3] = "D"
    double_wall[0][0] = "A"
    double_wall[0][6] = "B"
    double_wall[6][0] = "C"
    double_wall[6][6] = "#"
    suite.add("04_structured", "diagonal_and_walls", format_cases([
        (10, 10, finalize(diag_only)),
        (10, 10, finalize(checker)),
        (7, 7, finalize(double_wall)),
    ]))
    rings = make_grid(11, 11, ".")
    for layer in (1, 3):
        for k in range(layer, 11 - layer):
            rings[layer][k] = "D"
            rings[10 - layer][k] = "D"
            rings[k][layer] = "D"
            rings[k][10 - layer] = "D"
    rings[0][0] = "A"
    rings[0][10] = "B"
    rings[10][0] = "C"
    rings[0][5] = "E"
    rings[2][5] = "E"
    rings[2][8] = "F"
    rings[5][5] = "#"
    rings[4][5] = "F"
    suite.add("04_structured", "concentric_tunnel_rings", format_cases([
        (11, 11, finalize(rings)),
    ]))
    suite.add("04_structured", "all_22_tunnels_chain", format_cases([
        build_tunnel_chain(20, 20, reachable=True),
        build_tunnel_chain(20, 20, reachable=False),
    ]))
    stripes = make_grid(12, 12, ".")
    for col in range(1, 12, 2):
        for row in range(12):
            stripes[row][col] = "D"
    stripes[0][0] = "A"
    stripes[0][2] = "B"
    stripes[0][4] = "C"
    stripes[5][0] = "G"
    stripes[5][2] = "G"
    stripes[5][4] = "H"
    stripes[5][6] = "H"
    stripes[11][10] = "I"
    stripes[2][6] = "I"
    stripes[11][10] = "#"
    stripes[9][4] = "I"
    stripes[9][10] = "I"
    suite.add("04_structured", "striped_barriers", format_cases([
        (12, 12, finalize(stripes)),
    ]))
    suite.add("04_structured", "skewed_distances", format_cases([
        (1, 20, ["A#B" + "." * 16 + "C"]),
        (1, 20, ["A" + "." * 16 + "BC#"]),
    ]))

    suite.add("05_adversarial", "serpentine_max", format_cases([
        build_max_serpentine_no_diag(20, 20),
    ]))
    suite.add("05_adversarial", "full_tunnel_clique", format_cases([
        build_tunnel_clique(20, 20, "E", reachable=True),
        build_tunnel_clique(20, 20, "Z", reachable=False),
    ]))
    suite.add("05_adversarial", "diagonal_squeeze", format_cases([
        (3, 2, ["AD", "D#", "BC"]),
        (4, 4, ["A.D.", ".D#D", "B.DC", "D..D"]),
    ]))
    tunnel_faster = make_grid(5, 10, ".")
    place_basic(tunnel_faster, (0, 0), (4, 0), (2, 0), [(2, 9)])
    tunnel_faster[0][1] = "E"
    tunnel_faster[2][8] = "E"
    tunnel_slower = make_grid(5, 10, ".")
    place_basic(tunnel_slower, (0, 0), (0, 1), (0, 2), [(0, 4)])
    tunnel_slower[1][1] = "E"
    tunnel_slower[4][9] = "E"
    suite.add("05_adversarial", "tunnel_vs_walk", format_cases([
        (5, 10, finalize(tunnel_faster)),
        (5, 10, finalize(tunnel_slower)),
    ]))
    multi_clique = make_grid(20, 20, ".")
    for row in range(20):
        for col in range(20):
            multi_clique[row][col] = TUNNELS[(row + col) % 2]
    place_basic(multi_clique, (0, 0), (19, 0), (0, 19), [(19, 19)])
    suite.add("05_adversarial", "alternating_big_cliques", format_cases([
        (20, 20, finalize(multi_clique)),
    ]))

    def make_random_block(rng, per_seed):
        count = min(15, max(1, per_seed))
        return format_cases([build_random_case(rng) for _ in range(count)])

    suite.random_cases(make_random_block, seeds=32, per_seed=15)

    def make_exhaustive():
        perms = list(itertools.permutations(["A", "B", "C", "#"]))
        for chunk_idx in range(0, len(perms), 12):
            batch = []
            for p in perms[chunk_idx:chunk_idx + 12]:
                batch.append((2, 2, [p[0] + p[1], p[2] + p[3]]))
            yield f"perm2x2_{chunk_idx // 12}", format_cases(batch)
        masks_d = []
        for code in range(16):
            row0 = "A" + ("D" if code & 1 else ".") + "B"
            row1 = ("D" if code & 2 else ".") + "#" + ("D" if code & 4 else ".")
            row2 = "C" + ("D" if code & 8 else ".") + "."
            masks_d.append((3, 3, [row0, row1, row2]))
        yield "masks3x3_d_0", format_cases(masks_d[:15])
        yield "masks3x3_d_1", format_cases(masks_d[15:])
        masks_e = []
        for c0 in (".", "D", "E"):
            for c1 in (".", "D", "E"):
                masks_e.append((2, 3, ["A" + c0 + "#", "B" + c1 + "C"]))
        yield "masks2x3_e", format_cases(masks_e)

    suite.exhaustive_cases(make_exhaustive)

    max_input_cases = [
        build_max_serpentine_no_diag(20, 20),
        build_tunnel_clique(20, 20, "E", reachable=True),
        build_tunnel_clique(20, 20, "F", reachable=False),
        build_tunnel_chain(20, 20, reachable=True),
        build_tunnel_chain(20, 20, reachable=False),
    ]
    rng_max = random.Random(20261222)
    while len(max_input_cases) < 15:
        cells = make_grid(20, 20, ".")
        for row in range(20):
            for col in range(20):
                val = rng_max.random()
                if val < 0.35:
                    cells[row][col] = "D"
                elif val < 0.65:
                    cells[row][col] = rng_max.choice(TUNNELS)
        coords = [(r, c) for r in range(20) for c in range(20)]
        rng_max.shuffle(coords)
        place_basic(cells, coords[0], coords[1], coords[2], coords[3:5])
        max_input_cases.append((20, 20, finalize(cells)))
    suite.add("08_max_input", "t15_20x20_full", format_cases(max_input_cases))

    max_output_cases = [build_tunnel_clique(20, 20, TUNNELS[i % 22], reachable=False) for i in range(15)]
    for idx in range(len(max_output_cases)):
        height, width, grid = max_output_cases[idx]
        rows = [list(row) for row in grid]
        rows[0][3] = "." if idx % 2 == 0 else "D"
        rows[1][0] = "D" if idx % 3 == 0 else TUNNELS[(idx + 1) % 22]
        max_output_cases[idx] = (height, width, finalize(rows))
    suite.add("09_max_output", "t15_all_impossible", format_cases(max_output_cases))

    suite.add("10_format", "blank_lines_and_spaces", format_cases(
        [(5, 6, ["C..E#.", ".D....", "F..E..", ".D..A.", ".B.D.F"]),
         (4, 4, ["C.D#", ".FDD", "A..E", ".B.F"])],
        sep="   ",
        lead="  ",
        trail="  ",
        blank_between=True,
    ))

    state_cases = [
        build_tunnel_clique(20, 20, "E", reachable=True),
        (2, 2, ["AB", "C#"]),
        build_tunnel_clique(20, 20, "E", reachable=False),
        (3, 4, ["A.E.", "D..D", "B.#C"]),
        (2, 2, ["AB", "CD"]),
        build_max_serpentine_no_diag(20, 20),
        (1, 4, ["AEBC"]),
        (1, 5, ["AEBC#"]),
    ]
    suite.add("11_state", "mixed_reset", format_cases(state_cases))

    width_cases = [
        (2, 2, ["AB", "C#"]),
        (1, 12, ["A" + "." * 7 + "BC#."]),
        (1, 13, ["A" + "." * 8 + "BC#."]),
        (1, 14, ["A" + "." * 9 + "BC#."]),
        build_serpentine(11, 19, wrap_with_d=True, safe_at_end=True),
        build_max_serpentine_no_diag(20, 20),
    ]
    suite.add("12_numeric", "answer_digit_widths", format_cases(width_cases))

    long_cases = []
    for idx in range(15):
        if idx % 3 == 0:
            long_cases.append(build_max_serpentine_no_diag(20, 20))
        elif idx % 3 == 1:
            long_cases.append(build_tunnel_clique(20, 20, TUNNELS[idx % 22], reachable=True))
        else:
            cells = make_grid(20, 20, ".")
            for r in range(20):
                for c in range(20):
                    if (r + c) % 2 == 0:
                        cells[r][c] = TUNNELS[(r * 7 + c + idx) % 22]
            place_basic(cells, (0, 0), (19, 0), (0, 19), [(19, 19)])
            long_cases.append((20, 20, finalize(cells)))
    suite.add("13_long_run", "t15_heavy_mixed", format_cases(long_cases))

    extreme_cases = []
    for idx in range(15):
        cells = make_grid(20, 20, "D")
        for r in range(20):
            for c in range(20):
                if (r % 2 == 0) or (c == (19 if (r // 2) % 2 == 0 else 0)):
                    cells[r][c] = TUNNELS[(r + c + idx) % 22]
        cells[0][0] = "A"
        cells[0][1] = "B"
        cells[0][2] = "C"
        cells[19][19] = "#"
        cells[18][19] = "D"
        cells[19][18] = "D"
        cells[18][18] = "D"
        extreme_cases.append((20, 20, finalize(cells)))
    suite.add("14_extreme", "t15_20x20_all_tunnels_impossible", format_cases(extreme_cases))

    env_crlf = format_cases(
        [(5, 6, ["C..E#.", ".D....", "F..E..", ".D..A.", ".B.D.F"]),
         (4, 4, ["C.D#", ".FDD", "A..E", ".B.F"])],
        eol="\r\n",
        sep="\t",
        trail="  ",
        blank_between=True,
        zero_pad=True,
    )
    suite.add("15_envelope", "crlf_tabs_leading_zeros", env_crlf, raw=True)
    env_no_eol = format_cases(
        [(2, 2, ["AB", "C#"]), (1, 4, ["A#BC"])],
        eol="\n",
    ).rstrip("\n")
    suite.add("15_envelope", "no_trailing_newline", env_no_eol, raw=True)

    suite.skip(
        "16_recursion",
        "The grid has at most 20 by 20 cells and uses iterative BFS with no recursive calls.",
    )

    mem_cases = []
    for idx in range(15):
        cells = make_grid(20, 20, ".")
        for r in range(20):
            for c in range(20):
                cells[r][c] = TUNNELS[(r * 20 + c + idx) % 22]
        place_basic(cells, (0, 0), (0, 1), (0, 2), [(19, 19)])
        mem_cases.append((20, 20, finalize(cells)))
    suite.add("17_memory", "t15_full_tunnel_tables", format_cases(mem_cases))

    suite.skip(
        "18_precision",
        "Every move costs exactly 1 integer unit with no floating-point values or rounding.",
    )
    suite.skip(
        "19_collision",
        "Grid cells and tunnel letters use fixed dense arrays with no hash tables at all.",
    )

    trap_detour = make_grid(6, 8, ".")
    for r in range(5):
        trap_detour[r][2] = "D"
        trap_detour[r][4] = "D"
    trap_detour[4][3] = "D"
    trap_detour[0][0] = "A"
    trap_detour[5][0] = "B"
    trap_detour[0][7] = "C"
    trap_detour[0][3] = "#"
    trap_detour[1][1] = "E"
    trap_detour[1][3] = "E"
    trap_wrong_tunnel = make_grid(5, 8, ".")
    place_basic(trap_wrong_tunnel, (0, 0), (0, 1), (0, 2), [(0, 4)])
    trap_wrong_tunnel[0][3] = "E"
    trap_wrong_tunnel[4][7] = "E"
    trap_wrong_tunnel[3][6] = "D"
    trap_wrong_tunnel[3][7] = "D"
    trap_wrong_tunnel[4][6] = "D"
    trap_4dir_vs_8dir = make_grid(5, 5, "D")
    trap_4dir_vs_8dir[0][0] = "A"
    trap_4dir_vs_8dir[1][1] = "."
    trap_4dir_vs_8dir[2][2] = "E"
    trap_4dir_vs_8dir[4][4] = "E"
    trap_4dir_vs_8dir[3][3] = "#"
    trap_4dir_vs_8dir[0][4] = "B"
    trap_4dir_vs_8dir[1][3] = "."
    trap_4dir_vs_8dir[4][0] = "C"
    trap_4dir_vs_8dir[3][1] = "."
    trap_4dir_vs_8dir[2][1] = "."
    suite.add("20_heuristic_trap", "greedy_and_tunnel_traps", format_cases([
        (6, 8, finalize(trap_detour)),
        (5, 8, finalize(trap_wrong_tunnel)),
        (5, 5, finalize(trap_4dir_vs_8dir)),
    ]))

    suite.write()


if __name__ == "__main__":
    build_suite()
