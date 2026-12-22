#!/usr/bin/env python3
import math
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
while ROOT != ROOT.parent and not (ROOT / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_COORD = 1_000_000
MAX_MEMBERS = 1_000_000
MAX_INPUT_BYTES = 30_000_000
MAX_OUTPUT_BYTES = 13_000_000


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    team_count = int(tokens[0])
    query_count = int(tokens[1])
    origin_x = int(tokens[2])
    origin_y = int(tokens[3])
    gcd = math.gcd
    rays = defaultdict(list)
    answers = [0] * team_count
    pos = 4
    for team_idx in range(team_count):
        dx = int(tokens[pos]) - origin_x
        dy = int(tokens[pos + 1]) - origin_y
        members = int(tokens[pos + 2])
        pos += 3
        g = gcd(abs(dx), abs(dy))
        key = (dx // g, dy // g)
        dist_sq = dx * dx + dy * dy
        rays[key].append((dist_sq, team_idx, members))
    for group in rays.values():
        if len(group) == 1:
            answers[group[0][1]] = group[0][2]
        else:
            group.sort(key=lambda item: item[0])
            running = 0
            for _, team_idx, members in group:
                running += members
                answers[team_idx] = running
    out = [str(answers[int(tokens[pos + i]) - 1]) for i in range(query_count)]
    return "\n".join(out) + "\n"


def format_case(origin_x, origin_y, teams, queries):
    lines = [f"{len(teams)} {len(queries)} {origin_x} {origin_y}"]
    lines.extend(f"{x} {y} {members}" for x, y, members in teams)
    lines.extend(str(target) for target in queries)
    return "\n".join(lines) + "\n"


def verify_oracle_constants():
    sample = (
        "6 6 3 2\n"
        "5 6 3\n"
        "2 1 5\n"
        "4 4 2\n"
        "4 3 1\n"
        "5 4 2\n"
        "7 6 1\n"
        "6\n5\n4\n3\n2\n1\n"
    )
    assert oracle(sample) == "4\n3\n1\n2\n5\n5\n"
    opposite = format_case(5, 5, [(6, 6, 10), (7, 7, 20), (4, 4, 3), (3, 3, 7)], [1, 2, 3, 4])
    assert oracle(opposite) == "10\n30\n3\n10\n"
    overflow_32 = format_case(
        1,
        1,
        [(i + 2, 1, MAX_MEMBERS) for i in range(5000)],
        [1, 2148, 5000],
    )
    assert oracle(overflow_32) == "1000000\n2148000000\n5000000000\n"
    nearly_collinear = format_case(
        1,
        1,
        [(1_000_000, 999_999, 100), (999_999, 999_998, 200)],
        [1, 2],
    )
    assert oracle(nearly_collinear) == "100\n200\n"


def make_random_block(rng, per_seed):
    if rng.random() < 0.35:
        grid_side = rng.randint(15, 45)
        origin_x = rng.randint(1, grid_side)
        origin_y = rng.randint(1, grid_side)
        coord_low, coord_high = 1, grid_side
        member_high = 1000
    else:
        origin_x = rng.randint(1, MAX_COORD)
        origin_y = rng.randint(1, MAX_COORD)
        coord_low, coord_high = 1, MAX_COORD
        member_high = MAX_MEMBERS
    occupied = {(origin_x, origin_y)}
    teams = []
    if rng.random() < 0.5 and coord_high - coord_low > 200:
        for step in range(1, 25):
            nx = origin_x + step * 3
            ny = origin_y + step * 2
            if nx <= MAX_COORD and ny <= MAX_COORD and (nx, ny) not in occupied:
                occupied.add((nx, ny))
                teams.append((nx, ny, rng.randint(1, member_high)))
    while len(teams) < per_seed:
        x = rng.randint(coord_low, coord_high)
        y = rng.randint(coord_low, coord_high)
        if (x, y) in occupied:
            continue
        occupied.add((x, y))
        teams.append((x, y, rng.randint(1, member_high)))
    query_count = rng.randint(per_seed // 2, per_seed * 2)
    queries = [rng.randint(1, len(teams)) for _ in range(query_count)]
    return format_case(origin_x, origin_y, teams, queries)


def build_exhaustive_cases():
    cases = []
    origin = (2, 2)
    cells = [(x, y) for x in range(1, 4) for y in range(1, 4) if (x, y) != origin]
    for first_idx in range(len(cells)):
        for second_idx in range(first_idx + 1, len(cells)):
            teams = [
                (cells[first_idx][0], cells[first_idx][1], 3),
                (cells[second_idx][0], cells[second_idx][1], 7),
            ]
            cases.append((
                f"pair_{first_idx}_{second_idx}",
                format_case(origin[0], origin[1], teams, [1, 2]),
            ))
    small_ray = [(2, 2), (3, 3), (4, 4)]
    for idx in range(len(small_ray)):
        for jdx in range(len(small_ray)):
            if idx == jdx:
                continue
            for kdx in range(len(small_ray)):
                if kdx == idx or kdx == jdx:
                    continue
                teams = [
                    (small_ray[idx][0], small_ray[idx][1], 1),
                    (small_ray[jdx][0], small_ray[jdx][1], 2),
                    (small_ray[kdx][0], small_ray[kdx][1], 4),
                ]
                cases.append((
                    f"rayperm_{idx}{jdx}{kdx}",
                    format_case(1, 1, teams, [1, 2, 3]),
                ))
    return cases


def build_max_input_exact():
    team_count = 1_000_000
    query_count = 1_000_000
    origin_x = 1
    origin_y = 1
    lines = [f"{team_count} {query_count} {origin_x} {origin_y}"]
    xs = list(range(100_000, 1_000_001))
    extra = 1_000_000 - len(xs)
    for i, x in enumerate(xs):
        y = 1_000_000 if (i & 1) == 0 else 999_999
        lines.append(f"{x} {y} 1000000")
    for i in range(extra):
        lines.append(f"{100_000 + i} 999998 1000000")
    for i in range(query_count):
        target = 100_000 + ((i * 2654435761) % 900_001)
        lines.append(str(target))
    return "\n".join(lines) + "\n"


def build_max_output_case():
    team_count = 1_000_000
    query_count = 1_000_000
    origin_x = 1
    origin_y = 1
    lines = [f"{team_count} {query_count} {origin_x} {origin_y}"]
    for x in range(2, 1_000_001):
        lines.append(f"{x} 1 1000000")
    lines.append("1 2 1000000")
    lines.extend(["999999"] * query_count)
    text = "\n".join(lines) + "\n"
    expected = "999999000000\n" * query_count
    return text, expected


def build_long_run_case():
    team_count = 1_000_000
    query_count = 1_000_000
    origin_x = 500_000
    origin_y = 500_000
    rng = random.Random(20261301)
    lines = [f"{team_count} {query_count} {origin_x} {origin_y}"]
    occupied = {(origin_x, origin_y)}
    added = 0
    while added < team_count:
        x = rng.randint(1, MAX_COORD)
        y = rng.randint(1, MAX_COORD)
        if (x, y) in occupied:
            continue
        occupied.add((x, y))
        lines.append(f"{x} {y} {rng.randint(1, MAX_MEMBERS)}")
        added += 1
    for i in range(query_count):
        lines.append(str(((i * 999983) % team_count) + 1))
    return "\n".join(lines) + "\n"


def build_extreme_case():
    team_count = 1_000_000
    query_count = 1_000_000
    origin_x = 1
    origin_y = 1
    rng = random.Random(20261401)
    order = list(range(2, 1_000_001))
    rng.shuffle(order)
    lines = [f"{team_count} {query_count} {origin_x} {origin_y}"]
    farthest_id = 0
    for idx, x in enumerate(order):
        lines.append(f"{x} 1 1000000")
        if x == 1_000_000:
            farthest_id = idx + 1
    lines.append("1 1000000 1000000")
    rank_of_x = [0] * (1_000_001)
    for idx, x in enumerate(order):
        rank_of_x[x] = idx + 1
    query_ids = [farthest_id] * 900_000
    for idx in range(100_000):
        query_ids.append(rank_of_x[900_001 + idx])
    rng.shuffle(query_ids)
    lines.extend(str(q) for q in query_ids)
    text = "\n".join(lines) + "\n"
    expected_lines = []
    for q in query_ids:
        if q == team_count:
            expected_lines.append("1000000")
        else:
            x = order[q - 1]
            expected_lines.append(str((x - 1) * 1_000_000))
    return text, "\n".join(expected_lines) + "\n"


def build_memory_case():
    team_count = 1_000_000
    query_count = 1_000_000
    origin_x = 1_000_000
    origin_y = 1
    lines = [f"{team_count} {query_count} {origin_x} {origin_y}"]
    count = 0
    for row in range(1, 1001):
        for col in range(1, 1001):
            if col == origin_x and row == origin_y:
                continue
            lines.append(f"{col} {row} {((row * 1000 + col) % MAX_MEMBERS) + 1}")
            count += 1
            if count == team_count:
                break
        if count == team_count:
            break
    lines.extend(str(((i * 65537) % team_count) + 1) for i in range(query_count))
    return "\n".join(lines) + "\n"


def main():
    verify_oracle_constants()
    suite = Suite(
        "GOODF",
        oracle,
        ROOT / "geometry-grids" / "GOODF" if (ROOT / "geometry-grids" / "GOODF").exists() else Path(__file__).resolve().parent,
        level=2,
        max_total_bytes=320 * 1024 * 1024,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample(
        "6 6 3 2\n"
        "5 6 3\n"
        "2 1 5\n"
        "4 4 2\n"
        "4 3 1\n"
        "5 4 2\n"
        "7 6 1\n"
        "6\n5\n4\n3\n2\n1\n"
    )

    suite.add("02_tiny", "single_east", format_case(1, 1, [(2, 1, 1)], [1]))
    suite.add("02_tiny", "single_west", format_case(1_000_000, 1_000_000, [(999_999, 1_000_000, 1_000_000)], [1]))
    suite.add("02_tiny", "single_north", format_case(5, 5, [(5, 10, 42)], [1]))
    suite.add("02_tiny", "single_south", format_case(5, 5, [(5, 1, 7)], [1]))
    suite.add("02_tiny", "single_diag", format_case(10, 10, [(1, 1, 99)], [1]))
    suite.add("02_tiny", "two_same_ray", format_case(1, 1, [(100, 100, 5), (2, 2, 3)], [1, 2, 1]))

    suite.add(
        "03_boundary",
        "corners",
        format_case(
            1,
            1,
            [(1, 1_000_000, 1), (1_000_000, 1, 1_000_000), (1_000_000, 1_000_000, 1_000_000)],
            [1, 2, 3],
        ),
    )
    suite.add(
        "03_boundary",
        "far_corner_origin",
        format_case(
            1_000_000,
            1_000_000,
            [(1, 1, 500_000), (500_000, 500_000, 500_000), (1, 1_000_000, 1), (1_000_000, 1, 1)],
            [1, 2, 3, 4],
        ),
    )
    suite.add(
        "03_boundary",
        "max_delta_axes",
        format_case(
            500_000,
            500_000,
            [
                (1, 500_000, 1),
                (1_000_000, 500_000, 2),
                (500_000, 1, 4),
                (500_000, 1_000_000, 8),
                (1, 1, 16),
                (1_000_000, 1_000_000, 32),
                (1, 1_000_000, 64),
                (1_000_000, 1, 128),
            ],
            [1, 2, 3, 4, 5, 6, 7, 8],
        ),
    )

    eight_dir_teams = []
    for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)]:
        for step in range(1, 11):
            eight_dir_teams.append((100 + dx * step, 100 + dy * step, step * 10))
    suite.add(
        "04_structured",
        "eight_rays_sorted",
        format_case(100, 100, eight_dir_teams, list(range(1, len(eight_dir_teams) + 1))),
    )
    rev_teams = list(reversed(eight_dir_teams))
    suite.add(
        "04_structured",
        "eight_rays_reversed",
        format_case(100, 100, rev_teams, list(range(len(rev_teams), 0, -1))),
    )
    equal_m_teams = [(10 + k * 2, 10 + k * 3, 5) for k in range(1, 51)]
    suite.add("04_structured", "single_ray_equal_m", format_case(10, 10, equal_m_teams, list(range(1, 51))))
    ring_teams = []
    for x in range(1, 22):
        for y in range(1, 22):
            if (x, y) != (11, 11):
                ring_teams.append((x, y, (x + y) % 7 + 1))
    suite.add("04_structured", "full_grid_21", format_case(11, 11, ring_teams, list(range(1, len(ring_teams) + 1))))

    alt_opp = []
    for k in range(1, 201):
        alt_opp.append((500 + k, 500 + 2 * k, k))
        alt_opp.append((500 - k, 500 - 2 * k, k + 1000))
    suite.add("05_adversarial", "alternating_opposite", format_case(500, 500, alt_opp, list(range(1, len(alt_opp) + 1))))
    rng_adv = random.Random(20260501)
    single_shuffled = [(1 + k, 1 + 2 * k, rng_adv.randint(1, 1000)) for k in range(1, 1001)]
    rng_adv.shuffle(single_shuffled)
    suite.add(
        "05_adversarial",
        "single_ray_shuffled",
        format_case(1, 1, single_shuffled, [rng_adv.randint(1, 1000) for _ in range(1000)]),
    )
    primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71]
    distinct_prime_rays = [(1000 + p, 1000 + q, p * q) for p in primes for q in primes if p != q]
    suite.add(
        "05_adversarial",
        "all_distinct_primes",
        format_case(1000, 1000, distinct_prime_rays, list(range(1, len(distinct_prime_rays) + 1))),
    )

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(build_exhaustive_cases)

    max_in_text = build_max_input_exact()
    suite.add("08_max_input", "max_n_q_7digit", max_in_text)

    max_out_text, max_out_expected = build_max_output_case()
    suite.add("09_max_output", "max_ray_sum_1m", max_out_text, expected=max_out_expected)

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "  6   6   3   2  \n\n"
        "5   6   3\n"
        "  2 1 5  \n\n"
        "4 4 2\n4 3 1\n5 4 2\n7 6 1\n\n"
        "6\n\n5\n4\n3\n2\n1\n",
    )
    suite.add(
        "10_format",
        "crlf_and_padding",
        "4 4 10 10\r\n11 10 2\r\n12 10 3\r\n9 10 5\r\n8 10 7\r\n1\r\n2\r\n3\r\n4\r\n",
        raw=True,
        expected="2\n5\n5\n12\n",
    )

    suite.add(
        "11_state",
        "repeated_queries_cycle",
        format_case(
            1,
            1,
            [(1 + k, 1, k) for k in range(1, 201)] + [(1, 1 + k, k * 2) for k in range(1, 201)],
            [1, 200, 1, 200, 201, 400, 201, 400, 100, 300, 100, 300] * 50,
        ),
    )

    num_teams = [(2 + k, 2, MAX_MEMBERS) for k in range(1, 5001)]
    suite.add(
        "12_numeric",
        "int32_overflow_chain",
        format_case(2, 2, num_teams, [1, 2147, 2148, 4294, 4295, 5000]),
    )
    suite.add(
        "12_numeric",
        "bitpack_extremes",
        format_case(
            500_000,
            500_000,
            [
                (1, 1, MAX_MEMBERS),
                (1_000_000, 1_000_000, MAX_MEMBERS),
                (1, 1_000_000, MAX_MEMBERS),
                (1_000_000, 1, MAX_MEMBERS),
                (499_999, 500_000, MAX_MEMBERS),
                (500_001, 500_000, MAX_MEMBERS),
                (500_000, 499_999, MAX_MEMBERS),
                (500_000, 500_001, MAX_MEMBERS),
                (1, 499_999, MAX_MEMBERS),
                (1_000_000, 500_001, MAX_MEMBERS),
            ],
            list(range(1, 11)),
        ),
    )

    suite.add("13_long_run", "random_1m_distinct", build_long_run_case())

    extreme_text, extreme_expected = build_extreme_case()
    suite.add("14_extreme", "combined_maxima", extreme_text, expected=extreme_expected)

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "3 3 1 1\n2 2 10\n3 3 20\n4 4 30\n3\n2\n1",
        raw=True,
        expected="60\n30\n10\n",
    )
    suite.add(
        "15_envelope",
        "leading_zeros_tabs_crlf",
        "0004\t0004\t0003\t0002\r\n"
        "0005\t0006\t0003   \r\n"
        "   0004\t0004\t0002\r\n"
        "\t\r\n"
        "0002\t0001\t0005\r\n"
        "0001\t0001\t0009\r\n"
        "0001\r\n0002\r\n0003\r\n0004",
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "GOODF defines independent ray prefix sums on a flat grid with no graph, tree, or recursive structure.",
    )

    suite.add("17_memory", "full_grid_1m", build_memory_case())

    precision_teams = [
        (1_000_000, 999_999, 1),
        (999_999, 999_998, 2),
        (999_998, 999_997, 4),
        (1_000_000, 999_998, 8),
        (999_999, 999_997, 16),
        (500_000, 499_999, 32),
        (999_999, 999_999, 64),
        (500_000, 500_000, 128),
        (1_000_000, 2, 256),
        (999_999, 2, 512),
        (2, 1_000_000, 1024),
        (2, 999_999, 2048),
    ]
    suite.add(
        "18_precision",
        "near_collinear_long_rays",
        format_case(1, 1, precision_teams, list(range(1, len(precision_teams) + 1))),
    )

    collision_teams = []
    seen_col = {(500_000, 500_000)}
    for exp in range(1, 19):
        step = 1 << exp
        if step < 499_999:
            for sgn_x in (-1, 1):
                for sgn_y in (-1, 1):
                    pt = (500_000 + sgn_x * step, 500_000 + sgn_y)
                    if pt not in seen_col:
                        seen_col.add(pt)
                        collision_teams.append((pt[0], pt[1], exp))
    for k in range(1, 200):
        for dx, dy in [(1, k), (k, 1), (-1, k), (k, -1), (1, -k), (-k, 1), (-1, -k), (-k, -1)]:
            pt = (500_000 + dx, 500_000 + dy)
            if pt not in seen_col:
                seen_col.add(pt)
                collision_teams.append((pt[0], pt[1], k))
    suite.add(
        "19_collision",
        "clustered_power2_directions",
        format_case(500_000, 500_000, collision_teams, list(range(1, len(collision_teams) + 1))),
    )

    trap_teams = [
        (11, 11, 100),
        (12, 12, 200),
        (9, 9, 1),
        (8, 8, 2),
        (10, 11, 5),
        (10, 13, 7),
        (10, 9, 11),
        (11, 10, 13),
        (9, 10, 17),
        (15, 15, 19),
        (13, 13, 23),
    ]
    suite.add(
        "20_heuristic_trap",
        "opposite_ray_and_unsorted",
        format_case(10, 10, trap_teams, [1, 2, 3, 4, 10, 11, 10, 6, 7, 8, 9]),
    )

    suite.write()


if __name__ == "__main__":
    main()
