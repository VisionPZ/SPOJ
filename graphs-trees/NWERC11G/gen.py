#!/usr/bin/env python3
from __future__ import annotations

import decimal
import math
import random
import string
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

decimal.getcontext().prec = 50
ZERO_PAIR = (decimal.Decimal(0), 0)
MAX_INPUT_BYTES = 8670904
MAX_OUTPUT_BYTES = 210000
MAX_COORD = 1000000


def dec_dist(ax: int, ay: int, bx: int, by: int) -> decimal.Decimal:
    dx = ax - bx
    dy = ay - by
    return decimal.Decimal(dx * dx + dy * dy).sqrt()


def solve_case_oracle(people: list[tuple[str, int, int]],
                      obs: list[tuple[str, str, str]]) -> str:
    idx_map = {name: i for i, (name, _, _) in enumerate(people)}
    shooter_map: dict[int, int] = {}
    shooter_names: list[str] = []
    edges: dict[tuple[int, int], decimal.Decimal] = {}

    def get_shooter(pid: int) -> int:
        if pid not in shooter_map:
            sid = len(shooter_names)
            shooter_map[pid] = sid
            shooter_names.append(people[pid][0])
        return shooter_map[pid]

    for w_name, a_name, b_name in obs:
        wi = idx_map[w_name]
        ai = idx_map[a_name]
        bi = idx_map[b_name]
        sa = get_shooter(ai)
        sb = get_shooter(bi)
        _, wx, wy = people[wi]
        _, ax, ay = people[ai]
        _, bx, by = people[bi]
        w = dec_dist(wx, wy, bx, by) - dec_dist(wx, wy, ax, ay)
        key = (sa, sb)
        if key not in edges or w < edges[key]:
            edges[key] = w

    k = len(shooter_names)
    edge_list = [(u, v, w) for (u, v), w in edges.items()]

    pot = [(decimal.Decimal(0), 0)] * k
    for _ in range(k):
        changed = False
        for u, v, w in edge_list:
            cand = (pot[u][0] + w, pot[u][1] - 1)
            if cand < pot[v]:
                pot[v] = cand
                changed = True
        if not changed:
            break
    else:
        for u, v, w in edge_list:
            if (pot[u][0] + w, pot[u][1] - 1) < pot[v]:
                return "IMPOSSIBLE"

    forced = [[False] * k for _ in range(k)]
    for s in range(k):
        dist = [None] * k
        dist[s] = ZERO_PAIR
        for _ in range(k - 1):
            changed = False
            for u, v, w in edge_list:
                du = dist[u]
                if du is None:
                    continue
                cand = (du[0] + w, du[1] - 1)
                dv = dist[v]
                if dv is None or cand < dv:
                    dist[v] = cand
                    changed = True
            if not changed:
                break
        for t in range(k):
            if t != s and dist[t] is not None and dist[t] < ZERO_PAIR:
                forced[s][t] = True

    before = [0] * k
    for a in range(k):
        for b in range(a + 1, k):
            ab = forced[a][b]
            ba = forced[b][a]
            if not ab and not ba:
                return "UNKNOWN"
            if ab:
                before[b] += 1
            else:
                before[a] += 1

    order = [""] * k
    for i in range(k):
        order[before[i]] = shooter_names[i]
    return " ".join(order)


def parse_and_solve(text: str) -> str:
    tokens = text.split()
    pos = 0
    t = int(tokens[pos])
    pos += 1
    out = []
    for _ in range(t):
        n = int(tokens[pos])
        m = int(tokens[pos + 1])
        pos += 2
        people = []
        for _ in range(n):
            name = tokens[pos]
            x = int(tokens[pos + 1])
            y = int(tokens[pos + 2])
            pos += 3
            people.append((name, x, y))
        obs = []
        for _ in range(m):
            s1 = tokens[pos]
            assert tokens[pos + 1] == "heard"
            s2 = tokens[pos + 2]
            assert tokens[pos + 3] == "firing"
            assert tokens[pos + 4] == "before"
            s3 = tokens[pos + 5]
            assert s2 != s3
            pos += 6
            obs.append((s1, s2, s3))
        out.append(solve_case_oracle(people, obs))
    return "\n".join(out) + "\n"


def format_case(people: list[tuple[str, int, int]],
                obs: list[tuple[str, str, str]]) -> str:
    lines = [f"{len(people)} {len(obs)}"]
    for name, x, y in people:
        lines.append(f"{name} {x} {y}")
    for w, a, b in obs:
        lines.append(f"{w} heard {a} firing before {b}")
    return "\n".join(lines)


def format_suite(cases: list[tuple[list[tuple[str, int, int]],
                                    list[tuple[str, str, str]]]]) -> str:
    parts = [str(len(cases))]
    for people, obs in cases:
        parts.append(format_case(people, obs))
    return "\n".join(parts) + "\n"


def make_unique_names(count: int, length: int, tag: int) -> list[str]:
    alphabet = string.ascii_letters
    names: list[str] = []
    seen: set[str] = set()
    seed = tag * 10007 + 42
    while len(names) < count:
        if length >= 3:
            body = []
            x = seed
            for _ in range(length - 2):
                body.append(alphabet[x % 52])
                x = (x * 1103515245 + 12345) & 0x7FFFFFFF
            q, r = divmod(len(names), 52)
            name = alphabet[q % 52] + alphabet[r] + "".join(body)
        else:
            name = alphabet[len(names) % 52]
        seed += 19
        if name not in seen:
            seen.add(name)
            names.append(name)
    return names


def verify_planted_unique(people: list[tuple[str, int, int]],
                          obs: list[tuple[str, str, str]],
                          times: dict[str, int],
                          expected_order: list[str]) -> None:
    pos_map = {name: (x, y) for name, x, y in people}
    dist_cache: dict[tuple[str, str], float] = {}

    def get_d(a: str, b: str) -> float:
        key = (a, b)
        if key not in dist_cache:
            ax, ay = pos_map[a]
            bx, by = pos_map[b]
            dist_cache[key] = math.hypot(ax - bx, ay - by)
        return dist_cache[key]

    shooters = set()
    forced_edges: set[tuple[str, str]] = set()
    for w, a, b in obs:
        assert a != b
        shooters.add(a)
        shooters.add(b)
        diff = get_d(w, b) - get_d(w, a)
        assert times[a] - times[b] < diff - 1e-4
        if diff <= -1e-4:
            forced_edges.add((a, b))
    assert shooters == set(expected_order)
    for i in range(len(expected_order) - 1):
        assert (expected_order[i], expected_order[i + 1]) in forced_edges


def build_planted_unique_case(n: int, m: int, rng: random.Random,
                              name_len: int = 20, tag: int = 1,
                              min_coord: int = 900000,
                              max_coord: int = 1000000,
                              shuffle_people: bool = True,
                              shuffle_obs: bool = True,
                              dense_sign_mix: bool = False):
    names = make_unique_names(n, name_len, tag)
    coords: set[tuple[int, int]] = set()
    people: list[tuple[str, int, int]] = []
    while len(people) < n:
        x = rng.randint(min_coord, max_coord)
        y = rng.randint(min_coord, max_coord)
        if (x, y) not in coords:
            coords.add((x, y))
            people.append((names[len(people)], x, y))
    true_order = list(names)
    rng.shuffle(true_order)
    pos_map = {name: (x, y) for name, x, y in people}
    times: dict[str, int] = {true_order[0]: 0}
    for i in range(1, n):
        a = true_order[i - 1]
        b = true_order[i]
        ax, ay = pos_map[a]
        bx, by = pos_map[b]
        gap = int(math.ceil(math.hypot(ax - bx, ay - by))) + (2 if dense_sign_mix else 10)
        times[b] = times[a] + gap
    obs: list[tuple[str, str, str]] = []
    for i in range(n - 1):
        a = true_order[i]
        b = true_order[i + 1]
        obs.append((b, a, b))
    attempts = 0
    while len(obs) < m:
        attempts += 1
        wi = rng.randrange(n)
        ai = rng.randrange(n)
        bi = rng.randrange(n)
        if ai == bi:
            continue
        w = names[wi]
        a = names[ai]
        b = names[bi]
        wx, wy = pos_map[w]
        ax, ay = pos_map[a]
        bx, by = pos_map[b]
        diff = math.hypot(wx - bx, wy - by) - math.hypot(wx - ax, wy - ay)
        if dense_sign_mix and attempts < m * 20:
            if times[a] > times[b] and times[a] - times[b] < diff - 1.0:
                obs.append((w, a, b))
                continue
        if times[a] - times[b] < diff - 1.0:
            obs.append((w, a, b))
    verify_planted_unique(people, obs, times, true_order)
    if shuffle_people:
        rng.shuffle(people)
    if shuffle_obs:
        rng.shuffle(obs)
    return people, obs, " ".join(true_order)


def build_max_input_case(seed: int, dense_sign_mix: bool = False):
    rng = random.Random(seed)
    cases = []
    outputs = []
    for ci in range(100):
        people, obs, ans = build_planted_unique_case(
            100, 1000, rng, name_len=20, tag=seed * 100 + ci,
            min_coord=100000, max_coord=1000000,
            dense_sign_mix=dense_sign_mix)
        cases.append((people, obs))
        outputs.append(ans)
    return format_suite(cases), "\n".join(outputs) + "\n"


def build_max_output_case():
    rng = random.Random(990011)
    cases = []
    outputs = []
    for ci in range(100):
        people, obs, ans = build_planted_unique_case(
            100, 99, rng, name_len=20, tag=7000 + ci,
            min_coord=0, max_coord=1000000)
        cases.append((people, obs))
        outputs.append(ans)
    return format_suite(cases), "\n".join(outputs) + "\n"


def build_precision_case() -> str:
    p_close_a, p_close_b = (1000000, 0), (999999, 1414)
    d1 = dec_dist(0, 0, p_close_a[0], p_close_a[1])
    d2 = dec_dist(0, 0, p_close_b[0], p_close_b[1])
    assert abs(d1 - d2) > decimal.Decimal("1e-7")
    case1 = (
        [("Witness", 0, 0), ("Alpha", p_close_a[0], p_close_a[1]),
         ("Beta", p_close_b[0], p_close_b[1])],
        [("Witness", "Alpha", "Beta"), ("Beta", "Alpha", "Beta")],
    )
    case2 = (
        [("W", 0, 0), ("A", 1000000, 1000000), ("B", 1000000, 999999),
         ("C", 999999, 1000000)],
        [("W", "A", "B"), ("W", "B", "C"), ("W", "C", "A")],
    )
    case3 = (
        [("O", 0, 0), ("P", 1000000, 1), ("Q", 1000000, 0)],
        [("O", "P", "Q"), ("O", "Q", "P")],
    )
    case4 = (
        [("Origin", 0, 0), ("FarOne", 1000000, 1000000),
         ("FarTwo", 999999, 999999), ("FarThree", 999998, 1000000)],
        [("Origin", "FarOne", "FarTwo"), ("Origin", "FarTwo", "FarThree"),
         ("FarTwo", "FarOne", "FarTwo"), ("FarThree", "FarTwo", "FarThree")],
    )
    return format_suite([case1, case2, case3, case4])


def build_random_block(rng: random.Random, per_seed: int) -> str:
    cases = []
    for idx in range(per_seed):
        mode = idx % 5
        n = rng.randint(2, 8)
        names = make_unique_names(n, rng.randint(1, 20), rng.randint(1, 100000))
        coords: set[tuple[int, int]] = set()
        people = []
        while len(people) < n:
            if mode == 4:
                x = rng.randint(0, 10) * 100000
                y = rng.randint(0, 10) * 100000
            elif mode == 3:
                x = len(people) * rng.randint(1, 50)
                y = 0
            else:
                x = rng.randint(0, MAX_COORD)
                y = rng.randint(0, MAX_COORD)
            if (x, y) not in coords:
                coords.add((x, y))
                people.append((names[len(people)], x, y))
        pos_map = {name: (x, y) for name, x, y in people}
        obs = []
        if mode == 0:
            shooter_cnt = rng.randint(2, n)
            shooters = rng.sample(names, shooter_cnt)
            times = {s: i * rng.randint(1, 500) for i, s in enumerate(shooters)}
            m = rng.randint(1, 25)
            for _ in range(m):
                w = rng.choice(names)
                a, b = rng.sample(shooters, 2)
                wx, wy = pos_map[w]
                ax, ay = pos_map[a]
                bx, by = pos_map[b]
                diff = math.hypot(wx - bx, wy - by) - math.hypot(wx - ax, wy - ay)
                if times[a] - times[b] < diff - 1e-3:
                    obs.append((w, a, b))
            if not obs:
                obs.append((shooters[1], shooters[0], shooters[1]))
        elif mode == 1:
            shooter_cnt = rng.randint(2, n)
            shooters = rng.sample(names, shooter_cnt)
            for i in range(shooter_cnt - 1):
                obs.append((shooters[i + 1], shooters[i], shooters[i + 1]))
            extra = rng.randint(0, 10)
            for _ in range(extra):
                w = rng.choice(names)
                i = rng.randrange(shooter_cnt - 1)
                j = rng.randint(i + 1, shooter_cnt - 1)
                obs.append((w, shooters[i], shooters[j]))
        else:
            m = rng.randint(1, 20)
            for _ in range(m):
                w = rng.choice(names)
                a, b = rng.sample(names, 2)
                obs.append((w, a, b))
        rng.shuffle(people)
        rng.shuffle(obs)
        cases.append((people, obs))
    return format_suite(cases)


def verify_oracle_self_check() -> None:
    sample = (
        "3\n"
        "4 2\n"
        "BillyTheKid 0 0\n"
        "Andy 10 0\n"
        "John 19 0\n"
        "Larry 20 0\n"
        "Andy heard BillyTheKid firing before John\n"
        "Larry heard John firing before BillyTheKid\n"
        "2 2\n"
        "Andy 0 0\n"
        "Beate 0 1\n"
        "Andy heard Beate firing before Andy\n"
        "Beate heard Andy firing before Beate\n"
        "3 1\n"
        "Andy 0 0\n"
        "Beate 0 1\n"
        "Charles 1 3\n"
        "Beate heard Andy firing before Charles\n"
    )
    expected = "BillyTheKid John\nIMPOSSIBLE\nUNKNOWN\n"
    assert parse_and_solve(sample) == expected

    assert solve_case_oracle(
        [("A", 0, 0), ("B", 10, 0), ("C", 15, 0)],
        [("B", "A", "B"), ("C", "B", "C")],
    ) == "A B C"
    assert solve_case_oracle(
        [("A", 0, 0), ("B", 10, 0), ("C", 15, 0), ("W", 50, 0)],
        [("A", "B", "A"), ("B", "C", "B"), ("C", "A", "C")],
    ) == "IMPOSSIBLE"
    assert solve_case_oracle(
        [("A", 0, 0), ("B", 10, 0), ("C", 100, 0)],
        [("B", "A", "B"), ("A", "C", "B")],
    ) == "UNKNOWN"


def main() -> None:
    verify_oracle_self_check()
    suite = Suite(
        "NWERC11G",
        parse_and_solve,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    sample = (
        "3\n"
        "4 2\n"
        "BillyTheKid 0 0\n"
        "Andy 10 0\n"
        "John 19 0\n"
        "Larry 20 0\n"
        "Andy heard BillyTheKid firing before John\n"
        "Larry heard John firing before BillyTheKid\n"
        "2 2\n"
        "Andy 0 0\n"
        "Beate 0 1\n"
        "Andy heard Beate firing before Andy\n"
        "Beate heard Andy firing before Beate\n"
        "3 1\n"
        "Andy 0 0\n"
        "Beate 0 1\n"
        "Charles 1 3\n"
        "Beate heard Andy firing before Charles\n"
    )
    suite.sample(sample)

    suite.add("02_tiny", "min_unique", format_suite([
        ([("a", 0, 0), ("b", 1, 0)], [("b", "a", "b")]),
    ]))
    suite.add("02_tiny", "min_unknown", format_suite([
        ([("a", 0, 0), ("b", 1, 0)], [("a", "a", "b")]),
    ]))
    suite.add("02_tiny", "min_impossible", format_suite([
        ([("a", 0, 0), ("b", 1, 0)], [("b", "a", "b"), ("a", "b", "a")]),
    ]))
    suite.add("02_tiny", "witness_only_unused", format_suite([
        ([("wOne", 5, 5), ("wTwo", 9, 9), ("shooterA", 0, 0), ("shooterB", 1, 0)],
         [("shooterB", "shooterA", "shooterB")]),
    ]))
    suite.add("02_tiny", "single_letter_case", format_suite([
        ([("a", 0, 0), ("A", 1, 0)], [("A", "a", "A")]),
    ]))

    suite.add("03_boundary", "zero_and_max_coords", format_suite([
        ([("Zero", 0, 0), ("Max", 1000000, 1000000)],
         [("Max", "Zero", "Max")]),
        ([("CornerA", 0, 1000000), ("CornerB", 1000000, 0)],
         [("CornerA", "CornerB", "CornerA")]),
    ]))
    suite.add("03_boundary", "max_name_len_20", format_suite([
        ([("a" * 20, 0, 0), ("B" * 20, 1000000, 1000000), ("c" * 19 + "D", 500000, 500000)],
         [("B" * 20, "a" * 20, "B" * 20), ("c" * 19 + "D", "B" * 20, "c" * 19 + "D")]),
    ]))
    suite.add("03_boundary", "duplicate_pair_tightening", format_suite([
        ([("A", 0, 0), ("B", 100, 0), ("Wfar", 1000, 0), ("Wnear", 100, 1)],
         [("Wfar", "B", "A"), ("Wnear", "A", "B")]),
        ([("A", 0, 0), ("B", 100, 0), ("Wone", 100, 1), ("Wtwo", 0, 1)],
         [("Wone", "A", "B"), ("Wtwo", "B", "A")]),
    ]))
    suite.add("03_boundary", "only_two_shooters_among_100", format_suite([
        ([(f"P{i:02d}" + "x" * 10, i * 10, i * 3) for i in range(100)],
         [("P50" + "x" * 10, "P00" + "x" * 10, "P99" + "x" * 10),
          ("P99" + "x" * 10, "P00" + "x" * 10, "P99" + "x" * 10)]),
    ]))

    suite.add("04_structured", "collinear_unique", format_suite([
        ([(chr(65 + i), i * 100, 0) for i in range(10)],
         [(chr(65 + i + 1), chr(65 + i), chr(65 + i + 1)) for i in range(9)]),
    ]))
    suite.add("04_structured", "reverse_collinear", format_suite([
        ([(chr(65 + i), i * 100, 0) for i in range(10)],
         [(chr(65 + i), chr(65 + i + 1), chr(65 + i)) for i in range(9)]),
    ]))
    suite.add("04_structured", "alternating_order", format_suite([
        ([(chr(65 + i), i * 50, (i % 2) * 50) for i in range(8)],
         [("E", "A", "E"), ("B", "E", "B"), ("F", "B", "F"), ("C", "F", "C"),
          ("G", "C", "G"), ("D", "G", "D"), ("H", "D", "H")]),
    ]))
    suite.add("04_structured", "grid_duplicate_obs", format_suite([
        ([("N0", 0, 0), ("N1", 10, 0), ("N2", 0, 10), ("N3", 10, 10)],
         [("N1", "N0", "N1")] * 5 + [("N2", "N1", "N2")] * 5 + [("N3", "N2", "N3")] * 5),
    ]))
    suite.add("04_structured", "star_unknown", format_suite([
        ([("Center", 500, 500)] + [(f"Leaf{chr(65 + i)}", 500 + 100 * (i + 1), 500) for i in range(6)],
         [(f"Leaf{chr(65 + i)}", "Center", f"Leaf{chr(65 + i)}") for i in range(6)]),
    ]))

    suite.add("05_adversarial", "three_cycle_impossible", format_suite([
        ([("A", 0, 0), ("B", 100, 0), ("C", 50, 87)],
         [("B", "A", "B"), ("C", "B", "C"), ("A", "C", "A")]),
    ]))
    suite.add("05_adversarial", "long_negative_cycle_12", format_suite([
        ([(chr(65 + i), i * 1000, (i * i) % 300) for i in range(12)],
         [(chr(65 + (i + 1) % 12), chr(65 + i), chr(65 + (i + 1) % 12)) for i in range(12)]),
    ]))
    suite.add("05_adversarial", "single_missing_link_unknown", format_suite([
        ([(chr(65 + i), i * 20, 0) for i in range(10)],
         [(chr(65 + i + 1), chr(65 + i), chr(65 + i + 1)) for i in range(9) if i != 4]),
    ]))
    suite.add("05_adversarial", "contradiction_with_non_shooters", format_suite([
        ([("W1", 0, 0), ("W2", 0, 10), ("A", 1, 0), ("B", 9, 0)],
         [("A", "B", "A"), ("B", "A", "B")]),
    ]))

    suite.random_cases(build_random_block, seeds=32, per_seed=12)

    exh_cases = []
    p2 = [("A", 0, 0), ("B", 10, 0)]
    single2 = [(w, a, b) for w in ("A", "B") for a in ("A", "B") for b in ("A", "B") if a != b]
    for i, o1 in enumerate(single2):
        exh_cases.append((f"n2_s{i:02d}", format_suite([(p2, [o1])])))
    for i in range(len(single2)):
        for j in range(i + 1, len(single2)):
            exh_cases.append((f"n2_p{i:02d}_{j:02d}", format_suite([(p2, [single2[i], single2[j]])])))
    suite.exhaustive_cases(lambda: exh_cases)

    max_in_text, max_in_out = build_max_input_case(20261111, dense_sign_mix=False)
    suite.add("08_max_input", "t100_n100_m1000", max_in_text, expected=max_in_out)

    max_out_text, max_out_out = build_max_output_case()
    suite.add("09_max_output", "t100_n100_len20_unique", max_out_text, expected=max_out_out)

    fmt_text = (
        "\r\n  3  \r\n"
        "\r\n"
        "4   2\r\n"
        "BillyTheKid\t0   0  \r\n"
        "  Andy 10\t0\r\n"
        "John 19 0\r\n"
        "Larry 20 0\r\n"
        "Andy   heard\tBillyTheKid  firing   before   John\r\n"
        "Larry heard John firing before BillyTheKid\r\n"
        "\r\n"
        "2 2\r\n"
        "Andy 0 0\r\n"
        "Beate 0 1\r\n"
        "Andy heard Beate firing before Andy\r\n"
        "Beate heard Andy firing before Beate\r\n"
        "\r\n"
        "3 1\r\n"
        "Andy 0 0\r\n"
        "Beate 0 1\r\n"
        "Charles 1 3\r\n"
        "Beate heard Andy firing before Charles\r\n"
    )
    suite.add("10_format", "crlf_tabs_blank_lines", fmt_text,
              expected="BillyTheKid John\nIMPOSSIBLE\nUNKNOWN\n", raw=True)

    state_block = (
        "3 2\nA 0 0\nB 10 0\nC 20 0\nB heard A firing before B\nC heard B firing before C\n"
        "2 2\nA 0 0\nB 1 0\nA heard B firing before A\nB heard A firing before B\n"
        "3 1\nX 0 0\nY 0 1\nZ 1 3\nY heard X firing before Z\n"
        "3 2\nA 0 0\nB 10 0\nC 20 0\nB heard A firing before B\nC heard B firing before C\n"
    )
    suite.add("11_state", "mixed_repeated_cases", "20\n" + state_block * 5)

    suite.add("12_numeric", "int32_overflow_coords", format_suite([
        ([("Origin", 0, 0), ("FarDiag", 1000000, 1000000), ("MidDiag", 500000, 500000)],
         [("FarDiag", "Origin", "FarDiag"), ("MidDiag", "Origin", "MidDiag"),
          ("FarDiag", "MidDiag", "FarDiag")]),
        ([("A", 0, 0), ("B", 1000000, 1000000)],
         [("A", "B", "A"), ("B", "A", "B")]),
    ]))
    suite.add("12_numeric", "large_triangle_inequality", format_suite([
        ([("P", 0, 0), ("Q", 1000000, 0), ("R", 500000, 866025)],
         [("Q", "P", "Q"), ("R", "Q", "R"), ("P", "R", "P")]),
        ([("P", 0, 0), ("Q", 1000000, 0), ("R", 500000, 866025)],
         [("Q", "P", "Q"), ("R", "Q", "R")]),
    ]))

    long_run_text, long_run_out = build_max_input_case(20262222, dense_sign_mix=True)
    suite.add("13_long_run", "t100_n100_m1000_dense_mixed", long_run_text, expected=long_run_out)

    ext_text, ext_out = build_max_input_case(20263333, dense_sign_mix=False)
    suite.add("14_extreme", "t100_n100_m1000_max_all", ext_text, expected=ext_out)

    env_text = (
        "003\r\n"
        "004\t002\r\n"
        "BillyTheKid 000000 000000\r\n"
        "Andy\t000010\t000000\r\n"
        "John 000019 000000\r\n"
        "Larry 000020 000000\r\n"
        "Andy heard BillyTheKid firing before John   \r\n"
        "Larry\theard\tJohn\tfiring\tbefore\tBillyTheKid\r\n"
        "002 002\r\n"
        "Andy 0 0\r\n"
        "Beate 0 1\r\n"
        "Andy heard Beate firing before Andy\r\n"
        "Beate heard Andy firing before Beate\r\n"
        "003 001\r\n"
        "Andy 0 0\r\n"
        "Beate 0 1\r\n"
        "Charles 1 3\r\n"
        "Beate heard Andy firing before Charles"
    )
    suite.add("15_envelope", "no_eof_nl_leading_zeros_crlf", env_text,
              expected="BillyTheKid John\nIMPOSSIBLE\nUNKNOWN\n", raw=True)

    chain_names = make_unique_names(100, 10, 1600)
    chain_people = [(chain_names[i], i * 1000, 0) for i in range(100)]
    chain_obs = [(chain_names[i + 1], chain_names[i], chain_names[i + 1]) for i in range(99)]
    rng_ch = random.Random(1600)
    shuffled_people = list(chain_people)
    shuffled_obs = list(chain_obs)
    rng_ch.shuffle(shuffled_people)
    rng_ch.shuffle(shuffled_obs)
    suite.add("16_recursion", "pure_chain_100", format_suite([(shuffled_people, shuffled_obs)]),
              expected=" ".join(chain_names) + "\n")

    mem_text, mem_out = build_max_input_case(20264444, dense_sign_mix=False)
    suite.add("17_memory", "max_alloc_t100_n100_m1000", mem_text, expected=mem_out)

    suite.add("18_precision", "near_1e7_distances", build_precision_case())

    col_names_prefix = "AbCdEfGhIjKlMnOpQrS"
    col_names = [col_names_prefix + ch for ch in string.ascii_letters[:50]]
    col_names += ["zYxWvUtSrQpOnMlKjIh" + ch for ch in string.ascii_letters[:50]]
    col_people = [(col_names[i], i * 100, (i * 37) % 10000) for i in range(100)]
    col_obs = [(col_names[i + 1], col_names[i], col_names[i + 1]) for i in range(99)]
    suite.add("19_collision", "shared_19char_prefix_100", format_suite([(col_people, col_obs)]),
              expected=" ".join(col_names) + "\n")

    suite.add("20_heuristic_trap", "positive_plus_negative_cycle", format_suite([
        ([("A", 0, 0), ("B", 10, 0), ("C", 14, 0), ("Wbc", 11, 0), ("Wca", 10, 0)],
         [("B", "A", "B"), ("Wbc", "B", "C"), ("Wca", "C", "A")]),
        ([("A", 0, 0), ("B", 10, 0), ("C", 14, 0), ("Wpos", 11, 0), ("Wneg", 0, 0)],
         [("B", "A", "B"), ("Wpos", "B", "C"), ("C", "B", "C")]),
    ]))
    suite.add("20_heuristic_trap", "transitive_forcing_via_pos_edge", format_suite([
        ([("A", 0, 0), ("B", 10, 0), ("C", 14, 0), ("W", 11, 0)],
         [("B", "A", "B"), ("W", "B", "C")]),
        ([("A", 0, 0), ("B", 10, 0), ("C", 14, 0), ("W", 11, 0), ("ExtraWitness", 500, 500)],
         [("B", "A", "B"), ("W", "B", "C"), ("C", "B", "C")]),
    ]))

    suite.add("20_heuristic_trap", "witness_closer_reverses_order", format_suite([
        ([("Billy", 0, 0), ("John", 100, 0), ("CloseBilly", 1, 0), ("CloseJohn", 99, 0)],
         [("CloseBilly", "Billy", "John"), ("CloseJohn", "John", "Billy")]),
        ([("Billy", 0, 0), ("John", 100, 0), ("CloseBilly", 1, 0), ("MidJohn", 51, 0)],
         [("MidJohn", "Billy", "John"), ("CloseBilly", "Billy", "John")]),
    ]))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    main()
