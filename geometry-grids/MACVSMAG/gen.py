from collections import deque
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

YES_ANSWER = "YAY MACHAU"
NO_ANSWER = "MAGGU FOREVER"
MAX_N = 1000000000
MAX_M = 100000
MAX_INPUT_BYTES = 2200062
MAX_OUTPUT_BYTES = len(NO_ANSWER) + 1
COORD_SHIFT = 30
COORD_MASK = (1 << COORD_SHIFT) - 1
NEIGHBORS_8 = (
    (-1, -1), (-1, 0), (-1, 1),
    (0, -1),           (0, 1),
    (1, -1),  (1, 0),  (1, 1),
)
NEIGHBORS_4 = ((-1, 0), (1, 0), (0, -1), (0, 1))


def parse_case(text):
    tokens = [int(tok) for tok in text.split()]
    grid_n, book_m, ax, ay, bx, by = tokens[:6]
    books = [(tokens[6 + 2 * i], tokens[7 + 2 * i]) for i in range(book_m)]
    return grid_n, book_m, ax, ay, bx, by, books


def direct_grid_bfs(ax, ay, bx, by, books):
    min_x, max_x = min(ax, bx), max(ax, bx)
    min_y, max_y = min(ay, by), max(ay, by)
    blocked = set(books)
    if (ax, ay) in blocked or (bx, by) in blocked:
        return False
    queue = deque([(ax, ay)])
    visited = {(ax, ay)}
    while queue:
        cx, cy = queue.popleft()
        if cx == bx and cy == by:
            return True
        for dx, dy in NEIGHBORS_4:
            nx, ny = cx + dx, cy + dy
            if min_x <= nx <= max_x and min_y <= ny <= max_y:
                nxt = (nx, ny)
                if nxt not in visited and nxt not in blocked:
                    visited.add(nxt)
                    queue.append(nxt)
    return False


def dual_hash_bfs(ax, ay, bx, by, books):
    min_x, max_x = (ax, bx) if ax <= bx else (bx, ax)
    min_y, max_y = (ay, by) if ay <= by else (by, ay)
    flip_x = ax > bx
    flip_y = ay > by
    height = max_x - min_x
    width = max_y - min_y
    blocked = set()
    for bx_i, by_i in books:
        if min_x <= bx_i <= max_x and min_y <= by_i <= max_y:
            nx = max_x - bx_i if flip_x else bx_i - min_x
            ny = max_y - by_i if flip_y else by_i - min_y
            if (nx == 0 and ny == 0) or (nx == height and ny == width):
                return False
            if height == 0 or width == 0:
                return False
            blocked.add((nx << COORD_SHIFT) | ny)
    if not blocked:
        return True
    visited = set()
    queue = deque()
    for key in blocked:
        nx = key >> COORD_SHIFT
        ny = key & COORD_MASK
        if nx == 0 or ny == width:
            visited.add(key)
            queue.append(key)
    while queue:
        key = queue.popleft()
        cx = key >> COORD_SHIFT
        cy = key & COORD_MASK
        if cy == 0 or cx == height:
            return False
        for dx, dy in NEIGHBORS_8:
            nx = cx + dx
            ny = cy + dy
            if 0 <= nx <= height and 0 <= ny <= width:
                nkey = (nx << COORD_SHIFT) | ny
                if nkey in blocked and nkey not in visited:
                    visited.add(nkey)
                    queue.append(nkey)
    return True


def oracle(text):
    grid_n, book_m, ax, ay, bx, by, books = parse_case(text)
    min_x, max_x = min(ax, bx), max(ax, bx)
    min_y, max_y = min(ay, by), max(ay, by)
    area = (max_x - min_x + 1) * (max_y - min_y + 1)
    if area <= 4000:
        reachable = direct_grid_bfs(ax, ay, bx, by, books)
        dual = dual_hash_bfs(ax, ay, bx, by, books)
        assert reachable == dual, f"oracle mismatch on {(ax, ay, bx, by, books[:10])}"
    else:
        reachable = dual_hash_bfs(ax, ay, bx, by, books)
    return YES_ANSWER if reachable else NO_ANSWER


def fmt(grid_n, ax, ay, bx, by, books):
    lines = [f"{grid_n} {len(books)} {ax} {ay} {bx} {by}"]
    lines.extend(f"{x} {y}" for x, y in books)
    return "\n".join(lines) + "\n"


def self_check():
    sample = "1000 2 10 1000 1000 10\n1 1\n100 100\n"
    assert oracle(sample) == YES_ANSWER
    assert oracle("5 1 1 1 5 5\n1 1\n") == NO_ANSWER
    assert oracle("5 1 1 1 5 5\n5 5\n") == NO_ANSWER
    assert oracle("3 3 1 1 3 3\n1 3\n2 2\n3 1\n") == NO_ANSWER
    for mask in range(1, 1 << 9):
        books = []
        for idx in range(9):
            if (mask >> idx) & 1:
                books.append((idx // 3 + 1, idx % 3 + 1))
        assert direct_grid_bfs(1, 1, 3, 3, books) == dual_hash_bfs(1, 1, 3, 3, books)
        assert direct_grid_bfs(3, 1, 1, 3, books) == dual_hash_bfs(3, 1, 1, 3, books)


def make_random_case(rng, per_seed):
    mode = rng.randrange(5)
    if mode == 0:
        grid_n = rng.randint(2, 12)
        ax, ay = rng.randint(1, grid_n), rng.randint(1, grid_n)
        bx, by = rng.randint(1, grid_n), rng.randint(1, grid_n)
        book_m = rng.randint(1, min(per_seed, grid_n * grid_n))
        books = [(rng.randint(1, grid_n), rng.randint(1, grid_n)) for _ in range(book_m)]
    elif mode == 1:
        grid_n = rng.randint(15, 60)
        ax, ay = rng.randint(1, grid_n), rng.randint(1, grid_n)
        bx, by = rng.randint(1, grid_n), rng.randint(1, grid_n)
        min_x, max_x = min(ax, bx), max(ax, bx)
        min_y, max_y = min(ay, by), max(ay, by)
        books = []
        if rng.random() < 0.5 and max_x > min_x and max_y > min_y:
            row = rng.randint(min_x, max_x)
            for col in range(min_y, max_y + 1):
                if rng.random() < 0.9:
                    books.append((row, col))
        while len(books) < per_seed:
            books.append((rng.randint(1, grid_n), rng.randint(1, grid_n)))
        rng.shuffle(books)
        books = books[:per_seed]
    elif mode == 2:
        grid_n = MAX_N
        span = rng.randint(5, 25)
        ox = rng.randint(1, grid_n - span)
        oy = rng.randint(1, grid_n - span)
        corners = [
            (ox, oy, ox + span, oy + span),
            (ox + span, oy + span, ox, oy),
            (ox, oy + span, ox + span, oy),
            (ox + span, oy, ox, oy + span),
        ]
        ax, ay, bx, by = rng.choice(corners)
        books = [(ox + rng.randint(0, span), oy + rng.randint(0, span)) for _ in range(per_seed)]
    elif mode == 3:
        grid_n = rng.randint(5, 50)
        ax = rng.randint(1, grid_n)
        ay = rng.randint(1, grid_n)
        if rng.random() < 0.5:
            bx = ax
            by = rng.randint(1, grid_n)
        else:
            bx = rng.randint(1, grid_n)
            by = ay
        books = [(rng.randint(1, grid_n), rng.randint(1, grid_n)) for _ in range(per_seed)]
    else:
        grid_n = MAX_N
        ax, ay = rng.randint(1, grid_n), rng.randint(1, grid_n)
        bx, by = rng.randint(1, grid_n), rng.randint(1, grid_n)
        books = [(rng.randint(1, grid_n), rng.randint(1, grid_n)) for _ in range(per_seed)]
    if not books:
        books.append((1, 1))
    return fmt(grid_n, ax, ay, bx, by, books)


def build_suite():
    self_check()
    suite = Suite(
        "MACVSMAG",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("1000 2 10 1000 1000 10\n1 1\n100 100\n")

    suite.add("02_tiny", "n1_blocked", fmt(1, 1, 1, 1, 1, [(1, 1)]))
    suite.add("02_tiny", "n2_same_outside", fmt(2, 1, 1, 1, 1, [(2, 2)]))
    suite.add("02_tiny", "n2_row_outside", fmt(2, 1, 1, 1, 2, [(2, 1)]))
    suite.add("02_tiny", "n2_row_block_a", fmt(2, 1, 1, 1, 2, [(1, 1)]))
    suite.add("02_tiny", "n2_row_block_b", fmt(2, 1, 1, 1, 2, [(1, 2)]))
    suite.add("02_tiny", "n2_diag_block", fmt(3, 1, 1, 2, 2, [(1, 2), (2, 1)]))
    suite.add("02_tiny", "n2_diag_open", fmt(3, 1, 1, 2, 2, [(1, 2), (3, 3)]))

    suite.add("03_boundary", "orient_tl_br", fmt(MAX_N, 1, 1, MAX_N, MAX_N, [(1, 2), (MAX_N, MAX_N - 1)]))
    suite.add("03_boundary", "orient_br_tl", fmt(MAX_N, MAX_N, MAX_N, 1, 1, [(MAX_N, 1), (1, MAX_N)]))
    suite.add("03_boundary", "orient_tr_bl", fmt(MAX_N, 1, MAX_N, MAX_N, 1, [(1, 1), (MAX_N, MAX_N)]))
    suite.add("03_boundary", "orient_bl_tr", fmt(MAX_N, MAX_N, 1, 1, MAX_N, [(MAX_N, MAX_N), (1, 1)]))
    suite.add("03_boundary", "row_strip_blocked", fmt(MAX_N, 500, 10, 500, 1000, [(500, 500)]))
    suite.add("03_boundary", "row_strip_clear", fmt(MAX_N, 500, 10, 500, 1000, [(499, 500), (501, 500)]))
    suite.add("03_boundary", "col_strip_blocked", fmt(MAX_N, 10, 500, 1000, 500, [(500, 500)]))
    suite.add("03_boundary", "col_strip_clear", fmt(MAX_N, 10, 500, 1000, 500, [(500, 499), (500, 501)]))
    suite.add("03_boundary", "outside_all_four", fmt(100, 20, 30, 80, 70, [(19, 50), (81, 50), (50, 29), (50, 71)]))
    suite.add("03_boundary", "dup_at_start", fmt(10, 2, 2, 9, 9, [(2, 2), (2, 2), (5, 5)]))
    suite.add("03_boundary", "dup_at_end", fmt(10, 2, 2, 9, 9, [(5, 5), (9, 9), (9, 9)]))
    suite.add("03_boundary", "diag_wall_gap", fmt(100, 1, 1, 100, 100, [(i, 101 - i) for i in range(1, 101) if i != 50]))
    suite.add("03_boundary", "diag_wall_full", fmt(100, 1, 1, 100, 100, [(i, 101 - i) for i in range(1, 101)]))

    asc_diag = [(i, 201 - i) for i in range(1, 201)]
    suite.add("04_structured", "sorted_asc_block", fmt(200, 1, 1, 200, 200, asc_diag))
    suite.add("04_structured", "sorted_desc_block", fmt(200, 1, 1, 200, 200, list(reversed(asc_diag))))
    suite.add("04_structured", "all_equal_open", fmt(100, 1, 1, 100, 100, [(50, 50)] * 500))
    suite.add("04_structured", "all_equal_block", fmt(100, 1, 1, 100, 100, [(1, 1)] * 500))
    checker = [(x, y) for x in range(1, 21) for y in range(1, 21) if (x + y) % 2 == 1]
    suite.add("04_structured", "checkerboard_block", fmt(20, 1, 1, 20, 20, checker))
    suite.add("04_structured", "horiz_wall_gap", fmt(100, 1, 1, 100, 100, [(50, y) for y in range(1, 101) if y != 73]))
    suite.add("04_structured", "horiz_wall_full", fmt(100, 1, 1, 100, 100, [(50, y) for y in range(1, 101)]))
    suite.add("04_structured", "vert_wall_gap", fmt(100, 1, 1, 100, 100, [(x, 50) for x in range(1, 101) if x != 27]))
    suite.add("04_structured", "same_s1_side_open", fmt(100, 1, 1, 100, 100, [(1, y) for y in range(2, 101)] + [(x, 100) for x in range(1, 100)]))
    suite.add("04_structured", "same_s2_side_open", fmt(100, 1, 1, 100, 100, [(x, 1) for x in range(2, 101)] + [(100, y) for y in range(1, 100)]))

    snake_len = MAX_M
    diag_open = [(i, snake_len + 1 - i) for i in range(1, snake_len)]
    suite.add("05_adversarial", "diag_1e5_gap", fmt(snake_len, 1, 1, snake_len, snake_len, diag_open))
    diag_full = [(i, snake_len + 1 - i) for i in range(1, snake_len + 1)]
    suite.add("05_adversarial", "diag_1e5_full_rev", fmt(snake_len, 1, 1, snake_len, snake_len, list(reversed(diag_full))))
    dense_two_rows = [(500, y) for y in range(2, 50002)] + [(501, y) for y in range(2, 50002)]
    suite.add("05_adversarial", "two_dense_rows_1e5", fmt(MAX_N, 1, 1, MAX_N, MAX_N, dense_two_rows))
    zigzag = []
    for k in range(25000):
        bx = 2 + 2 * k
        by = 2 + 2 * k
        zigzag.extend([(bx, by), (bx, by + 1), (bx + 1, by + 1), (bx + 1, by + 2)])
    suite.add("05_adversarial", "zigzag_1e5", fmt(MAX_N, 1, 1, 60000, 60000, list(reversed(zigzag))))
    rng_adv = random.Random(999111)
    comb_wall = [(2, y) for y in range(1, 50001)] + [(3, y) for y in range(50001, 100001)]
    rng_adv.shuffle(comb_wall)
    suite.add("05_adversarial", "shuffled_near_join", fmt(100001, 1, 1, 100001, 100001, comb_wall))

    suite.random_cases(make_random_case, seeds=32, per_seed=200)

    for mask in range(1, 1 << 4):
        books = []
        for idx in range(4):
            if (mask >> idx) & 1:
                books.append((idx // 2 + 1, idx % 2 + 1))
        suite.add("07_exhaustive", f"m{mask:02d}", fmt(2, 1, 1, 2, 2, books))

    rng_max = random.Random(1234567)
    max_open_books = [(rng_max.randint(200000000, 999999999), rng_max.randint(200000000, 999999999)) for _ in range(MAX_M)]
    suite.add("08_max_input", "max_1e5_open", fmt(MAX_N, 100000000, 100000000, MAX_N, MAX_N, max_open_books))
    max_block_books = list(max_open_books[:-1]) + [(100000000, 100000000)]
    suite.add("08_max_input", "max_1e5_block", fmt(MAX_N, 100000000, 100000000, MAX_N, MAX_N, max_block_books))

    wall_out = [(i, MAX_M + 1 - i) for i in range(1, MAX_M + 1)]
    suite.add("09_max_output", "maggu_forever", fmt(MAX_N, 1, 1, MAX_M, MAX_M, wall_out))

    suite.add("10_format", "blank_lines", "1000 2 10 1000 1000 10\n\n  1   1  \n\n\n100\t100\n\n", expected=YES_ANSWER + "\n", raw=True)
    suite.add("10_format", "crlf_lines", "5 3 1 1 5 5\r\n1 5\r\n2 4\r\n3 3\r\n", expected=YES_ANSWER + "\n", raw=True)
    suite.add("10_format", "extra_spaces", "   5   2   1   1   5   5   \n   1   2   \n   2   1   \n", expected=NO_ANSWER + "\n", raw=True)

    suite.add("11_state", "repeat_a_open", fmt(50, 1, 1, 50, 50, [(25, 25)]))
    suite.add("11_state", "repeat_b_block", fmt(50, 1, 1, 50, 50, [(i, 51 - i) for i in range(1, 51)]))
    suite.add("11_state", "repeat_c_flip_open", fmt(50, 50, 50, 1, 1, [(25, 25)]))

    suite.add("12_numeric", "max_coord_bits_open", fmt(MAX_N, 1, 1, MAX_N, MAX_N, [(1, MAX_N), (MAX_N, 1), (MAX_N - 1, MAX_N - 1), (500000000, 500000000)]))
    suite.add("12_numeric", "col_zero_wrap_guard", fmt(MAX_N, 1, 1, MAX_N, MAX_N, [(1, MAX_N), (2, 1), (3, MAX_N - 1)]))
    suite.add("12_numeric", "row_boundary_diag", fmt(MAX_N, 1, 1, MAX_N, MAX_N, [(500000000, 1), (500000001, 2), (500000000, MAX_N)]))
    suite.add("12_numeric", "max_minus_one_flip", fmt(MAX_N, MAX_N, MAX_N - 1, 2, 1, [(MAX_N, 1), (2, MAX_N - 1), (3, MAX_N - 2)]))

    rng_long = random.Random(20261222)
    long_rand = [(rng_long.randint(1, MAX_N), rng_long.randint(1, MAX_N)) for _ in range(MAX_M)]
    suite.add("13_long_run", "rand_1e5_full_box", fmt(MAX_N, 1, 1, MAX_N, MAX_N, long_rand))
    comb_no_touch = [(1000 + 2 * (k // 2000), 1000 + (k % 2000)) for k in range(MAX_M)]
    rng_long.shuffle(comb_no_touch)
    suite.add("13_long_run", "interior_rows_1e5", fmt(MAX_N, 1, 1, MAX_N, MAX_N, comb_no_touch))

    rng_ext = random.Random(777888)
    ext_books = [(i, 1000000001 - i) for i in range(1, 50001)]
    ext_books.extend([(rng_ext.randint(100000000, MAX_N), rng_ext.randint(100000000, MAX_N)) for _ in range(49999)])
    ext_books.append((1000000000, 1))
    rng_ext.shuffle(ext_books)
    suite.add("14_extreme", "flipped_max_all", fmt(MAX_N, MAX_N, 1, 1, MAX_N, ext_books))

    suite.add("15_envelope", "no_trailing_nl", "10 2 1 1 10 10\n1 2\n2 1", expected=NO_ANSWER + "\n", raw=True)
    suite.add("15_envelope", "leading_zeros", "0001000 0002 0010 01000 01000 0010\n0001 0001\n0100 0100\n", expected=YES_ANSWER + "\n", raw=True)
    suite.add("15_envelope", "tabs_crlf_trailing", "\t5\t3\t1\t1\t5\t5\t\r\n\t1\t5\r\n\t2\t4\r\n\t3\t3  \r\n", expected=YES_ANSWER + "\n", raw=True)
    suite.add("15_envelope", "huge_leading_zero_tok", ("0" * 50) + "100 1 1 1 100 100\n" + ("0" * 40) + "50 " + ("0" * 40) + "50\n", expected=YES_ANSWER + "\n", raw=True)

    suite.skip(
        "16_recursion",
        "MACVSMAG uses iterative radix sort, linear sweep, and iterative union-find with no recursion.",
    )

    mem_books = [(1 + (i % 1000), 1 + (i // 1000) * 2) for i in range(MAX_M)]
    suite.add("17_memory", "full_1e5_tables", fmt(MAX_N, 1, 1, MAX_N, MAX_N, mem_books))

    suite.skip(
        "18_precision",
        "MACVSMAG uses only exact integer grid coordinates up to 10^9 with zero floating-point arithmetic.",
    )

    pow2_books = [(1 << (i % 29), 1 << ((i // 29) % 29)) for i in range(29 * 29)]
    suite.add("19_collision", "pow2_grid", fmt(MAX_N, 1, 1, MAX_N, MAX_N, pow2_books))
    mod_books = [(1 + 65536 * (i % 300), 1 + 65536 * (i // 300)) for i in range(60000)]
    suite.add("19_collision", "stride_65536", fmt(MAX_N, 1, 1, MAX_N, MAX_N, mod_books))

    suite.add("20_heuristic_trap", "dense_same_s1_open", fmt(10, 1, 1, 10, 10, [(1, y) for y in range(2, 11)] + [(x, 10) for x in range(1, 10)] + [(2, 9), (3, 8)]))
    suite.add("20_heuristic_trap", "diag_only_not_4conn", fmt(6, 1, 1, 6, 6, [(1, 6), (2, 5), (3, 4), (4, 3), (5, 2), (6, 1)]))
    suite.add("20_heuristic_trap", "no_detour_outside_rect", fmt(10, 3, 3, 7, 7, [(3, 7), (4, 6), (5, 5), (6, 4), (7, 3)]))
    suite.add("20_heuristic_trap", "book_on_start_only", fmt(10, 3, 3, 7, 7, [(3, 3)]))

    report = suite.write()
    print(f"generated {report['case_count']} cases, {report['random_seed_count']} seeds")


if __name__ == "__main__":
    build_suite()
