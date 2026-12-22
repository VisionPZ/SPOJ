#!/usr/bin/env python3
from collections import defaultdict, deque
import itertools
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_INPUT_TARGET = 810003
MAX_OUTPUT_TARGET = 787000
MAX_LIST_LEN = 100
MULTI_CASE_COUNT = 1000


def solve_case_dag_oracle(player_count, lists_by_player):
    assert 2 <= player_count <= 9
    assert len(lists_by_player) == player_count - 1

    node_id = {}
    node_is_one = []
    node_one_rival = []
    adj = []
    indegree = []

    def get_node(first, second, occurrence):
        key = (first, second, occurrence)
        if key not in node_id:
            idx = len(node_id)
            node_id[key] = idx
            node_is_one.append(first == 1)
            node_one_rival.append(second if first == 1 else 0)
            adj.append([])
            indegree.append(0)
        return node_id[key]

    seen_directed = defaultdict(int)
    for player in range(2, player_count + 1):
        rival_str = lists_by_player[player - 2]
        assert 1 <= len(rival_str) <= MAX_LIST_LEN
        local_occ = defaultdict(int)
        prev_node = None
        for ch in rival_str:
            rival = ord(ch) - 48
            assert 1 <= rival <= player_count and rival != player
            occ = local_occ[rival]
            local_occ[rival] = occ + 1
            if rival == 1:
                cur_node = get_node(1, player, occ)
            else:
                low, high = (player, rival) if player < rival else (rival, player)
                cur_node = get_node(low, high, occ)
                seen_directed[(player, rival)] += 1
            if prev_node is not None:
                adj[prev_node].append(cur_node)
                indegree[cur_node] += 1
            prev_node = cur_node

    for u in range(2, player_count + 1):
        for v in range(u + 1, player_count + 1):
            assert seen_directed[(u, v)] == seen_directed[(v, u)]

    total_nodes = len(node_id)
    queue = deque(idx for idx in range(total_nodes) if indegree[idx] == 0)
    topo = []
    while queue:
        cur = queue.popleft()
        topo.append(cur)
        for nxt in adj[cur]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                queue.append(nxt)
    assert len(topo) == total_nodes

    one_nodes = [idx for idx in range(total_nodes) if node_is_one[idx]]
    one_count = len(one_nodes)
    assert one_count >= 1

    one_bit = {}
    for pos, idx in enumerate(one_nodes):
        one_bit[idx] = 1 << pos

    reach = [0] * total_nodes
    for cur in reversed(topo):
        mask = 0
        for nxt in adj[cur]:
            mask |= reach[nxt] | one_bit.get(nxt, 0)
        reach[cur] = mask

    total_pairs = 0
    ordered_pairs = []
    for idx in one_nodes:
        after_count = reach[idx].bit_count()
        total_pairs += after_count
        ordered_pairs.append((after_count, node_one_rival[idx]))

    assert total_pairs == one_count * (one_count - 1) // 2
    ordered_pairs.sort(key=lambda item: -item[0])
    seen_ranks = [item[0] for item in ordered_pairs]
    assert seen_ranks == list(range(one_count - 1, -1, -1))
    return "".join(str(item[1]) for item in ordered_pairs)


def oracle(text):
    tokens = text.split()
    pos = 0
    outputs = []
    while pos < len(tokens):
        player_count = int(tokens[pos])
        pos += 1
        if player_count == -1:
            break
        rival_lists = tokens[pos:pos + player_count - 1]
        pos += player_count - 1
        outputs.append(solve_case_dag_oracle(player_count, rival_lists))
    return "\n".join(outputs) + ("\n" if outputs else "")


def format_case(player_count, lists_by_player):
    return f"{player_count}\n{' '.join(lists_by_player)}\n"


def format_stream(cases):
    return "".join(format_case(n, lsts) for n, lsts in cases) + "-1\n"


def lists_from_matches(player_count, matches):
    buckets = [[] for _ in range(player_count + 1)]
    for u, v in matches:
        buckets[u].append(str(v))
        buckets[v].append(str(u))
    for player in range(2, player_count + 1):
        assert 1 <= len(buckets[player]) <= MAX_LIST_LEN
    assert len(buckets[1]) >= 1
    return ["".join(buckets[player]) for player in range(2, player_count + 1)]


def build_max_output_case(perm=None):
    order = list(range(2, 10)) if perm is None else list(perm)
    assert sorted(order) == list(range(2, 10))
    matches = []
    for idx, player in enumerate(order):
        one_games = 99 if idx in (0, len(order) - 1) else 98
        matches.extend([(1, player)] * one_games)
        if idx + 1 < len(order):
            matches.append((player, order[idx + 1]))
    return (9, lists_from_matches(9, matches))


def build_min_output_max_len_case(offset=0, one_count=2):
    order = list(range(2, 10))
    order = order[offset % 8:] + order[:offset % 8]
    if one_count == 1:
        return build_paired_full_case(order, one_players=[order[0]], trim_player=order[1])
    return build_paired_full_case(order, one_players=[order[0], order[0]], trim_player=None)


def build_paired_full_case(order, one_players, trim_player=None):
    target = [MAX_LIST_LEN] * 10
    if trim_player is not None:
        target[trim_player] = MAX_LIST_LEN - 1
    matches = []
    for p in one_players:
        matches.append((1, p))
        target[p] -= 1

    rem = [target[p] for p in order]
    assert sum(rem) % 2 == 0
    while sum(rem) > 0:
        active = [idx for idx in range(8) if rem[idx] > 0]
        active.sort(key=lambda idx: -rem[idx])
        assert len(active) >= 2
        a, b = active[0], active[1]
        matches.append((order[a], order[b]))
        rem[a] -= 1
        rem[b] -= 1
    assert sum(rem) == 0
    return (9, lists_from_matches(9, matches))


def build_cascade_max_case(shift=0):
    order = list(range(2, 10))
    order = order[shift % 8:] + order[:shift % 8]
    matches = []
    used = [0] * 10
    cur = order[0]
    matches.append((1, cur))
    used[cur] += 1
    idx = 0
    while True:
        nxt = order[(idx + 1) % 8]
        if used[cur] < MAX_LIST_LEN and used[nxt] < MAX_LIST_LEN:
            matches.append((cur, nxt))
            used[cur] += 1
            used[nxt] += 1
            if used[nxt] < MAX_LIST_LEN:
                matches.append((1, nxt))
                used[nxt] += 1
            cur = nxt
            idx = (idx + 1) % 8
        else:
            break
    return (9, lists_from_matches(9, matches))


def build_random_unique_case(rng, max_n=9, max_len=25, one_prob=0.35):
    player_count = rng.randint(2, max_n)
    players = list(range(2, player_count + 1))
    matches = []
    used = [0] * (player_count + 1)
    total_target = rng.randint(1, min(max_len * (player_count - 1), 160))

    last_one_player = None
    has_one = False

    def add_match(u, v, cap=max_len):
        if u == v:
            return False
        if u != 1 and used[u] >= cap:
            return False
        if v != 1 and used[v] >= cap:
            return False
        matches.append((u, v))
        if u != 1:
            used[u] += 1
        if v != 1:
            used[v] += 1
        return True

    attempts = 0
    while len(matches) < total_target and attempts < total_target * 4 + 20:
        attempts += 1
        want_one = (not has_one) or (rng.random() < one_prob)
        if want_one:
            if last_one_player is None:
                cand = [p for p in players if used[p] < max_len]
                if not cand:
                    break
                p = rng.choice(cand)
                add_match(1, p)
                last_one_player = p
                has_one = True
            else:
                same_choice = rng.random() < 0.35 or player_count == 2
                if same_choice and used[last_one_player] < max_len:
                    add_match(1, last_one_player)
                else:
                    others = [p for p in players if p != last_one_player and used[p] < max_len]
                    if not others or used[last_one_player] >= max_len:
                        if used[last_one_player] < max_len:
                            add_match(1, last_one_player)
                        else:
                            break
                    else:
                        if rng.random() < 0.65 or len(others) < 2:
                            nxt = rng.choice(others)
                            if used[last_one_player] < max_len and used[nxt] < max_len:
                                add_match(last_one_player, nxt)
                                if used[nxt] < max_len:
                                    add_match(1, nxt)
                                    last_one_player = nxt
                        else:
                            chain_len = rng.randint(2, min(4, len(others)))
                            path = [last_one_player] + rng.sample(others, chain_len)
                            ok = used[path[0]] + 1 <= max_len and used[path[-1]] + 2 <= max_len
                            for k in range(1, len(path) - 1):
                                if used[path[k]] + 2 > max_len:
                                    ok = False
                                    break
                            if ok:
                                for k in range(len(path) - 1):
                                    assert add_match(path[k], path[k + 1])
                                assert add_match(1, path[-1])
                                last_one_player = path[-1]
        else:
            cand = [p for p in players if used[p] < max_len]
            if len(cand) < 2:
                continue
            a, b = rng.sample(cand, 2)
            add_match(a, b)

    if not has_one:
        p = rng.choice(players)
        matches.append((1, p))
        used[p] += 1

    for p in players:
        if used[p] == 0:
            if p == last_one_player:
                assert add_match(1, p, cap=MAX_LIST_LEN)
            else:
                avail = [q for q in players if q != p and used[q] < max_len]
                if not avail:
                    avail = [q for q in players if q != p and used[q] < MAX_LIST_LEN]
                partner = rng.choice(avail)
                assert add_match(p, partner, cap=MAX_LIST_LEN)

    return (player_count, lists_from_matches(player_count, matches))


def make_random_block(rng, count):
    cases = []
    for idx in range(count):
        if idx % 10 == 0:
            n_cap = 9
            len_cap = 100
            one_prob = 0.7
        elif idx % 5 == 0:
            n_cap = 4
            len_cap = 12
            one_prob = 0.5
        else:
            n_cap = 9
            len_cap = rng.randint(3, 30)
            one_prob = rng.uniform(0.15, 0.75)
        cases.append(build_random_unique_case(rng, max_n=n_cap, max_len=len_cap, one_prob=one_prob))
    return format_stream(cases)


def build_exhaustive_cases():
    out = []
    n2_cases = [(2, ["1" * length]) for length in range(1, 17)]
    out.append(("n2_len_1_16", format_stream(n2_cases)))

    n3_cases = []
    seen = set()
    for len2 in range(1, 5):
        for len3 in range(1, 5):
            for s2_tup in itertools.product(("1", "3"), repeat=len2):
                s2 = "".join(s2_tup)
                c2_3 = s2.count("3")
                for s3_tup in itertools.product(("1", "2"), repeat=len3):
                    s3 = "".join(s3_tup)
                    if s3.count("2") != c2_3:
                        continue
                    if "1" not in s2 and "1" not in s3:
                        continue
                    try:
                        solve_case_dag_oracle(3, [s2, s3])
                    except AssertionError:
                        continue
                    key = (s2, s3)
                    if key not in seen:
                        seen.add(key)
                        n3_cases.append((3, [s2, s3]))
    assert len(n3_cases) > 50
    out.append(("n3_all_len_le_4", format_stream(n3_cases)))

    n4_cases = []
    for perm in itertools.permutations((2, 3, 4)):
        a, b, c = perm
        n4_cases.append((4, lists_from_matches(4, [(1, a), (a, b), (1, b), (b, c), (1, c)])))
        n4_cases.append((4, lists_from_matches(4, [(a, b), (1, a), (a, c), (1, c), (b, c), (1, b)])))
        n4_cases.append((4, lists_from_matches(4, [(1, a), (a, c), (1, c), (c, b), (1, b), (b, a), (1, a)])))
    out.append(("n4_all_perms", format_stream(n4_cases)))

    return out


def verify_known_asserts():
    assert solve_case_dag_oracle(4, ["314", "142", "321"]) == "324"
    assert solve_case_dag_oracle(9, ["31", "412", "513", "614", "715", "816", "917", "18"]) == "98765432"
    assert solve_case_dag_oracle(4, ["1" * 29, "4", "3"]) == "2" * 29
    max_n, max_lsts = build_max_output_case()
    assert max(len(s) for s in max_lsts) == 100
    assert len(solve_case_dag_oracle(max_n, max_lsts)) == 786


def main():
    verify_known_asserts()
    suite = Suite(
        "TAP2012F",
        oracle,
        ROOT,
        level=2,
        min_random_seeds=32,
        max_input_bytes=MAX_INPUT_TARGET,
        max_output_bytes=MAX_OUTPUT_TARGET,
    )

    suite.sample(
        "4\n"
        "314 142 321\n"
        "9\n"
        "31 412 513 614 715 816 917 18\n"
        "4\n"
        "11111111111111111111111111111 4 3\n"
        "-1\n"
    )

    suite.add("02_tiny", "n2_single", format_stream([(2, ["1"])]))
    suite.add("02_tiny", "n2_pair", format_stream([(2, ["11"])]))
    suite.add("02_tiny", "n3_minimal_two", format_stream([(3, ["13", "2"])]))
    suite.add("02_tiny", "n3_minimal_flip", format_stream([(3, ["3", "21"])]))

    suite.add("03_boundary", "n2_max_len", format_stream([(2, ["1" * 100])]))
    suite.add("03_boundary", "n9_one_game_each", format_stream([
        build_max_output_case(),
    ]))
    suite.add("03_boundary", "n9_min_out_len1", format_stream([
        build_min_output_max_len_case(0, one_count=1),
    ]))
    suite.add("03_boundary", "n9_min_out_len2_all100", format_stream([
        build_min_output_max_len_case(0, one_count=2),
    ]))

    suite.add("04_structured", "asc_chain", format_stream([
        (9, lists_from_matches(9, [(1, p) for p in [2]] + [m for p in range(2, 9) for m in ((p, p + 1), (1, p + 1))])),
    ]))
    suite.add("04_structured", "desc_chain", format_stream([
        (9, lists_from_matches(9, [(1, 9)] + [m for p in range(9, 2, -1) for m in ((p, p - 1), (1, p - 1))])),
    ]))
    suite.add("04_structured", "star_hub_2", format_stream([
        (9, lists_from_matches(9, [(1, 2)] + [m for p in range(3, 10) for m in ((2, p), (1, p), (p, 2))] + [(1, 2)])),
    ]))
    suite.add("04_structured", "rematch_burst", format_stream([
        (3, lists_from_matches(3, [(2, 3)] * 49 + [(1, 2), (2, 3), (1, 3)] + [(2, 3)] * 49)),
    ]))
    suite.add("04_structured", "palindrome_l1", format_stream([
        (5, lists_from_matches(5,
            [(1, 2), (2, 3), (1, 3), (3, 4), (1, 4), (4, 5), (1, 5),
             (5, 4), (1, 4), (4, 3), (1, 3), (3, 2), (1, 2)]
        )),
    ]))
    suite.add("04_structured", "alternating_2_3", format_stream([
        (3, lists_from_matches(3, [m for _ in range(32) for m in ((1, 2), (2, 3), (1, 3), (3, 2))] + [(1, 2)])),
    ]))

    suite.add("05_adversarial", "cascade_unlock_9", format_stream([
        build_cascade_max_case(shift) for shift in range(8)
    ]))
    suite.add("05_adversarial", "ping_pong_wait", format_stream([
        (9, lists_from_matches(9,
            [(p, p + 1) for _ in range(40) for p in (2, 4, 6, 8)] +
            [(1, 2), (2, 3), (1, 3), (3, 4), (1, 4), (4, 5), (1, 5), (5, 6), (1, 6), (6, 7), (1, 7), (7, 8), (1, 8), (8, 9), (1, 9)]
        )),
    ]))
    suite.add("05_adversarial", "delayed_single_one", format_stream([
        build_paired_full_case(list(range(2, 10)), one_players=[9], trim_player=8),
        (9, lists_from_matches(9,
            [(2, 3), (4, 5), (6, 7), (8, 9)] * 49 +
            [(1, 9), (9, 8), (8, 7), (7, 6), (6, 5), (5, 4), (4, 3), (3, 2), (1, 2)]
        )),
    ]))
    suite.add("05_adversarial", "reverse_reveal_max", format_stream([
        build_max_output_case(list(range(9, 1, -1))),
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(build_exhaustive_cases)

    max_input_cases = []
    for idx in range(MULTI_CASE_COUNT):
        order = list(range(2, 10))
        order = order[idx % 8:] + order[:idx % 8]
        if idx % 2 == 0:
            max_input_cases.append(build_min_output_max_len_case(idx, one_count=2))
        else:
            max_input_cases.append(build_max_output_case(order))
    suite.add("08_max_input", "thousand_max_len", format_stream(max_input_cases))

    max_output_cases = []
    rng_out = random.Random(20260909)
    for _ in range(MULTI_CASE_COUNT):
        order = list(range(2, 10))
        rng_out.shuffle(order)
        max_output_cases.append(build_max_output_case(order))
    suite.add("09_max_output", "thousand_max_out", format_stream(max_output_cases))

    suite.add("10_format", "blank_lines", (
        "\n\n4\n\n314   142   321\n\n\n"
        "  9\n  31\t412\t513 614 715 816 917 18  \n\n"
        "  -1  \n"
    ))
    suite.add("10_format", "wide_spaces", (
        "   4   \n"
        "   314        142        321   \n"
        "   2   \n"
        "   111   \n"
        "   -1   \n"
    ))
    suite.add("10_format", "inline_cases", "4 314 142 321 2 11 3 13 21 -1\n")

    mixed_state = [
        build_max_output_case(list(range(2, 10))),
        (2, ["1"]),
        build_min_output_max_len_case(0, one_count=1),
        (3, ["13", "21"]),
        build_max_output_case(list(range(9, 1, -1))),
        (2, ["1" * 100]),
    ] * 10
    suite.add("11_state", "mixed_reset", format_stream(mixed_state))
    suite.add("11_state", "identical_repeat", format_stream([
        (4, ["314", "142", "321"]) for _ in range(100)
    ]))

    suite.add("12_numeric", "max_single_786", format_stream([
        build_max_output_case([9, 2, 8, 3, 7, 4, 6, 5]),
    ]))
    suite.add("12_numeric", "all_max_100_edge", format_stream([
        build_paired_full_case([2, 3, 4, 5, 6, 7, 8, 9], one_players=[2, 2], trim_player=None),
        (2, ["1" * 100]),
        build_min_output_max_len_case(3, one_count=1),
    ]))

    long_run_cases = [build_cascade_max_case(i) for i in range(MULTI_CASE_COUNT)]
    suite.add("13_long_run", "thousand_cascades", format_stream(long_run_cases))

    extreme_cases = []
    rng_ext = random.Random(20261414)
    for idx in range(MULTI_CASE_COUNT):
        order = list(range(2, 10))
        rng_ext.shuffle(order)
        if idx % 3 == 0:
            extreme_cases.append(build_max_output_case(order))
        elif idx % 3 == 1:
            extreme_cases.append(build_min_output_max_len_case(idx, one_count=2))
        else:
            extreme_cases.append(build_cascade_max_case(idx))
    suite.add("14_extreme", "combined_thousand", format_stream(extreme_cases))

    suite.add("15_envelope", "no_trailing_nl", "4\n314 142 321\n-1", raw=True, expected="324\n")
    suite.add("15_envelope", "crlf_lines", "4\r\n314 142 321\r\n9\r\n31 412 513 614 715 816 917 18\r\n-1\r\n", raw=True, expected="324\n98765432\n")
    suite.add("15_envelope", "leading_zeros_n", "04\n314 142 321\n009\n31 412 513 614 715 816 917 18\n-1\n")
    suite.add("15_envelope", "tabs_and_blank_tabs", "\t \n04\t\n314\t142\t321\t\n \t \n02\n1\n-1\t\n")
    suite.add("15_envelope", "max_token_no_nl", format_case(*build_max_output_case()) + "-1", raw=True, expected=oracle(format_case(*build_max_output_case()) + "-1\n"))
    suite.add("15_envelope", "single_space_eof", "2 1 -1 ", raw=True, expected="2\n")

    prefix_chunk = format_case(4, ["314", "142", "321"])
    repeat_cnt = (1 << 18) // len(prefix_chunk)
    boundary_body = prefix_chunk * repeat_cnt
    pad_needed = (1 << 18) - 1 - len(boundary_body)
    boundary_text = boundary_body + (" " * pad_needed) + "-1"
    boundary_expected = "324\n" * repeat_cnt
    suite.add("15_envelope", "read_buffer_boundary", boundary_text, raw=True, expected=boundary_expected)

    suite.skip(
        "16_recursion",
        "Iterative ready-pair stack and queue use zero recursion; N <= 9 and list lengths <= 100 bound each case to 800 characters."
    )

    mem_cases = []
    rng_mem = random.Random(20261717)
    for _ in range(MULTI_CASE_COUNT):
        order = list(range(2, 10))
        rng_mem.shuffle(order)
        mem_cases.append(build_max_output_case(order))
    suite.add("17_memory", "multi_buffer_flush", format_stream(mem_cases))

    suite.skip(
        "18_precision",
        "The statement uses only discrete competitor digits 1 through 9 and chronological string order with zero floating-point math."
    )
    suite.skip(
        "19_collision",
        "The algorithm indexes fixed arrays of size 10 by competitor digit 2 through 9 and uses zero hash tables or hash functions."
    )

    suite.add("20_heuristic_trap", "first_string_with_1_wrong", format_stream([
        (4, lists_from_matches(4, [(1, 4), (4, 2), (2, 3), (1, 3), (3, 2), (1, 2)])),
    ]))
    suite.add("20_heuristic_trap", "most_ones_last", format_stream([
        (9, lists_from_matches(9,
            [(1, 9), (9, 8), (8, 7), (7, 6), (6, 5), (5, 4), (4, 3), (3, 2)] +
            [(1, 2)] * 99
        )),
    ]))
    suite.add("20_heuristic_trap", "deferred_one_after_mutual", format_stream([
        (5, lists_from_matches(5,
            [(2, 3), (4, 5), (2, 4), (3, 5), (1, 5), (5, 4), (4, 3), (3, 2), (1, 2), (2, 3), (1, 3), (3, 4), (1, 4)]
        )),
    ]))
    suite.add("20_heuristic_trap", "reverse_rematch_order", format_stream([
        (4, lists_from_matches(4,
            [(3, 4), (3, 4), (1, 4), (4, 2), (2, 3), (1, 3), (3, 2), (1, 2), (2, 4), (1, 4)]
        )),
    ]))

    report = suite.write()
    print(
        f"generated level={report['suite_level']} cases={report['case_count']} "
        f"seeds={report['random_seed_count']} "
        f"max_in={report['max_input_bytes']} max_out={report['max_output_bytes']}"
    )


if __name__ == "__main__":
    main()
