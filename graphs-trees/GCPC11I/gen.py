#!/usr/bin/env python3
import pathlib
import random
import sys
from collections import deque

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

CODE = "GCPC11I"
MAX_INPUT_BYTES = 960804
MAX_OUTPUT_BYTES = 1600
SUCCESS_TEXT = "Suiting Success"
FAILURE_TEXT = "Lonesome Willy"


def parse_cases(text):
    tokens = [int(tok) for tok in text.split()]
    pos = 0
    case_count = tokens[pos]
    pos += 1
    cases = []
    for _ in range(case_count):
        weaver_count = tokens[pos]
        pile_count = tokens[pos + 1]
        pos += 2
        weavers = []
        for _ in range(weaver_count):
            weavers.append((tokens[pos], tokens[pos + 1], tokens[pos + 2], tokens[pos + 3]))
            pos += 4
        piles = []
        for _ in range(pile_count):
            piles.append((tokens[pos], tokens[pos + 1], tokens[pos + 2]))
            pos += 3
        cases.append((weavers, piles))
    return cases


def push_relabel_max_flow(node_count, source, sink, adjacency):
    height = [0] * node_count
    excess = [0] * node_count
    count = [0] * (2 * node_count + 2)
    active = deque()
    in_queue = [False] * node_count
    height[source] = node_count
    count[node_count] = 1
    count[0] = node_count - 1
    pointer = [0] * node_count

    for edge in adjacency[source]:
        target, cap, rev = edge
        if cap > 0:
            edge[1] = 0
            adjacency[target][rev][1] += cap
            excess[source] -= cap
            excess[target] += cap
            if target != source and target != sink and not in_queue[target]:
                in_queue[target] = True
                active.append(target)

    while active:
        node = active.popleft()
        in_queue[node] = False
        while excess[node] > 0:
            if pointer[node] < len(adjacency[node]):
                edge = adjacency[node][pointer[node]]
                target, cap, rev = edge
                if cap > 0 and height[node] == height[target] + 1:
                    flow = excess[node] if excess[node] < cap else cap
                    edge[1] -= flow
                    adjacency[target][rev][1] += flow
                    excess[node] -= flow
                    excess[target] += flow
                    if target != source and target != sink and not in_queue[target]:
                        in_queue[target] = True
                        active.append(target)
                else:
                    pointer[node] += 1
            else:
                old_height = height[node]
                min_height = 2 * node_count + 1
                for target, cap, _ in adjacency[node]:
                    if cap > 0 and height[target] < min_height:
                        min_height = height[target]
                if min_height >= 2 * node_count + 1:
                    break
                count[old_height] -= 1
                new_height = min_height + 1
                height[node] = new_height
                count[new_height] += 1
                pointer[node] = 0
                if old_height > 0 and old_height < node_count and count[old_height] == 0:
                    for other in range(node_count):
                        if other != source and other != sink and old_height < height[other] < node_count:
                            count[height[other]] -= 1
                            height[other] = node_count + 1
                            count[height[other]] += 1
                            pointer[other] = 0
                if height[node] >= node_count:
                    break
    return excess[sink]


def add_directed_edge(adjacency, src, dst, cap):
    rev_src = len(adjacency[dst])
    rev_dst = len(adjacency[src])
    adjacency[src].append([dst, cap, rev_src])
    adjacency[dst].append([src, 0, rev_dst])


def solve_single_oracle(weavers, piles):
    wx0, wy0, wf0, wr0 = weavers[0]
    willy_rsq = wr0 * wr0
    willy_total = wf0
    leftover = []
    for px, py, pf in piles:
        dx = px - wx0
        dy = py - wy0
        if dx * dx + dy * dy <= willy_rsq:
            willy_total += pf
        else:
            leftover.append((px, py, pf))
    rivals = weavers[1:]
    if not rivals:
        return True
    caps = []
    for _, _, wf, _ in rivals:
        if wf > willy_total:
            return False
        caps.append(willy_total - wf)
    active_piles = []
    for px, py, pf in leftover:
        owners = []
        for ridx, (rx, ry, _, rr) in enumerate(rivals):
            dx = px - rx
            dy = py - ry
            if dx * dx + dy * dy <= rr * rr:
                owners.append(ridx)
        if not owners:
            continue
        if len(owners) == 1:
            caps[owners[0]] -= pf
            if caps[owners[0]] < 0:
                return False
        else:
            active_piles.append((pf, owners))
    total_needed = sum(pf for pf, _ in active_piles)
    if total_needed == 0:
        return True
    if sum(caps) < total_needed:
        return False
    source = 0
    sink = 1
    pile_offset = 2
    rival_offset = pile_offset + len(active_piles)
    node_count = rival_offset + len(rivals)
    adjacency = [[] for _ in range(node_count)]
    for ridx, cap in enumerate(caps):
        if cap > 0:
            add_directed_edge(adjacency, rival_offset + ridx, sink, cap)
    for pidx, (pf, owners) in enumerate(active_piles):
        pnode = pile_offset + pidx
        add_directed_edge(adjacency, source, pnode, pf)
        has_edge = False
        for ridx in owners:
            if caps[ridx] > 0:
                add_directed_edge(adjacency, pnode, rival_offset + ridx, pf)
                has_edge = True
        if not has_edge:
            return False
    flow = push_relabel_max_flow(node_count, source, sink, adjacency)
    return flow == total_needed


def solve_by_hall_bruteforce(weavers, piles):
    wx0, wy0, wf0, wr0 = weavers[0]
    willy_total = wf0
    leftover = []
    for px, py, pf in piles:
        if (px - wx0) ** 2 + (py - wy0) ** 2 <= wr0 ** 2:
            willy_total += pf
        else:
            leftover.append((px, py, pf))
    rivals = weavers[1:]
    caps = [willy_total - wf for _, _, wf, _ in rivals]
    if any(cap < 0 for cap in caps):
        return False
    pile_info = []
    for px, py, pf in leftover:
        mask = 0
        for ridx, (rx, ry, _, rr) in enumerate(rivals):
            if (px - rx) ** 2 + (py - ry) ** 2 <= rr ** 2:
                mask |= 1 << ridx
        if mask != 0:
            pile_info.append((pf, mask))
    count = len(pile_info)
    for subset in range(1 << count):
        demand = 0
        neighbor_mask = 0
        for idx in range(count):
            if (subset >> idx) & 1:
                demand += pile_info[idx][0]
                neighbor_mask |= pile_info[idx][1]
        supply = 0
        for ridx in range(len(rivals)):
            if (neighbor_mask >> ridx) & 1:
                supply += caps[ridx]
        if demand > supply:
            return False
    return True


def oracle(text):
    cases = parse_cases(text)
    return "\n".join(
        SUCCESS_TEXT if solve_single_oracle(weavers, piles) else FAILURE_TEXT
        for weavers, piles in cases
    ) + "\n"


def format_case(weavers, piles):
    lines = [f"{len(weavers)} {len(piles)}"]
    for wx, wy, wf, wr in weavers:
        lines.append(f"{wx} {wy} {wf} {wr}")
    for px, py, pf in piles:
        lines.append(f"{px} {py} {pf}")
    return "\n".join(lines)


def format_suite(cases, sep="\n"):
    return f"{len(cases)}\n" + sep.join(format_case(weavers, piles) for weavers, piles in cases) + "\n"


def verify_oracle():
    sample_a = (
        [(0, 0, 1, 10), (10, 0, 1, 10), (20, 0, 1, 10)],
        [(5, 0, 2), (15, 0, 4)],
    )
    sample_b = (
        [(0, 0, 1, 10), (10, 0, 1, 10), (20, 0, 1, 10)],
        [(5, 0, 2), (15, 0, 5)],
    )
    hall_trap = (
        [(0, 0, 10, 0), (100, 0, 0, 10), (120, 0, 0, 10), (140, 0, 0, 10)],
        [(100, 0, 6), (120, 0, 6), (100, 1, 5), (140, 0, 1)],
    )
    assert solve_single_oracle(*sample_a) is True
    assert solve_single_oracle(*sample_b) is False
    assert solve_single_oracle(*hall_trap) == solve_by_hall_bruteforce(*hall_trap)
    rng = random.Random(12345)
    for _ in range(80):
        wcount = rng.randint(1, 5)
        pcount = rng.randint(1, 7)
        weavers = [(rng.randint(0, 10), rng.randint(0, 10), rng.randint(1, 10), rng.randint(0, 8)) for _ in range(wcount)]
        piles = [(rng.randint(0, 10), rng.randint(0, 10), rng.randint(1, 8)) for _ in range(pcount)]
        assert solve_single_oracle(weavers, piles) == solve_by_hall_bruteforce(weavers, piles)


def make_random_block(rng, per_seed):
    cases = []
    remaining_items = per_seed
    while len(cases) < 100 and (remaining_items > 0 or len(cases) < 6):
        mode = rng.randint(0, 4)
        if mode == 0:
            wcount = rng.randint(1, 8)
            pcount = rng.randint(1, 16)
            coord_max = 20
            fiber_max = 10
            rad_max = 12
        elif mode == 1:
            wcount = rng.randint(5, 25)
            pcount = rng.randint(10, 50)
            coord_max = 100
            fiber_max = 100
            rad_max = 60
        elif mode == 2:
            wcount = rng.randint(2, 15)
            pcount = rng.randint(5, 40)
            coord_max = 10000
            fiber_max = 10000
            rad_max = 7000
        elif mode == 3:
            wcount = rng.randint(3, 12)
            pcount = rng.randint(5, 25)
            coord_max = 50
            fiber_max = 50
            rad_max = 35
        else:
            wcount = rng.randint(1, 6)
            pcount = rng.randint(1, 12)
            coord_max = 5
            fiber_max = 5
            rad_max = 3
        weavers = [
            (rng.randint(0, coord_max), rng.randint(0, coord_max), rng.randint(1, fiber_max), rng.randint(0, rad_max))
            for _ in range(wcount)
        ]
        piles = [
            (rng.randint(0, coord_max), rng.randint(0, coord_max), rng.randint(1, fiber_max))
            for _ in range(pcount)
        ]
        if mode == 3:
            willy_sum = weavers[0][2] + sum(
                pf for px, py, pf in piles
                if (px - weavers[0][0]) ** 2 + (py - weavers[0][1]) ** 2 <= weavers[0][3] ** 2
            )
            base_cap = max(1, willy_sum - 1)
            weavers = [(wx, wy, rng.randint(1, base_cap), wr) for wx, wy, _, wr in weavers[1:]]
            weavers.insert(0, (weavers[0][0] if weavers else 0, 0, rng.randint(1, fiber_max), rad_max))
            willy_sum = weavers[0][2] + sum(
                pf for px, py, pf in piles
                if (px - weavers[0][0]) ** 2 + (py - weavers[0][1]) ** 2 <= weavers[0][3] ** 2
            )
            target = max(1, (len(weavers) - 1) * max(1, willy_sum // 2))
            if piles:
                share = max(1, target // len(piles))
                piles = [(px, py, max(1, min(10000, share + rng.randint(-2, 2)))) for px, py, _ in piles]
        cases.append((weavers, piles))
        remaining_items -= wcount + pcount
    return format_suite(cases)


def make_exhaustive_cases():
    out = []
    for mask_w in range(4):
        weavers = [
            (0, 0, 1 + (mask_w & 1), 2),
            (4, 0, 1 + ((mask_w >> 1) & 1), 2),
            (8, 0, 1, 2),
        ]
        for pile_cfg in range(8):
            piles = [
                (1, 0, 1 + (pile_cfg & 1)),
                (3, 0, 1 + ((pile_cfg >> 1) & 1)),
                (6, 0, 1 + ((pile_cfg >> 2) & 1)),
            ]
            out.append((f"w{mask_w}_p{pile_cfg}", format_suite([(weavers, piles)])))
    return out


def make_dense_case(wcount, pcount, feasible, coord_base=10000, radius=10000, fval=10000):
    weavers = [(coord_base, coord_base, fval, radius)]
    if feasible:
        for i in range(1, wcount):
            weavers.append((coord_base, coord_base, fval, radius))
        piles = [(coord_base, coord_base, fval) for _ in range(pcount)]
    else:
        for i in range(1, wcount):
            weavers.append((coord_base, coord_base, fval, radius))
        piles = [(coord_base, coord_base, fval) for _ in range(pcount)]
        weavers[0] = (coord_base - 1, coord_base, 1, 0)
    return (weavers, piles)


def make_tight_flow_case(wcount=100, pcount=400, extra_deficit=0):
    weavers = []
    for i in range(wcount):
        if i == 0:
            weavers.append((0, 0, 10000, 0))
        else:
            weavers.append((9000 + (i % 10) * 100, 9000 + (i // 10) * 100, 1, 10000))
    piles = []
    for j in range(pcount):
        piles.append((9000 + (j % 20) * 50, 9000 + (j // 20) * 50, 10000))
    total_demand = sum(pf for _, _, pf in piles)
    if wcount > 1:
        need_per_rival = (total_demand + extra_deficit + (wcount - 2)) // (wcount - 1)
        willy_f = min(10000, max(1, 1 + need_per_rival))
        weavers[0] = (0, 0, willy_f, 0)
    return (weavers, piles)


def make_bipartite_overlap_case(rng, wcount=100, pcount=400, feasible=True):
    weavers = [(0, 0, 10000, 0)]
    for i in range(1, wcount):
        weavers.append((5000 + (i % 10) * 100, 5000 + (i // 10) * 100, 1, 1500))
    piles = []
    for j in range(pcount):
        px = 5000 + (j % 20) * 50
        py = 5000 + (j // 20) * 50
        piles.append((px, py, 2400 + (j % 13) * 10 if feasible else 2600 + (j % 13) * 10))
    return (weavers, piles)


def make_chain_case(wcount=100, pcount=400, feasible=True):
    weavers = [(0, 0, 10000, 0)]
    rivals = wcount - 1
    for i in range(rivals):
        weavers.append((200 + i * 20, 0, 1, 15))
    piles = []
    for i in range(rivals - 1):
        piles.append((210 + i * 20, 0, 9999))
    for i in range(rivals - 1, pcount):
        target_r = i % rivals
        piles.append((200 + target_r * 20, 0, 1 if feasible else 10000))
    return (weavers, piles)


def make_greedy_trap_suite():
    trap1 = (
        [(0, 0, 10, 0), (100, 0, 0, 10), (110, 0, 0, 10)],
        [(105, 0, 10), (95, 0, 10)],
    )
    trap2 = (
        [(0, 0, 10, 0), (100, 0, 0, 10), (110, 0, 0, 10), (120, 0, 0, 10)],
        [(105, 0, 9), (115, 0, 9), (92, 0, 10), (128, 0, 2)],
    )
    trap3 = (
        [(0, 0, 100, 0), (500, 0, 1, 100), (600, 0, 1, 100), (700, 0, 1, 100), (800, 0, 1, 100)],
        [(550, 0, 99), (650, 0, 99), (750, 0, 99), (420, 0, 99)],
    )
    trap4 = (
        [(0, 0, 50, 0), (100, 0, 10, 20), (130, 0, 10, 20), (160, 0, 10, 20)],
        [(115, 0, 20), (145, 0, 20), (175, 0, 40), (85, 0, 40)],
    )
    return format_suite([trap1, trap2, trap3, trap4])


def build():
    verify_oracle()
    suite = Suite(
        CODE,
        oracle,
        pathlib.Path(__file__).resolve().parent,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample = (
        "2\n"
        "3 2\n"
        "0 0 1 10\n"
        "10 0 1 10\n"
        "20 0 1 10\n"
        "5 0 2\n"
        "15 0 4\n"
        "3 2\n"
        "0 0 1 10\n"
        "10 0 1 10\n"
        "20 0 1 10\n"
        "5 0 2\n"
        "15 0 5\n"
    )
    suite.sample(sample)

    suite.add("02_tiny", "single_willy", format_suite([
        ([(0, 0, 1, 0)], [(0, 0, 1)]),
        ([(0, 0, 1, 0)], [(1, 0, 1)]),
        ([(5, 5, 1, 10)], [(5, 5, 10000)]),
    ]))
    suite.add("02_tiny", "two_weavers", format_suite([
        ([(0, 0, 1, 0), (10, 0, 1, 0)], [(10, 0, 1)]),
        ([(0, 0, 1, 0), (10, 0, 2, 0)], [(10, 0, 1)]),
        ([(0, 0, 5, 0), (10, 0, 5, 0)], [(50, 0, 10000)]),
        ([(0, 0, 1, 5), (10, 0, 1, 5)], [(5, 0, 10)]),
        ([(0, 0, 1, 5), (10, 0, 2, 5)], [(5, 0, 10)]),
    ]))

    suite.add("03_boundary", "extremes", format_suite([
        ([(0, 0, 1, 10000), (10000, 10000, 1, 10000)], [(6000, 8000, 10000), (4000, 2000, 10000)]),
        ([(0, 0, 1, 9999), (10000, 10000, 1, 10000)], [(6000, 8000, 10000)]),
        ([(0, 0, 10000, 0), (10000, 10000, 1, 0)], [(10000, 10000, 9999)]),
        ([(0, 0, 10000, 0), (10000, 10000, 1, 0)], [(10000, 10000, 10000)]),
        ([(5000, 5000, 1, 7071), (0, 0, 1, 7072)], [(10000, 10000, 1)]),
        ([(5000, 5000, 1, 7072), (0, 0, 1, 7071)], [(10000, 10000, 1)]),
        ([(0, 0, 1, 5), (6, 8, 1, 5)], [(3, 4, 10000), (3, 5, 1)]),
        ([(0, 0, 1, 10000), (10000, 0, 10000, 10000)], [(10000, 10000, 10000)]),
    ]))

    suite.add("04_structured", "patterns", format_suite([
        ([(i * 10, 0, 1, 10) for i in range(10)], [(i * 10 + 5, 0, 1) for i in range(15)]),
        ([(50, 50, 5, 100) for _ in range(10)], [(50, 50, 10) for _ in range(20)]),
        ([(0, 0, 10, 0)] + [(i * 100, 0, 1, 10) for i in range(1, 10)], [(i * 100, 0, 9) for i in range(1, 10)]),
        ([(0, 0, 10, 0)] + [(i * 100, 0, 1, 10) for i in range(1, 10)], [(i * 100, 0, 10) for i in range(1, 10)]),
        ([(0, 0, 1, 0)] + [(1000, 1000, 1, 50) for _ in range(10)], [(1000, 1000, 1) for _ in range(5)]),
        ([(0, 0, 1, 10000)] + [(i * 5, i * 5, 10000, 0) for i in range(1, 20)], [(500, 500, 10000) for _ in range(2)]),
    ]))

    hall_fail = (
        [(0, 0, 10, 0), (100, 0, 1, 20), (130, 0, 1, 20), (160, 0, 1, 20), (500, 0, 1, 20)],
        [(115, 0, 10), (145, 0, 10), (85, 0, 8), (500, 0, 1)],
    )
    hall_pass = (
        [(0, 0, 10, 0), (100, 0, 1, 20), (130, 0, 1, 20), (160, 0, 1, 20), (500, 0, 1, 20)],
        [(115, 0, 9), (145, 0, 9), (85, 0, 9), (500, 0, 9)],
    )
    single_rival_overload = (
        [(0, 0, 10, 0), (100, 0, 1, 5), (200, 0, 1, 5)],
        [(100, 0, 5), (100, 1, 5)],
    )
    zero_slack_rivals = (
        [(0, 0, 5, 0), (100, 0, 5, 100), (200, 0, 5, 100), (300, 0, 4, 100)],
        [(150, 0, 1), (250, 0, 1)],
    )
    suite.add("05_adversarial", "flow_traps", format_suite([
        hall_fail, hall_pass, single_rival_overload, zero_slack_rivals,
        make_chain_case(40, 120, feasible=True),
        make_chain_case(40, 120, feasible=False),
        make_tight_flow_case(30, 80, extra_deficit=0),
        make_tight_flow_case(30, 80, extra_deficit=5),
    ]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive_cases)

    rng_big = random.Random(20261222)
    max_in_cases = []
    for i in range(100):
        if i % 3 == 0:
            max_in_cases.append(make_dense_case(100, 400, feasible=True, coord_base=10000, radius=10000, fval=10000))
        elif i % 3 == 1:
            max_in_cases.append(make_dense_case(100, 400, feasible=False, coord_base=10000, radius=10000, fval=10000))
        else:
            weavers = [(10000, 10000, 10000, 10000)]
            for r in range(1, 100):
                weavers.append((10000 - (r % 10) * 1, 10000 - (r // 10) * 1, 10000 - (r % 5), 10000))
            piles = [(10000 - (p % 20), 10000 - (p // 20), 10000 - (p % 3)) for p in range(400)]
            max_in_cases.append((weavers, piles))
    suite.add("08_max_input", "max_100_100_400", format_suite(max_in_cases))

    assert oracle(format_suite([make_dense_case(100, 400, feasible=False)])).strip() == FAILURE_TEXT
    assert oracle(format_suite([make_dense_case(100, 400, feasible=True)])).strip() == SUCCESS_TEXT

    max_out_cases = []
    for i in range(100):
        w = 2 + (i % 6)
        p = 1 + (i % 8)
        weavers = [(0, 0, 10000, 10000)] + [(100 * k, 0, 1, 10000) for k in range(1, w)]
        piles = [(0, 0, 10000) for _ in range(p)]
        max_out_cases.append((weavers, piles))
    suite.add("09_max_output", "all_success_100", format_suite(max_out_cases))

    fmt_text = (
        "\n  3  \r\n"
        " 3   2 \n"
        "0\t0  1  10\n"
        "10 0\t1 10 \r\n"
        "20 0 1 10\n\n"
        "5 0 2\n"
        "15 0 4\n\n"
        "3 2\r\n"
        "0 0 1 10\r\n"
        "10 0 1 10\r\n"
        "20 0 1 10\r\n"
        "5 0 2\r\n"
        "15 0 5\r\n\r\n"
        "1 1\n"
        " 0  0  1  0 \n"
        " 0  0  1 \n"
    )
    suite.add("10_format", "blank_crlf_tabs", fmt_text, raw=True, expected=oracle(fmt_text))

    state_cases = []
    for i in range(20):
        if i % 4 == 0:
            state_cases.append(make_dense_case(100, 400, feasible=True, coord_base=5000, radius=10000, fval=5000))
        elif i % 4 == 1:
            state_cases.append(([(0, 0, 1, 0), (10, 0, 2, 0)], [(10, 0, 1)]))
        elif i % 4 == 2:
            state_cases.append(([(0, 0, 10, 5), (10, 0, 1, 5)], [(5, 0, 100), (10, 0, 110)]))
        else:
            state_cases.append(([(0, 0, 10, 5), (10, 0, 1, 5)], [(5, 0, 100), (10, 0, 109)]))
    suite.add("11_state", "mixed_reset", format_suite(state_cases))

    numeric_cases = [
        ([(0, 0, 10000, 10000), (10000, 10000, 1, 0)], [(1, 1, 10000) for _ in range(400)]),
        ([(0, 0, 10000, 10000), (10000, 10000, 1, 10000)], [(0, 0, 10000) for _ in range(399)] + [(10000, 10000, 10000)]),
        ([(0, 0, 1, 10000), (10000, 10000, 1, 10000)], [(0, 0, 10000) for _ in range(399)] + [(10000, 10000, 10000)]),
        ([(0, 0, 10000, 0), (10000, 10000, 10000, 10000)], [(10000, 10000, 1)]),
        ([(0, 0, 10000, 0), (10000, 10000, 9999, 10000)], [(10000, 10000, 1)]),
        ([(0, 0, 10000, 0), (10000, 10000, 9999, 10000)], [(10000, 10000, 2)]),
    ]
    suite.add("12_numeric", "max_sums_ties", format_suite(numeric_cases))

    long_run_cases = []
    for i in range(100):
        long_run_cases.append(make_bipartite_overlap_case(rng_big, wcount=100, pcount=400, feasible=(i % 2 == 0)))
    suite.add("13_long_run", "dense_overlap_100", format_suite(long_run_cases))

    extreme_cases = []
    for i in range(100):
        extreme_cases.append(make_dense_case(100, 400, feasible=True, coord_base=10000, radius=10000, fval=10000))
    suite.add("14_extreme", "max_all_success", format_suite(extreme_cases))

    env_text = (
        "0003\r\n"
        "00003\t00002   \r\n"
        "00000 00000 00001 00010\r\n"
        "00010\t00000 00001 00010\r\n"
        "00020 00000 00001 00010 \r\n"
        "   \r\n"
        "00005 00000 00002\r\n"
        "00015 00000 00004\r\n"
        "00003 00002\r\n"
        "00000 00000 00001 00010\r\n"
        "00010 00000 00001 00010\r\n"
        "00020 00000 00001 00010\r\n"
        "00005 00000 00002\r\n"
        "00015 00000 00005\r\n"
        "00001 00001\r\n"
        "00000 00000 00001 00000\r\n"
        "00000 00000 00001"
    )
    suite.add("15_envelope", "no_eof_nl_zeros", env_text, raw=True, expected=oracle(env_text))

    chain_cases = [
        make_chain_case(100, 400, feasible=True),
        make_chain_case(100, 400, feasible=False),
    ]
    suite.add("16_recursion", "longest_chain_100_400", format_suite(chain_cases))

    mem_cases = []
    for i in range(10):
        weavers = [(0, 0, 10000, 0)] + [(5000 + (r % 10), 5000 + (r // 10), 1, 10000) for r in range(99)]
        piles = [(5000 + (p % 20), 5000 + (p // 20), 1000 + (p % 100)) for p in range(400)]
        mem_cases.append((weavers, piles))
    suite.add("17_memory", "complete_bipartite_40k", format_suite(mem_cases))

    prec_cases = [
        ([(0, 0, 1, 10000), (0, 0, 1, 9999)], [(6000, 8000, 10000)]),
        ([(0, 0, 1, 10000), (0, 0, 1, 10000)], [(9999, 141, 5), (9999, 142, 5)]),
        ([(0, 0, 1, 5000), (0, 0, 1, 4999)], [(3000, 4000, 5)]),
        ([(0, 0, 100, 0), (0, 0, 1, 9999)], [(7070, 7070, 99), (7071, 7071, 99)]),
        ([(0, 0, 100, 0), (10000, 10000, 1, 9999)], [(2930, 2930, 99), (2929, 2929, 99)]),
        ([(0, 0, 100, 0), (0, 0, 1, 1000)], [(600, 800, 100), (601, 800, 100)]),
    ]
    suite.add("18_precision", "exact_radius_sq", format_suite(prec_cases))

    suite.skip(
        "19_collision",
        "statement has only indexed weavers W<=100 and piles P<=400 stored in flat arrays; no hash table or key container is used",
    )

    suite.add("20_heuristic_trap", "greedy_fails_flow_wins", make_greedy_trap_suite())

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    build()
