import collections
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

VOWELS = "aeiouy"
CONSONANTS = "bcdfghjklmnpqrstvwxz"


def parse_input(text):
    tokens = text.split()
    rows = int(tokens[0])
    cols = int(tokens[1])
    letter_tokens = tokens[2:2 + rows]
    domino_tokens = tokens[2 + rows:2 + 2 * rows]
    letter_stream = "".join(letter_tokens)
    domino_stream = "".join(domino_tokens)
    letters = [letter_stream[r * cols:(r + 1) * cols] for r in range(rows)]
    dominoes = [domino_stream[r * cols:(r + 1) * cols] for r in range(rows)]
    return rows, cols, letters, dominoes


def extract_domino_pairs(rows, cols, dominoes):
    pairs = []
    for r in range(rows):
        c = 0
        while c < cols:
            if dominoes[r][c] == "-":
                pairs.append(((r, c), (r, c + 1)))
                c += 2
            else:
                c += 1
    for c in range(cols):
        r = 0
        while r < rows:
            if dominoes[r][c] == "|":
                pairs.append(((r, c), (r + 1, c)))
                r += 2
            else:
                r += 1
    pairs.sort()
    return pairs


def brute_bfs_oracle(text):
    rows, cols, letters, dominoes = parse_input(text)
    vowel_cells = [
        (r, c)
        for r in range(rows)
        for c in range(cols)
        if letters[r][c] in VOWELS
    ]
    if not vowel_cells:
        return "0\n"
    index_of = {pos: idx for idx, pos in enumerate(vowel_cells)}
    full_mask = (1 << len(vowel_cells)) - 1
    start_mask = 1 << index_of[(0, 0)] if (0, 0) in index_of else 0
    if start_mask == full_mask:
        return "0\n"
    start_state = (tuple(extract_domino_pairs(rows, cols, dominoes)), (0, 0), start_mask)
    queue = collections.deque([(start_state, 0)])
    seen = {start_state}
    while queue:
        (state, empty, mask), dist = queue.popleft()
        er, ec = empty
        for idx, (first, second) in enumerate(state):
            r1, c1 = first
            r2, c2 = second
            if r1 == r2:
                if er == r1 and ec == c1 - 1:
                    next_pair = ((r1, c1 - 1), (r1, c1))
                    next_empty = (r2, c2)
                elif er == r2 and ec == c2 + 1:
                    next_pair = ((r2, c2), (r2, c2 + 1))
                    next_empty = (r1, c1)
                else:
                    continue
            else:
                if ec == c1 and er == r1 - 1:
                    next_pair = ((r1 - 1, c1), (r1, c1))
                    next_empty = (r2, c2)
                elif ec == c2 and er == r2 + 1:
                    next_pair = ((r2, c2), (r2 + 1, c2))
                    next_empty = (r1, c1)
                else:
                    continue
            next_mask = mask
            if next_empty in index_of:
                next_mask |= 1 << index_of[next_empty]
            if next_mask == full_mask:
                return f"{dist + 1}\n"
            next_state = list(state)
            next_state[idx] = next_pair
            key = (tuple(next_state), next_empty, next_mask)
            if key not in seen:
                seen.add(key)
                queue.append((key, dist + 1))
    return "NIE\n"


def peel_oracle(text):
    rows, cols, letters, dominoes = parse_input(text)
    targets = set()
    for r in range(rows):
        for c in range(cols):
            if letters[r][c] in VOWELS:
                if r % 2 != 0 or c % 2 != 0:
                    return "NIE\n"
                targets.add((r, c))
    if not targets or targets == {(0, 0)}:
        return "0\n"

    owner = {}
    for first, second in extract_domino_pairs(rows, cols, dominoes):
        owner[first] = second
        owner[second] = first

    adj = collections.defaultdict(list)
    for r in range(0, rows, 2):
        for c in range(0, cols, 2):
            for dr, dc in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                mr, mc = r + dr, c + dc
                ur, uc = r + 2 * dr, c + 2 * dc
                if 0 <= ur < rows and 0 <= uc < cols and (mr, mc) in owner:
                    if owner[(mr, mc)] == (ur, uc):
                        adj[(r, c)].append((ur, uc))

    dist = {(0, 0): 0}
    parent = {}
    children_count = collections.defaultdict(int)
    queue = collections.deque([(0, 0)])
    while queue:
        cur = queue.popleft()
        for nxt in adj[cur]:
            if nxt not in dist:
                dist[nxt] = dist[cur] + 1
                parent[nxt] = cur
                children_count[cur] += 1
                queue.append(nxt)

    for t in targets:
        if t not in dist:
            return "NIE\n"

    alive = set(dist.keys())
    leaves = collections.deque(
        node for node in alive
        if node != (0, 0) and node not in targets and children_count[node] == 0
    )
    while leaves:
        node = leaves.popleft()
        alive.remove(node)
        par = parent[node]
        children_count[par] -= 1
        if par != (0, 0) and par not in targets and children_count[par] == 0:
            leaves.append(par)

    edge_count = len(alive) - 1
    max_depth = max(dist[t] for t in targets)
    return f"{2 * edge_count - max_depth}\n"


def oracle(text):
    rows, cols, _, _ = parse_input(text)
    if rows * cols <= 15:
        fast = peel_oracle(text)
        slow = brute_bfs_oracle(text)
        assert fast == slow, f"oracle mismatch on {rows}x{cols}: {fast!r} vs {slow!r}"
        return slow
    return peel_oracle(text)


def format_case(rows, cols, letters, dominoes, sep=" ", line_end="\n", trailing=True):
    lines = [f"{rows}{sep}{cols}"]
    lines.extend("".join(row) for row in letters)
    lines.extend("".join(row) for row in dominoes)
    body = line_end.join(lines)
    return body + line_end if trailing else body


def blank_letters(rows, cols, ch="z"):
    return [[ch for _ in range(cols)] for _ in range(rows)]


def set_vowels(letters, positions, rng=None):
    for idx, (r, c) in enumerate(positions):
        if rng is None:
            letters[r][c] = VOWELS[idx % len(VOWELS)]
        else:
            letters[r][c] = rng.choice(VOWELS)
    return letters


def tiling_horizontal_comb(rows, cols):
    grid = [["|"] * cols for _ in range(rows)]
    grid[0][0] = "."
    for c in range(1, cols):
        grid[0][c] = "-"
    return grid


def tiling_vertical_comb(rows, cols):
    grid = [["-"] * cols for _ in range(rows)]
    grid[0][0] = "."
    for r in range(1, rows):
        grid[r][0] = "|"
    return grid


def tiling_snake(rows, cols):
    grid = [["-"] * cols for _ in range(rows)]
    grid[0][0] = "."
    for r in range(1, rows, 2):
        turn = cols - 1 if ((r // 2) % 2 == 0) else 0
        grid[r][turn] = "|"
        grid[r + 1][turn] = "|"
    return grid


def validate_tiling(rows, cols, grid):
    assert rows % 2 == 1 and cols % 2 == 1
    assert grid[0][0] == "."
    seen = [[False] * cols for _ in range(rows)]
    seen[0][0] = True
    for r in range(rows):
        c = 0
        while c < cols:
            if grid[r][c] == "-":
                assert c + 1 < cols and grid[r][c + 1] == "-"
                assert not seen[r][c] and not seen[r][c + 1]
                seen[r][c] = seen[r][c + 1] = True
                c += 2
            else:
                c += 1
    for c in range(cols):
        r = 0
        while r < rows:
            if grid[r][c] == "|":
                assert r + 1 < rows and grid[r + 1][c] == "|"
                assert not seen[r][c] and not seen[r + 1][c]
                seen[r][c] = seen[r + 1][c] = True
                r += 2
            else:
                r += 1
    assert all(seen[r][c] for r in range(rows) for c in range(cols))


def tiling_centered_comb(rows, cols):
    grid = [["-"] * cols for _ in range(rows)]
    mid_c = (cols // 2) // 2 * 2
    grid[0][0] = "."
    for r in range(1, rows):
        grid[r][mid_c] = "|"
    return grid


def tiling_flip_mcmc(rows, cols, base_grid, steps, rng):
    grid = [row[:] for row in base_grid]
    if rows < 2 or cols < 2:
        return grid
    for _ in range(steps):
        r = rng.randrange(rows - 1)
        c = rng.randrange(cols - 1)
        a, b = grid[r][c], grid[r][c + 1]
        d, e = grid[r + 1][c], grid[r + 1][c + 1]
        if a == "-" and b == "-" and d == "-" and e == "-":
            ok = True
            for rr in (r, r + 1):
                left = c
                while left > 0 and grid[rr][left - 1] == "-":
                    left -= 1
                if (c - left) % 2 != 0:
                    ok = False
                    break
            if ok:
                grid[r][c] = grid[r][c + 1] = "|"
                grid[r + 1][c] = grid[r + 1][c + 1] = "|"
        elif a == "|" and b == "|" and d == "|" and e == "|":
            ok = True
            for cc in (c, c + 1):
                top = r
                while top > 0 and grid[top - 1][cc] == "|":
                    top -= 1
                if (r - top) % 2 != 0:
                    ok = False
                    break
            if ok:
                grid[r][c] = grid[r][c + 1] = "-"
                grid[r + 1][c] = grid[r + 1][c + 1] = "-"
    return grid


def tiling_vertical_snake(rows, cols):
    transposed = tiling_snake(cols, rows)
    grid = []
    for r in range(rows):
        row = []
        for c in range(cols):
            ch = transposed[c][r]
            if ch == "-":
                row.append("|")
            elif ch == "|":
                row.append("-")
            else:
                row.append(".")
        grid.append(row)
    return grid


def run_oracle_asserts():
    sample = "3 3\nytr\nhgf\ndsa\n.--\n|||\n|||\n"
    assert peel_oracle(sample) == "2\n"
    assert brute_bfs_oracle(sample) == "2\n"

    alt_3x3 = "3 3\naaa\nbbb\nccc\n.||\n|||\n|--\n"
    assert peel_oracle(alt_3x3) == "NIE\n"
    assert brute_bfs_oracle(alt_3x3) == "NIE\n"

    alt_3x3_ok = "3 3\nzba\nbbb\nazb\n.||\n|||\n|--\n"
    assert peel_oracle(alt_3x3_ok) == "3\n"
    assert brute_bfs_oracle(alt_3x3_ok) == "3\n"

    line_1x5 = "1 5\nzbzbe\n.----\n"
    assert peel_oracle(line_1x5) == "2\n"
    assert brute_bfs_oracle(line_1x5) == "2\n"


def build_suite():
    run_oracle_asserts()
    suite = Suite(
        code="STC06",
        oracle=oracle,
        root=ROOT,
        level=2,
        max_input_bytes=9666,
        max_output_bytes=5,
    )

    suite.sample("3 3\nytr\nhgf\ndsa\n.--\n|||\n|||\n")

    suite.add("02_tiny", "1x1_vowel", format_case(1, 1, [["a"]], [["."]]))
    suite.add("02_tiny", "1x1_consonant", format_case(1, 1, [["z"]], [["."]]))
    suite.add("02_tiny", "1x3_reach", format_case(1, 3, [["zbe"]], [[".--"]]))
    suite.add("02_tiny", "1x3_odd_nie", format_case(1, 3, [["zaz"]], [[".--"]]))
    suite.add("02_tiny", "3x1_reach", format_case(3, 1, [["z"], ["b"], ["y"]], [["."], ["|"], ["|"]]))
    suite.add("02_tiny", "3x1_odd_nie", format_case(3, 1, [["z"], ["i"], ["z"]], [["."], ["|"], ["|"]]))
    suite.add("02_tiny", "3x3_no_vowels", format_case(3, 3, blank_letters(3, 3, "m"), tiling_horizontal_comb(3, 3)))
    suite.add("02_tiny", "3x3_only_origin", format_case(3, 3, set_vowels(blank_letters(3, 3), [(0, 0)]), tiling_horizontal_comb(3, 3)))
    suite.add("02_tiny", "3x3_all_vowels_nie", format_case(3, 3, blank_letters(3, 3, "u"), tiling_horizontal_comb(3, 3)))

    suite.add("03_boundary", "1x69_all_even_vowels", format_case(
        1, 69, set_vowels(blank_letters(1, 69), [(0, c) for c in range(0, 69, 2)]), tiling_horizontal_comb(1, 69)))
    suite.add("03_boundary", "69x1_last_vowel", format_case(
        69, 1, set_vowels(blank_letters(69, 1), [(68, 0)]), tiling_vertical_comb(69, 1)))
    suite.add("03_boundary", "69x69_corner_only", format_case(
        69, 69, set_vowels(blank_letters(69, 69), [(68, 68)]), tiling_horizontal_comb(69, 69)))
    suite.add("03_boundary", "69x69_odd_col_nie", format_case(
        69, 69, set_vowels(blank_letters(69, 69), [(68, 67)]), tiling_horizontal_comb(69, 69)))
    suite.add("03_boundary", "69x69_odd_row_nie", format_case(
        69, 69, set_vowels(blank_letters(69, 69), [(67, 68)]), tiling_vertical_comb(69, 69)))
    suite.add("03_boundary", "69x69_odd_both_nie", format_case(
        69, 69, set_vowels(blank_letters(69, 69), [(67, 67)]), tiling_snake(69, 69)))
    suite.add("03_boundary", "3x13_every_vowel_letter", format_case(
        3, 13, [list("abedifojukybz"), list("bcdfghjklmnpq"), list("rstvwxzbcdfgh")], tiling_horizontal_comb(3, 13)))
    suite.add("03_boundary", "67x69_all_even", format_case(
        67, 69, set_vowels(blank_letters(67, 69), [(r, c) for r in range(0, 67, 2) for c in range(0, 69, 2)]),
        tiling_vertical_comb(67, 69)))

    suite.add("04_structured", "hcomb_15x15_leaves", format_case(
        15, 15, set_vowels(blank_letters(15, 15), [(14, c) for c in range(0, 15, 2)]), tiling_horizontal_comb(15, 15)))
    suite.add("04_structured", "vcomb_15x15_leaves", format_case(
        15, 15, set_vowels(blank_letters(15, 15), [(r, 14) for r in range(0, 15, 2)]), tiling_vertical_comb(15, 15)))
    suite.add("04_structured", "snake_15x15_even_all", format_case(
        15, 15, set_vowels(blank_letters(15, 15), [(r, c) for r in range(0, 15, 2) for c in range(0, 15, 2)]),
        tiling_snake(15, 15)))
    suite.add("04_structured", "vsnake_15x15_corners", format_case(
        15, 15, set_vowels(blank_letters(15, 15), [(0, 0), (0, 14), (14, 0), (14, 14)]), tiling_vertical_snake(15, 15)))
    suite.add("04_structured", "centered_15x15_diag", format_case(
        15, 15, set_vowels(blank_letters(15, 15), [(k, k) for k in range(0, 15, 2)]), tiling_centered_comb(15, 15)))

    suite.add("05_adversarial", "snake_69x69_end_only", format_case(
        69, 69, set_vowels(blank_letters(69, 69), [(68, 68)]), tiling_snake(69, 69)))
    suite.add("05_adversarial", "vsnake_69x69_end_only", format_case(
        69, 69, set_vowels(blank_letters(69, 69), [(68, 68)]), tiling_vertical_snake(69, 69)))
    suite.add("05_adversarial", "hcomb_69x69_all_leaves", format_case(
        69, 69, set_vowels(blank_letters(69, 69), [(68, c) for c in range(0, 69, 2)]), tiling_horizontal_comb(69, 69)))
    suite.add("05_adversarial", "centered_69x69_all_leaves", format_case(
        69, 69, set_vowels(blank_letters(69, 69), [(r, 0) for r in range(0, 69, 2)] + [(r, 68) for r in range(0, 69, 2)]),
        tiling_centered_comb(69, 69)))
    adv_almost = set_vowels(blank_letters(69, 69), [(r, c) for r in range(0, 69, 2) for c in range(0, 69, 2)])
    adv_almost[68][67] = "y"
    suite.add("05_adversarial", "69x69_one_hidden_odd_y", format_case(69, 69, adv_almost, tiling_horizontal_comb(69, 69)))

    def add_random_cases():
        sizes = [3, 5, 7, 9, 11, 15, 21, 31, 45, 55, 69]
        bases = [tiling_horizontal_comb, tiling_vertical_comb, tiling_snake, tiling_vertical_snake, tiling_centered_comb]
        for seed in range(32):
            rng = random.Random(20260000 + seed * 7919)
            rows = rng.choice(sizes)
            cols = rng.choice(sizes)
            base_fn = bases[seed % len(bases)]
            grid = tiling_flip_mcmc(rows, cols, base_fn(rows, cols), 200, rng)
            validate_tiling(rows, cols, grid)
            lets = blank_letters(rows, cols, "z")
            if seed % 5 == 0:
                even_pos = [(r, c) for r in range(0, rows, 2) for c in range(0, cols, 2)]
                pick = rng.sample(even_pos, min(len(even_pos), rng.randint(1, max(1, len(even_pos)))))
                set_vowels(lets, pick, rng)
                rr = rng.randrange(rows)
                cc = rng.randrange(cols)
                if rr % 2 == 0 and cc % 2 == 0:
                    if cc + 1 < cols:
                        cc += 1
                    elif rr + 1 < rows:
                        rr += 1
                if rows > 1 or cols > 1:
                    lets[rr][cc] = rng.choice(VOWELS)
            elif seed % 5 == 4:
                for r in range(rows):
                    for c in range(cols):
                        lets[r][c] = rng.choice(CONSONANTS)
            else:
                even_pos = [(r, c) for r in range(0, rows, 2) for c in range(0, cols, 2)]
                pick = rng.sample(even_pos, rng.randint(1, min(len(even_pos), 40)))
                for r in range(rows):
                    for c in range(cols):
                        lets[r][c] = rng.choice(CONSONANTS)
                set_vowels(lets, pick, rng)
            suite.add("06_random", f"s{seed:02d}", format_case(rows, cols, lets, grid), seed=seed)

    add_random_cases()

    ex_tilings = [
        ("t0", tiling_horizontal_comb(3, 3)),
        ("t1", [[".", "|", "|"], ["|", "|", "|"], ["|", "-", "-"]]),
    ]
    even_3x3 = [(0, 0), (0, 2), (2, 0), (2, 2)]
    for tname, grid in ex_tilings:
        for mask in range(16):
            lets = blank_letters(3, 3, "b")
            chosen = [even_3x3[bit] for bit in range(4) if (mask >> bit) & 1]
            set_vowels(lets, chosen)
            suite.add("07_exhaustive", f"{tname}_m{mask:02d}", format_case(3, 3, lets, grid))

    max_in_letters = [[CONSONANTS[(r * 7 + c * 3) % len(CONSONANTS)] for c in range(69)] for r in range(69)]
    set_vowels(max_in_letters, [(r, c) for r in range(0, 69, 2) for c in range(0, 69, 2)])
    suite.add("08_max_input", "69x69_exact_max", format_case(69, 69, max_in_letters, tiling_horizontal_comb(69, 69)))

    max_out_letters = blank_letters(69, 69, "b")
    set_vowels(max_out_letters, [(r, 0) for r in range(0, 69, 2)] + [(r, 68) for r in range(0, 69, 2)])
    suite.add("09_max_output", "69x69_max_digits", format_case(69, 69, max_out_letters, tiling_centered_comb(69, 69)))

    suite.add("10_format", "blank_lines_and_spaces", "  3   3  \n\nytr\n  hgf  \ndsa\n\n.--\n|||\n|||  \n", raw=True)
    suite.add("10_format", "crlf_extra_blank", "3 3\r\n\r\nytr\r\nhgf\r\ndsa\r\n\r\n.--\r\n|||\r\n|||\r\n", raw=True)

    suite.add("11_state", "no_vowels_after_big", format_case(69, 69, blank_letters(69, 69, "k"), tiling_snake(69, 69)))
    suite.add("11_state", "origin_only_69x69", format_case(69, 69, set_vowels(blank_letters(69, 69, "k"), [(0, 0)]), tiling_vertical_comb(69, 69)))

    suite.add("12_numeric", "answer_zero", format_case(5, 5, blank_letters(5, 5, "n"), tiling_horizontal_comb(5, 5)))
    suite.add("12_numeric", "answer_one", format_case(5, 5, set_vowels(blank_letters(5, 5, "n"), [(0, 2)]), tiling_horizontal_comb(5, 5)))
    suite.add("12_numeric", "answer_1224_snake", format_case(69, 69, set_vowels(blank_letters(69, 69, "n"), [(0, 0), (68, 68)]), tiling_snake(69, 69)))

    rng_lr = random.Random(9001)
    lr_grid = tiling_flip_mcmc(69, 69, tiling_snake(69, 69), 5000, rng_lr)
    validate_tiling(69, 69, lr_grid)
    lr_lets = set_vowels(blank_letters(69, 69, "c"), [(r, c) for r in range(0, 69, 2) for c in range(0, 69, 2)], rng_lr)
    suite.add("13_long_run", "69x69_mixed_all_even", format_case(69, 69, lr_lets, lr_grid))
    suite.add("13_long_run", "69x69_snake_all_even", format_case(
        69, 69, set_vowels(blank_letters(69, 69, "c"), [(r, c) for r in range(0, 69, 2) for c in range(0, 69, 2)]), tiling_snake(69, 69)))

    ext_lets = blank_letters(69, 69, "x")
    set_vowels(ext_lets, [(r, c) for r in range(0, 69, 2) for c in range(0, 69, 2)])
    suite.add("14_extreme", "69x69_centered_all_vowels", format_case(69, 69, ext_lets, tiling_centered_comb(69, 69)))

    suite.add("15_envelope", "no_trailing_newline", "3 3\nytr\nhgf\ndsa\n.--\n|||\n|||", raw=True)
    suite.add("15_envelope", "leading_zeros_tabs", "  003\t003\r\nytr\thgf\tdsa\r\n.--\t|||\t|||\r\n", raw=True)
    suite.add("15_envelope", "trailing_spaces_only", "3 3   \nytr   \nhgf   \ndsa   \n.--   \n|||   \n|||   \n", raw=True)

    suite.add("16_recursion", "69x69_depth_1224", format_case(
        69, 69, set_vowels(blank_letters(69, 69, "t"), [(68, 68), (0, 2)]), tiling_snake(69, 69)))

    suite.add("17_memory", "69x69_full_allocation", format_case(
        69, 69, set_vowels(blank_letters(69, 69, "d"), [(r, c) for r in range(0, 69, 2) for c in range(0, 69, 2)]),
        tiling_horizontal_comb(69, 69)))

    suite.skip("18_precision", "The statement counts discrete integer domino moves and uses no floating point values or rounding.")
    suite.skip("19_collision", "The statement uses fixed grid coordinates below 70 by 70 and requires no hash tables or string key lookup.")

    trap_lets = set_vowels(blank_letters(21, 5, "b"), [(0, 2), (20, 0)])
    suite.add("20_heuristic_trap", "shallow_vs_deep_end", format_case(21, 5, trap_lets, tiling_vertical_comb(21, 5)))
    trap_lets2 = set_vowels(blank_letters(5, 21, "b"), [(2, 0), (0, 20)])
    suite.add("20_heuristic_trap", "row_major_last_wrong", format_case(5, 21, trap_lets2, tiling_horizontal_comb(5, 21)))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}B, max_out={report['max_output_bytes']}B")


if __name__ == "__main__":
    build_suite()
