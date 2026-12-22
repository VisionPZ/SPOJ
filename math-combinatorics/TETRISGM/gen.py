#!/usr/bin/env python3
from functools import lru_cache
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills/spoj/tools/spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills/spoj/tools"))
from spoj_hardcases import Suite

SHAPES = (
    ("#", "#", "#", "#"),
    ("####",),
    ("##.", ".##"),
    (".##", "##."),
    ("#.", "##", ".#"),
    (".#", "##", "#."),
    ("#.", "#.", "##"),
    (".#", ".#", "##"),
    ("###", "#.."),
    ("###", "..#"),
    ("###", ".#."),
    (".#", "##", ".#"),
    ("#.", "##", "#."),
    (".#.", "###"),
    ("##", "##"),
)

SHAPE_CELLS = []
for shape in SHAPES:
    coords = sorted(
        (row_idx, col_idx)
        for row_idx, line in enumerate(shape)
        for col_idx, cell in enumerate(line)
        if cell == "#"
    )
    SHAPE_CELLS.append(tuple(coords))


def normalize_cells(cells):
    min_row = min(row_idx for row_idx, _ in cells)
    min_col = min(col_idx for _, col_idx in cells)
    return tuple(sorted((row_idx - min_row, col_idx - min_col) for row_idx, col_idx in cells))


def connected_components(cells):
    remaining = set(cells)
    result = []
    while remaining:
        start = next(iter(remaining))
        stack = [start]
        remaining.remove(start)
        component = []
        while stack:
            row_idx, col_idx = stack.pop()
            component.append((row_idx, col_idx))
            for delta_row, delta_col in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                neighbor = (row_idx + delta_row, col_idx + delta_col)
                if neighbor in remaining:
                    remaining.remove(neighbor)
                    stack.append(neighbor)
        if len(component) >= 2:
            result.append(normalize_cells(component))
    return tuple(sorted(result))


@lru_cache(None)
def component_moves(component, is_bob):
    occupied = set(component)
    delta_row, delta_col = (0, 1) if is_bob else (1, 0)
    outcomes = set()
    for row_idx, col_idx in component:
        partner = (row_idx + delta_row, col_idx + delta_col)
        if partner in occupied:
            leftover = [cell for cell in component if cell != (row_idx, col_idx) and cell != partner]
            outcomes.add(connected_components(leftover))
    return tuple(sorted(outcomes))


@lru_cache(None)
def board_minimax_wins(state, is_bob):
    counts = dict(state)
    for component in counts:
        for spawned in component_moves(component, is_bob):
            updated = dict(counts)
            if updated[component] == 1:
                del updated[component]
            else:
                updated[component] -= 1
            for piece in spawned:
                updated[piece] = updated.get(piece, 0) + 1
            if not board_minimax_wins(tuple(sorted(updated.items())), not is_bob):
                return True
    return False


def counts_to_board_state(tile_counts):
    grouped = {}
    for shape_idx, quantity in enumerate(tile_counts):
        if quantity > 0:
            key = SHAPE_CELLS[shape_idx]
            grouped[key] = grouped.get(key, 0) + quantity
    return tuple(sorted(grouped.items()))


@lru_cache(None)
def game_value_minimax(half_score, unit_switches, half_switches, star_parity, is_bob):
    if unit_switches == 0 and half_switches == 0 and star_parity == 0:
        if half_score > 0:
            return not is_bob
        if half_score < 0:
            return is_bob
        return False
    if not is_bob:
        if unit_switches > 0 and not game_value_minimax(half_score + 2, unit_switches - 1, half_switches, star_parity, True):
            return True
        if half_switches > 0 and not game_value_minimax(half_score + 1, unit_switches, half_switches - 1, star_parity, True):
            return True
        if star_parity > 0 and not game_value_minimax(half_score, unit_switches, half_switches, star_parity ^ 1, True):
            return True
        return False
    if unit_switches > 0 and not game_value_minimax(half_score - 2, unit_switches - 1, half_switches, star_parity, False):
        return True
    if half_switches > 0 and not game_value_minimax(half_score - 1, unit_switches, half_switches - 1, star_parity, False):
        return True
    if star_parity > 0 and not game_value_minimax(half_score, unit_switches, half_switches, star_parity ^ 1, False):
        return True
    return False


def decompose_counts(tile_counts):
    half_score = (
        4 * (tile_counts[0] - tile_counts[1])
        - (tile_counts[2] + tile_counts[3])
        + (tile_counts[4] + tile_counts[5])
        + (tile_counts[6] + tile_counts[7])
        - (tile_counts[8] + tile_counts[9])
    )
    unit_switches = tile_counts[14]
    half_switches = tile_counts[2] + tile_counts[3] + tile_counts[4] + tile_counts[5]
    star_parity = (tile_counts[10] + tile_counts[11] + tile_counts[12] + tile_counts[13]) & 1
    return half_score, unit_switches, half_switches, star_parity


def alice_wins_closed_form(tile_counts):
    half_score, unit_switches, half_switches, star_parity = decompose_counts(tile_counts)
    if (unit_switches & 1) == 1:
        switch_gain = 1 if (half_switches & 1) == 1 else 2
    else:
        switch_gain = 1 if (half_switches & 1) == 1 else 0
    final_score = half_score + switch_gain
    if final_score > 0:
        return True
    if final_score < 0:
        return False
    return star_parity == ((unit_switches + half_switches + 1) & 1)


def oracle(text):
    tokens = [int(tok) for tok in text.split()]
    if not tokens:
        return ""
    case_count = tokens[0]
    assert len(tokens) == 1 + 15 * case_count
    lines = []
    pos = 1
    for case_number in range(1, case_count + 1):
        tile_counts = tokens[pos:pos + 15]
        pos += 15
        assert all(0 <= value <= 100 for value in tile_counts)
        half_score, unit_switches, half_switches, star_parity = decompose_counts(tile_counts)
        closed = alice_wins_closed_form(tile_counts)
        if unit_switches <= 6 and half_switches <= 6 and abs(half_score) <= 12:
            assert game_value_minimax(half_score, unit_switches, half_switches, star_parity, False) == closed
        if sum(tile_counts) <= 4:
            assert board_minimax_wins(counts_to_board_state(tile_counts), False) == closed
        winner = "Alice" if closed else "Bob"
        lines.append(f"Case #{case_number}: {winner}")
    if not lines:
        return ""
    return "\n".join(lines) + "\n"


def verify_oracles():
    for unit_switches in range(5):
        for half_switches in range(5):
            for star_parity in (0, 1):
                for half_score in range(-6, 7):
                    probe = [0] * 15
                    probe[14] = unit_switches
                    probe[2] = half_switches
                    probe[10] = star_parity
                    need_half = half_score + half_switches
                    if need_half >= 0:
                        probe[6] = need_half
                    else:
                        probe[8] = -need_half
                    assert decompose_counts(probe) == (half_score, unit_switches, half_switches, star_parity)
                    assert (
                        game_value_minimax(half_score, unit_switches, half_switches, star_parity, False)
                        == alice_wins_closed_form(probe)
                    )
    for first_idx in range(15):
        single = [0] * 15
        single[first_idx] = 1
        assert board_minimax_wins(counts_to_board_state(single), False) == alice_wins_closed_form(single)
        for second_idx in range(first_idx, 15):
            pair = [0] * 15
            pair[first_idx] += 1
            pair[second_idx] += 1
            assert board_minimax_wins(counts_to_board_state(pair), False) == alice_wins_closed_form(pair)
    rng = random.Random(9513001)
    for _ in range(300):
        sample_counts = [0] * 15
        for _ in range(rng.randint(1, 5)):
            sample_counts[rng.randrange(15)] += 1
        assert board_minimax_wins(counts_to_board_state(sample_counts), False) == alice_wins_closed_form(sample_counts)


def format_case(rows):
    return f"{len(rows)}\n" + "".join(" ".join(str(v) for v in row) + "\n" for row in rows)


def zero_row():
    return [0] * 15


def make_row_with_target(target_half, unit_switches, half_switches, star_parity, rng):
    row = [0] * 15
    row[14] = unit_switches
    for _ in range(half_switches):
        row[rng.choice((2, 3, 4, 5))] += 1
    star_total = rng.randrange(0, 100)
    if (star_total & 1) != star_parity:
        star_total += 1
    row[10 + rng.randrange(4)] = star_total
    current_half = decompose_counts(row)[0]
    diff = target_half - current_half
    while diff >= 4 and row[0] < 100:
        row[0] += 1
        diff -= 4
    while diff <= -4 and row[1] < 100:
        row[1] += 1
        diff += 4
    while diff > 0 and row[6] < 100:
        row[6] += 1
        diff -= 1
    while diff < 0 and row[8] < 100:
        row[8] += 1
        diff += 1
    if diff > 0 and row[7] + diff <= 100:
        row[7] += diff
        diff = 0
    if diff < 0 and row[9] - diff <= 100:
        row[9] -= diff
        diff = 0
    assert diff == 0 and all(0 <= v <= 100 for v in row)
    return row


def make_random_block(rng, per_seed):
    rows = []
    for idx in range(per_seed):
        mode = idx % 4
        if mode == 0:
            rows.append([rng.randint(0, 100) for _ in range(15)])
        elif mode == 1:
            unit_switches = rng.randint(0, 10)
            half_switches = rng.randint(0, 10)
            star_parity = rng.randint(0, 1)
            gain = (1 if (half_switches & 1) else 2) if (unit_switches & 1) else (1 if (half_switches & 1) else 0)
            target_half = -gain + rng.randint(-2, 2)
            rows.append(make_row_with_target(target_half, unit_switches, half_switches, star_parity, rng))
        elif mode == 2:
            rows.append([rng.choice((0, 0, 0, 1, 2)) for _ in range(15)])
        else:
            rows.append([rng.choice((0, 1, 99, 100)) for _ in range(15)])
    return format_case(rows)


def make_exhaustive():
    cases = []
    reps = (0, 1, 2, 4, 6, 8, 10, 14)
    rows_small = []
    for mask in range(1, 1 << 5):
        row = zero_row()
        for bit, shape_idx in enumerate((2, 4, 6, 10, 14)):
            if mask & (1 << bit):
                row[shape_idx] = 1
        rows_small.append(row)
    cases.append(("rep_subsets", format_case(rows_small)))

    rows_pairs = []
    for first_idx in range(15):
        for second_idx in range(first_idx, 15):
            row = zero_row()
            row[first_idx] += 1
            row[second_idx] += 1
            rows_pairs.append(row)
    cases.append(("all_pairs", format_case(rows_pairs)))

    rows_switches = []
    for unit_switches in range(4):
        for half_switches in range(4):
            for star_parity in (0, 1):
                for offset in (-2, -1, 0, 1, 2):
                    gain = (1 if (half_switches & 1) else 2) if (unit_switches & 1) else (1 if (half_switches & 1) else 0)
                    row = zero_row()
                    row[14] = unit_switches
                    row[2] = half_switches
                    row[10] = star_parity
                    need_half = (-gain + offset) + half_switches
                    if need_half >= 0:
                        row[6] = need_half
                    else:
                        row[8] = -need_half
                    rows_switches.append(row)
    cases.append(("switch_grid", format_case(rows_switches)))

    rows_neg = []
    for shape_idx in reps:
        row = zero_row()
        row[shape_idx] = 2
        rows_neg.append(row)
    cases.append(("rep_doubles", format_case(rows_neg)))
    return cases


def build_suite():
    verify_oracles()
    suite = Suite(
        "TETRISGM",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=1200000,
        max_output_bytes=340000,
    )

    suite.sample(
        "3\n"
        "5 4 0 0 0 0 0 0 0 0 0 0 0 0 0\n"
        "5 5 0 0 0 0 0 0 0 0 0 0 0 0 0\n"
        "100 100 0 0 0 0 0 0 0 0 0 2 1 0 0\n"
    )

    suite.add("02_tiny", "zero_cases", "0\n")
    suite.add("02_tiny", "all_zero_board", format_case([zero_row()]))
    for shape_idx in range(15):
        row = zero_row()
        row[shape_idx] = 1
        suite.add("02_tiny", f"single_{shape_idx + 1:02d}", format_case([row]))

    boundary_rows = [
        [100 if i == shape_idx else 0 for i in range(15)]
        for shape_idx in range(15)
    ]
    boundary_rows.append([100] * 15)
    boundary_rows.append([1] * 15)
    suite.add("03_boundary", "max_single_and_all", format_case(boundary_rows))

    tie_rows = []
    rng_tie = random.Random(10101)
    for unit_parity in (0, 1):
        for half_parity in (0, 1):
            for star_parity in (0, 1):
                for offset in (-1, 0, 1):
                    unit_switches = 98 + unit_parity
                    half_switches = 98 + half_parity
                    gain = (1 if half_parity else 2) if unit_parity else (1 if half_parity else 0)
                    target_half = -gain + offset
                    row = zero_row()
                    row[14] = unit_switches
                    row[2] = 24 + half_parity
                    row[3] = 25
                    row[4] = 25
                    row[5] = 24
                    row[10] = 98 + star_parity
                    diff = target_half - decompose_counts(row)[0]
                    if diff > 0:
                        row[6] = diff
                    elif diff < 0:
                        row[8] = -diff
                    tie_rows.append(row)
    suite.add("03_boundary", "high_count_ties", format_case(tie_rows))

    structured_rows = [
        list(range(1, 16)),
        list(range(15, 0, -1)),
        [50 if i % 2 == 0 else 0 for i in range(15)],
        [50 if i % 2 == 1 else 0 for i in range(15)],
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 100, 100, 100, 100, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 100, 100, 100, 99, 0],
        [0, 0, 100, 100, 100, 100, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 100, 100, 100, 99, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 100, 100, 100, 100, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 99, 100, 100, 100, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 100, 100, 100, 99, 0, 0, 0, 0, 0],
        [100, 100, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 100],
        [100, 100, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 99],
        [100, 100, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 100],
        [100, 100, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 99],
    ]
    suite.add("04_structured", "patterns", format_case(structured_rows))

    adv_rows = []
    for unit_switches in (0, 1, 2, 3, 99, 100):
        for half_switches in (0, 1, 2, 3, 99, 100):
            for star_parity in (0, 1):
                gain = (1 if (half_switches & 1) else 2) if (unit_switches & 1) else (1 if (half_switches & 1) else 0)
                for delta_off in (-1, 0, 1):
                    target = -gain + delta_off
                    adv_rows.append(make_row_with_target(target, unit_switches, half_switches, star_parity, rng_tie))
    suite.add("05_adversarial", "exact_zero_boundaries", format_case(adv_rows))

    suite.random_cases(make_random_block, seeds=32, per_seed=60)
    suite.exhaustive_cases(make_exhaustive)

    max_in_rows = [[100] * 15 for _ in range(20000)]
    suite.add("08_max_input", "all_hundreds_20k", format_case(max_in_rows))

    max_out_row = [100] + [0] * 14
    max_out_rows = [max_out_row for _ in range(20000)]
    suite.add("09_max_output", "all_alice_20k", format_case(max_out_rows))

    format_text = (
        "\n\n   4  \n\n"
        "  5   4 0 0 0 0 0 0 0 0 0 0 0 0 0   \n\n\n"
        "5 5   0 0 0 0 0 0 0 0 0 0 0 0 0\n"
        "  0  0  0  0  0  0  0  0  0  0  0  1  0  0  0 \n"
        "0 0 0 0 0 0 0 0 0 0 0 0 0 0 0\n\n"
    )
    suite.add("10_format", "blank_and_spare_spaces", format_text)

    state_rows = [
        [100, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 100, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        zero_row(),
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0],
        zero_row(),
        [0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
        zero_row(),
        [0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1],
        zero_row(),
        [0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0],
    ] * 4
    suite.add("11_state", "repeated_resets", format_case(state_rows))

    numeric_rows = [
        [100, 0, 0, 0, 100, 100, 100, 100, 0, 0, 100, 100, 100, 100, 100],
        [0, 100, 100, 100, 0, 0, 0, 0, 100, 100, 100, 100, 100, 100, 100],
        [0, 100, 100, 100, 0, 0, 0, 0, 100, 100, 99, 100, 100, 100, 99],
        [100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 0, 0, 0, 0, 0],
        [100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 99, 100],
        [100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 99, 99],
        [100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 99],
        [100, 100, 99, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 99, 99],
        [100, 100, 99, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100],
        [100, 100, 99, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 99, 100],
    ]
    suite.add("12_numeric", "extremes", format_case(numeric_rows))

    cycle_rows = adv_rows[:200]
    long_run_rows = [cycle_rows[idx % len(cycle_rows)] for idx in range(20000)]
    suite.add("13_long_run", "boundary_cycle_20k", format_case(long_run_rows))

    extreme_rng = random.Random(20269513)
    extreme_rows = [
        [extreme_rng.randint(96, 100) for _ in range(15)]
        for _ in range(20000)
    ]
    suite.add("14_extreme", "near_max_20k", format_case(extreme_rows))

    envelope_text = (
        "004\r\n"
        "005\t004\t000\t000\t000\t000\t000\t000\t000\t000\t000\t000\t000\t000\t000  \r\n"
        "005\t005\t000\t000\t000\t000\t000\t000\t000\t000\t000\t000\t000\t000\t000\r\n"
        "100 100 000 000 000 000 000 000 000 000 000 002 001 000 000\r\n"
        "000 000 001 000 000 000 000 000 000 000 000 000 000 000 000"
    )
    suite.add("15_envelope", "crlf_tabs_leading_zeros_no_eof_nl", envelope_text, expected=oracle(envelope_text), raw=True)

    suite.skip("16_recursion", "The closed-form solution uses constant-space arithmetic with no recursion or stack chains.")
    suite.skip("17_memory", "Each test case uses 15 scalar counters and constant working memory beyond the I/O buffers.")
    suite.skip("18_precision", "All game values are exact multiples of 1/2 doubled to integers with no floating point.")
    suite.skip("19_collision", "No hash tables, maps, or key-lookup structures are used anywhere in the solution.")

    trap_rows = [
        [0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0],
        [0, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1],
        [0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 0, 0, 0, 1],
        [0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 1, 0, 0, 0, 1],
        [0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1],
        [0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
        [0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1],
        [0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 2],
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2],
        [0, 0, 1, 1, 1, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0],
        [0, 0, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    ]
    suite.add("20_heuristic_trap", "hot_switches_and_star_parity", format_case(trap_rows))

    suite.write()


if __name__ == "__main__":
    build_suite()
