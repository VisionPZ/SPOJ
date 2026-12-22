#!/usr/bin/env python3
from functools import lru_cache
from itertools import product
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_GAMES = 50000
MAX_DIGITS = 13
MAX_INPUT_BYTES = MAX_GAMES * (MAX_DIGITS + 1)
MAX_OUTPUT_BYTES = MAX_GAMES * (MAX_DIGITS + 3)


@lru_cache(maxsize=None)
def can_current_win(c1, c2, c3, c4, c5, c6):
    counts = [0, c1, c2, c3, c4, c5, c6]
    played_sum = 84 - (c1 + 2 * c2 + 3 * c3 + 4 * c4 + 5 * c5 + 6 * c6)
    assert played_sum <= 31
    for card in range(1, 7):
        if counts[card] > 0 and played_sum + card <= 31:
            counts[card] -= 1
            opponent_wins = can_current_win(
                counts[1], counts[2], counts[3], counts[4], counts[5], counts[6]
            )
            counts[card] += 1
            if not opponent_wins:
                return True
    return False


def unmemoized_can_win(counts, played_sum):
    for card in range(1, 7):
        if counts[card] > 0 and played_sum + card <= 31:
            counts[card] -= 1
            opp = unmemoized_can_win(counts, played_sum + card)
            counts[card] += 1
            if not opp:
                return True
    return False


def solve_game(digits):
    counts = [0, 4, 4, 4, 4, 4, 4]
    total = 0
    for ch in digits:
        assert ch in "123456", f"invalid card {ch!r}"
        card = ord(ch) - ord("0")
        assert counts[card] > 0, f"too many {card}s in {digits!r}"
        counts[card] -= 1
        total += card
        assert total <= 31, f"sum exceeds 31 in {digits!r}"
    cur_wins = can_current_win(
        counts[1], counts[2], counts[3], counts[4], counts[5], counts[6]
    )
    a_to_move = (len(digits) % 2) == 0
    return "A" if (cur_wins == a_to_move) else "B"


def oracle(text):
    if not text:
        return ""
    out_lines = []
    for raw_line in text.splitlines():
        cleaned = "".join(ch for ch in raw_line if ch not in " \t\r")
        winner = solve_game(cleaned)
        out_lines.append(f"{cleaned} {winner}\n")
    return "".join(out_lines)


def self_check():
    sample_in = "356656\n35665\n3566\n111126666\n552525\n"
    sample_out = "356656 B\n35665 B\n3566 A\n111126666 A\n552525 A\n"
    assert oracle(sample_in) == sample_out
    rng = random.Random(313131)
    checked = 0
    while checked < 40:
        counts = [0, 4, 4, 4, 4, 4, 4]
        total = 0
        while total < 22:
            legal = [v for v in range(1, 7) if counts[v] > 0 and total + v <= 31]
            v = rng.choice(legal)
            counts[v] -= 1
            total += v
        memo_ans = can_current_win(
            counts[1], counts[2], counts[3], counts[4], counts[5], counts[6]
        )
        naive_ans = unmemoized_can_win(counts[:], total)
        assert memo_ans == naive_ans
        checked += 1


def make_random_game(rng, min_len=0, max_len=13):
    target_len = rng.randint(min_len, max_len)
    counts = [0, 4, 4, 4, 4, 4, 4]
    total = 0
    moves = []
    for _ in range(target_len):
        legal = [v for v in range(1, 7) if counts[v] > 0 and total + v <= 31]
        if not legal:
            break
        v = rng.choice(legal)
        counts[v] -= 1
        total += v
        moves.append(str(v))
    return "".join(moves)


def make_max_length_block(count, rng):
    base = list("1111222233334")
    lines = []
    for _ in range(count):
        rng.shuffle(base)
        lines.append("".join(base))
    return "\n".join(lines) + "\n"


def make_all_reachable_states():
    lines = []
    for c1, c2, c3, c4, c5, c6 in product(range(5), repeat=6):
        played_sum = 84 - (c1 + 2 * c2 + 3 * c3 + 4 * c4 + 5 * c5 + 6 * c6)
        if played_sum <= 31:
            seq = (
                "1" * (4 - c1)
                + "2" * (4 - c2)
                + "3" * (4 - c3)
                + "4" * (4 - c4)
                + "5" * (4 - c5)
                + "6" * (4 - c6)
            )
            lines.append(seq)
    assert len(lines) == 3551
    return "\n".join(lines) + "\n"


def make_length_0_to_3():
    lines = [""]
    for length in range(1, 4):
        for tup in product("123456", repeat=length):
            lines.append("".join(tup))
    return "\n".join(lines) + "\n"


def greedy_wins_from(digits, pick_largest):
    counts = [0, 4, 4, 4, 4, 4, 4]
    total = 0
    for ch in digits:
        v = int(ch)
        counts[v] -= 1
        total += v
    legal = [v for v in range(1, 7) if counts[v] > 0 and total + v <= 31]
    if not legal:
        return False
    choice = max(legal) if pick_largest else min(legal)
    counts[choice] -= 1
    return not can_current_win(
        counts[1], counts[2], counts[3], counts[4], counts[5], counts[6]
    )


def find_heuristic_traps(pick_largest, limit=400):
    traps = []
    for c1, c2, c3, c4, c5, c6 in product(range(5), repeat=6):
        played_sum = 84 - (c1 + 2 * c2 + 3 * c3 + 4 * c4 + 5 * c5 + 6 * c6)
        if played_sum > 31:
            continue
        if not can_current_win(c1, c2, c3, c4, c5, c6):
            continue
        seq = (
            "1" * (4 - c1)
            + "2" * (4 - c2)
            + "3" * (4 - c3)
            + "4" * (4 - c4)
            + "5" * (4 - c5)
            + "6" * (4 - c6)
        )
        if not greedy_wins_from(seq, pick_largest):
            traps.append(seq)
            if len(traps) >= limit:
                break
    assert len(traps) > 0
    return "\n".join(traps) + "\n"


def build_suite():
    self_check()
    suite = Suite(
        "GAME31",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("356656\n35665\n3566\n111126666\n552525\n")

    suite.add("02_tiny", "empty_input", "", expected="", raw=True)
    suite.add("02_tiny", "single_empty_game", "\n", raw=True)
    suite.add("02_tiny", "single_cards", "1\n2\n3\n4\n5\n6\n")
    suite.add("02_tiny", "two_empty_games", "\n\n", raw=True)

    suite.add("03_boundary", "sum_31_exact",
              "356656\n666643\n666652\n666553\n5555641\n4444555\n656563\n")
    suite.add("03_boundary", "sum_30_with_and_without_one",
              "111126666\n666633\n5555442\n444433332\n666651\n")
    suite.add("03_boundary", "max_length_13",
              "1111222233334\n4333322221111\n1231231231234\n1122331122334\n")
    suite.add("03_boundary", "four_of_a_kind_and_sum_25",
              "1111\n2222\n3333\n4444\n5555\n6666\n66661\n555541\n4444333\n")

    suite.add("04_structured", "sorted_ascending",
              "123456\n112233\n11223344\n11122233344\n1111222233334\n")
    suite.add("04_structured", "sorted_descending",
              "654321\n665544\n666553\n66664\n66665\n666633\n")
    suite.add("04_structured", "all_equal_prefixes",
              "1\n11\n111\n1111\n2\n22\n222\n2222\n3\n33\n333\n3333\n4\n44\n444\n4444\n5\n55\n555\n5555\n6\n66\n666\n6666\n")
    suite.add("04_structured", "alternating_pairs",
              "161616\n616161\n252525\n525252\n343434\n434343\n12121212\n23232323\n")

    suite.add("05_adversarial", "dead_end_below_31",
              "1111222233334\n1111222233335\n1111222233336\n6666222\n555544\n")
    suite.add("05_adversarial", "low_sum_traps",
              "\n1\n2\n3\n4\n5\n6\n35\n356\n3566\n35665\n552\n5525\n55252\n")
    rng_adv = random.Random(9001)
    adv_late = [make_random_game(rng_adv, 9, 13) for _ in range(500)]
    suite.add("05_adversarial", "late_game_mix", "\n".join(adv_late) + "\n")

    suite.random_cases(
        lambda rng, n: "\n".join(make_random_game(rng, 0, 13) for _ in range(n)) + "\n",
        seeds=32,
        per_seed=100,
    )

    suite.add("07_exhaustive", "lengths_0_to_3", make_length_0_to_3())
    suite.add("07_exhaustive", "all_3551_states", make_all_reachable_states())

    rng_max_in = random.Random(10801)
    suite.add("08_max_input", "fifty_thousand_len13", make_max_length_block(MAX_GAMES, rng_max_in))

    rng_max_out = random.Random(10902)
    suite.add("09_max_output", "fifty_thousand_len13_alt", make_max_length_block(MAX_GAMES, rng_max_out))

    suite.add("10_format", "blank_games_interleaved",
              "\n356656\n\n35665\n\n\n3566\n\n111126666\n\n")
    suite.add("10_format", "spaces_and_tabs",
              "  3566  \n\t35665\t\n   \n\t\n 111126666 \t\n\t552525   \n")
    suite.add("10_format", "crlf_mixed",
              "356656\r\n35665\n3566\r\n\r\n111126666\n552525\r\n", raw=True)

    rng_state = random.Random(11001)
    state_pool = ["", "356656", "35665", "3566", "111126666", "552525",
                  "1111222233334", "666643", "1111", "6666", "1", "6"]
    state_lines = [rng_state.choice(state_pool) for _ in range(5000)]
    suite.add("11_state", "interleaved_repeats", "\n".join(state_lines) + "\n")
    suite.add("11_state", "alternating_win_loss",
              ("1111222233334\n\n356656\n3566\n" * 500))

    rollover_lines = []
    for card in range(1, 7):
        for used in range(5):
            if card * used <= 31:
                rollover_lines.append(str(card) * used)
    for target in range(25, 32):
        for start in range(1, 7):
            seq = [start]
            s = start
            counts = [0, 4, 4, 4, 4, 4, 4]
            counts[start] -= 1
            while s < target:
                rem = target - s
                fit = [v for v in range(6, 0, -1) if v <= rem and counts[v] > 0]
                if not fit:
                    break
                v = fit[0]
                counts[v] -= 1
                s += v
                seq.append(v)
            if s == target:
                rollover_lines.append("".join(str(x) for x in seq))
    suite.add("12_numeric", "sum_25_to_31_and_counts", "\n".join(rollover_lines) + "\n")
    suite.add("12_numeric", "all_single_card_counts",
              "1\n11\n111\n1111\n11112\n11113\n11114\n11115\n11116\n"
              "6\n66\n666\n6666\n66661\n66662\n66663\n66664\n66665\n")

    rng_long = random.Random(13001)
    suite.add("13_long_run", "forty_five_thousand_mixed",
              "\n".join(make_random_game(rng_long, 0, 13) for _ in range(45000)) + "\n")

    rng_ext = random.Random(14001)
    ext_lines = []
    base = list("1111222233334")
    for i in range(MAX_GAMES):
        if i % 10 == 0:
            ext_lines.append("1111222233334")
        else:
            rng_ext.shuffle(base)
            ext_lines.append("".join(base))
    suite.add("14_extreme", "fifty_thousand_combined", "\n".join(ext_lines) + "\n")

    suite.add("15_envelope", "no_trailing_newline", "356656\n35665\n3566", raw=True)
    suite.add("15_envelope", "crlf_only_empty", "\r\n", raw=True)
    suite.add("15_envelope", "crlf_trailing_spaces_tabs",
              "  356656 \t\r\n\t35665  \r\n   \r\n111126666\r\n\r\n", raw=True)
    chunk_lines = []
    size = 0
    rng_env = random.Random(15001)
    while size < 65542:
        line = make_random_game(rng_env, 11, 13) + "\n"
        chunk_lines.append(line)
        size += len(line)
    chunk_lines.append("1111222233334")
    suite.add("15_envelope", "split_across_64k_buffer", "".join(chunk_lines), raw=True)

    suite.skip(
        "16_recursion",
        "Maximum game depth is 13 cards because four 1s, 2s, 3s plus one 4 reach sum 28, and the solution is iterative with no recursion.",
    )
    suite.skip(
        "17_memory",
        "The fixed state table holds 5^6 = 15625 bytes and fixed 64 KiB read / 256 KiB write buffers independent of input line count.",
    )
    suite.skip(
        "18_precision",
        "All game values are exact small integers between 0 and 84 with no floating-point arithmetic or rounding operations.",
    )
    suite.skip(
        "19_collision",
        "States map bijectively by base-5 card counts to 0..15624 with no hashing or collision-prone lookup structure.",
    )

    suite.add("20_heuristic_trap", "greedy_largest_fails", find_heuristic_traps(True))
    suite.add("20_heuristic_trap", "greedy_smallest_fails", find_heuristic_traps(False))

    return suite


def print_trace(digits):
    counts = [0, 4, 4, 4, 4, 4, 4]
    total = 0
    strides = [0, 1, 5, 25, 125, 625, 3125]
    state_index = 15624
    for step, ch in enumerate(digits, 1):
        card = int(ch)
        counts[card] -= 1
        total += card
        state_index -= strides[card]
        player = "A" if step % 2 == 1 else "B"
        print(f"move {step}: {player} plays {card} -> sum={total}, left={counts[1:]}, idx={state_index}")
    cur_wins = can_current_win(
        counts[1], counts[2], counts[3], counts[4], counts[5], counts[6]
    )
    next_player = "A" if len(digits) % 2 == 0 else "B"
    winner = solve_game(digits)
    print(f"next={next_player}, currentPlayerWins={int(cur_wins)}, winner={winner}")
    if cur_wins:
        win_moves = []
        for card in range(1, 7):
            if counts[card] > 0 and total + card <= 31:
                nc = counts[:]
                nc[card] -= 1
                if not can_current_win(nc[1], nc[2], nc[3], nc[4], nc[5], nc[6]):
                    win_moves.append(card)
        print(f"winning replies for {next_player}: {win_moves}")


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "--trace":
        self_check()
        print_trace(sys.argv[2] if len(sys.argv) >= 3 else "3566")
    else:
        build_suite().write()
