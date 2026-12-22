#!/usr/bin/env python3
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

SUITS = ("D", "B", "M")
SUIT_IDX = {"D": 0, "B": 1, "M": 2}
ROYAL_RANKS = {1, 4, 7}
TERM_RANKS = {0, 8}


def _suit_arch_flags(counts, pair_used):
    """Explicit recursive backtracking over components (independent from Nim greedy/closed-form)."""
    flags = set()

    def dfs(arr, has_pair, has_seq, all_sg):
        first = -1
        for r in range(9):
            if arr[r] > 0:
                first = r
                break
        if first == -1:
            if has_pair:
                flags.add((not has_seq, all_sg))
            return
        if arr[first] >= 3:
            arr[first] -= 3
            dfs(arr, has_pair, has_seq, all_sg and (first in TERM_RANKS))
            arr[first] += 3
        if first <= 6 and arr[first + 1] > 0 and arr[first + 2] > 0:
            arr[first] -= 1
            arr[first + 1] -= 1
            arr[first + 2] -= 1
            dfs(arr, has_pair, True, all_sg and (first == 0 or first == 6))
            arr[first] += 1
            arr[first + 1] += 1
            arr[first + 2] += 1
        if not has_pair and arr[first] >= 2:
            arr[first] -= 2
            dfs(arr, True, has_seq, all_sg and (first in TERM_RANKS))
            arr[first] += 2

    dfs(list(counts), pair_used, False, True)
    return flags


def oracle_single_hand(hidden_str, declared_str):
    hidden = [[0] * 9 for _ in range(3)]
    declared = [[0] * 9 for _ in range(3)]
    for i in range(0, len(hidden_str), 2):
        r = int(hidden_str[i]) - 1
        s = SUIT_IDX[hidden_str[i + 1]]
        hidden[s][r] += 1
    declared_chunks = 0
    declared_sg = True
    declared_royal = True
    if declared_str != "NONE":
        for i in range(0, len(declared_str), 2):
            r = int(declared_str[i]) - 1
            s = SUIT_IDX[declared_str[i + 1]]
            declared[s][r] += 1
        for s in range(3):
            for r in range(9):
                if declared[s][r] > 0:
                    declared_chunks += 1
                    if r not in TERM_RANKS:
                        declared_sg = False
                    if r not in ROYAL_RANKS:
                        declared_royal = False

    waits = []
    for cand_s in range(3):
        for cand_r in range(9):
            if hidden[cand_s][cand_r] + declared[cand_s][cand_r] >= 4:
                continue
            hidden[cand_s][cand_r] += 1
            suits_present = set()
            dragons = 0
            all_sg = declared_sg
            all_royal = declared_royal
            all_even = True
            for s in range(3):
                for r in range(9):
                    tot = hidden[s][r] + declared[s][r]
                    if tot > 0:
                        suits_present.add(s)
                    if tot == 4:
                        dragons += 1
                    if hidden[s][r] > 0:
                        if r not in TERM_RANKS:
                            all_sg = False
                        if r not in ROYAL_RANKS:
                            all_royal = False
                    if hidden[s][r] % 2 != 0:
                        all_even = False

            best = 0
            if len(suits_present) <= 2:
                base = 1 + dragons + (2 if len(suits_present) == 1 else 0)
                if declared_chunks == 0 and all_even:
                    score = base + 2 + (2 if all_sg else 0)
                    if score > best:
                        best = score

                suit_flags = []
                total_pairs_possible = [False]
                f0 = _suit_arch_flags(hidden[0], True)
                f1 = _suit_arch_flags(hidden[1], True)
                f2 = _suit_arch_flags(hidden[2], True)
                p0 = _suit_arch_flags(hidden[0], False)
                p1 = _suit_arch_flags(hidden[1], False)
                p2 = _suit_arch_flags(hidden[2], False)
                for ps in range(3):
                    sets = [f0, f1, f2]
                    sets[ps] = [p0, p1, p2][ps]
                    if not sets[0] or not sets[1] or not sets[2]:
                        continue
                    for c0, g0 in sets[0]:
                        for c1, g1 in sets[1]:
                            for c2, g2 in sets[2]:
                                is_chunk = c0 and c1 and c2
                                is_sg = declared_sg and g0 and g1 and g2
                                sc = base
                                if is_chunk:
                                    sc += 1
                                    if all_royal:
                                        sc += 2
                                if is_sg:
                                    sc += 2
                                if sc > best:
                                    best = sc

            hidden[cand_s][cand_r] -= 1
            if best > 0:
                waits.append(f"{cand_r + 1}{SUITS[cand_s]}: {best}")
    return waits


def oracle(text):
    tokens = text.split()
    t = int(tokens[0])
    out = []
    pos = 1
    for idx in range(1, t + 1):
        h = tokens[pos]
        d = tokens[pos + 1]
        pos += 2
        waits = oracle_single_hand(h, d)
        out.append(f"Case #{idx}:")
        if waits:
            out.extend(waits)
        else:
            out.append("NONE")
    return "\n".join(out) + "\n"


def format_case(hands, sep="\n", header_prefix="", header_suffix="", between=" ",
                trailing_nl=True, case_count_str=None):
    lines = []
    header = str(len(hands)) if case_count_str is None else case_count_str
    lines.append(f"{header_prefix}{header}{header_suffix}")
    for h, d in hands:
        lines.append(f"{h}{between}{d}")
    body = sep.join(lines)
    return body + (sep if trailing_nl else "")


def tiles_from_counts(counts, rng=None):
    out = []
    for s in range(3):
        for r in range(9):
            out.extend([f"{r + 1}{SUITS[s]}"] * counts[s][r])
    if rng is not None:
        rng.shuffle(out)
    return "".join(out)


def tiles_str_from_list(tiles, rng=None):
    arr = list(tiles)
    if rng is not None:
        rng.shuffle(arr)
    return "".join(arr) if arr else "NONE"


def make_random_hand(rng):
    allowed_suits = rng.sample([0, 1, 2], 1 if rng.random() < 0.35 else 2)
    declared_chunks = rng.choice([0, 0, 0, 1, 2, 3, 4])
    hidden = [[0] * 9 for _ in range(3)]
    declared = [[0] * 9 for _ in range(3)]
    used = [[0] * 9 for _ in range(3)]

    def can_add(s, r, k):
        return used[s][r] + k <= 4

    def add_decl(s, r, k):
        declared[s][r] += k
        used[s][r] += k

    def add_hid(s, r, k):
        hidden[s][r] += k
        used[s][r] += k

    actual_decl = 0
    for _ in range(declared_chunks):
        candidates = [(s, r) for s in allowed_suits for r in range(9) if can_add(s, r, 3)]
        if not candidates:
            break
        s, r = rng.choice(candidates)
        k = 4 if (can_add(s, r, 4) and rng.random() < 0.35) else 3
        add_decl(s, r, k)
        actual_decl += 1

    rem_melds = 4 - actual_decl
    mode = rng.random()
    if actual_decl == 0 and mode < 0.2:
        pairs_added = 0
        for _ in range(100):
            if pairs_added == 7:
                break
            cands = [(s, r) for s in allowed_suits for r in range(9) if can_add(s, r, 2)]
            if not cands:
                break
            s, r = rng.choice(cands)
            add_hid(s, r, 2)
            pairs_added += 1
        if pairs_added < 7:
            return make_random_hand(rng)
    elif mode < 0.85:
        for _ in range(rem_melds):
            built = False
            for _try in range(40):
                s = rng.choice(allowed_suits)
                if rng.random() < 0.45:
                    r = rng.randrange(9)
                    if can_add(s, r, 3):
                        add_hid(s, r, 3)
                        built = True
                        break
                else:
                    r = rng.randrange(7)
                    if can_add(s, r, 1) and can_add(s, r + 1, 1) and can_add(s, r + 2, 1):
                        add_hid(s, r, 1)
                        add_hid(s, r + 1, 1)
                        add_hid(s, r + 2, 1)
                        built = True
                        break
            if not built:
                return make_random_hand(rng)
        pair_cands = [(s, r) for s in allowed_suits for r in range(9) if can_add(s, r, 2)]
        if not pair_cands:
            return make_random_hand(rng)
        ps, pr = rng.choice(pair_cands)
        add_hid(ps, pr, 2)
    else:
        target_hidden = 13 - 3 * actual_decl
        for _ in range(target_hidden):
            cands = [(s, r) for s in allowed_suits for r in range(9) if can_add(s, r, 1)]
            s, r = rng.choice(cands)
            add_hid(s, r, 1)
        return tiles_from_counts(hidden, rng), (tiles_from_counts(declared, rng) if actual_decl else "NONE")

    rem_tiles = []
    for s in range(3):
        for r in range(9):
            rem_tiles.extend([(s, r)] * hidden[s][r])
    drop_s, drop_r = rng.choice(rem_tiles)
    hidden[drop_s][drop_r] -= 1
    if rng.random() < 0.25:
        cands = [(s, r) for s in allowed_suits for r in range(9) if used[s][r] < 4]
        if cands:
            ns, nr = rng.choice(cands)
            hidden[ns][nr] += 1
        else:
            hidden[drop_s][drop_r] += 1
    return tiles_from_counts(hidden, rng), (tiles_from_counts(declared, rng) if actual_decl else "NONE")


def check_oracle_asserts():
    sample_text = (
        "7 \n"
        "8D8D8D5D2D2D2D 6D6D6D7D7D7D \n"
        "8D8D8D5D2D2D2D6D6D6D7D7D7D NONE \n"
        "1D1D1D1D 3D3D3D4D4D4D5D5D5D \n"
        "2D2D2D5D5D5D2M2M2M5M5M8M8M NONE \n"
        "1D1D1D1D2D2D2D2D3D3D3D3D9M NONE \n"
        "1D1D1D1D9D9D9D9D1M1M1M1M9M NONE\n"
        "2D2D3D3D4D5D5D6D6D7D7D8D8D NONE\n"
    )
    expected_sample = (
        "Case #1:\n5D: 4\n"
        "Case #2:\n4D: 3\n5D: 4\n6D: 4\n7D: 4\n8D: 4\n"
        "Case #3:\nNONE\n"
        "Case #4:\n5M: 4\n8M: 4\n"
        "Case #5:\n9M: 6\n"
        "Case #6:\n9M: 8\n"
        "Case #7:\n1D: 3\n4D: 5\n"
    )
    assert oracle(sample_text) == expected_sample
    assert oracle_single_hand("1D1D1D2D3D4D5D6D7D8D9D9D9D", "NONE") == [
        "1D: 4", "2D: 3", "3D: 3", "4D: 3", "5D: 3", "6D: 3", "7D: 3", "8D: 3", "9D: 4"
    ]
    assert oracle_single_hand("5B", "2D2D2D2D5D5D5D5D8D8D8D8D2B2B2B2B") == ["5B: 8"]
    assert oracle_single_hand("1D1D1D2D2D2D3D3D3D1B1B9B9B", "NONE") == ["1B: 3", "9B: 3"]


def build_suite():
    check_oracle_asserts()
    max_input_bytes = 4 + 100 * 36
    max_output_bytes = 6392
    suite = Suite(
        "MAHJONG",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_input_bytes,
        max_output_bytes=max_output_bytes,
    )

    sample_text = (
        "7 \n"
        "8D8D8D5D2D2D2D 6D6D6D7D7D7D \n"
        "8D8D8D5D2D2D2D6D6D6D7D7D7D NONE \n"
        "1D1D1D1D 3D3D3D4D4D4D5D5D5D \n"
        "2D2D2D5D5D5D2M2M2M5M5M8M8M NONE \n"
        "1D1D1D1D2D2D2D2D3D3D3D3D9M NONE \n"
        "1D1D1D1D9D9D9D9D1M1M1M1M9M NONE\n"
        "2D2D3D3D4D5D5D6D6D7D7D8D8D NONE\n"
    )
    suite.add("01_sample", "sample", sample_text, raw=True)

    suite.add("02_tiny", "four_kongs_wait", format_case([("5B", "2D2D2D2D5D5D5D5D8D8D8D8D2B2B2B2B")]))
    suite.add("02_tiny", "four_pongs_wait_dragon", format_case([("5B", "2D2D2D5D5D5D8D8D8D2B2B2B")]))
    suite.add("02_tiny", "four_pongs_same_rank_none", format_case([("1D1D1D1D", "2D2D2D3D3D3D4D4D4D")]))
    suite.add("02_tiny", "single_kong_pair_wait", format_case([("1D2D3D4D5D6D7D8D9D9D", "1B1B1B1B")]))

    suite.add("03_boundary", "all_four_held_no_wait", format_case([
        ("1D1D1D1D", "3D3D3D4D4D4D5D5D5D"),
        ("9M9M9M9M", "1M1M1M2M2M2M3M3M3M"),
        ("5B", "1B1B1B2B2B2B3B3B3B4B4B4B"),
        ("2D2D2D2D3D3D3D3D4D4D4D4D5D", "NONE"),
    ]))
    suite.add("03_boundary", "terminals_no_wrap", format_case([
        ("1D2D3D7D8D9D1B1B1B8B9B1M1M", "NONE"),
        ("8D9D1D2D3D4D5D6D7D8D9D9D9D", "NONE"),
        ("7B8B9B1B2B3B7B8B9B9B8B9B1B", "NONE"),
        ("1M1M1M2M2M2M3M3M3M8M9M1M9M", "NONE"),
    ]))
    suite.add("03_boundary", "two_suits_boundary", format_case([
        ("1D1D1D2D2D2D3D3D3D1B1B9B9B", "NONE"),
        ("1D2D3D4D5D6D7D8D9D1M1M9M9M", "NONE"),
        ("2B2B2B5B5B5B8B8B8B2M2M5M5M", "NONE"),
        ("1B1B1B2B2B2B3B3B3B1M1M1M9M", "NONE"),
    ]))
    suite.add("03_boundary", "hundred_none_waits", format_case([
        ("1D1D1D1D", "3D3D3D4D4D4D5D5D5D") if i % 2 == 0 else ("9M9M9M9M", "1M1M1M2M2M2M3M3M3M")
        for i in range(100)
    ]))

    nine_gates_d = "1D1D1D2D3D4D5D6D7D8D9D9D9D"
    nine_gates_b = "1B1B1B2B3B4B5B6B7B8B9B9B9B"
    nine_gates_m = "1M1M1M2M3M4M5M6M7M8M9M9M9M"
    suite.add("04_structured", "nine_gates_all_suits", format_case([
        (nine_gates_d, "NONE"),
        (nine_gates_b, "NONE"),
        (nine_gates_m, "NONE"),
    ]))
    rng_s = random.Random(42)
    suite.add("04_structured", "scrambled_orders", format_case([
        (tiles_str_from_list(["1D", "9D", "2D", "8D", "3D", "7D", "4D", "6D", "5D", "1D", "1D", "9D", "9D"], rng_s), "NONE"),
        ("5D2D8D2D5D8D2D", "6D7D6D7D6D7D"),
        ("1B1B1B1B2B2B2B2B3B3B3B3B9B", "NONE"),
        ("2M2M5M5M8M8M2B2B5B5B8B8B2D", "NONE"),
    ]))
    suite.add("04_structured", "royal_and_seven_pairs", format_case([
        ("2D2D2D5D5D5D8D8D8D2B2B5B5B", "NONE"),
        ("2D2D5D5D8D8D2B2B5B5B8B8B2B", "NONE"),
        ("1B1B1B1B9B9B9B9B1M1M1M1M9M", "NONE"),
        ("1D1D1D1D2D2D2D2D3D3D3D3D4D", "NONE"),
        ("2D2D5D5D8D8D2M2M5M5M8M8M8M", "NONE"),
    ]))
    suite.add("04_structured", "pure_sky_ground_and_dragons", format_case([
        ("1D1D1D1D2D3D7D8D9D7D8D9D9D", "NONE"),
        ("1B1B2B3B7B8B9B7B8B9B", "1B1B1B"),
        ("1M2M3M7M8M9M9M", "1M1M1M9M9M9M"),
        ("1D2D3D1D2D3D7D8D9D9D", "9D9D9D"),
    ]))

    suite.add("05_adversarial", "competing_architectures", format_case([
        ("1D1D1D2D2D2D3D3D3D1B1B9B9B", "NONE"),
        ("1D1D1D2D2D2D3D3D3D7D7D7D9D", "NONE"),
        ("1D1D1D1D2D2D2D2D3D3D3D3D9M", "NONE"),
        ("1D1D1D9D9D9D1B1B1B9B9B1D9D", "NONE"),
        ("2D2D3D3D4D4D5D5D6D6D7D7D8D", "NONE"),
        ("1D1D2D2D3D3D7D7D8D8D9D9D1D", "NONE"),
        ("2D2D2D3D3D3D4D4D4D5D5D5D2D", "NONE"),
        ("1D2D3D1D2D3D1D2D3D1D9D9D9D", "NONE"),
    ]))
    suite.add("05_adversarial", "declared_dragon_interactions", format_case([
        ("1D1D2D3D4D5D6D7D8D9D", "1D1D1D"),
        ("1D2D3D4D5D6D7D", "1D1D1D9D9D9D"),
        ("5D5D5D5D2D2D2D", "8D8D8D6D6D6D"),
        ("2D5D8D5D", "2D2D2D2B2B2B5B5B5B"),
        ("2D", "2D2D2D5D5D5D8D8D8D5B5B5B"),
        ("2B", "2D2D2D2D5D5D5D5D8D8D8D8D2B2B2B"),
    ]))
    suite.add("05_adversarial", "two_suit_shared_waits", format_case([
        ("2D3D4D5D6D7D8D8D1B2B3B4B5B", "NONE"),
        ("1D1D1D2D2D2D3D3D1B1B2B2B3B", "NONE"),
        ("3D4D5D6D7D8D2B2B2B5B5B8B8B", "NONE"),
        ("1D2D3D1D2D3D1B2B3B7B8B9B9B", "NONE"),
        ("2D2D5D5D8D8D5B5B5B8B8B8B2D", "NONE"),
        ("1D1D1D9D9D9D2B2B2B3B3B4B4B", "NONE"),
    ]))

    def make_random_block(rng, per_seed):
        hands = [make_random_hand(rng) for _ in range(per_seed)]
        return format_case(hands)

    suite.random_cases(make_random_block, seeds=32, per_seed=100)

    small_hidden_list = []
    for r in range(9):
        small_hidden_list.append((f"{r + 1}D", "2D2D2D2D5D5D5D5D8D8D8D8D2B2B2B2B"))
    for r in range(9):
        small_hidden_list.append((f"{r + 1}B", "2D2D2D2D5D5D5D5D8D8D8D8D2B2B2B2B"))
    for r in range(9):
        small_hidden_list.append((f"{r + 1}M", "2D2D2D2D5D5D5D5D8D8D8D8D2B2B2B2B"))
    suite.add("07_exhaustive", "all_27_hidden_with_four_kongs", format_case(small_hidden_list))

    royal_four = []
    royal_tiles = ["2D", "5D", "8D", "2B", "5B", "8B"]
    for i in range(len(royal_tiles)):
        t1 = royal_tiles[i]
        decl = "".join(royal_tiles[j] * 3 for j in range(len(royal_tiles)) if j != i)[:18]
        royal_four.append((t1 * 4, decl))
    suite.add("07_exhaustive", "all_royal_pongs_plus_quad", format_case(royal_four))

    small_ranks = []
    for a in range(1, 5):
        for b in range(a, 5):
            for c in range(b, 5):
                for d in range(c, 5):
                    tiles = [f"{a}D", f"{b}D", f"{c}D", f"{d}D"]
                    if len(small_ranks) < 100:
                        small_ranks.append(("".join(tiles), "7D7D7D8D8D8D9D9D9D"))
    suite.add("07_exhaustive", "four_hidden_ranks_1_to_4", format_case(small_ranks))

    max_in_hands = []
    for i in range(100):
        s1, s2 = (0, 1) if i % 3 == 0 else ((1, 2) if i % 3 == 1 else (0, 2))
        r_list = [(i + k * 2) % 9 + 1 for k in range(4)]
        decl = (
            f"{r_list[0]}{SUITS[s1]}" * 4
            + f"{r_list[1]}{SUITS[s1]}" * 4
            + f"{r_list[2]}{SUITS[s2]}" * 4
            + f"{r_list[3]}{SUITS[s2]}" * 4
        )
        hid_r = ((i * 3) % 9) + 1
        hid_s = s1 if i % 2 == 0 else s2
        if f"{hid_r}{SUITS[hid_s]}" * 4 in decl:
            for cand in range(1, 10):
                if f"{cand}{SUITS[hid_s]}" * 4 not in decl:
                    hid_r = cand
                    break
        max_in_hands.append((f"{hid_r}{SUITS[hid_s]}", decl))
    suite.add("08_max_input", "hundred_four_kong_hands", format_case(max_in_hands))

    max_out_hands = [(nine_gates_d if i % 3 == 0 else (nine_gates_b if i % 3 == 1 else nine_gates_m), "NONE") for i in range(100)]
    suite.add("09_max_output", "hundred_nine_gates", format_case(max_out_hands))

    suite.add("10_format", "blank_lines_and_spaces",
              "  3  \n\n"
              "  8D8D8D5D2D2D2D    6D6D6D7D7D7D  \n\n"
              "8D8D8D5D2D2D2D6D6D6D7D7D7D\tNONE\n"
              "   1D1D1D1D9D9D9D9D1M1M1M1M9M\tNONE  \n\n", raw=False)
    suite.add("10_format", "crlf_line_endings",
              "3\r\n8D8D8D5D2D2D2D 6D6D6D7D7D7D\r\n1D1D1D1D 3D3D3D4D4D4D5D5D5D\r\n2D2D3D3D4D5D5D6D6D7D7D8D8D NONE\r\n",
              raw=True, expected=oracle("3\n8D8D8D5D2D2D2D 6D6D6D7D7D7D\n1D1D1D1D 3D3D3D4D4D4D5D5D5D\n2D2D3D3D4D5D5D6D6D7D7D8D8D NONE\n"))
    suite.add("10_format", "leading_spaces_and_tabs",
              "\t2\n\n   2D2D2D5D5D5D2M2M2M5M5M8M8M\t\tNONE   \n\t1D1D1D1D2D2D2D2D3D3D3D3D9M   NONE\n",
              raw=False)

    state_hands = [
        ("1D1D1D1D9D9D9D9D1M1M1M1M9M", "NONE"),
        ("1D1D1D1D", "3D3D3D4D4D4D5D5D5D"),
        ("5B", "2D2D2D2D5D5D5D5D8D8D8D8D2B2B2B2B"),
        ("1D1D1D1D9D9D9D9D1M1M1M1M9M", "NONE"),
        ("2D2D2D5D5D5D2M2M2M5M5M8M8M", "NONE"),
        ("1D1D1D1D2D2D2D2D3D3D3D3D9M", "NONE"),
        ("1D1D1D1D", "3D3D3D4D4D4D5D5D5D"),
        ("2D2D3D3D4D5D5D6D6D7D7D8D8D", "NONE"),
    ] * 12
    suite.add("11_state", "mixed_repeated_state_check", format_case(state_hands))

    score_hands = [
        ("1D1D1D2D3D4D5D6D7D8D9D9D9D", "NONE"),
        ("1D2D3D4D5D6D7D8D9D1B1B1B2B", "NONE"),
        ("1D2D3D4D5D6D7D1B1B1B", "9M9M9M"),
        ("1D2D3D4D5D6D1B1B1B2B", "9B9B9B"),
        ("2D2D2D5D5D5D2M2M2M5M5M8M8M", "NONE"),
        ("1D1D1D1D2D2D2D2D3D3D3D3D9M", "NONE"),
        ("1D1D1D1D9D9D9D9D1M1M1M1M9M", "NONE"),
        ("5B", "2D2D2D2D5D5D5D5D8D8D8D8D2B2B2B2B"),
        ("1D1D1D1D2D2D2D2D3D3D3D3D4D", "NONE"),
        ("1D1D1D9D9D9D1B1B1B9B9B1B9B", "NONE"),
        ("1D1D1D2D3D7D8D9D7D8D9D9D1D", "NONE"),
        ("2D2D2D2D5D5D5D5D8D8D8D8D2B", "NONE"),
        ("2B", "2D2D2D2D5D5D5D5D8D8D8D8D5B5B5B"),
        ("1D2D3D1D2D3D7D8D9D7D8D9D9D", "NONE"),
    ]
    suite.add("12_numeric", "all_score_combinations_1_to_8", format_case(score_hands))
    suite.add("12_numeric", "dragon_zero_to_four_sweep", format_case([
        ("5B", "2D2D2D5D5D5D8D8D8D2B2B2B"),
        ("5B", "2D2D2D2D5D5D5D8D8D8D2B2B2B"),
        ("5B", "2D2D2D2D5D5D5D5D8D8D8D2B2B2B"),
        ("5B", "2D2D2D2D5D5D5D5D8D8D8D8D2B2B2B"),
        ("5B", "2D2D2D2D5D5D5D5D8D8D8D8D2B2B2B2B"),
    ]))

    long_hands = [
        (nine_gates_d, "NONE"),
        ("1D1D1D2D2D2D3D3D3D1B1B9B9B", "NONE"),
        ("2D2D3D3D4D4D5D5D6D6D7D7D8D", "NONE"),
        ("1D1D1D1D2D2D2D2D3D3D3D3D9M", "NONE"),
        ("1D1D1D1D9D9D9D9D1M1M1M1M9M", "NONE"),
    ] * 20
    suite.add("13_long_run", "hundred_ambiguous_hands", format_case(long_hands))
    long_hands_b = [
        ("2D2D2D5D5D5D8D8D8D2B2B5B5B", "NONE"),
        ("1D1D1D9D9D9D1B1B1B9B9B1D9D", "NONE"),
        ("1B1B1B2B2B2B3B3B3B4B4B4B5B", "NONE"),
        ("1M1M1M1M9M9M9M9M1D1D1D1D9D", "NONE"),
    ] * 25
    suite.add("13_long_run", "hundred_seven_pairs_and_royal", format_case(long_hands_b))

    extreme_hands = []
    rng_e = random.Random(20269999)
    for i in range(100):
        if i % 5 == 0:
            extreme_hands.append((tiles_str_from_list([nine_gates_d[k:k+2] for k in range(0, len(nine_gates_d), 2)], rng_e), "NONE"))
        elif i % 5 == 1:
            extreme_hands.append(("5B", "2D2D2D2D5D5D5D5D8D8D8D8D2B2B2B2B"))
        elif i % 5 == 2:
            extreme_hands.append(("1D1D1D1D9D9D9D9D1M1M1M1M9M", "NONE"))
        elif i % 5 == 3:
            extreme_hands.append(("1D1D1D2D2D2D3D3D3D1B1B9B9B", "NONE"))
        else:
            extreme_hands.append(make_random_hand(rng_e))
    suite.add("14_extreme", "combined_max_and_ambiguous", format_case(extreme_hands))

    env_canonical = "3\n8D8D8D5D2D2D2D 6D6D6D7D7D7D\n1D1D1D1D9D9D9D9D1M1M1M1M9M NONE\n2D2D3D3D4D5D5D6D6D7D7D8D8D NONE\n"
    suite.add("15_envelope", "no_trailing_newline_leading_zero_tabs",
              "  003\t\r\n\r\n8D8D8D5D2D2D2D\t6D6D6D7D7D7D  \r\n\t1D1D1D1D9D9D9D9D1M1M1M1M9M   NONE\r\n2D2D3D3D4D5D5D6D6D7D7D8D8D\tNONE",
              raw=True, expected=oracle(env_canonical))

    suite.skip("16_recursion", "Hand size is fixed at 13 base tiles across 27 tile kinds with no graph or tree input, so there is no recursion depth limit to trigger.")
    suite.skip("17_memory", "Input has at most 100 hands of at most 17 tiles across 27 tile kinds, so memory usage is constant and far below the 1536 MB limit.")
    suite.skip("18_precision", "All tile counts and win scores are small exact integers between 0 and 8, so floating-point precision cannot occur.")
    suite.skip("19_collision", "Tile kinds map directly to a fixed 3 by 9 array of 27 integer counts with no hash table or dynamic key container.")

    suite.add("20_heuristic_trap", "architecture_and_rule_traps", format_case([
        ("1D1D1D2D2D2D3D3D3D1B1B9B9B", "NONE"),
        ("2D2D5D5D8D8D2M2M5M5M8M8M8M", "NONE"),
        ("2D2D2D3D3D3D4D4D4D2B2B5B5B", "NONE"),
        ("1D1D2D2D3D3D4D4D5D5D6D6D7D", "NONE"),
        ("8D9D1D2D2D2D3D3D3D4D4D4D5D", "NONE"),
        ("1D1D1D1D9D9D9D9D1M1M1M1M9M", "NONE"),
        ("2D2D3D3D4D5D5D6D6D7D7D8D8D", "NONE"),
        ("1D1D1D1D", "3D3D3D4D4D4D5D5D5D"),
        ("1D2D3D4D5D6D7D8D9D1D", "1D1D1D"),
        ("1D1D1D2D2D2D3D3D3D9B9B9B1B", "NONE"),
    ]))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    build_suite()
