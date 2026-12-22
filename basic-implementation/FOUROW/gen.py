#!/usr/bin/env python3
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOOLS = ROOT.parents[1] / "skills" / "spoj" / "tools"
sys.path.insert(0, str(TOOLS))
from spoj_hardcases import Suite

DIRS = ((0, 1), (1, 0), (1, 1), (1, -1))


def find_winning_cells(cols, target):
    marks = set()
    for r in range(6):
        for c in range(7):
            if r >= len(cols[c]) or cols[c][r] != target:
                continue
            for dr, dc in DIRS:
                cells = []
                for k in range(4):
                    nr = r + k * dr
                    nc = c + k * dc
                    if 0 <= nr < 6 and 0 <= nc < 7 and nr < len(cols[nc]) and cols[nc][nr] == target:
                        cells.append((nr, nc))
                    else:
                        break
                if len(cells) == 4:
                    marks.update(cells)
    return marks


def eval_moves(game_num, moves):
    cols = [[] for _ in range(7)]
    invalid = False
    winner = None
    for idx, ch in enumerate(moves):
        col = ord(ch) - ord("1")
        if invalid or winner is not None or len(cols[col]) >= 6:
            invalid = True
            break
        player = "x" if idx % 2 == 0 else "o"
        cols[col].append(player)
        if find_winning_cells(cols, player):
            winner = player
    if invalid:
        return [f"Game #{game_num} is invalid."]
    if winner is not None:
        who = "first" if winner == "x" else "second"
        marks = find_winning_cells(cols, winner)
        upper = winner.upper()
        lines = [f"Game #{game_num} is over. The {who} player won.", "-------"]
        for r in range(5, -1, -1):
            row_chars = []
            has_chip = False
            for c in range(7):
                if r < len(cols[c]):
                    has_chip = True
                    row_chars.append(upper if (r, c) in marks else cols[c][r])
                else:
                    row_chars.append(" ")
            if has_chip:
                lines.append("".join(row_chars))
        lines.append("-------")
        return lines
    total = sum(len(col) for col in cols)
    if total == 42:
        return [f"Game #{game_num} is over. There is no winner."]
    return [f"Game #{game_num} is not over, yet."]


def oracle(text):
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    idx = 0
    while idx < len(lines) and lines[idx].strip() == "":
        idx += 1
    t = int(lines[idx].strip())
    idx += 1
    out = []
    for tc in range(1, t + 1):
        while idx < len(lines) and lines[idx].strip() == "":
            idx += 1
        line = lines[idx]
        idx += 1
        m = re.search(r"#\s*(\d+)\s*:(.*)", line)
        game_num = int(m.group(1))
        moves = "".join(ch for ch in m.group(2) if "1" <= ch <= "7")
        out.extend(eval_moves(game_num, moves))
    return "\n".join(out) + "\n"


def format_case(games, sep=": ", end="\n"):
    parts = [str(len(games))]
    for i, mv in enumerate(games, 1):
        parts.append(f"Game #{i}{sep}{mv}")
    return end.join(parts) + end


def classify_moves(moves):
    cols = [[] for _ in range(7)]
    winner = None
    for idx, ch in enumerate(moves):
        col = ord(ch) - ord("1")
        if winner is not None or len(cols[col]) >= 6:
            return "invalid"
        player = "x" if idx % 2 == 0 else "o"
        cols[col].append(player)
        if find_winning_cells(cols, player):
            winner = player
    if winner is not None:
        return winner
    if len(moves) == 42:
        return "draw"
    return "open"


def make_draw_moves(rng):
    while True:
        cols = [[] for _ in range(7)]
        moves = []
        ok = True
        for step in range(42):
            player = "x" if step % 2 == 0 else "o"
            candidates = [c for c in range(7) if len(cols[c]) < 6]
            rng.shuffle(candidates)
            chosen = None
            for c in candidates:
                cols[c].append(player)
                if not find_winning_cells(cols, player):
                    chosen = c
                    break
                cols[c].pop()
            if chosen is None:
                ok = False
                break
            moves.append(str(chosen + 1))
        if ok:
            return "".join(moves)


def make_full_second_win(rng):
    while True:
        cols = [[] for _ in range(7)]
        moves = []
        ok = True
        for step in range(42):
            player = "x" if step % 2 == 0 else "o"
            candidates = [c for c in range(7) if len(cols[c]) < 6]
            rng.shuffle(candidates)
            chosen = None
            if step == 41:
                for c in candidates:
                    cols[c].append(player)
                    if find_winning_cells(cols, player):
                        chosen = c
                        break
                    cols[c].pop()
            else:
                for c in candidates:
                    cols[c].append(player)
                    if not find_winning_cells(cols, player):
                        chosen = c
                        break
                    cols[c].pop()
            if chosen is None:
                ok = False
                break
            moves.append(str(chosen + 1))
        if ok and len(moves) == 42:
            return "".join(moves)


def make_full_first_win(rng):
    while True:
        cols = [[] for _ in range(7)]
        moves = []
        ok = True
        for step in range(41):
            player = "x" if step % 2 == 0 else "o"
            candidates = [c for c in range(7) if len(cols[c]) < 6]
            rng.shuffle(candidates)
            chosen = None
            if step == 40:
                for c in candidates:
                    cols[c].append(player)
                    if find_winning_cells(cols, player):
                        chosen = c
                        break
                    cols[c].pop()
            else:
                for c in candidates:
                    cols[c].append(player)
                    if not find_winning_cells(cols, player):
                        chosen = c
                        break
                    cols[c].pop()
            if chosen is None:
                ok = False
                break
            moves.append(str(chosen + 1))
        if ok and len(moves) == 41:
            return "".join(moves)


def make_random_game(rng):
    kind = rng.randint(0, 9)
    cols = [[] for _ in range(7)]
    moves = []
    winner = None
    target_len = rng.randint(0, 42)
    if kind <= 6:
        for step in range(target_len):
            candidates = [c for c in range(7) if len(cols[c]) < 6]
            if not candidates:
                break
            c = rng.choice(candidates)
            player = "x" if step % 2 == 0 else "o"
            cols[c].append(player)
            moves.append(str(c + 1))
            if find_winning_cells(cols, player):
                winner = player
                if kind == 0 and step + 1 < 42:
                    extra = rng.randint(1, min(3, 42 - step - 1))
                    for _ in range(extra):
                        moves.append(str(rng.randint(1, 7)))
                break
    elif kind == 7:
        for step in range(min(target_len, 41)):
            c = rng.randint(0, 6)
            moves.append(str(c + 1))
            if len(cols[c]) >= 6:
                break
            cols[c].append("x" if step % 2 == 0 else "o")
    elif kind == 8:
        c = rng.randint(1, 7)
        alt = 1 if c != 1 else 2
        seq = [c, alt] * 3 + [c]
        moves = [str(x) for x in seq]
    else:
        col = rng.randint(1, 7)
        other = 1 if col != 1 else 2
        for _ in range(6):
            moves.append(str(col))
        moves.append(str(col))
        if len(moves) < 42:
            moves.append(str(other))
    return "".join(moves)


def make_five_in_row_horiz(player_first=True):
    prefix = "" if player_first else "7"
    return prefix + "112244553"


def make_seven_in_row_horiz():
    return "1122335566774"


def make_cross_win():
    return "434343122332155665764"


def find_multi_line_wins():
    rng = random.Random(1337)
    found = {}
    for _ in range(20000):
        if "multi_x" in found and "multi_o" in found and "five_x" in found:
            break
        cols = [[] for _ in range(7)]
        moves = []
        for step in range(42):
            avail = [c for c in range(7) if len(cols[c]) < 6]
            c = rng.choice(avail)
            player = "x" if step % 2 == 0 else "o"
            cols[c].append(player)
            moves.append(str(c + 1))
            marks = find_winning_cells(cols, player)
            if marks:
                if len(marks) >= 7 and player == "x" and "multi_x" not in found:
                    found["multi_x"] = "".join(moves)
                if len(marks) >= 7 and player == "o" and "multi_o" not in found:
                    found["multi_o"] = "".join(moves)
                if len(marks) == 5 and player == "x" and "five_x" not in found:
                    found["five_x"] = "".join(moves)
                break
    return found


def find_five_diag():
    rng = random.Random(4242)
    for _ in range(50000):
        c_list = [[] for _ in range(7)]
        mv = []
        for step in range(42):
            avail = [c for c in range(7) if len(c_list[c]) < 6]
            c = rng.choice(avail)
            player = "x" if step % 2 == 0 else "o"
            c_list[c].append(player)
            mv.append(str(c + 1))
            marks = find_winning_cells(c_list, player)
            if marks:
                if len(marks) == 5:
                    rs = {r for r, _ in marks}
                    cs = {c0 for _, c0 in marks}
                    if len(rs) == 5 and len(cs) == 5:
                        return "".join(mv)
                break
    return "1223433544465555"


def find_top_row_win():
    rng = random.Random(9001)
    for _ in range(50000):
        c_list = [[] for _ in range(7)]
        mv = []
        for step in range(42):
            avail = [c for c in range(7) if len(c_list[c]) < 6]
            c = rng.choice(avail)
            player = "x" if step % 2 == 0 else "o"
            c_list[c].append(player)
            mv.append(str(c + 1))
            marks = find_winning_cells(c_list, player)
            if marks:
                if all(r == 5 for r, _ in marks):
                    return "".join(mv)
                break
    return "1111122222333334"


def find_six_horiz():
    return "11223355664"


def build_suite():
    suite = Suite(
        "FOUROW",
        oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=5241,
        max_output_bytes=10386,
    )

    sample_text = (
        "2\n"
        "Game #1: 2143563445575\n"
        "Game #2: 123456\n"
    )
    sample_expected = (
        "Game #1 is over. The first player won.\n"
        "-------\n"
        "    X  \n"
        "   Xx  \n"
        "  Xoo  \n"
        "oXoxxoo\n"
        "-------\n"
        "Game #2 is not over, yet.\n"
    )
    assert oracle(sample_text) == sample_expected
    assert oracle(format_case([make_seven_in_row_horiz()])).count("X") == 7
    assert "is invalid." in oracle(format_case(["1111111"]))
    assert "is invalid." in oracle(format_case(["12121213"]))

    suite.sample(sample_text)

    suite.add("02_tiny", "empty_moves", format_case([""]))
    suite.add("02_tiny", "one_move", format_case(["1"]))
    suite.add("02_tiny", "one_move_right", format_case(["7"]))
    suite.add("02_tiny", "six_moves", format_case(["123456"]))
    suite.add("02_tiny", "min_x_win", format_case(["1212121"]))
    suite.add("02_tiny", "min_o_win", format_case(["12121232"]))

    rng_fixed = random.Random(20260405)
    draw_a = make_draw_moves(rng_fixed)
    draw_b = make_draw_moves(rng_fixed)
    assert classify_moves(draw_a) == "draw"
    win_p2_full = make_full_second_win(rng_fixed)
    assert classify_moves(win_p2_full) == "o"
    win_p1_full = make_full_first_win(rng_fixed)
    assert classify_moves(win_p1_full) == "x"

    suite.add("03_boundary", "draw_42", format_case([draw_a]))
    suite.add("03_boundary", "open_41", format_case([draw_b[:41]]))
    suite.add("03_boundary", "x_win_41", format_case([win_p1_full]))
    suite.add("03_boundary", "o_win_42", format_case([win_p2_full]))
    suite.add("03_boundary", "col_overflow_1", format_case(["1212131314141"]))
    suite.add("03_boundary", "post_win_42", format_case([win_p1_full + "1"]))
    assert classify_moves("111111") == "open"
    suite.add("03_boundary", "exact_col_6", format_case(["111111"]))
    suite.add("03_boundary", "post_win_col_overflow", format_case(["121212111"]))

    multi = find_multi_line_wins()
    five_diag = find_five_diag()
    top_win = find_top_row_win()
    assert classify_moves(five_diag) in ("x", "o")
    assert classify_moves(top_win) in ("x", "o")
    suite.add("04_structured", "five_horiz_x", format_case([make_five_in_row_horiz(True)]))
    suite.add("04_structured", "five_horiz_o", format_case([make_five_in_row_horiz(False)]))
    suite.add("04_structured", "six_horiz_x", format_case([find_six_horiz()]))
    suite.add("04_structured", "seven_horiz_x", format_case([make_seven_in_row_horiz()]))
    suite.add("04_structured", "vert_edges", format_case(["1212121", "7676767", "17273747"]))
    suite.add("04_structured", "multi_line_wins", format_case([
        multi["multi_x"],
        multi["multi_o"],
        multi["five_x"],
        five_diag,
    ]))
    suite.add("04_structured", "top_row_win", format_case([top_win]))

    suite.add("05_adversarial", "overflow_both_edges", format_case([
        "112112112",
        "776776776",
        "4444444",
    ]))
    suite.add("05_adversarial", "win_and_overflow", format_case([
        "12121217777777",
        "11223344444444",
    ]))
    suite.add("05_adversarial", "late_wins_mix", format_case([
        make_full_second_win(rng_fixed) for _ in range(10)
    ] + [
        make_full_first_win(rng_fixed) + "7" for _ in range(10)
    ]))
    suite.add("05_adversarial", "mirrors_and_diags", format_case([
        "12234334454",
        "76654554434",
        "2143563445575",
        "6745325443313",
    ]))

    def make_random_block(rng, per_seed):
        count = max(1, min(99, per_seed))
        return format_case([make_random_game(rng) for _ in range(count)])

    suite.random_cases(make_random_block, seeds=32, per_seed=60)

    suite.add("07_exhaustive", "all_len1", format_case([str(c) for c in range(1, 8)]))
    suite.add("07_exhaustive", "all_len2", format_case([
        f"{a}{b}" for a in range(1, 8) for b in range(1, 8)
    ]))
    suite.add("07_exhaustive", "all_vert_x_wins", format_case([
        f"{c}{1 if c != 1 else 2}{c}{1 if c != 1 else 2}{c}{1 if c != 1 else 2}{c}"
        for c in range(1, 8)
    ]))
    suite.add("07_exhaustive", "all_horiz_x_wins", format_case([
        f"{s}{s}{s+1}{s+1}{s+2}{s+2}{s+3}" for s in range(1, 5)
    ]))

    max_in_games = [make_draw_moves(rng_fixed) if i % 3 == 0 else (
        make_full_second_win(rng_fixed) if i % 3 == 1 else make_full_first_win(rng_fixed) + "1"
    ) for i in range(99)]
    suite.add("08_max_input", "t99_len42", format_case(max_in_games))

    full_p2_games = [make_full_second_win(rng_fixed) for _ in range(99)]
    suite.add("09_max_output", "t99_second_wins_full", format_case(full_p2_games))

    suite.add("10_format", "blank_lines_spaces", (
        "\n\n3\n\n"
        "Game #1:   2143563445575   \n\n"
        "Game #2: 1 2 3 4 5 6\n"
        "Game #3:\n"
    ))
    suite.add("10_format", "no_space_after_colon", format_case([
        "2143563445575",
        "123456",
        "",
        "1212121",
    ], sep=":"))

    state_games = []
    for i in range(99):
        mod = i % 9
        if mod == 0:
            state_games.append("1111111")
        elif mod == 1:
            state_games.append(make_seven_in_row_horiz())
        elif mod == 2:
            state_games.append("")
        elif mod == 3:
            state_games.append(draw_a)
        elif mod == 4:
            state_games.append(win_p2_full)
        elif mod == 5:
            state_games.append("12121213")
        elif mod == 6:
            state_games.append(multi["multi_x"])
        elif mod == 7:
            state_games.append("4")
        else:
            state_games.append(multi["multi_o"])
    suite.add("11_state", "mixed_t99", format_case(state_games))

    suite.add("12_numeric", "t99_transition", format_case([
        str((i % 7) + 1) for i in range(99)
    ]))
    suite.add("12_numeric", "edge_cols_full", format_case([
        "1" * 6 + "7" * 6 + "2" * 6 + "6" * 6 + "3" * 6 + "5" * 6 + "4" * 6,
        "7" * 6 + "1" * 6,
        "171717171717",
    ]))

    long_run_games = []
    for i in range(99):
        if i % 2 == 0:
            long_run_games.append(make_draw_moves(rng_fixed))
        else:
            long_run_games.append(make_full_first_win(rng_fixed))
    suite.add("13_long_run", "t99_draws_and_late_wins", format_case(long_run_games))

    extreme_games = [make_full_second_win(rng_fixed) for _ in range(99)]
    suite.add("14_extreme", "t99_max_both", format_case(extreme_games))

    crlf_text = format_case(["2143563445575", "123456", win_p2_full], sep=":\t", end="\r\n")
    suite.add("15_envelope", "crlf_tabs", crlf_text, expected=oracle(crlf_text), raw=True)

    no_eof_nl = "2\nGame #1: 2143563445575\nGame #2: 12121232"
    suite.add("15_envelope", "no_eof_newline", no_eof_nl, expected=oracle(no_eof_nl), raw=True)

    suite.skip("16_recursion", "FOUROW has a fixed 6x7 board with at most 42 moves and requires no recursion or deep chain traversal.")
    suite.skip("17_memory", "FOUROW operates on a constant 6x7 grid per game with t < 100, so memory stays tiny and fixed.")
    suite.skip("18_precision", "FOUROW uses only exact board characters and small integer indices up to 99 with no floating-point arithmetic.")
    suite.skip("19_collision", "FOUROW performs direct grid simulation over seven slots and requires no hashing or keyed lookup tables.")
    suite.skip("20_heuristic_trap", "FOUROW simulates a given move sequence deterministically with no optimization, greedy choice, or heuristic search.")

    report = suite.write()
    print(f"generated {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    build_suite()
