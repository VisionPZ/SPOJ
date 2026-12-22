import bisect
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

SAMPLE_INPUT = """7
15 4
100 15
25 2
175 2
25 5
175 2
25 5
0 0
10
35 500000000
200 500000000
0 0
3
255 1
10 1
255 2
10 1
255 2
10 1
255 1
0 0
0
"""

SAMPLE_OUTPUT = """7
85 5
0 2
85 5
75 10
150 2
75 3
0 2
150 2
0 4
0 0
10
0 499999990
165 20
0 499999990
0 0
3
245 9
0 0
0
"""


def encode_rle(values):
    if not values:
        return []
    runs = []
    cur_val = values[0]
    cur_len = 1
    for val in values[1:]:
        if val == cur_val:
            cur_len += 1
        else:
            runs.append((cur_val, cur_len))
            cur_val = val
            cur_len = 1
    runs.append((cur_val, cur_len))
    return runs


def merge_run(out_runs, val, length):
    if length <= 0:
        return
    if out_runs and out_runs[-1][0] == val:
        out_runs[-1] = (val, out_runs[-1][1] + length)
    else:
        out_runs.append((val, length))


def oracle_bruteforce(width, runs):
    pixels = []
    for val, length in runs:
        pixels.extend([val] * length)
    total = len(pixels)
    rows = total // width
    out = [0] * total
    for r in range(rows):
        r0 = max(0, r - 1)
        r1 = min(rows - 1, r + 1)
        for c in range(width):
            c0 = max(0, c - 1)
            c1 = min(width - 1, c + 1)
            center = pixels[r * width + c]
            best = 0
            for nr in range(r0, r1 + 1):
                base = nr * width
                for nc in range(c0, c1 + 1):
                    diff = abs(center - pixels[base + nc])
                    if diff > best:
                        best = diff
            out[r * width + c] = best
    return encode_rle(out)


def oracle_events(width, runs):
    starts = []
    vals = []
    pos = 0
    for val, length in runs:
        starts.append(pos)
        vals.append(val)
        pos += length
    total = pos
    starts.append(total)
    rows = total // width

    candidates = {0, total}
    for s in starts:
        sr = s // width
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1, 2):
                p = s + dr * width + dc
                if 0 <= p < total:
                    candidates.add(p)
        for nr in (sr - 1, sr, sr + 1):
            if 0 <= nr < rows:
                row_base = nr * width
                candidates.add(row_base)
                if width > 1:
                    candidates.add(row_base + 1)
                    candidates.add(row_base + width - 1)

    pts = sorted(candidates)

    def pixel_at(idx):
        k = bisect.bisect_right(starts, idx) - 1
        return vals[k]

    def edge_at(idx):
        r = idx // width
        c = idx - r * width
        center = pixel_at(idx)
        best = 0
        r0 = 0 if r == 0 else r - 1
        r1 = rows - 1 if r == rows - 1 else r + 1
        c0 = 0 if c == 0 else c - 1
        c1 = width - 1 if c == width - 1 else c + 1
        for nr in range(r0, r1 + 1):
            base = nr * width
            for nc in range(c0, c1 + 1):
                diff = abs(center - pixel_at(base + nc))
                if diff > best:
                    best = diff
        return best

    out_runs = []
    for i in range(len(pts) - 1):
        p = pts[i]
        q = pts[i + 1]
        if p < q:
            merge_run(out_runs, edge_at(p), q - p)
    return out_runs


def parse_input(text):
    tokens = [int(tok) for tok in text.split()]
    images = []
    idx = 0
    while idx < len(tokens):
        width = tokens[idx]
        idx += 1
        if width == 0:
            break
        runs = []
        while idx + 1 < len(tokens):
            val = tokens[idx]
            length = tokens[idx + 1]
            idx += 2
            if val == 0 and length == 0:
                break
            runs.append((val, length))
        images.append((width, runs))
    return images


def format_input(images):
    lines = []
    for width, runs in images:
        assert width >= 1
        total = sum(length for _, length in runs)
        assert 2 <= total <= 10**9, f"illegal pixel count {total}"
        assert total % width == 0, f"width {width} does not divide total {total}"
        assert len(runs) <= 1000, f"too many runs {len(runs)}"
        for idx, (val, length) in enumerate(runs):
            assert 0 <= val <= 255, f"illegal value {val}"
            assert 1 <= length <= 10**9, f"illegal length {length}"
            if idx > 0:
                assert val != runs[idx - 1][0], f"adjacent equal runs at {idx}"
        lines.append(str(width))
        for val, length in runs:
            lines.append(f"{val} {length}")
        lines.append("0 0")
    lines.append("0")
    return "\n".join(lines) + "\n"


def format_output(width_and_runs):
    lines = []
    for width, runs in width_and_runs:
        lines.append(str(width))
        for val, length in runs:
            lines.append(f"{val} {length}")
        lines.append("0 0")
    lines.append("0")
    return "\n".join(lines) + "\n"


def solve_oracle(text):
    images = parse_input(text)
    out = []
    for width, runs in images:
        total = sum(length for _, length in runs)
        if total <= 25000:
            out.append((width, oracle_bruteforce(width, runs)))
        else:
            out.append((width, oracle_events(width, runs)))
    return format_output(out)


def collapse_runs(raw_runs):
    out = []
    for val, length in raw_runs:
        if length <= 0:
            continue
        if out and out[-1][0] == val:
            out[-1] = (val, out[-1][1] + length)
        else:
            out.append((val, length))
    return out


def make_random_image(rng, max_runs=20, max_total=10**9, force_small=False):
    if force_small:
        rows = rng.randint(1, 20)
        width = rng.randint(1, 20)
        total = max(2, rows * width)
        if total != rows * width:
            width = 2
            rows = 1
        target_runs = rng.randint(1, min(max_runs, total))
    else:
        mode = rng.randint(0, 3)
        if mode == 0:
            width = rng.randint(1, 12)
            rows = rng.randint(1, 20)
        elif mode == 1:
            width = rng.randint(1, 1000)
            rows = rng.randint(1, 1000)
        elif mode == 2:
            width = rng.choice([1, 2, 3, 5, 7, 10, 100, 1000, 10**6])
            rows = max(1, min(max_total // width, rng.randint(1, 10**9 // width)))
        else:
            rows = rng.choice([1, 2, 3, 5, 10, 1000])
            width = rng.randint(2, max(2, max_total // rows))
        total = rows * width
        if total < 2:
            total = 2
            width = 2
        target_runs = rng.randint(1, min(max_runs, total))

    if target_runs == 1:
        val = rng.randint(0, 255)
        return (width, [(val, total)])

    cuts = sorted(rng.sample(range(1, total), target_runs - 1))
    positions = [0] + cuts + [total]
    runs = []
    prev_val = -1
    for i in range(target_runs):
        length = positions[i + 1] - positions[i]
        val = rng.randint(0, 255)
        if val == prev_val:
            val = (val + rng.randint(1, 255)) % 256
        runs.append((val, length))
        prev_val = val
    return (width, runs)


def make_isolated_dots_image(width=20, pairs=500):
    runs = []
    stride = width * 3
    for i in range(pairs - 1):
        val = 255 if i % 2 == 0 else 180 + (i % 70)
        runs.append((val, 1))
        gap = stride + ((i * 7) % max(1, width - 3))
        runs.append((0, gap))
    total = sum(l for _, l in runs)
    rem = width - (total % width)
    if rem == width:
        rem = width
    if len(runs) + 1 <= 1000:
        runs.append((255, 1))
        rem2 = (width - ((total + 1) % width)) % width
        if rem2 > 0:
            runs.append((0, rem2))
    else:
        runs[-1] = (0, runs[-1][1] + rem)
    runs = collapse_runs(runs)
    total = sum(l for _, l in runs)
    extra = (width - (total % width)) % width
    if extra > 0:
        if runs[-1][0] == 0:
            runs[-1] = (0, runs[-1][1] + extra)
        else:
            runs.append((0, extra))
    return (width, runs[:1000] if len(runs) > 1000 else runs)


def make_row_burst_image(width=1000, side_rows=2, burst_len=998, total_pixels=None):
    raw = []
    if side_rows > 0:
        raw.append((0, side_rows * width))
    for i in range(burst_len):
        val = ((i * 73) % 255) + 1
        raw.append((val, 1))
    used = sum(l for _, l in raw)
    rem = (width - (used % width)) % width
    if total_pixels is not None and total_pixels > used + rem:
        rem += ((total_pixels - used - rem) // width) * width
    if rem == 0:
        rem = side_rows * width
    raw.append((0, rem))
    return (width, collapse_runs(raw))


def make_exact_1000_pairs(width=1000, total_rows=1000000, offset_base=0):
    raw = []
    target_total = width * total_rows
    first_len = width * 2 + 1 if total_rows >= 3 and width * 2 + 1001 < target_total else 1
    raw.append((0, first_len))
    used = first_len
    for i in range(1, 999):
        val = (i * 37 + offset_base) % 256
        if val == raw[-1][0]:
            val = (val + 1) % 256
        length = 1 + ((i * 19 + offset_base) % 1000)
        if used + length + (999 - i) >= target_total:
            length = 1
        raw.append((val, length))
        used += length
    rem = target_total - used
    if rem <= 0:
        rem = (width - (used % width)) % width
        if rem == 0:
            rem = width
    last_val = 0 if raw[-1][0] != 0 else 255
    raw.append((last_val, rem))
    return (width, raw)


def make_multi_row_burst(width=1000000, rows_per_burst=1000):
    raw = []
    val = 0
    for i in range(1000):
        val = (val + 1 + (i * 29) % 250) % 256
        raw.append((val, width))
    return (width, raw)


def make_max_pairs_many_output(width=100, image_index=0):
    raw = []
    raw.append((0, width))
    val_prev = 0
    for i in range(499):
        v = 1 + ((i * 41 + image_index * 17) % 255)
        if v == val_prev:
            v = (v % 255) + 1
        raw.append((v, 1))
        gap = 3 * width + (i % 5)
        raw.append((0, gap))
        val_prev = 0
    used = sum(l for _, l in raw)
    rem = (width - (used % width)) % width
    if rem > 0:
        raw[-1] = (0, raw[-1][1] + rem)
    return (width, raw)


def make_alternating_cols_image(width, rows, v1=0, v2=255):
    raw = []
    for r in range(rows):
        for c in range(width):
            raw.append((v1 if (r + c) % 2 == 0 else v2, 1))
    return (width, collapse_runs(raw))


def make_stripes_image(width, rows, horizontal=True):
    raw = []
    if horizontal:
        for r in range(rows):
            raw.append((0 if r % 2 == 0 else 255, width))
    else:
        for r in range(rows):
            for c in range(width):
                raw.append((0 if c % 2 == 0 else 255, 1))
    return (width, collapse_runs(raw))


def make_dense_input_image(seed_val, pairs=1000):
    rng = random.Random(seed_val)
    width = 1000
    target_total = 10**9
    raw = []
    prev_val = -1
    remaining = target_total
    for i in range(pairs - 1):
        val = rng.randint(100, 255)
        if val == prev_val:
            val = 100 + ((val - 99) % 156)
        length = rng.randint(100000, 999999)
        raw.append((val, length))
        remaining -= length
        prev_val = val
    val = 100 if prev_val != 100 else 255
    raw.append((val, remaining))
    return (width, raw)


def self_check():
    assert solve_oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
    for width, runs in parse_input(SAMPLE_INPUT):
        if sum(length for _, length in runs) <= 10000:
            assert oracle_bruteforce(width, runs) == oracle_events(width, runs)
    rng = random.Random(12345)
    for _ in range(80):
        width, runs = make_random_image(rng, max_runs=30, force_small=True)
        bf = oracle_bruteforce(width, runs)
        ev = oracle_events(width, runs)
        assert bf == ev, f"mismatch on w={width} runs={runs}"
    for w, r in [
        (1, [(0, 1), (255, 1)]),
        (2, [(0, 1), (255, 1)]),
        (1, [(10, 1), (20, 1), (10, 1), (20, 1)]),
        (4, [(10, 1), (20, 1), (10, 1), (20, 1)]),
        (5, [(0, 4), (100, 1), (0, 20)]),
        (5, [(100, 1), (0, 4), (0, 5), (0, 5)]),
    ]:
        assert oracle_bruteforce(w, r) == oracle_events(w, r)


def build_suite():
    self_check()
    suite = Suite(
        "MCU20E",
        solve_oracle,
        ROOT,
        level=2,
        max_input_bytes=300000,
        max_output_bytes=800000,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "two_pixels_horizontal", format_input([
        (2, [(0, 1), (255, 1)]),
        (2, [(42, 2)]),
    ]))
    suite.add("02_tiny", "two_pixels_vertical", format_input([
        (1, [(0, 1), (255, 1)]),
        (1, [(100, 2)]),
    ]))
    suite.add("02_tiny", "single_row_and_col", format_input([
        (3, [(0, 1), (128, 1), (255, 1)]),
        (1, [(0, 1), (128, 1), (255, 1)]),
        (5, [(200, 5)]),
        (1, [(10, 5)]),
    ]))
    suite.add("02_tiny", "two_by_two_all_patterns", format_input([
        (2, [(0, 1), (100, 1), (200, 1), (50, 1)]),
        (2, [(0, 2), (255, 2)]),
        (2, [(0, 1), (255, 2), (0, 1)]),
        (2, [(255, 1), (0, 3)]),
    ]))
    suite.add("02_tiny", "three_by_three_center_spike", format_input([
        (3, [(0, 4), (255, 1), (0, 4)]),
        (3, [(255, 4), (0, 1), (255, 4)]),
        (3, [(100, 9)]),
    ]))

    suite.add("03_boundary", "max_pixels_single_run", format_input([
        (1, [(0, 10**9)]),
        (10**9, [(255, 10**9)]),
        (100000, [(128, 10**9)]),
    ]))
    suite.add("03_boundary", "max_pixels_two_runs_split", format_input([
        (1, [(0, 1), (255, 10**9 - 1)]),
        (1, [(0, 10**9 - 1), (255, 1)]),
        (10**9, [(0, 1), (255, 10**9 - 1)]),
        (10**9, [(0, 10**9 - 1), (255, 1)]),
        (10**9 // 2, [(0, 10**9 // 2), (255, 10**9 // 2)]),
    ]))
    suite.add("03_boundary", "pixel_value_extremes", format_input([
        (4, [(0, 1), (255, 1), (0, 2), (255, 4), (0, 4)]),
        (10, [(0, 5), (1, 5), (254, 5), (255, 5)]),
        (1000, [(0, 999), (255, 1), (0, 1999), (255, 1)]),
    ]))
    suite.add("03_boundary", "exact_1000_pairs", format_input([
        make_exact_1000_pairs(1000, 1000000, 0),
        make_exact_1000_pairs(1, 1000000000, 13),
        make_exact_1000_pairs(1000000, 1000, 29),
    ]))
    suite.add("03_boundary", "single_row_exact_1000_pairs", format_input([
        make_exact_1000_pairs(10**9, 1, 5),
        (1000, [(i % 256, 1) for i in range(1000)]),
    ]))

    suite.add("04_structured", "all_equal_and_stripes", format_input([
        (10, [(77, 100)]),
        make_stripes_image(8, 8, horizontal=True),
        make_stripes_image(8, 8, horizontal=False),
        make_alternating_cols_image(8, 8, 10, 200),
        make_alternating_cols_image(7, 7, 0, 255),
    ]))
    suite.add("04_structured", "ramp_and_reverse", format_input([
        (16, [(i, 1) for i in range(256)]),
        (16, [(255 - i, 1) for i in range(256)]),
        (256, [(i, 1) for i in range(256)]),
        (1, [(i, 1) for i in range(256)]),
    ]))
    suite.add("04_structured", "row_boundary_wraps", format_input([
        (5, [(0, 4), (100, 1), (0, 20)]),
        (5, [(100, 1), (0, 14)]),
        (7, [(10, 6), (250, 2), (10, 20)]),
        (10, [(10, 15), (20, 1), (10, 84)]),
    ]))
    suite.add("04_structured", "frame_and_diagonal_blocks", format_input([
        (10, collapse_runs([(255, 10), (255, 1), (0, 8), (255, 2), (0, 8), (255, 2), (0, 8), (255, 11)])),
        (6, [(0, 1), (50, 5), (0, 2), (50, 4), (0, 3), (50, 3), (0, 4), (50, 2), (0, 5), (50, 1)]),
    ]))

    suite.add("05_adversarial", "isolated_dots_max_split", format_input([
        make_isolated_dots_image(10, 499),
        make_isolated_dots_image(100, 499),
        make_isolated_dots_image(1000, 499),
    ]))
    suite.add("05_adversarial", "single_row_1000_burst", format_input([
        make_row_burst_image(1000, 2, 998, 10**9),
        make_row_burst_image(1000, 0, 998, 1000),
        make_row_burst_image(10**6, 1, 998, 10**9),
    ]))
    suite.add("05_adversarial", "sliding_window_dense_rows", format_input([
        make_multi_row_burst(10**6, 1000),
        make_exact_1000_pairs(3, 333333333, 7),
        make_exact_1000_pairs(2, 500000000, 19),
    ]))
    suite.add("05_adversarial", "wrap_across_many_tiny_runs", format_input([
        (1, [(i % 2 * 255, 1) for i in range(1000)]),
        (2, [(i % 2 * 255, 1) for i in range(1000)]),
        (3, [(i % 2 * 255, 1) for i in range(999)]),
        (7, [(i % 3 * 120, 1) for i in range(994)]),
    ]))

    def make_random_block(rng, count):
        images = []
        for idx in range(count):
            if idx < 4:
                images.append(make_random_image(rng, max_runs=40, force_small=True))
            elif idx < 8:
                images.append(make_random_image(rng, max_runs=120, force_small=False))
            else:
                images.append(make_random_image(rng, max_runs=25, force_small=False))
        return format_input(images)

    suite.random_cases(make_random_block, seeds=32, per_seed=12)

    exhaustive_images = []
    for width in (1, 2, 4):
        total = 4
        for mask in range(1 << total):
            raw = [(255 if (mask >> i) & 1 else 0, 1) for i in range(total)]
            exhaustive_images.append((width, collapse_runs(raw)))
    suite.add("07_exhaustive", "all_4pixel_binary_widths_1_2_4", format_input(exhaustive_images))

    exhaustive_2x3 = []
    for mask in range(1 << 6):
        raw = [(200 if (mask >> i) & 1 else 50, 1) for i in range(6)]
        exhaustive_2x3.append((3, collapse_runs(raw)))
    suite.add("07_exhaustive", "all_2x3_binary", format_input(exhaustive_2x3))

    exhaustive_3x2 = []
    for mask in range(1 << 6):
        raw = [(180 if (mask >> i) & 1 else 20, 1) for i in range(6)]
        exhaustive_3x2.append((2, collapse_runs(raw)))
    suite.add("07_exhaustive", "all_3x2_binary", format_input(exhaustive_3x2))

    max_in_images = [make_dense_input_image(5000 + i, 1000) for i in range(28)]
    suite.add("08_max_input", "dense_1000pair_batch", format_input(max_in_images))

    max_out_images = [make_max_pairs_many_output(100, i) for i in range(55)]
    suite.add("09_max_output", "many_output_runs_batch", format_input(max_out_images))

    fmt_text = (
        "\n"
        "7\n"
        "  15   4  \n"
        "\t100\t15\n"
        "\n"
        "25 2\r\n"
        "175 2\r\n"
        "25 5\n"
        "175   2\n"
        "25 5\n"
        "0   0\n"
        "\n"
        "3\n"
        "255 1\n"
        "10 1\n"
        "255 2\n"
        "10 1\n"
        "255 2\n"
        "10 1\n"
        "255 1\n"
        "0 0\n"
        "0\n"
    )
    suite.add("10_format", "blanks_tabs_crlf_spaces", fmt_text, raw=True, expected=format_output([
        (7, oracle_bruteforce(7, [(15, 4), (100, 15), (25, 2), (175, 2), (25, 5), (175, 2), (25, 5)])),
        (3, oracle_bruteforce(3, [(255, 1), (10, 1), (255, 2), (10, 1), (255, 2), (10, 1), (255, 1)])),
    ]))

    state_images = [
        (7, [(15, 4), (100, 15), (25, 2), (175, 2), (25, 5), (175, 2), (25, 5)]),
        (1, [(0, 10**9)]),
        (7, [(15, 4), (100, 15), (25, 2), (175, 2), (25, 5), (175, 2), (25, 5)]),
        (10, [(35, 500000000), (200, 500000000)]),
        (2, [(255, 1), (0, 1)]),
        (7, [(15, 4), (100, 15), (25, 2), (175, 2), (25, 5), (175, 2), (25, 5)]),
    ]
    suite.add("11_state", "mixed_and_repeated_images", format_input(state_images))

    numeric_images = [
        (10**9, [(0, 500000000), (255, 500000000)]),
        (10**9, [(255, 1), (0, 999999998), (255, 1)]),
        (1, [(255, 1), (0, 999999998), (255, 1)]),
        (31622, [(0, 31622 * 10000), (255, 31622 * 10000), (1, 31622 * 11622)]),
        (100000000, [(127, 100000000), (128, 100000000), (0, 800000000)]),
    ]
    suite.add("12_numeric", "billion_pixel_boundaries", format_input(numeric_images))

    long_run_images = [make_exact_1000_pairs(1000, 1000000, i * 11) for i in range(10)]
    long_run_images.extend(make_row_burst_image(1000, 2, 998, 10**9) for _ in range(5))
    long_run_images.extend(make_isolated_dots_image(1000, 499) for _ in range(5))
    suite.add("13_long_run", "repeated_1000pair_billion_px", format_input(long_run_images))

    extreme_images = [make_max_pairs_many_output(500000, i) for i in range(5)]
    extreme_images.extend(make_dense_input_image(9000 + i, 1000) for i in range(5))
    extreme_images.extend(make_multi_row_burst(10**6, 1000) for _ in range(3))
    extreme_images.append((10**9, [(0, 1), (255, 1), (0, 10**9 - 4), (255, 1), (0, 1)]))
    extreme_images.append((1, [(0, 1), (255, 1), (0, 10**9 - 4), (255, 1), (0, 1)]))
    suite.add("14_extreme", "combined_max_width_runs_output", format_input(extreme_images))

    envelope_text = (
        "007\r\n"
        "015 0004\r\n"
        "100 0015\t\r\n"
        "025 002\n"
        "175 0002\n"
        "025 005\n"
        "175 002\n"
        "025 005\n"
        "000 000\r\n"
        "0000"
    )
    suite.add("15_envelope", "no_eof_newline_leading_zeros_crlf", envelope_text, raw=True, expected=format_output([
        (7, oracle_bruteforce(7, [(15, 4), (100, 15), (25, 2), (175, 2), (25, 5), (175, 2), (25, 5)])),
    ]))

    suite.skip(
        "16_recursion",
        "Flat RLE image processing uses only bounded iterative loops with no recursive calls or trees.",
    )

    suite.add("17_memory", "max_runs_and_wide_strips", format_input([
        make_exact_1000_pairs(10**9 // 3, 3, 41),
        make_exact_1000_pairs(1, 10**9, 53),
        make_row_burst_image(10**9 // 10, 3, 998, 10**9),
    ]))

    suite.skip(
        "18_precision",
        "All coordinates, pixel values (0-255), run lengths, and edge differences are exact integers with no floating point.",
    )
    suite.skip(
        "19_collision",
        "The algorithm uses fixed flat arrays and sorted row pointers with no hash tables or associative maps.",
    )
    suite.skip(
        "20_heuristic_trap",
        "Edge detection is an exact deterministic max-neighbor-difference computation with no greedy or heuristic choices.",
    )

    suite.write()


if __name__ == "__main__":
    build_suite()
