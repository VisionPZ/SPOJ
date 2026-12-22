#!/usr/bin/env python3
from pathlib import Path
import random
import re
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_INPUT_BYTES = 3 + 50 * (9 + 50 * 50 * 51)
MAX_OUTPUT_BYTES = 100
TOKEN_RE = re.compile(rb"[0-9]+|[XO]+")


def dsu_count_3d(layers_count, rows_count, cols_count, flat_cells):
    row_stride = cols_count + 2
    layer_stride = (rows_count + 2) * row_stride
    total_slots = (layers_count + 2) * layer_stride
    padded = bytearray(total_slots)
    pos = 0
    for layer_idx in range(1, layers_count + 1):
        layer_base = layer_idx * layer_stride
        for row_idx in range(1, rows_count + 1):
            start = layer_base + row_idx * row_stride + 1
            padded[start:start + cols_count] = flat_cells[pos:pos + cols_count]
            pos += cols_count

    parent = list(range(total_slots))
    x_count = 0
    o_count = 0
    offsets = (
        -1,
        -row_stride - 1, -row_stride, -row_stride + 1,
        -layer_stride - row_stride - 1, -layer_stride - row_stride, -layer_stride - row_stride + 1,
        -layer_stride - 1, -layer_stride, -layer_stride + 1,
        -layer_stride + row_stride - 1, -layer_stride + row_stride, -layer_stride + row_stride + 1,
    )
    for layer_idx in range(1, layers_count + 1):
        layer_base = layer_idx * layer_stride
        for row_idx in range(1, rows_count + 1):
            idx = layer_base + row_idx * row_stride + 1
            end = idx + cols_count
            while idx < end:
                color = padded[idx]
                if color == 88:
                    x_count += 1
                else:
                    o_count += 1
                cur_root = idx
                merges = 0
                for off in offsets:
                    nb = idx + off
                    if padded[nb] == color:
                        r = nb
                        while parent[r] != r:
                            parent[r] = parent[parent[r]]
                            r = parent[r]
                        if r != cur_root:
                            if cur_root == idx:
                                cur_root = r
                            elif r < cur_root:
                                parent[cur_root] = r
                                cur_root = r
                            else:
                                parent[r] = cur_root
                            merges += 1
                parent[idx] = cur_root
                if color == 88:
                    x_count -= merges
                else:
                    o_count -= merges
                idx += 1
    return x_count, o_count


def oracle(text):
    data = text.encode("utf-8")
    tokens = TOKEN_RE.findall(data)
    if not tokens:
        return ""
    idx = 0
    case_count = int(tokens[idx])
    idx += 1
    results = []
    for _ in range(case_count):
        layers_count = int(tokens[idx])
        rows_count = int(tokens[idx + 1])
        cols_count = int(tokens[idx + 2])
        idx += 3
        need = layers_count * rows_count * cols_count
        grid_bytes = bytearray()
        while len(grid_bytes) < need:
            grid_bytes.extend(tokens[idx])
            idx += 1
        x_count, o_count = dsu_count_3d(layers_count, rows_count, cols_count, grid_bytes[:need])
        results.append("X" if x_count >= o_count else "O")
    return "\n".join(results) + "\n"


def minimax_winner_small(layers_count, rows_count, cols_count, cells):
    def build_graph(board):
        comp = [-1] * (layers_count * rows_count * cols_count)
        colors = []
        bc = rows_count * cols_count
        cid = 0
        for i in range(layers_count):
            for j in range(rows_count):
                for k in range(cols_count):
                    idx = i * bc + j * cols_count + k
                    if comp[idx] != -1:
                        continue
                    col = board[idx]
                    comp[idx] = cid
                    colors.append(col)
                    stack = [(i, j, k)]
                    while stack:
                        x, y, z = stack.pop()
                        for nx in range(max(0, x - 1), min(layers_count, x + 2)):
                            for ny in range(max(0, y - 1), min(rows_count, y + 2)):
                                for nz in range(max(0, z - 1), min(cols_count, z + 2)):
                                    ni = nx * bc + ny * cols_count + nz
                                    if comp[ni] == -1 and board[ni] == col:
                                        comp[ni] = cid
                                        stack.append((nx, ny, nz))
                    cid += 1
        x_map = {}
        o_map = {}
        for u, col in enumerate(colors):
            if col == "X":
                x_map[u] = len(x_map)
            else:
                o_map[u] = len(o_map)
        ax = [set() for _ in x_map]
        ao = [set() for _ in o_map]
        for x in range(layers_count):
            for y in range(rows_count):
                for z in range(cols_count):
                    u = comp[x * bc + y * cols_count + z]
                    for nx in range(max(0, x - 1), min(layers_count, x + 2)):
                        for ny in range(max(0, y - 1), min(rows_count, y + 2)):
                            for nz in range(max(0, z - 1), min(cols_count, z + 2)):
                                v = comp[nx * bc + ny * cols_count + nz]
                                if u != v and colors[u] == "X" and colors[v] == "O":
                                    ax[x_map[u]].add(o_map[v])
                                    ao[o_map[v]].add(x_map[u])
        return tuple(frozenset(s) for s in ax), tuple(frozenset(s) for s in ao)

    def can_win(ax, ao):
        if len(ao) == 0:
            return True
        if len(ax) == 0:
            return False
        if len(ao) == 1:
            return True
        for target_o in range(len(ao)):
            merged = ao[target_o]
            o_map = {}
            new_o = 0
            for o in range(len(ao)):
                if o != target_o:
                    o_map[o] = new_o
                    new_o += 1
            x_map = {}
            new_x = 0
            merged_id = -1
            for x in range(len(ax)):
                if x in merged:
                    if merged_id == -1:
                        merged_id = new_x
                        new_x += 1
                    x_map[x] = merged_id
                else:
                    x_map[x] = new_x
                    new_x += 1
            nax = [set() for _ in range(new_x)]
            nao = [set() for _ in range(new_o)]
            for x in range(len(ax)):
                nx = x_map[x]
                for o in ax[x]:
                    if o != target_o:
                        no = o_map[o]
                        nax[nx].add(no)
                        nao[no].add(nx)
            if not can_win(tuple(frozenset(s) for s in nao), tuple(frozenset(s) for s in nax)):
                return True
        return False

    ax, ao = build_graph(cells)
    return "X" if can_win(ax, ao) else "O"


def format_case(layers_count, rows_count, cols_count, layers, sep=""):
    lines = [f"{layers_count} {rows_count} {cols_count}"]
    for li, layer in enumerate(layers):
        if li > 0 and sep != "":
            lines.append(sep)
        lines.extend(layer)
    return "\n".join(lines)


def pack_cases(cases):
    return f"{len(cases)}\n" + "\n".join(cases) + "\n"


def make_grid_from_fn(a, b, c, fn):
    return [["".join("X" if fn(i, j, k) else "O" for k in range(c)) for j in range(b)] for i in range(a)]


def make_random_grid(rng, a, b, c, prob_x):
    return [["".join("X" if rng.random() < prob_x else "O" for _ in range(c)) for _ in range(b)] for _ in range(a)]


def make_isolated_dots(a, b, c, dot_char):
    bg = "O" if dot_char == "X" else "X"
    return [
        [
            "".join(dot_char if (k % 2 == 0 and j % 2 == 0 and i % 2 == 0) else bg for k in range(c))
            for j in range(b)
        ]
        for i in range(a)
    ]


def make_corner_snake(a, b, c, snake_char):
    bg = "O" if snake_char == "X" else "X"
    mark = [[[False] * c for _ in range(b)] for _ in range(a)]
    for i in range(a):
        if i % 2 == 0:
            for j in range(b):
                if j % 2 == 0:
                    for k in range(c):
                        mark[i][j][k] = True
                elif j == b - 1 or (j + 1 < b and i < a):
                    k = c - 1 if (j // 2) % 2 == 0 else 0
                    mark[i][j][k] = True
        else:
            j = b - 1 if (i // 2) % 2 == 0 else 0
            k = c - 1 if ((b - 1) // 2) % 2 == 0 else 0
            if (i // 2) % 2 == 1:
                k = 0
            mark[i][j][k] = True
    return [["".join(snake_char if mark[i][j][k] else bg for k in range(c)) for j in range(b)] for i in range(a)]


def make_diagonal_chain(a, b, c, chain_char):
    bg = "O" if chain_char == "X" else "X"
    return [
        ["".join(chain_char if i == j == k else bg for k in range(c)) for j in range(b)]
        for i in range(a)
    ]


def make_full_snake_50(snake_char):
    bg = "O" if snake_char == "X" else "X"
    a = b = c = 50
    mark = [[[False] * c for _ in range(b)] for _ in range(a)]
    for i in range(0, a, 2):
        for j in range(0, b, 2):
            for k in range(c):
                mark[i][j][k] = True
            if j + 2 < b:
                end_k = c - 1 if ((j // 2) % 2 == 0) else 0
                mark[i][j + 1][end_k] = True
        if i + 2 < a:
            end_j = (b - 2) if ((i // 2) % 2 == 0) else 0
            end_k = c - 1 if (((end_j // 2) % 2 == 0) and (i // 2) % 2 == 0) else 0
            if (i // 2) % 2 == 0 and ((end_j // 2) % 2 == 1):
                end_k = 0
            if (i // 2) % 2 == 1:
                end_j = 0
                end_k = 0
            mark[i + 1][end_j][end_k] = True
    return [["".join(snake_char if mark[i][j][k] else bg for k in range(c)) for j in range(b)] for i in range(a)]


def make_full_50_block(kind, rng):
    a = b = c = 50
    if kind == "dots_x":
        return format_case(a, b, c, make_isolated_dots(a, b, c, "X"))
    if kind == "dots_o":
        return format_case(a, b, c, make_isolated_dots(a, b, c, "O"))
    if kind == "planes_x":
        return format_case(a, b, c, make_grid_from_fn(a, b, c, lambda i, j, k: i % 2 == 0))
    if kind == "planes_y":
        return format_case(a, b, c, make_grid_from_fn(a, b, c, lambda i, j, k: j % 2 == 0))
    if kind == "planes_z":
        return format_case(a, b, c, make_grid_from_fn(a, b, c, lambda i, j, k: k % 2 == 0))
    if kind == "checker":
        return format_case(a, b, c, make_grid_from_fn(a, b, c, lambda i, j, k: (i + j + k) % 2 == 0))
    if kind == "shells":
        return format_case(
            a, b, c,
            make_grid_from_fn(a, b, c, lambda i, j, k: min(i, j, k, a - 1 - i, b - 1 - j, c - 1 - k) % 2 == 0),
        )
    if kind == "diag":
        return format_case(a, b, c, make_grid_from_fn(a, b, c, lambda i, j, k: (i + j + k) % 2 == 1))
    if kind == "snake_x":
        return format_case(a, b, c, make_full_snake_50("X"))
    if kind == "snake_o":
        return format_case(a, b, c, make_full_snake_50("O"))
    if kind == "all_x":
        return format_case(a, b, c, [["X" * c for _ in range(b)] for _ in range(a)])
    if kind == "all_o":
        return format_case(a, b, c, [["O" * c for _ in range(b)] for _ in range(a)])
    if kind == "rand_dense":
        return format_case(a, b, c, make_random_grid(rng, a, b, c, 0.25))
    if kind == "rand_half":
        return format_case(a, b, c, make_random_grid(rng, a, b, c, 0.5))
    if kind == "trap_x_heavy":
        g = make_grid_from_fn(a, b, c, lambda i, j, k: not ((i == 0 and j == 0 and k == 0) or (i == 49 and j == 49 and k == 49)))
        return format_case(a, b, c, g)
    return format_case(a, b, c, make_grid_from_fn(a, b, c, lambda i, j, k: i % 2 == 1))


def main():
    sample_text = (
        "3\n"
        "2 3 5\n"
        "OXOOO\n"
        "OOXXX\n"
        "XXXXO\n"
        "\n"
        "XOXOO\n"
        "XOOXO\n"
        "OXXOX\n"
        "1 1 6\n"
        "OXOXXO\n"
        "1 1 3\n"
        "OOO\n"
    )
    assert oracle(sample_text) == "X\nO\nO\n"
    assert minimax_winner_small(1, 1, 6, "OXOXXO") == "O"
    assert minimax_winner_small(1, 1, 5, "XOXOX") == "X"
    assert minimax_winner_small(2, 2, 2, "XOOOOOOX") == "X"
    assert oracle("1\n2 2 2\nXO\nOO\nOO\nOX\n") == "X\n"

    suite = Suite(
        "CONQUER",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(sample_text)

    suite.add("02_tiny", "single_x", pack_cases([format_case(1, 1, 1, [["X"]])]))
    suite.add("02_tiny", "single_o", pack_cases([format_case(1, 1, 1, [["O"]])]))
    suite.add("02_tiny", "pairs_all", pack_cases([
        format_case(1, 1, 2, [["XX"]]),
        format_case(1, 1, 2, [["OO"]]),
        format_case(1, 1, 2, [["XO"]]),
        format_case(1, 1, 2, [["OX"]]),
        format_case(1, 2, 1, [["X", "O"]]),
        format_case(2, 1, 1, [["O"], ["X"]]),
    ]))

    suite.add("03_boundary", "sticks_50", pack_cases([
        format_case(1, 1, 50, [["".join("XO"[k % 2] for k in range(50))]]),
        format_case(1, 1, 50, [["".join("OX"[k % 2] for k in range(50))]]),
        format_case(1, 50, 1, [[("XO"[j % 2]) for j in range(50)]]),
        format_case(50, 1, 1, [[("OX"[i % 2])] for i in range(50)]),
    ]))
    suite.add("03_boundary", "slabs_50", pack_cases([
        format_case(1, 50, 50, make_grid_from_fn(1, 50, 50, lambda i, j, k: j % 2 == 0)),
        format_case(50, 1, 50, make_grid_from_fn(50, 1, 50, lambda i, j, k: i % 2 == 0)),
        format_case(50, 50, 1, make_grid_from_fn(50, 50, 1, lambda i, j, k: k == 0 and j % 2 == 1)),
    ]))
    suite.add("03_boundary", "single_cell_in_50", pack_cases([
        format_case(50, 50, 50, make_grid_from_fn(50, 50, 50, lambda i, j, k: i == 25 and j == 25 and k == 25)),
        format_case(50, 50, 50, make_grid_from_fn(50, 50, 50, lambda i, j, k: not (i == 0 and j == 0 and k == 0))),
    ]))

    suite.add("04_structured", "planes_and_checker", pack_cases([
        format_case(50, 50, 50, make_grid_from_fn(50, 50, 50, lambda i, j, k: i % 2 == 0)),
        format_case(50, 50, 50, make_grid_from_fn(50, 50, 50, lambda i, j, k: j % 2 == 0)),
        format_case(50, 50, 50, make_grid_from_fn(50, 50, 50, lambda i, j, k: k % 2 == 0)),
        format_case(50, 50, 50, make_grid_from_fn(50, 50, 50, lambda i, j, k: (i + j + k) % 2 == 0)),
        format_case(50, 50, 50, make_grid_from_fn(50, 50, 50, lambda i, j, k: min(i, j, k, 49 - i, 49 - j, 49 - k) % 2 == 0)),
        format_case(50, 50, 50, make_grid_from_fn(50, 50, 50, lambda i, j, k: min(i, j, k, 49 - i, 49 - j, 49 - k) % 2 == 1)),
    ]))
    suite.add("04_structured", "uniform_and_alt", pack_cases([
        format_case(50, 50, 50, [["X" * 50 for _ in range(50)] for _ in range(50)]),
        format_case(50, 50, 50, [["O" * 50 for _ in range(50)] for _ in range(50)]),
        format_case(10, 10, 10, make_grid_from_fn(10, 10, 10, lambda i, j, k: (i // 2 + j // 2 + k // 2) % 2 == 0)),
    ]))

    suite.add("05_adversarial", "isolated_dots_and_diag", pack_cases([
        format_case(50, 50, 50, make_isolated_dots(50, 50, 50, "X")),
        format_case(50, 50, 50, make_isolated_dots(50, 50, 50, "O")),
        format_case(50, 50, 50, make_diagonal_chain(50, 50, 50, "X")),
        format_case(50, 50, 50, make_diagonal_chain(50, 50, 50, "O")),
        format_case(9, 9, 9, make_grid_from_fn(9, 9, 9, lambda i, j, k: (i + j + k) % 2 == 0 and (i % 2 == 0))),
    ]))
    suite.add("05_adversarial", "corner_chain_vs_planes", pack_cases([
        format_case(6, 6, 6, make_grid_from_fn(6, 6, 6, lambda i, j, k: i == j == k)),
        format_case(6, 6, 6, make_grid_from_fn(6, 6, 6, lambda i, j, k: i == j and k == 0)),
        format_case(5, 5, 5, make_corner_snake(5, 5, 5, "X")),
        format_case(5, 5, 5, make_corner_snake(5, 5, 5, "O")),
    ]))

    def make_random_block(rng, per_seed):
        cases = []
        for idx in range(per_seed):
            a = rng.randint(1, 6)
            b = rng.randint(1, 6)
            c = rng.randint(1, 6)
            if idx < 4:
                a, b, c = 1, 1, rng.randint(1, 20)
            elif idx < 8:
                a, b, c = 1, rng.randint(2, 10), rng.randint(2, 10)
            prob = rng.uniform(0.05, 0.95)
            cases.append(format_case(a, b, c, make_random_grid(rng, a, b, c, prob)))
        return pack_cases(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=50)

    def make_exhaustive():
        items = []
        all_2x2x2 = [
            format_case(2, 2, 2, [
                ["".join("X" if (m >> (i * 4 + j * 2 + k)) & 1 else "O" for k in range(2)) for j in range(2)]
                for i in range(2)
            ])
            for m in range(256)
        ]
        for start in range(0, len(all_2x2x2), 50):
            items.append((f"cube2_{start:03d}", pack_cases(all_2x2x2[start:start + 50])))
        all_1x1x6 = [
            format_case(1, 1, 6, [["".join("X" if (m >> k) & 1 else "O" for k in range(6))]])
            for m in range(64)
        ]
        for start in range(0, len(all_1x1x6), 32):
            items.append((f"line6_{start:03d}", pack_cases(all_1x1x6[start:start + 32])))
        return items

    suite.exhaustive_cases(make_exhaustive)

    rng_max = random.Random(20261222)
    max_kinds = [
        "dots_x", "dots_o", "planes_x", "planes_y", "planes_z",
        "checker", "shells", "diag", "all_x", "all_o",
        "rand_dense", "rand_half", "trap_x_heavy", "snake_x", "snake_o",
    ]
    max_cases_08 = [make_full_50_block(max_kinds[i % len(max_kinds)], rng_max) for i in range(50)]
    suite.add("08_max_input", "full_50x50x50x50", pack_cases(max_cases_08))

    out_cases_09 = [format_case(1, 1, 1, [["X" if i % 2 == 0 else "O"]]) for i in range(50)]
    suite.add("09_max_output", "fifty_answers", pack_cases(out_cases_09))

    fmt_text = (
        "  4  \n"
        "\n"
        "  2   2   3  \n"
        "  XOX  \n"
        "  OOO  \n"
        "\n"
        "  OXO  \n"
        "  XXX  \n"
        "\n"
        "\n"
        "1 1 5\n"
        "  OXOXO  \n"
        "1 1 1\n"
        "O\n"
        "2 2 2\n"
        "XO\n"
        "OO\n"
        "\n"
        "OO\n"
        "OX\n"
    )
    suite.add("10_format", "blanks_and_spaces", fmt_text)

    state_cases = []
    for idx in range(50):
        if idx % 5 == 0:
            state_cases.append(format_case(20, 20, 20, make_isolated_dots(20, 20, 20, "X")))
        elif idx % 5 == 1:
            state_cases.append(format_case(1, 1, 1, [["O"]]))
        elif idx % 5 == 2:
            state_cases.append(format_case(1, 1, 1, [["X"]]))
        elif idx % 5 == 3:
            state_cases.append(format_case(12, 12, 12, make_grid_from_fn(12, 12, 12, lambda i, j, k: i % 2 == 0)))
        else:
            state_cases.append(format_case(1, 1, 3, [["OXO"]]))
    suite.add("11_state", "mixed_sizes_repeat", pack_cases(state_cases))

    numeric_cases = [
        format_case(50, 50, 50, make_grid_from_fn(50, 50, 50, lambda i, j, k: i % 2 == 0)),
        format_case(49, 50, 50, make_grid_from_fn(49, 50, 50, lambda i, j, k: i % 2 == 0)),
        format_case(49, 50, 50, make_grid_from_fn(49, 50, 50, lambda i, j, k: i % 2 == 1)),
        format_case(50, 50, 50, make_isolated_dots(50, 50, 50, "X")),
        format_case(50, 50, 50, make_isolated_dots(50, 50, 50, "O")),
        format_case(1, 1, 49, [["".join("XO"[k % 2] for k in range(49))]]),
        format_case(1, 1, 49, [["".join("OX"[k % 2] for k in range(49))]]),
    ]
    suite.add("12_numeric", "ties_and_max_comps", pack_cases(numeric_cases))

    long_run_cases = [make_full_50_block("dots_x" if i % 4 == 0 else ("dots_o" if i % 4 == 1 else ("snake_x" if i % 4 == 2 else "planes_x")), rng_max) for i in range(50)]
    suite.add("13_long_run", "fifty_hard_50x50x50", pack_cases(long_run_cases))

    extreme_cases = [
        make_full_50_block("trap_x_heavy" if i % 5 == 0 else ("dots_x" if i % 5 == 1 else ("dots_o" if i % 5 == 2 else ("shells" if i % 5 == 3 else "checker"))), rng_max)
        for i in range(50)
    ]
    suite.add("14_extreme", "combined_maxima", pack_cases(extreme_cases))

    env_no_nl = "2\n1 1 5\nOXOXO\n2 2 2\nXO\nOO\nOO\nOX"
    suite.add("15_envelope", "no_trailing_newline", env_no_nl, expected="O\nX\n", raw=True)
    env_crlf = "\t03\r\n  01\t01\t06  \r\n\tOXOXXO\t\r\n\r\n02 02 02\r\nXO\r\nOO\r\n   \r\nOO\r\nOX\r\n01 01 01\r\nX"
    suite.add("15_envelope", "crlf_tabs_leading_zeros", env_crlf, expected="O\nX\nX\n", raw=True)

    suite.add("16_recursion", "deep_3d_snakes", pack_cases([
        format_case(50, 50, 50, make_full_snake_50("X")),
        format_case(50, 50, 50, make_full_snake_50("O")),
        format_case(50, 50, 50, make_diagonal_chain(50, 50, 50, "X")),
    ]))

    suite.add("17_memory", "max_grid_50_cases", pack_cases([
        make_full_50_block("shells" if i % 2 == 0 else "planes_z", rng_max) for i in range(50)
    ]))

    suite.skip(
        "18_precision",
        "CONQUER counts exact integer connected components of X and O cells in a 3D grid with no floating-point arithmetic, rounding, or division.",
    )
    suite.skip(
        "19_collision",
        "CONQUER uses dense flat 3D grid arrays indexed directly by coordinates with no hash table, dictionary, or collision-prone key lookup.",
    )

    trap_cases = [
        format_case(50, 50, 50, make_grid_from_fn(50, 50, 50, lambda i, j, k: not ((i == 0 and j == 0 and k == 0) or (i == 49 and j == 49 and k == 49)))),
        format_case(2, 2, 2, [["OX", "XX"], ["XX", "XO"]]),
        format_case(1, 2, 2, [["OX", "XO"]]),
        format_case(3, 3, 3, make_grid_from_fn(3, 3, 3, lambda i, j, k: (i, j, k) not in ((0, 0, 0), (1, 1, 1), (2, 2, 2)))),
    ]
    suite.add("20_heuristic_trap", "majority_and_conn_traps", pack_cases(trap_cases))

    suite.write()


if __name__ == "__main__":
    main()
