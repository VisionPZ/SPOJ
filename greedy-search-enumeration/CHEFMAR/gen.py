#!/usr/bin/env python3
from __future__ import annotations

import bisect
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


class ChunkedSortedList:
    def __init__(self, block_size: int = 256) -> None:
        self.block_size = block_size
        self.blocks: list[list[tuple[int, int, int, int]]] = []
        self.maxes: list[tuple[int, int, int, int]] = []

    def _find_block(self, key: tuple[int, int, int, int]) -> int:
        return bisect.bisect_left(self.maxes, key)

    def add(self, key: tuple[int, int, int, int]) -> None:
        if not self.blocks:
            self.blocks.append([key])
            self.maxes.append(key)
            return
        bidx = self._find_block(key)
        if bidx == len(self.blocks):
            bidx -= 1
            self.blocks[bidx].append(key)
            self.maxes[bidx] = key
        else:
            bisect.insort(self.blocks[bidx], key)
        if len(self.blocks[bidx]) > self.block_size * 2:
            half = self.blocks[bidx][self.block_size:]
            del self.blocks[bidx][self.block_size:]
            self.maxes[bidx] = self.blocks[bidx][-1]
            self.blocks.insert(bidx + 1, half)
            self.maxes.insert(bidx + 1, half[-1])

    def remove(self, key: tuple[int, int, int, int]) -> None:
        bidx = self._find_block(key)
        block = self.blocks[bidx]
        pos = bisect.bisect_left(block, key)
        del block[pos]
        if not block:
            del self.blocks[bidx]
            del self.maxes[bidx]
        elif pos == len(block):
            self.maxes[bidx] = block[-1]

    def predecessor(self, key: tuple[int, int, int, int]) -> tuple[int, int, int, int] | None:
        if not self.blocks:
            return None
        bidx = self._find_block(key)
        if bidx == len(self.blocks):
            return self.blocks[-1][-1]
        block = self.blocks[bidx]
        pos = bisect.bisect_left(block, key)
        if pos > 0:
            return block[pos - 1]
        if bidx > 0:
            return self.blocks[bidx - 1][-1]
        return None


def parse_input(text: str) -> list[list[tuple[int, int, int]]]:
    tokens = text.split()
    pos = 0
    case_count = int(tokens[pos])
    pos += 1
    cases = []
    for _ in range(case_count):
        square_count = int(tokens[pos])
        pos += 1
        squares = []
        for _ in range(square_count):
            sq_x = int(tokens[pos])
            sq_y = int(tokens[pos + 1])
            sq_a = int(tokens[pos + 2])
            pos += 3
            squares.append((sq_x, sq_y, sq_a))
        cases.append(squares)
    return cases


def oracle_bruteforce(squares: list[tuple[int, int, int]]) -> str:
    count = len(squares)
    subtree_mask = [0] * count
    for outer in range(count):
        ox, oy, oa = squares[outer]
        mask = 1 << outer
        for inner in range(count):
            if inner == outer:
                continue
            ix, iy, ia = squares[inner]
            if ox <= ix and oy <= iy and ix + ia <= ox + oa and iy + ia <= oy + oa:
                mask |= 1 << inner
        subtree_mask[outer] = mask

    full_mask = (1 << count) - 1
    memo: dict[int, bool] = {0: False}

    def can_win(remaining: int) -> bool:
        cached = memo.get(remaining)
        if cached is not None:
            return cached
        bits = remaining
        while bits:
            lsb = bits & -bits
            idx = lsb.bit_length() - 1
            bits ^= lsb
            nxt = remaining & ~subtree_mask[idx]
            if not can_win(nxt):
                memo[remaining] = True
                return True
        memo[remaining] = False
        return False

    for idx in range(count):
        if not can_win(full_mask & ~subtree_mask[idx]):
            return f"Fat {idx + 1}"
    return "Fit"


def oracle_large(squares: list[tuple[int, int, int]]) -> str:
    count = len(squares)
    events = []
    for idx in range(count):
        sq_x, sq_y, sq_a = squares[idx]
        events.append((sq_y, 1, -sq_a, idx + 1))
        events.append((sq_y + sq_a, 0, sq_a, idx + 1))
    events.sort()

    active = ChunkedSortedList()
    parent = [0] * (count + 1)
    endpoints: list[tuple[tuple[int, int, int, int], tuple[int, int, int, int]]] = [((0, 0, 0, 0), (0, 0, 0, 0))] * (count + 1)

    for _, ev_type, _, sq_id in events:
        sq_x, _, sq_a = squares[sq_id - 1]
        if ev_type == 1:
            left_key = (sq_x, 1, -sq_a, sq_id)
            right_key = (sq_x + sq_a, 0, sq_a, sq_id)
            pred = active.predecessor(left_key)
            if pred is None:
                parent[sq_id] = 0
            elif pred[1] == 1:
                parent[sq_id] = pred[3]
            else:
                parent[sq_id] = parent[pred[3]]
            active.add(left_key)
            active.add(right_key)
            endpoints[sq_id] = (left_key, right_key)
        else:
            left_key, right_key = endpoints[sq_id]
            active.remove(left_key)
            active.remove(right_key)

    children: list[list[int]] = [[] for _ in range(count + 1)]
    for sq_id in range(1, count + 1):
        children[parent[sq_id]].append(sq_id)

    order = list(children[0])
    cursor = 0
    while cursor < len(order):
        node = order[cursor]
        cursor += 1
        order.extend(children[node])

    grundy = [0] * (count + 1)
    for node in reversed(order):
        xor_sum = 0
        for child in children[node]:
            xor_sum ^= grundy[child]
        grundy[node] = xor_sum + 1

    total_xor = 0
    for root in children[0]:
        total_xor ^= grundy[root]

    if total_xor == 0:
        return "Fit"

    needed = [-1] * (count + 1)
    for root in children[0]:
        needed[root] = grundy[root] ^ total_xor

    best_move = count + 1
    for node in order:
        target = needed[node]
        if target == 0:
            if node < best_move:
                best_move = node
        elif target > 0:
            delta = (grundy[node] - 1) ^ (target - 1)
            for child in children[node]:
                needed[child] = grundy[child] ^ delta

    return f"Fat {best_move}"


def oracle(text: str) -> str:
    lines = []
    for squares in parse_input(text):
        if len(squares) <= 9:
            ans = oracle_bruteforce(squares)
        else:
            ans = oracle_large(squares)
        lines.append(ans)
    return "\n".join(lines) + "\n"


def verify_oracle_invariants() -> None:
    sample_cases = parse_input(SAMPLE_INPUT)
    assert oracle_bruteforce(sample_cases[0]) == "Fat 2"
    assert oracle_bruteforce(sample_cases[1]) == "Fit"
    assert oracle_large(sample_cases[0]) == "Fat 2"
    assert oracle_large(sample_cases[1]) == "Fit"
    rng = random.Random(123456)
    for count in range(1, 9):
        for _ in range(12):
            parents = [0] * (count + 1)
            for node in range(2, count + 1):
                parents[node] = rng.randint(0, node - 1)
            perm = list(range(1, count + 1))
            rng.shuffle(perm)
            remap = [0] * (count + 1)
            for idx, node in enumerate(perm, 1):
                remap[node] = idx
            rpar = [0] * (count + 1)
            for node in range(1, count + 1):
                p = parents[node]
                rpar[remap[node]] = 0 if p == 0 else remap[p]
            squares = pack_forest(rpar, margin=rng.choice([0, 1]), gap=rng.choice([0, 1]))
            assert oracle_bruteforce(squares) == oracle_large(squares)


def pack_forest(parents: list[int], margin: int = 1, gap: int = 1,
                base_x: int = 0, base_y: int = 0) -> list[tuple[int, int, int]]:
    count = len(parents) - 1
    children: list[list[int]] = [[] for _ in range(count + 1)]
    for node in range(1, count + 1):
        children[parents[node]].append(node)

    order = list(children[0])
    cursor = 0
    while cursor < len(order):
        node = order[cursor]
        cursor += 1
        order.extend(children[node])

    side_len = [1] * (count + 1)
    grid_info: list[tuple[int, list[int], list[int]]] = [(1, [], [])] * (count + 1)
    for node in reversed(order):
        kids = children[node]
        if not kids:
            side_len[node] = 1
            continue
        klen = len(kids)
        cols = math.isqrt(klen)
        if cols * cols < klen:
            cols += 1
        rows = (klen + cols - 1) // cols
        col_w = [0] * cols
        row_h = [0] * rows
        for idx, kid in enumerate(kids):
            r = idx // cols
            c = idx % cols
            sz = side_len[kid]
            if sz > col_w[c]:
                col_w[c] = sz
            if sz > row_h[r]:
                row_h[r] = sz
        total_w = sum(col_w) + gap * (cols - 1)
        total_h = sum(row_h) + gap * (rows - 1)
        inner = max(total_w, total_h)
        pad = 2 * margin
        side_len[node] = inner + (pad if (pad > 0 or klen > 1) else 1)
        grid_info[node] = (cols, col_w, row_h)

    pos_x = [0] * (count + 1)
    pos_y = [0] * (count + 1)
    root_kids = children[0]
    klen = len(root_kids)
    cols = math.isqrt(klen)
    if cols * cols < klen:
        cols += 1
    rows = (klen + cols - 1) // cols
    col_w = [0] * cols
    row_h = [0] * rows
    for idx, kid in enumerate(root_kids):
        r = idx // cols
        c = idx % cols
        if side_len[kid] > col_w[c]:
            col_w[c] = side_len[kid]
        if side_len[kid] > row_h[r]:
            row_h[r] = side_len[kid]
    col_x = [base_x] * cols
    for c in range(1, cols):
        col_x[c] = col_x[c - 1] + col_w[c - 1] + gap
    row_y = [base_y] * rows
    for r in range(1, rows):
        row_y[r] = row_y[r - 1] + row_h[r - 1] + gap
    for idx, kid in enumerate(root_kids):
        pos_x[kid] = col_x[idx % cols]
        pos_y[kid] = row_y[idx // cols]

    for node in order:
        kids = children[node]
        if not kids:
            continue
        cols, col_w, row_h = grid_info[node]
        rows = (len(kids) + cols - 1) // cols
        cx0 = pos_x[node] + margin
        cy0 = pos_y[node] + margin
        col_x = [cx0] * cols
        for c in range(1, cols):
            col_x[c] = col_x[c - 1] + col_w[c - 1] + gap
        row_y = [cy0] * rows
        for r in range(1, rows):
            row_y[r] = row_y[r - 1] + row_h[r - 1] + gap
        for idx, kid in enumerate(kids):
            pos_x[kid] = col_x[idx % cols]
            pos_y[kid] = row_y[idx // cols]

    return [(pos_x[node], pos_y[node], side_len[node]) for node in range(1, count + 1)]


def format_case(squares: list[tuple[int, int, int]]) -> str:
    lines = [str(len(squares))]
    lines.extend(f"{sq_x} {sq_y} {sq_a}" for sq_x, sq_y, sq_a in squares)
    return "\n".join(lines)


def format_file(cases: list[list[tuple[int, int, int]]]) -> str:
    return str(len(cases)) + "\n" + "\n".join(format_case(c) for c in cases) + "\n"


def make_chain(count: int, start_x: int = 0, start_y: int = 0,
               start_side: int = 99999999, step_x: int = 1, step_y: int = 1,
               step_side: int = 2) -> list[tuple[int, int, int]]:
    return [
        (start_x + i * step_x, start_y + i * step_y, start_side - i * step_side)
        for i in range(count)
    ]


def make_grid(count: int, start_x: int = 0, start_y: int = 0,
              side: int = 1, step: int = 2) -> list[tuple[int, int, int]]:
    cols = math.isqrt(count)
    if cols * cols < count:
        cols += 1
    return [
        (start_x + (i % cols) * step, start_y + (i // cols) * step, side)
        for i in range(count)
    ]


def make_star(count: int, outer_x: int = 0, outer_y: int = 0,
              margin: int = 1, gap: int = 1, inner_side: int = 1) -> list[tuple[int, int, int]]:
    inner_count = count - 1
    if inner_count == 0:
        return [(outer_x, outer_y, inner_side)]
    cols = math.isqrt(inner_count)
    if cols * cols < inner_count:
        cols += 1
    rows = (inner_count + cols - 1) // cols
    step = inner_side + gap
    span = max(cols, rows) * step - gap
    outer_side = span + 2 * margin
    res = [(outer_x, outer_y, outer_side)]
    for i in range(inner_count):
        res.append((outer_x + margin + (i % cols) * step, outer_y + margin + (i // cols) * step, inner_side))
    return res


def make_random_squares(rng: random.Random, count: int,
                        margin_choices: tuple[int, ...] = (0, 1),
                        gap_choices: tuple[int, ...] = (0, 1),
                        extreme_coords: bool = False) -> list[tuple[int, int, int]]:
    parents = [0] * (count + 1)
    mode = rng.randint(0, 4)
    for node in range(2, count + 1):
        if mode == 0:
            parents[node] = rng.randint(0, node - 1)
        elif mode == 1:
            parents[node] = 0 if rng.random() < 0.3 else node - 1
        elif mode == 2:
            parents[node] = 0 if rng.random() < 0.5 else rng.randint(1, max(1, node // 3))
        elif mode == 3:
            parents[node] = 0 if rng.random() < 0.7 else rng.randint(1, node - 1)
        else:
            parents[node] = rng.randint(max(0, node - 5), node - 1)
    perm = list(range(1, count + 1))
    rng.shuffle(perm)
    remap = [0] * (count + 1)
    for idx, node in enumerate(perm, 1):
        remap[node] = idx
    rpar = [0] * (count + 1)
    for node in range(1, count + 1):
        p = parents[node]
        rpar[remap[node]] = 0 if p == 0 else remap[p]
    bx = rng.randint(-90000000, 90000000) if extreme_coords else rng.randint(-1000, 1000)
    by = rng.randint(-90000000, 90000000) if extreme_coords else rng.randint(-1000, 1000)
    return pack_forest(rpar, margin=rng.choice(margin_choices), gap=rng.choice(gap_choices),
                       base_x=bx, base_y=by)


def make_random_block(rng: random.Random, per_seed: int) -> str:
    cases = []
    remaining = per_seed
    case_limit = rng.randint(2, 10)
    for idx in range(case_limit):
        left_cases = case_limit - idx
        if left_cases == 1:
            sq_count = max(1, remaining)
        elif rng.random() < 0.4:
            sq_count = rng.randint(1, min(9, max(1, remaining - left_cases + 1)))
        else:
            hi = max(1, min(60, remaining - left_cases + 1))
            sq_count = rng.randint(1, hi)
        remaining -= sq_count
        cases.append(make_random_squares(rng, sq_count, extreme_coords=(idx % 2 == 0)))
    return format_file(cases)


def enumerate_forests(count: int) -> list[list[int]]:
    forests = []
    def dfs(node: int, cur: list[int]) -> None:
        if node > count:
            forests.append(cur[:])
            return
        for p in range(count + 1):
            if p == node:
                continue
            x = p
            ok = True
            steps = 0
            while x != 0 and x < node:
                if x == node:
                    ok = False
                    break
                x = cur[x]
                steps += 1
                if steps > count:
                    ok = False
                    break
            if x == node:
                continue
            if p > node:
                cur[node] = p
                dfs(node + 1, cur)
            elif ok:
                cur[node] = p
                dfs(node + 1, cur)
    cur = [0] * (count + 1)
    dfs(1, cur)
    valid = []
    for par in forests:
        has_cycle = False
        for node in range(1, count + 1):
            seen = set()
            x = node
            while x != 0:
                if x in seen:
                    has_cycle = True
                    break
                seen.add(x)
                x = par[x]
            if has_cycle:
                break
        if not has_cycle:
            valid.append(par)
    return valid


SAMPLE_INPUT = """2
5
0 0 10
15 15 1
1 1 3
5 5 1
14 14 3
2
1 1 1
3 3 1
"""


def main() -> None:
    verify_oracle_invariants()
    max_input_bytes = 2 + 5 * 6 + 250000 * 31
    max_output_bytes = 100
    suite = Suite(
        "CHEFMAR",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_input_bytes,
        max_output_bytes=max_output_bytes,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "single", format_file([[(0, 0, 1)]]))
    suite.add("02_tiny", "two_nested", format_file([[(0, 0, 5), (1, 1, 1)]]))
    suite.add("02_tiny", "two_touch_side", format_file([[(0, 0, 5), (5, 0, 5)]]))
    suite.add("02_tiny", "two_touch_top", format_file([[(0, 0, 5), (0, 5, 5)]]))

    suite.add("03_boundary", "neg_max_corners", format_file([
        [(-100000000, -100000000, 1), (100000000, 100000000, 1), (-100000000, 100000000, 1)],
        [(100000000, -100000000, 99999999), (-100000000, -100000000, 99999999)],
    ]))
    suite.add("03_boundary", "inner_touch_all_edges", format_file([
        [(0, 0, 10), (0, 0, 5), (5, 0, 5), (0, 5, 5), (5, 5, 5)],
        [(0, 0, 10), (0, 0, 4), (4, 0, 6), (0, 4, 4), (0, 8, 2)],
    ]))
    suite.add("03_boundary", "corner_touch_diag", format_file([
        [(i * 10, i * 10, 10) for i in range(10)],
        [(i * 10, -i * 10, 10) for i in range(11)],
    ]))
    suite.add("03_boundary", "max_side_nested", format_file([
        [(-100000000 + i, -100000000 + i, 99999999 - 2 * i) for i in range(20)],
    ]))

    suite.add("04_structured", "flat_odd_even", format_file([
        make_grid(25, step=2),
        make_grid(26, step=2),
        make_grid(100, step=1),
    ]))
    suite.add("04_structured", "chains_odd_even", format_file([
        make_chain(15, start_side=200),
        make_chain(16, start_side=200),
        make_chain(30, start_side=200, step_x=0, step_y=0, step_side=1),
    ]))
    suite.add("04_structured", "stars", format_file([
        make_star(10),
        make_star(11),
        make_star(100, margin=0, gap=0),
        make_star(101, margin=0, gap=0),
    ]))
    binary_par = [0] * 64
    for node in range(2, 64):
        binary_par[node] = node // 2
    suite.add("04_structured", "binary_tree", format_file([
        pack_forest(binary_par, margin=1, gap=1),
        pack_forest(binary_par, margin=0, gap=0),
    ]))
    suite.add("04_structured", "shared_bl_tr", format_file([
        [(0, 0, 100 - i) for i in range(50)],
        [(i, i, 100 - i) for i in range(50)],
    ]))
    rev_chain = list(reversed(make_chain(40, start_side=500)))
    suite.add("04_structured", "reversed_input", format_file([
        rev_chain,
        list(reversed(make_star(50, margin=1, gap=1))),
    ]))

    suite.add("05_adversarial", "deep_chain_50k", format_file([
        make_chain(50000, start_x=-100000000, start_y=-100000000, start_side=99999999, step_x=1, step_y=1, step_side=2),
    ]))
    suite.add("05_adversarial", "wide_star_50k", format_file([
        make_star(50000, outer_x=-100000, outer_y=-100000, margin=0, gap=0, inner_side=1),
    ]))
    suite.add("05_adversarial", "shared_bottom_left_50k", format_file([
        [(0, 0, 99999999 - i) for i in range(50000)],
    ]))
    suite.add("05_adversarial", "shared_top_right_50k", format_file([
        [(i, i, 99999999 - i) for i in range(50000)],
    ]))
    suite.add("05_adversarial", "tight_grid_50k", format_file([
        make_grid(50000, start_x=-1000, start_y=-1000, side=1, step=1),
    ]))
    trap_cases = [
        pack_forest([0, 0, 0, 1, 1, 2], margin=1, gap=1),
        pack_forest([0, 0, 1, 1, 2, 2, 3, 3], margin=1, gap=1),
        pack_forest([0, 0, 1, 2, 2, 3, 3, 0, 7], margin=1, gap=1),
    ]
    suite.add("05_adversarial", "reverse_grundy_traps", format_file(trap_cases))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    small_forests = []
    for cnt in (1, 2, 3):
        small_forests.extend(enumerate_forests(cnt))
    small_forests.extend(enumerate_forests(4))
    batch_size = 10
    for bidx in range(0, len(small_forests), batch_size):
        chunk = small_forests[bidx:bidx + batch_size]
        packed = [pack_forest(par, margin=1, gap=1) for par in chunk]
        suite.add("07_exhaustive", f"f{bidx // batch_size:02d}", format_file(packed))

    max_chain_cases = [
        make_chain(50000, start_x=-100000000, start_y=-100000000, start_side=99999999, step_x=1, step_y=1, step_side=2)
        for _ in range(5)
    ]
    suite.add("08_max_input", "five_50k_chains", format_file(max_chain_cases))
    alt_chain_cases = [
        make_chain(50000, start_x=-99999999 + c * 2, start_y=-99999999 + c * 2, start_side=99999990, step_x=1, step_y=1, step_side=2)
        for c in range(5)
    ]
    suite.add("08_max_input", "five_50k_shifted", format_file(alt_chain_cases))

    pair_case = (
        make_chain(10000, start_x=-100000000, start_y=-100000000, start_side=50000, step_x=1, step_y=1, step_side=2)
        + make_chain(9999, start_x=10000000, start_y=10000000, start_side=50000, step_x=1, step_y=1, step_side=2)
    )
    max_out_text = format_file([pair_case] * 10)
    max_out_ans = oracle(max_out_text)
    assert len(max_out_ans.encode("utf-8")) == 100, f"got {len(max_out_ans)} bytes: {max_out_ans!r}"
    suite.add("09_max_output", "ten_fat_10000", max_out_text, expected=max_out_ans)

    fmt_blank = "\n\n2\n\n5\n0  0  10\n  15 15 1  \n1 1 3\n\n5 5 1\n14 14 3\n\n2\n1 1 1\n3 3 1\n\n"
    suite.add("10_format", "blank_and_spaces", fmt_blank, expected=oracle(fmt_blank), raw=True)
    fmt_crlf = SAMPLE_INPUT.replace("\n", "\r\n")
    suite.add("10_format", "crlf", fmt_crlf, expected=oracle(fmt_crlf), raw=True)
    fmt_tabs = "2\t\n5\t\n0\t0\t10\n15\t15\t1\n1\t1\t3\n5\t5\t1\n14\t14\t3\n2\n1\t1\t1\n3\t3\t1\n"
    suite.add("10_format", "tabs", fmt_tabs, expected=oracle(fmt_tabs), raw=True)

    suite.add("11_state", "repeated_alternating", format_file([
        make_chain(100, start_side=500),
        [(0, 0, 1)],
        make_star(100),
        [(0, 0, 1), (2, 2, 1)],
        make_chain(100, start_side=500),
        [(0, 0, 1)],
        make_star(100),
        [(0, 0, 1), (2, 2, 1)],
        make_grid(10, step=2),
        make_grid(11, step=2),
    ]))
    suite.add("11_state", "large_then_tiny", format_file([
        make_star(5000, margin=0, gap=0),
        [(0, 0, 1)],
        make_chain(5000, start_side=20000),
        [(0, 0, 5), (1, 1, 1)],
        make_grid(5000, step=1),
        [(100000000, 100000000, 99999999)],
    ]))

    suite.add("12_numeric", "extreme_sum_xy_plus_a", format_file([
        [(100000000, 100000000, 99999999), (100000001 - 1, 100000000, 50000000)],
        [(-100000000, -100000000, 99999999), (-100000000, -100000000, 1)],
        [(-100000000, 100000000, 99999999), (-1, 100000000, 99999999)],
    ]))
    suite.add("12_numeric", "xor_pow2_edges", format_file([
        make_chain(16384, start_x=-100000, start_y=-100000, start_side=99999999, step_x=1, step_y=1, step_side=2)
        + make_chain(16383, start_x=10000000, start_y=10000000, start_side=99999999, step_x=1, step_y=1, step_side=2),
        make_chain(32768, start_x=-100000, start_y=-100000, start_side=99999999, step_x=1, step_y=1, step_side=2),
    ]))
    suite.add("12_numeric", "zero_crossing_bounds", format_file([
        [(-1, -1, 2), (0, 0, 1), (-1, 0, 1), (0, -1, 1), (-1, -1, 1)],
        [(-100000000, -1, 99999999), (-100000000, 99999998, 1), (-100000000, -100000000, 99999999)],
    ]))

    long_mixed = []
    rng_long = random.Random(90001)
    for case_idx in range(5):
        if case_idx == 0:
            long_mixed.append(make_chain(50000, start_x=-100000000, start_y=-100000000, start_side=99999999, step_x=1, step_y=1, step_side=2))
        elif case_idx == 1:
            long_mixed.append(make_star(50000, outer_x=-1000000, outer_y=-1000000, margin=0, gap=0))
        elif case_idx == 2:
            long_mixed.append(make_grid(50000, start_x=-10000000, start_y=-10000000, side=1, step=2))
        elif case_idx == 3:
            par = [0] * 50001
            for node in range(2, 50001):
                par[node] = node // 2
            long_mixed.append(pack_forest(par, margin=0, gap=0, base_x=-1000000, base_y=-1000000))
        else:
            long_mixed.append(make_random_squares(rng_long, 50000, margin_choices=(0,), gap_choices=(0,), extreme_coords=True))
    suite.add("13_long_run", "five_50k_mixed", format_file(long_mixed))

    ten_25k = []
    for case_idx in range(10):
        bx = -50000000 + case_idx * 1000
        if case_idx % 2 == 0:
            ten_25k.append(make_chain(25000, start_x=bx, start_y=bx, start_side=99999999, step_x=1, step_y=1, step_side=2))
        else:
            par = [0] * 25001
            for node in range(2, 25001):
                par[node] = rng_long.randint(0, node - 1) if node < 50 else rng_long.randint(max(0, node - 20), node - 1)
            ten_25k.append(pack_forest(par, margin=0, gap=0, base_x=bx, base_y=bx))
    suite.add("13_long_run", "ten_25k_alt", format_file(ten_25k))

    extreme_cases = []
    for case_idx in range(5):
        part_a = make_chain(25000, start_x=-100000000, start_y=-100000000, start_side=99999999, step_x=1, step_y=1, step_side=2)
        part_b = make_chain(24999, start_x=10000000, start_y=10000000, start_side=99999999, step_x=1, step_y=1, step_side=2)
        part_c = [(99999999, -99999999, 1)]
        extreme_cases.append(part_a + part_b + part_c)
    suite.add("14_extreme", "five_50k_extreme_all", format_file(extreme_cases))

    env_no_nl = SAMPLE_INPUT.rstrip("\n")
    suite.add("15_envelope", "no_trailing_nl", env_no_nl, expected=oracle(env_no_nl), raw=True)
    env_lead_zero = "0000000000000000000000000000000002\n005\n00 00 010\n015 015 01\n01 01 03\n05 05 01\n014 014 03\n002\n0001 0001 0001\n0003 0003 0001\n"
    suite.add("15_envelope", "leading_zeros", env_lead_zero, expected=oracle(env_lead_zero), raw=True)
    env_crlf_no_nl = "2\r\n5\r\n0 0 10\r\n15 15 1\r\n1 1 3\r\n5 5 1\r\n14 14 3\r\n2\r\n1 1 1\r\n3 3 1"
    suite.add("15_envelope", "crlf_no_nl", env_crlf_no_nl, expected=oracle(env_crlf_no_nl), raw=True)
    env_spaces_only_sep = "   \n\t2   \n   5\n0 0 10   \n15 15 1\t\n1 1 3\n\t\n5 5 1\n14 14 3\n   \n2\n1 1 1\n3 3 1   "
    suite.add("15_envelope", "spaces_tabs_eof", env_spaces_only_sep, expected=oracle(env_spaces_only_sep), raw=True)

    suite.add("16_recursion", "five_chains_50k", format_file([
        make_chain(50000, start_x=-100000000 + c * 2, start_y=-100000000, start_side=99999999 - c * 4, step_x=1, step_y=1, step_side=2)
        for c in range(5)
    ]))

    mem_cases = []
    for c in range(5):
        outer = [(0, 0, 99999999)]
        inner = []
        for i in range(49999):
            inner.append((1 + i, 1 + i, 99999990 - 2 * i))
        mem_cases.append(outer + inner)
    suite.add("17_memory", "max_segtree_pool", format_file(mem_cases))

    suite.skip(
        "18_precision",
        "Statement uses only exact integer coordinates x, y, a and integer game values with no floating-point numbers or rounding.",
    )

    suite.add("19_collision", "all_same_x_y", format_file([
        [(0, 0, 60000 - i) for i in range(50000)],
    ]))
    suite.add("19_collision", "same_x_and_same_y_bands", format_file([
        [(0, i * 2, 1) for i in range(25000)] + [(i * 2 + 10, 0, 1) for i in range(25000)],
    ]))

    trap1 = [
        (0, 0, 10),
        (1, 1, 8),
        (2, 2, 6),
        (3, 3, 1),
        (5, 5, 1),
        (20, 20, 5),
        (21, 21, 1),
    ]
    trap2 = pack_forest([0, 0, 1, 1, 0, 4, 5, 5], margin=1, gap=1)
    trap3 = pack_forest([0, 0, 1, 2, 3, 1, 5, 6, 7], margin=1, gap=1)
    suite.add("20_heuristic_trap", "increase_parent_grundy", format_file([trap1, trap2, trap3]))
    suite.add("20_heuristic_trap", "non_root_non_leaf", format_file([
        pack_forest([0, 0, 1, 2, 3, 0, 5, 6], margin=1, gap=1),
        pack_forest([0, 0, 1, 2, 0, 4, 5, 5], margin=1, gap=1),
    ]))
    suite.add("20_heuristic_trap", "need_zero_stops_desc", format_file([
        pack_forest([0, 0, 1, 2, 3, 4], margin=1, gap=1),
        pack_forest([0, 0, 1, 1, 2, 3, 0, 6], margin=1, gap=1),
    ]))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, total_in={report['total_input_bytes']}B, total_out={report['total_output_bytes']}B")


if __name__ == "__main__":
    main()
