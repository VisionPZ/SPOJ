#!/usr/bin/env python3
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_INPUT_BYTES = 2_000_000
MAX_OUTPUT_BYTES = 500_000

SAMPLE_INPUT = (
    "2\n"
    "N N N N N N N N N N N N N N N N N N N N D D D D D D D D N N N N\n"
    "D D D D N N N N D D D D N N N N D D D D N N N N D D D D N N N N "
    "D D D D N N N N D D D D N N N N D D D D D D N N N N N D\n"
)

GAME_TABLE = {
    ("0", "0"): {"N": ("15", "0"), "D": ("0", "15")},
    ("15", "0"): {"N": ("30", "0"), "D": ("15", "15")},
    ("30", "0"): {"N": ("40", "0"), "D": ("30", "15")},
    ("40", "0"): {"N": "WIN_N", "D": ("40", "15")},
    ("0", "15"): {"N": ("15", "15"), "D": ("0", "30")},
    ("15", "15"): {"N": ("30", "15"), "D": ("15", "30")},
    ("30", "15"): {"N": ("40", "15"), "D": ("30", "30")},
    ("40", "15"): {"N": "WIN_N", "D": ("40", "30")},
    ("0", "30"): {"N": ("15", "30"), "D": ("0", "40")},
    ("15", "30"): {"N": ("30", "30"), "D": ("15", "40")},
    ("30", "30"): {"N": ("40", "30"), "D": ("30", "40")},
    ("40", "30"): {"N": "WIN_N", "D": ("40", "40")},
    ("0", "40"): {"N": ("15", "40"), "D": "WIN_D"},
    ("15", "40"): {"N": ("30", "40"), "D": "WIN_D"},
    ("30", "40"): {"N": ("40", "40"), "D": "WIN_D"},
    ("40", "40"): {"N": ("AD", "40"), "D": ("40", "AD")},
    ("AD", "40"): {"N": "WIN_N", "D": ("40", "40")},
    ("40", "AD"): {"N": ("40", "40"), "D": "WIN_D"},
}


def oracle(text):
    lines = text.splitlines()
    if not lines:
        return ""
    header_match = re.search(r"\d+", lines[0])
    if not header_match:
        return ""
    case_count = int(header_match.group(0))
    line_index = 1
    results = []
    for _ in range(case_count):
        game_state = ("0", "0")
        games = {"N": 0, "D": 0}
        tiebreak = None
        winner = None
        while winner is None and line_index < len(lines):
            tokens = re.findall(r"[ND]", lines[line_index])
            line_index += 1
            if not tokens:
                continue
            for player in tokens:
                if tiebreak is not None:
                    tiebreak[player] += 1
                    other = "D" if player == "N" else "N"
                    if tiebreak[player] >= 7 and tiebreak[player] - tiebreak[other] >= 2:
                        games[player] = 7
                        winner = player
                        break
                else:
                    next_state = GAME_TABLE[game_state][player]
                    if next_state in ("WIN_N", "WIN_D"):
                        game_winner = next_state[-1]
                        games[game_winner] += 1
                        game_state = ("0", "0")
                        other = "D" if game_winner == "N" else "N"
                        if games[game_winner] >= 6 and games[game_winner] - games[other] >= 2:
                            winner = game_winner
                            break
                        if games["N"] == 6 and games["D"] == 6:
                            tiebreak = {"N": 0, "D": 0}
                    else:
                        game_state = next_state
        if winner is None:
            break
        loser = "D" if winner == "N" else "N"
        if tiebreak is not None:
            results.append(f"{winner} 7 ({tiebreak[winner]}-{tiebreak[loser]})\n{loser} 6\n")
        else:
            results.append(f"{winner} {games[winner]}\n{loser} {games[loser]}\n")
    return "".join(results)


def format_line(seq, spaced=True, sep=" "):
    return sep.join(seq) if spaced else "".join(seq)


def make_game(winner, pattern="love", deuces=0):
    loser = "D" if winner == "N" else "N"
    if pattern == "love":
        return [winner] * 4
    if pattern == "15":
        return [loser, winner, winner, winner, winner]
    if pattern == "30":
        return [winner, loser, winner, loser, winner, winner]
    if pattern == "deuce":
        base = [winner, loser] * 3
        extra = [winner, loser] * deuces
        return base + extra + [winner, winner]
    raise ValueError(pattern)


def make_set_from_games(game_winners, tb_winner="N", tb_loser_pts=0,
                        tb_mode="normal", game_pattern="love", deuces=0):
    seq = []
    gn, gd = 0, 0
    for w in game_winners:
        seq.extend(make_game(w, game_pattern, deuces))
        if w == "N":
            gn += 1
        else:
            gd += 1
        if (gn >= 6 and gn - gd >= 2) or (gd >= 6 and gd - gn >= 2):
            return seq
        if gn == 6 and gd == 6:
            break
    if gn == 6 and gd == 6:
        loser = "D" if tb_winner == "N" else "N"
        if tb_mode == "normal":
            if tb_loser_pts >= 6:
                seq.extend([tb_winner, loser] * tb_loser_pts)
                seq.extend([tb_winner, tb_winner])
            else:
                seq.extend([loser] * tb_loser_pts)
                seq.extend([tb_winner] * 7)
        elif tb_mode == "comeback":
            seq.extend([loser] * 6)
            seq.extend([tb_winner] * 8)
        elif tb_mode == "alt":
            seq.extend([loser, tb_winner] * tb_loser_pts)
            seq.extend([tb_winner, tb_winner])
    return seq


def make_scoreline(winner, loser_games, tb_loser_pts=0, deuces=0, game_pattern="love"):
    loser = "D" if winner == "N" else "N"
    if loser_games <= 4:
        gw = [winner] * 5 + [loser] * loser_games + [winner]
        return make_set_from_games(gw, game_pattern=game_pattern, deuces=deuces)
    if loser_games == 5:
        gw = [winner, loser] * 5 + [winner, winner]
        return make_set_from_games(gw, game_pattern=game_pattern, deuces=deuces)
    gw = [winner, loser] * 6
    return make_set_from_games(
        gw, tb_winner=winner, tb_loser_pts=tb_loser_pts,
        game_pattern=game_pattern, deuces=deuces
    )


def make_pack(lines, header=None):
    head = str(len(lines)) if header is None else header
    return head + "\n" + "\n".join(lines) + "\n"


def make_random_set(rng):
    games = {"N": 0, "D": 0}
    seq = []
    while True:
        w = "N" if rng.random() < 0.5 else "D"
        l = "D" if w == "N" else "N"
        choice = rng.randrange(5)
        if choice == 0:
            seq.extend([w] * 4)
        elif choice == 1:
            g = [w, w, w, l]
            rng.shuffle(g)
            g.append(w)
            seq.extend(g)
        elif choice == 2:
            g = [w, w, w, l, l]
            rng.shuffle(g)
            g.append(w)
            seq.extend(g)
        elif choice == 3:
            g = [w, l] * 3
            rng.shuffle(g)
            extra = rng.randrange(4)
            for _ in range(extra):
                if rng.random() < 0.5:
                    g.extend([w, l])
                else:
                    g.extend([l, w])
            g.extend([w, w])
            seq.extend(g)
        else:
            pts = {"N": 0, "D": 0}
            while True:
                p = "N" if rng.random() < 0.5 else "D"
                o = "D" if p == "N" else "N"
                seq.append(p)
                pts[p] += 1
                if pts[p] >= 4 and pts[p] - pts[o] >= 2:
                    w = p
                    break
        games[w] += 1
        if games["N"] >= 6 and games["N"] - games["D"] >= 2:
            return seq
        if games["D"] >= 6 and games["D"] - games["N"] >= 2:
            return seq
        if games["N"] == 6 and games["D"] == 6:
            pts = {"N": 0, "D": 0}
            if rng.random() < 0.15:
                lead_first = rng.choice(("N", "D"))
                other = "D" if lead_first == "N" else "N"
                seq.extend([lead_first] * 6)
                pts[lead_first] = 6
                if rng.random() < 0.5:
                    seq.extend([other] * 6)
                    pts[other] = 6
            while True:
                p = "N" if rng.random() < 0.5 else "D"
                o = "D" if p == "N" else "N"
                seq.append(p)
                pts[p] += 1
                if pts[p] >= 7 and pts[p] - pts[o] >= 2:
                    return seq


def make_random_block(rng, per_seed):
    lines = []
    for _ in range(per_seed):
        seq = make_random_set(rng)
        spaced = rng.random() < 0.7
        lines.append(format_line(seq, spaced=spaced))
    return make_pack(lines)


def make_exhaustive():
    cases = []
    for bitmask in range(32):
        game_winners = [("N" if (bitmask >> bit) & 1 else "D") for bit in range(5)]
        seq = make_set_from_games(game_winners + ["N", "N", "N", "D", "D", "D", "N", "N"],
                                  tb_winner="N", tb_loser_pts=bitmask % 8, game_pattern="15")
        cases.append((f"m{bitmask:02d}", make_pack([format_line(seq, spaced=False)])))
    return cases


def verify_oracle():
    assert oracle(SAMPLE_INPUT) == "N 6\nD 2\nD 7 (7-5)\nN 6\n"
    assert oracle("1\n" + "N" * 24 + "\n") == "N 6\nD 0\n"
    seven_five = make_scoreline("D", 5)
    assert oracle("1\n" + " ".join(seven_five) + "\n") == "D 7\nN 5\n"
    ten_eight = make_scoreline("N", 6, tb_loser_pts=8)
    assert oracle("1\n" + " ".join(ten_eight) + "\n") == "N 7 (10-8)\nD 6\n"


def main():
    verify_oracle()
    suite = Suite(
        "RAFANOLE",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample(SAMPLE_INPUT)

    suite.add("02_tiny", "love_n_spaced", make_pack([format_line(["N"] * 24)]))
    suite.add("02_tiny", "love_d_spaced", make_pack([format_line(["D"] * 24)]))
    suite.add("02_tiny", "love_n_compact", make_pack([format_line(["N"] * 24, spaced=False)]))
    suite.add("02_tiny", "love_d_compact", make_pack([format_line(["D"] * 24, spaced=False)]))

    boundary_lines = []
    for winner in ("N", "D"):
        for loser_games in range(6):
            boundary_lines.append(format_line(make_scoreline(winner, loser_games)))
        for tb_loser in (0, 1, 2, 3, 4, 5, 6, 7, 8, 10):
            boundary_lines.append(format_line(make_scoreline(winner, 6, tb_loser_pts=tb_loser)))
    suite.add("03_boundary", "all_scorelines", make_pack(boundary_lines))

    game_point_lines = []
    for winner in ("N", "D"):
        for pattern in ("love", "15", "30"):
            game_point_lines.append(format_line(make_scoreline(winner, 3, game_pattern=pattern)))
        for deuces in (0, 1, 2, 5):
            game_point_lines.append(format_line(make_scoreline(winner, 4, game_pattern="deuce", deuces=deuces)))
    suite.add("03_boundary", "game_points_deuce", make_pack(game_point_lines))

    structured_lines = [
        format_line(make_set_from_games(["N"] * 5 + ["D"] * 7)),
        format_line(make_set_from_games(["D"] * 5 + ["N"] * 6 + ["D", "N"], tb_winner="N", tb_mode="comeback")),
        format_line(make_set_from_games(["N", "D"] * 6, tb_winner="D", tb_mode="comeback")),
        format_line(make_set_from_games(["N", "D"] * 6, tb_winner="N", tb_loser_pts=25, tb_mode="alt")),
        format_line(make_set_from_games(["D", "N"] * 6, tb_winner="D", tb_loser_pts=25, tb_mode="alt")),
        format_line(make_set_from_games(["N", "D"] * 5 + ["N", "N"], game_pattern="deuce", deuces=3)),
        format_line(make_set_from_games(["D", "N"] * 5 + ["D", "D"], game_pattern="deuce", deuces=3)),
    ]
    suite.add("04_structured", "comebacks_and_alternating", make_pack(structured_lines))

    deuce_marathon = ["N"] * 20 + ["N", "D"] * 100_000 + ["N", "N"]
    six_six_games = []
    for w in ["N", "D"] * 6:
        six_six_games.extend(make_game(w))
    tb_seq = six_six_games + ["N", "D"] * 50_000 + ["D", "D"]
    trailing_noise = ["N"] * 24 + ["D"] * 50 + ["N"] * 30
    suite.add("05_adversarial", "deuce_marathon", make_pack([format_line(deuce_marathon, spaced=False)]))
    suite.add("05_adversarial", "tiebreak_marathon", make_pack([format_line(tb_seq, spaced=False)]))
    suite.add("05_adversarial", "trailing_after_win", make_pack([
        format_line(trailing_noise),
        format_line(make_scoreline("D", 6, tb_loser_pts=6) + ["N"] * 40),
        format_line(make_scoreline("N", 5) + ["D"] * 25),
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive)

    spaced_love_n = format_line(["N"] * 24, spaced=True)
    spaced_love_d = format_line(["D"] * 24, spaced=True)
    max_in_count = 40_000
    max_in_lines = [spaced_love_n if i % 2 == 0 else spaced_love_d for i in range(max_in_count)]
    suite.add("08_max_input", "spaced_40000_sets", make_pack(max_in_lines))

    compact_love_n = format_line(["N"] * 24, spaced=False)
    compact_love_d = format_line(["D"] * 24, spaced=False)
    max_out_count = 62_500
    max_out_lines = [compact_love_n if i % 2 == 0 else compact_love_d for i in range(max_out_count)]
    suite.add("09_max_output", "compact_62500_sets", make_pack(max_out_lines))

    format_text = (
        "4   \r\n"
        "\r\n"
        "  " + format_line(["N"] * 24, sep="   ") + "   \r\n"
        "\n"
        "\t" + format_line(make_scoreline("D", 5), sep="\t") + "\t\n"
        "\r\n"
        "   " + format_line(make_scoreline("N", 6, tb_loser_pts=5), spaced=False) + "\r\n"
        + format_line(make_scoreline("D", 6, tb_loser_pts=9), sep="  ") + "\n"
    )
    suite.add("10_format", "blanks_tabs_crlf_spaces", format_text, raw=True, expected=oracle(format_text))

    state_mix = [
        format_line(make_scoreline("N", 6, tb_loser_pts=7)),
        format_line(["D"] * 24),
        format_line(make_scoreline("N", 5)),
        format_line(make_scoreline("D", 6, tb_loser_pts=0)),
        format_line(make_scoreline("N", 4, game_pattern="deuce", deuces=4)),
        format_line(make_scoreline("D", 6, tb_loser_pts=12)),
    ] * 10
    suite.add("11_state", "mixed_repeated_blocks", make_pack(state_mix))

    numeric_lines = [
        format_line(make_scoreline("N", 6, tb_loser_pts=7)),
        format_line(make_scoreline("D", 6, tb_loser_pts=8)),
        format_line(make_scoreline("N", 6, tb_loser_pts=97)),
        format_line(make_scoreline("D", 6, tb_loser_pts=98)),
        format_line(make_scoreline("N", 6, tb_loser_pts=997)),
        format_line(make_scoreline("D", 6, tb_loser_pts=998)),
        format_line(make_scoreline("N", 6, tb_loser_pts=9998)),
        format_line(make_scoreline("D", 6, tb_loser_pts=99998)),
    ]
    suite.add("12_numeric", "tiebreak_digit_boundaries", make_pack(numeric_lines))

    long_deuce_seq = ["N"] * 20 + ["N", "D"] * 450_000 + ["N", "N"]
    suite.add("13_long_run", "single_900k_deuce_set", make_pack([format_line(long_deuce_seq, spaced=True)]))
    tb_base = format_line(make_set_from_games(["N", "D"] * 6, tb_winner="N", tb_loser_pts=5), spaced=True)
    tb_alt = format_line(make_set_from_games(["D", "N"] * 6, tb_winner="D", tb_loser_pts=8), spaced=True)
    long_tb_lines = [tb_base if i % 2 == 0 else tb_alt for i in range(15_000)]
    suite.add("13_long_run", "15000_tiebreak_sets", make_pack(long_tb_lines))

    extreme_lines = []
    extreme_lines.append(format_line(["N", "D"] * 3 + ["N", "D"] * 100_000 + ["D", "D"] + ["N"] * 20 + ["D"] * 28, spaced=False))
    extreme_lines.append(format_line(make_scoreline("N", 6, tb_loser_pts=10_000), spaced=False))
    extreme_lines.append(format_line(make_scoreline("D", 6, tb_loser_pts=10_000), spaced=False))
    base_75_n = format_line(make_scoreline("N", 5, game_pattern="deuce", deuces=1), spaced=False)
    base_75_d = format_line(make_scoreline("D", 5, game_pattern="deuce", deuces=1), spaced=False)
    for i in range(10_000):
        extreme_lines.append(base_75_n if i % 2 == 0 else base_75_d)
    suite.add("14_extreme", "combined_deuce_tb_volume", make_pack(extreme_lines))

    no_newline_text = (
        "0003   \r\n"
        "\r\n"
        "\t" + format_line(["N"] * 24, spaced=False) + "   \r\n"
        + format_line(make_scoreline("D", 5), sep="\t") + "\r\n"
        + format_line(make_scoreline("N", 6, tb_loser_pts=6), spaced=False)
    )
    suite.add("15_envelope", "no_eof_nl_leading_zeros", no_newline_text, raw=True, expected=oracle(no_newline_text))

    huge_single_token = format_line(six_six_games) + " " + "".join(["N", "D"] * 250_000 + ["N", "N"])
    suite.add("15_envelope", "huge_single_token_tb", make_pack([huge_single_token]))

    suite.skip(
        "16_recursion",
        "Pure iterative state machine with zero recursion; the statement describes flat sequential volleys with no nested or tree structure.",
    )

    memory_lines = format_line(["N"] * 20 + ["D", "N"] * 475_000 + ["N", "N"], spaced=True)
    suite.add("17_memory", "single_1_9mb_line", make_pack([memory_lines]))

    suite.skip(
        "18_precision",
        "All scores are exact integers counting games and points (15, 30, 40, tiebreak counts); the statement involves zero floating-point arithmetic.",
    )

    suite.skip(
        "19_collision",
        "No hash tables, maps, or dynamic key lookups are used; each volley updates fixed scalar counters for two players N and D.",
    )

    deuce_heavy_win_n = make_game("N", "deuce", deuces=20)
    love_win_d = make_game("D", "love")
    more_volleys_loser = []
    for _ in range(6):
        more_volleys_loser.extend(deuce_heavy_win_n)
        more_volleys_loser.extend(love_win_d)
    more_volleys_loser.extend(["D"] * 7)

    stop_at_six_trap = make_set_from_games(["N"] * 5 + ["D"] * 5 + ["N"] + ["D"] * 2)
    stop_at_seven_tb_trap = make_set_from_games(["N", "D"] * 6, tb_winner="D", tb_mode="comeback")
    last_volley_trap = ["N"] * 24 + ["D"] * 10

    suite.add("20_heuristic_trap", "greedy_and_count_traps", make_pack([
        format_line(more_volleys_loser),
        format_line(stop_at_six_trap),
        format_line(stop_at_seven_tb_trap),
        format_line(last_volley_trap),
    ]))

    for case in suite.cases:
        header_count = int(re.search(r"\d+", case["text"].splitlines()[0]).group(0))
        out_lines = case["expected"].splitlines()
        assert len(out_lines) == header_count * 2, (
            f"{case['name']}: expected {header_count * 2} lines, got {len(out_lines)}"
        )

    report = suite.write()
    print(f"generated {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    main()
