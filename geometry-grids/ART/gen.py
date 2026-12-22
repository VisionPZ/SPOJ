import pathlib
import random
import sys

ROOT = pathlib.Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

SAMPLE_INPUT = """1
3
2 2
ab
cd
2 1
d
c
1 3
cca
"""

SAMPLE_STMT_OUTPUT = """2 3
bdd
acc
"""

MAX_INPUT_BYTES = 85233
MAX_OUTPUT_BYTES = 84070


def rotate_grid(grid, mode):
    height = len(grid)
    width = len(grid[0])
    if mode == 0:
        return grid
    if mode == 1:
        return tuple(
            "".join(grid[height - 1 - c][r] for c in range(height))
            for r in range(width)
        )
    if mode == 2:
        return tuple(
            "".join(grid[height - 1 - r][width - 1 - c] for c in range(width))
            for r in range(height)
        )
    return tuple(
        "".join(grid[c][width - 1 - r] for c in range(height))
        for r in range(width)
    )


def distinct_rotations(grid):
    seen = set()
    rots = []
    for mode in range(4):
        rot = rotate_grid(grid, mode)
        if rot not in seen:
            seen.add(rot)
            rots.append(rot)
    return rots


def parse_input(text):
    tokens = text.split()
    pos = 0
    case_count = int(tokens[pos])
    pos += 1
    cases = []
    for _ in range(case_count):
        theme_count = int(tokens[pos])
        pos += 1
        themes = []
        for _ in range(theme_count):
            rows = int(tokens[pos])
            cols = int(tokens[pos + 1])
            pos += 2
            grid = tuple(tokens[pos + r] for r in range(rows))
            pos += rows
            themes.append(grid)
        cases.append(themes)
    assert pos == len(tokens), f"unexpected trailing input tokens: {len(tokens) - pos}"
    return cases


def format_cases(cases):
    lines = [str(len(cases))]
    for themes in cases:
        lines.append(str(len(themes)))
        for grid in themes:
            lines.append(f"{len(grid)} {len(grid[0])}")
            lines.extend(grid)
    return "\n".join(lines) + "\n"


def contains_subgrid(painting, sub):
    ph = len(painting)
    pw = len(painting[0])
    sh = len(sub)
    sw = len(sub[0])
    if sh > ph or sw > pw:
        return False
    first_row = sub[0]
    for r in range(ph - sh + 1):
        row = painting[r]
        start = 0
        while True:
            c = row.find(first_row, start)
            if c == -1:
                break
            ok = True
            for dr in range(1, sh):
                if painting[r + dr][c:c + sw] != sub[dr]:
                    ok = False
                    break
            if ok:
                return True
            start = c + 1
    return False


def verify_certificate(inp_text, out_text):
    cases = parse_input(inp_text)
    tokens = out_text.split()
    pos = 0
    total_score = 0.0
    per_case_areas = []
    per_case_scores = []
    for ci, themes in enumerate(cases):
        if pos + 2 > len(tokens):
            return False, 0.0, [], [], f"case {ci + 1}: missing p q"
        try:
            p = int(tokens[pos])
            q = int(tokens[pos + 1])
        except ValueError:
            return False, 0.0, [], [], f"case {ci + 1}: non-integer p q"
        pos += 2
        if p <= 0 or q <= 0:
            return False, 0.0, [], [], f"case {ci + 1}: non-positive dims {p}x{q}"
        max_dim = max(max(len(g), len(g[0])) for g in themes)
        max_area = max_dim * max_dim * len(themes)
        if p * q > max_area:
            return False, 0.0, [], [], f"case {ci + 1}: area {p * q} exceeds {max_area}"
        if pos + p > len(tokens):
            return False, 0.0, [], [], f"case {ci + 1}: expected {p} rows, ran out"
        painting = tokens[pos:pos + p]
        pos += p
        for ri, row in enumerate(painting):
            if len(row) != q:
                return False, 0.0, [], [], f"case {ci + 1} row {ri}: len {len(row)} != {q}"
            if not row.islower() or not row.isascii() or not row.isalpha():
                return False, 0.0, [], [], f"case {ci + 1} row {ri}: invalid chars"
        for ti, grid in enumerate(themes):
            found = False
            for rot in distinct_rotations(grid):
                if contains_subgrid(painting, rot):
                    found = True
                    break
            if not found:
                return False, 0.0, [], [], f"case {ci + 1}: theme {ti + 1} missing"
        area = p * q
        score = area / float(max_area)
        per_case_areas.append(area)
        per_case_scores.append(score)
        total_score += score
    if pos != len(tokens):
        return False, 0.0, [], [], f"extra trailing tokens: {len(tokens) - pos}"
    return True, total_score, per_case_areas, per_case_scores, "ok"


def oracle_case(themes):
    total_height = sum(len(grid) for grid in themes)
    max_width = max(len(grid[0]) for grid in themes)
    out = [f"{total_height} {max_width}"]
    for grid in themes:
        for row in grid:
            out.append(row + "a" * (max_width - len(row)))
    return "\n".join(out)


def oracle(inp_text):
    cases = parse_input(inp_text)
    return "\n".join(oracle_case(themes) for themes in cases) + "\n"


def exact_min_area(themes):
    rot_sets = [distinct_rotations(g) for g in themes]
    active = [True] * len(themes)
    for i in range(len(themes)):
        if not active[i]:
            continue
        ai = len(themes[i]) * len(themes[i][0])
        for j in range(len(themes)):
            if i == j or not active[j]:
                continue
            aj = len(themes[j]) * len(themes[j][0])
            if ai > aj or (ai == aj and j > i):
                continue
            if any(contains_subgrid(rot, rot_sets[i][0]) for rot in rot_sets[j]):
                active[i] = False
                break
    reduced = [rot_sets[i] for i in range(len(themes)) if active[i]]
    reduced.sort(key=lambda rs: len(rs[0]) * len(rs[0][0]), reverse=True)
    if len(reduced) == 1:
        r0 = reduced[0][0]
        return len(r0) * len(r0[0])
    min_short = max(min(len(rs[0]), len(rs[0][0])) for rs in reduced)
    min_long = max(max(len(rs[0]), len(rs[0][0])) for rs in reduced)
    max_single = max(len(rs[0]) * len(rs[0][0]) for rs in reduced)
    color_lb = 0
    for code in range(26):
        ch = chr(97 + code)
        color_lb += max(sum(row.count(ch) for row in rs[0]) for rs in reduced)
    lb = max(max_single, min_short * min_long, color_lb)
    max_dim = max(max(len(g), len(g[0])) for g in themes)
    ub = max_dim * max_dim * len(themes)

    def can_pack(h, w):
        grid = [[-1] * w for _ in range(h)]
        cnt = [[0] * w for _ in range(h)]

        def dfs(idx):
            if idx == len(reduced):
                return True
            for rot in reduced[idx]:
                rh = len(rot)
                rw = len(rot[0])
                if rh > h or rw > w:
                    continue
                max_r = h - rh
                max_c = w - rw
                if idx == 0:
                    max_r //= 2
                for top in range(max_r + 1):
                    for left in range(max_c + 1):
                        ok = True
                        for dr in range(rh):
                            src = rot[dr]
                            grow = grid[top + dr]
                            for dc in range(rw):
                                val = ord(src[dc])
                                ex = grow[left + dc]
                                if ex != -1 and ex != val:
                                    ok = False
                                    break
                            if not ok:
                                break
                        if not ok:
                            continue
                        for dr in range(rh):
                            src = rot[dr]
                            grow = grid[top + dr]
                            crow = cnt[top + dr]
                            for dc in range(rw):
                                grow[left + dc] = ord(src[dc])
                                crow[left + dc] += 1
                        if dfs(idx + 1):
                            return True
                        for dr in range(rh):
                            grow = grid[top + dr]
                            crow = cnt[top + dr]
                            for dc in range(rw):
                                crow[left + dc] -= 1
                                if crow[left + dc] == 0:
                                    grow[left + dc] = -1
            return False

        return dfs(0)

    for area in range(lb, ub + 1):
        h = min_short
        while h * h <= area:
            if area % h == 0:
                w = area // h
                if w >= min_long and can_pack(h, w):
                    return area
            h += 1
    raise RuntimeError("no exact packing found")


def rand_grid(rng, rows, cols, alpha):
    letters = "abcdefghijklmnopqrstuvwxyz"[:alpha]
    return tuple("".join(rng.choice(letters) for _ in range(cols)) for _ in range(rows))


def solid_grid(rows, cols, ch):
    return tuple(ch * cols for _ in range(rows))


def checkerboard_grid(rows, cols, ch0, ch1, phase=0):
    return tuple(
        "".join(ch0 if (r + c + phase) % 2 == 0 else ch1 for c in range(cols))
        for r in range(rows)
    )


def corner_marker_grid(rows, cols, bg, fg, mr, mc):
    out = []
    for r in range(rows):
        row = [bg] * cols
        if r == mr:
            row[mc] = fg
        out.append("".join(row))
    return tuple(out)


def check_self_tests():
    ok, sc, areas, _, msg = verify_certificate(SAMPLE_INPUT, SAMPLE_STMT_OUTPUT)
    assert ok and areas == [6] and abs(sc - (6.0 / 27.0)) < 1e-12, (ok, sc, areas, msg)
    assert exact_min_area(parse_input(SAMPLE_INPUT)[0]) == 6
    assert exact_min_area([("a",)]) == 1
    assert exact_min_area([("ab", "cd"), ("dc", "ba")]) == 4
    base_sample = oracle(SAMPLE_INPUT)
    bok, _, _, _, bmsg = verify_certificate(SAMPLE_INPUT, base_sample)
    assert bok, bmsg


def build_suite():
    check_self_tests()
    suite = Suite(
        "ART",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "single_1x1", format_cases([[("z",)]]))
    suite.add("02_tiny", "two_same_1x1", format_cases([[("a",), ("a",)]]))
    suite.add("02_tiny", "two_diff_1x1", format_cases([[("a",), ("b",)]]))
    suite.add("02_tiny", "strip_rot_match", format_cases([[("ab",), ("a", "b")]]))
    suite.add("02_tiny", "three_cells_mix", format_cases([[("a",), ("b",), ("c",)]]))
    suite.add("02_tiny", "overlap_pair_2x2", format_cases([[("ab", "cd"), ("ce", "df")]]))

    suite.add("03_boundary", "single_20x20", format_cases([[rand_grid(random.Random(101), 20, 20, 26)]]))
    suite.add("03_boundary", "twenty_1x1_same", format_cases([[("m",) for _ in range(20)]]))
    suite.add("03_boundary", "twenty_1x1_distinct", format_cases([[(chr(97 + i),) for i in range(20)]]))
    suite.add("03_boundary", "strips_20x1_and_1x20", format_cases([
        [("abcdefghijklmnopqrst",), tuple(ch for ch in "abcdefghijklmnopqrst")]
    ]))
    suite.add("03_boundary", "strips_20x1_rev", format_cases([
        [("abcdefghijklmnopqrst",), tuple(ch for ch in "tsrqponmlkjihgfedcba")]
    ]))
    suite.add("03_boundary", "twenty_20x20_all_a", format_cases([[solid_grid(20, 20, "a") for _ in range(20)]]))

    suite.add("04_structured", "symmetric_rotations", format_cases([
        [("aba", "bab", "aba"), ("ab", "ba"), ("aa",), ("b",)],
        [("abcd", "dcba", "abcd", "dcba"), ("bc", "cb"), ("da", "ad")],
    ]))
    suite.add("04_structured", "subsumption_chain", format_cases([
        [tuple(row[:s] for row in rand_grid(random.Random(202), 20, 20, 5)[:s]) for s in range(1, 21)]
    ]))
    suite.add("04_structured", "checkerboards_shift", format_cases([
        [checkerboard_grid(12, 12, "a", "b", p % 2) for p in range(10)]
    ]))
    suite.add("04_structured", "stripes_hv", format_cases([
        [tuple(("ab" * 10)[:20] if r % 2 == 0 else ("cd" * 10)[:20] for r in range(10)) for _ in range(5)]
        + [tuple(("ac" * 10)[:20] if r % 2 == 0 else ("bd" * 10)[:20] for r in range(10)) for _ in range(5)]
    ]))

    suite.add("05_adversarial", "corner_diff_20x20", format_cases([
        [corner_marker_grid(20, 20, "a", chr(98 + (i % 25)), 19, 19 - (i % 5)) for i in range(20)]
    ]))
    suite.add("05_adversarial", "twenty_disjoint_20x20", format_cases([
        [solid_grid(20, 20, chr(97 + i)) for i in range(20)]
    ]))
    suite.add("05_adversarial", "shifted_checkers_20x20", format_cases([
        [checkerboard_grid(20, 20, chr(97 + (i % 4)), chr(101 + (i % 4)), i % 2) for i in range(20)]
    ]))
    suite.add("05_adversarial", "twenty_strips_1x20", format_cases([
        [(chr(97 + i) * 20,) for i in range(20)]
    ]))

    def make_random_block(rng, per_seed):
        case_count = 1 + (rng.randrange(4))
        cases = []
        for _ in range(case_count):
            k = rng.choice([2, 3, 4, 5, 7, 10, 15, 20])
            alpha = rng.choice([2, 3, 4, 6, 12, 26])
            max_side = rng.choice([3, 5, 8, 12, 20])
            themes = []
            for _ in range(k):
                r = rng.randint(1, max_side)
                c = rng.randint(1, max_side)
                themes.append(rand_grid(rng, r, c, alpha))
            cases.append(themes)
        return format_cases(cases)

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        items = []
        all_1x2 = ["".join((c1, c2)) for c1 in "ab" for c2 in "ab"]
        idx = 0
        for i in range(len(all_1x2)):
            for j in range(i, len(all_1x2)):
                items.append((f"p{idx:02d}", format_cases([[(all_1x2[i],), (all_1x2[j],)]])))
                idx += 1
        items.append(("tri_01", format_cases([[("ab", "aa"), ("aa", "b" + "a"), ("ba",)]])))
        items.append(("tri_02", format_cases([[("ab", "ba"), ("aa",), ("bb",)]])))
        items.append(("tri_03", format_cases([[("aba",), ("bab",), ("abb",)]])))
        items.append(("tri_04", format_cases([[("ab", "cd"), ("be", "df"), ("e", "f")]])))
        return items

    suite.exhaustive_cases(make_exhaustive)

    rng_max = random.Random(8080)
    max_in_cases = []
    for tc in range(10):
        alpha = 2 + (tc % 3) * 12 if tc < 6 else 26
        themes = [rand_grid(rng_max, 20, 20, alpha) for _ in range(20)]
        max_in_cases.append(themes)
    max_in_text = format_cases(max_in_cases)
    assert len(max_in_text.encode("utf-8")) == MAX_INPUT_BYTES, len(max_in_text)
    suite.add("08_max_input", "t10_k20_20x20", max_in_text)

    max_out_cases = [
        [solid_grid(20, 20, chr(97 + ((i + tc) % 26))) for i in range(20)]
        for tc in range(10)
    ]
    max_out_text = format_cases(max_out_cases)
    max_out_expected = oracle(max_out_text)
    assert len(max_out_expected.encode("utf-8")) == MAX_OUTPUT_BYTES, len(max_out_expected)
    suite.add("09_max_output", "t10_k20_400x20_base", max_out_text, expected=max_out_expected)

    fmt_text = (
        "\r\n 1 \r\n\r\n"
        "  3  \r\n"
        " 2   2 \r\n"
        " ab \r\n"
        " cd \r\n\r\n"
        " 2  1 \r\n"
        " d \r\n"
        " c \r\n"
        " 1  3 \r\n"
        " cca \r\n\r\n"
    )
    suite.add("10_format", "crlf_blank_spaces", fmt_text, raw=True, expected=oracle(fmt_text))

    state_cases = [
        [("ab", "cd"), ("d", "c"), ("cca",)],
        [("ab", "cd"), ("d", "c"), ("cca",)],
        [solid_grid(20, 20, chr(97 + i)) for i in range(20)],
        [("a",)],
        [checkerboard_grid(8, 8, "x", "y", i % 2) for i in range(6)],
        [("z",), ("y",), ("x",)],
        [rand_grid(random.Random(1111 + i), 10, 10, 4) for i in range(12)],
        [("ab", "cd"), ("d", "c"), ("cca",)],
    ]
    suite.add("11_state", "mixed_repeated", format_cases(state_cases))

    num_cases = [
        [solid_grid(20, 20, chr(97 + i)) for i in range(20)],
        [("a" * 20,) for _ in range(19)] + [solid_grid(20, 20, "b")],
        [("a",) for _ in range(19)] + [solid_grid(20, 20, "z")],
        [rand_grid(random.Random(1212), 1, 20, 26) for _ in range(20)],
    ]
    suite.add("12_numeric", "area_cap_8000_edges", format_cases(num_cases))

    rng_long = random.Random(1313)
    long_cases = []
    for tc in range(10):
        if tc % 3 == 0:
            themes = [corner_marker_grid(20, 20, "a", chr(98 + ((i + tc) % 25)), 19 - (i % 4), 19 - (i // 4)) for i in range(20)]
        elif tc % 3 == 1:
            themes = [rand_grid(rng_long, 20, 20, 2) for _ in range(20)]
        else:
            themes = [rand_grid(rng_long, 20, 20, 4) for _ in range(20)]
        long_cases.append(themes)
    suite.add("13_long_run", "t10_k20_heavy_match", format_cases(long_cases))

    rng_ext = random.Random(1414)
    ext_cases = []
    for tc in range(10):
        themes = []
        if tc < 3:
            base = rand_grid(rng_ext, 20, 20, 26)
            for i in range(20):
                if i < 5:
                    themes.append(tuple(row[:10 + i] for row in base[:10 + i]))
                else:
                    themes.append(rand_grid(rng_ext, 20, 20, 2))
        elif tc < 6:
            themes = [solid_grid(20, 20, chr(97 + ((i * 3 + tc) % 26))) for i in range(20)]
        else:
            themes = [rand_grid(rng_ext, 20, 20, 26) for _ in range(20)]
        ext_cases.append(themes)
    suite.add("14_extreme", "t10_k20_combined_max", format_cases(ext_cases))

    env_text = "1\t\r\n\r\n2\t\r\n2\t2\t\r\nab\r\ncd\r\n1\t3\r\ncca"
    suite.add("15_envelope", "tabs_crlf_no_eof_nl", env_text, raw=True, expected=oracle(env_text))

    suite.skip(
        "16_recursion",
        "no recursive input structure exists in the statement; themes are independent grids capped at 20x20 and the solver runs iteratively",
    )

    mem_cases = [
        [solid_grid(20, 20, chr(97 + (i % 20))) for i in range(20)]
        for _ in range(10)
    ]
    suite.add("17_memory", "t10_k20_max_workspace", format_cases(mem_cases))

    suite.skip(
        "18_precision",
        "input and output grids are discrete integer sizes and lowercase ASCII letters; no floating-point values are parsed or computed by the solver",
    )

    col_themes = []
    for i in range(20):
        rows = []
        for r in range(20):
            if r == 10:
                line = "a" * i + "b" + "a" * (19 - i)
            else:
                line = "a" * 20
            rows.append(line)
        col_themes.append(tuple(rows))
    col_themes2 = []
    for i in range(20):
        rows = []
        for r in range(20):
            if r == 19:
                line = "a" * (19 - i) + chr(98 + i) + "a" * i
            else:
                line = "a" * 20
            rows.append(line)
        col_themes2.append(tuple(rows))
    suite.add("19_collision", "single_diff_cell_20x20", format_cases([col_themes, col_themes2]))

    trap_cases = [
        [("ab", "cd"), ("d", "c"), ("cca",)],
        [("aa", "bb"), ("ab", "ab"), ("bb", "cc")],
        [("abc", "def"), ("cf", "bg"), ("g", "h")],
        [("aab", "bba"), ("baa", "abb"), ("aba", "bab")],
        [("ab", "cd"), ("bc", "da"), ("ef", "gh")],
        [("aabb", "ccdd"), ("bd", "eg"), ("de", "fg")],
    ]
    suite.add("20_heuristic_trap", "rotation_overlap_traps", format_cases(trap_cases))

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases, "
        f"max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}"
    )


if __name__ == "__main__":
    build_suite()
