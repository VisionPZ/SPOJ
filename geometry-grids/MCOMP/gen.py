#!/usr/bin/env python3
import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

CODE = "MCOMP"
MAX_COORD = 100000
SAMPLE = "3\n0 0\n0 2\n2 0\n"


def parse_points(text):
    tokens = text.split()
    count = int(tokens[0])
    points = []
    for index in range(count):
        points.append((int(tokens[1 + 2 * index]), int(tokens[2 + 2 * index])))
    return points


def brute_bottleneck(points):
    count = len(points)
    used = [False] * count
    cheapest = [10 ** 9] * count
    cheapest[0] = 0
    answer = 0
    for _ in range(count):
        pick = -1
        for index in range(count):
            if not used[index] and (pick == -1 or cheapest[index] < cheapest[pick]):
                pick = index
        used[pick] = True
        if cheapest[pick] > answer:
            answer = cheapest[pick]
        for other in range(count):
            if not used[other]:
                distance = abs(points[pick][0] - points[other][0]) + \
                           abs(points[pick][1] - points[other][1])
                if distance < cheapest[other]:
                    cheapest[other] = distance
    return answer


def bottleneck(points):
    count = len(points)
    rotated_x = [x + y for x, y in points]
    rotated_y = [x - y for x, y in points]
    order = sorted(range(count), key=lambda index: rotated_x[index])
    values = sorted(set(rotated_y))
    rank_of = {value: rank for rank, value in enumerate(values)}
    ranks = [rank_of[value] for value in rotated_y]
    rank_count = len(values)

    def connected(limit):
        tree = [0] * (rank_count + 1)
        holder = [-1] * rank_count
        parent = list(range(count))
        active_count = 0

        def find(node):
            while parent[node] != node:
                parent[node] = parent[parent[node]]
                node = parent[node]
            return node

        def unite(first, second):
            first_root = find(first)
            second_root = find(second)
            if first_root == second_root:
                return 0
            parent[first_root] = second_root
            return 1

        def add(rank, delta):
            rank += 1
            while rank <= rank_count:
                tree[rank] += delta
                rank += rank & (-rank)

        def prefix(rank):
            total = 0
            while rank > 0:
                total += tree[rank]
                rank -= rank & (-rank)
            return total

        def select(target):
            position = 0
            step = 1 << (rank_count.bit_length() - 1)
            while step:
                candidate = position + step
                if candidate <= rank_count and tree[candidate] < target:
                    position = candidate
                    target -= tree[candidate]
                step >>= 1
            return position

        components = count
        left = 0
        for point in order:
            coord = rotated_x[point]
            while left < count and rotated_x[order[left]] < coord - limit:
                leaving = order[left]
                add(ranks[leaving], -1)
                if holder[ranks[leaving]] == leaving:
                    holder[ranks[leaving]] = -1
                active_count -= 1
                left += 1
            rank = ranks[point]
            below = prefix(rank)
            if below >= 1:
                lower_rank = select(below)
                if holder[lower_rank] != -1 and values[lower_rank] >= rotated_y[point] - limit:
                    components -= unite(point, holder[lower_rank])
            if below < active_count:
                upper_rank = select(below + 1)
                if holder[upper_rank] != -1 and values[upper_rank] <= rotated_y[point] + limit:
                    components -= unite(point, holder[upper_rank])
            add(rank, 1)
            holder[rank] = point
            active_count += 1
            if components == 1:
                return True
        return components == 1

    low = 0
    high = max(max(rotated_x) - min(rotated_x), max(rotated_y) - min(rotated_y))
    while low < high:
        middle = (low + high) // 2
        if connected(middle):
            high = middle
        else:
            low = middle + 1
    return low


def oracle(text):
    return f"{bottleneck(parse_points(text))}\n"


def block(points):
    return str(len(points)) + "\n" + "".join(f"{x} {y}\n" for x, y in points)


def random_block(rng, per_seed):
    reach = rng.choice([3, 20, 1000, MAX_COORD])
    points = [(rng.randint(0, reach), rng.randint(0, reach)) for _ in range(per_seed)]
    return block(points)


def exhaustive_blocks():
    coordinates = [(x, y) for x in range(2) for y in range(2)]
    for count in range(3, 5):
        for index, combo in enumerate(itertools.combinations_with_replacement(coordinates, count)):
            yield f"n{count}_{index:04d}", block(list(combo))


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=1400000, max_output_bytes=7)

    assert oracle(SAMPLE) == "2\n"
    assert oracle("2\n0 0\n100000 100000\n") == "200000\n"
    assert oracle("2\n7 7\n7 7\n") == "0\n"
    rng_check = random.Random(99)
    for _ in range(200):
        size = rng_check.randint(2, 9)
        reach = rng_check.choice([2, 8, 50])
        probe = [(rng_check.randint(0, reach), rng_check.randint(0, reach))
                 for _ in range(size)]
        assert bottleneck(probe) == brute_bottleneck(probe), probe

    suite.sample(SAMPLE)

    suite.add_many("02_tiny", [
        block([(0, 0), (0, 0)]),
        block([(0, 0), (1, 0)]),
        block([(0, 0), (100000, 100000)]),
        block([(5, 5), (5, 5), (5, 5)]),
        block([(100000, 100000), (99999, 99999)]),
    ])

    suite.add("03_boundary", "four_corners",
              block([(0, 0), (0, MAX_COORD), (MAX_COORD, 0), (MAX_COORD, MAX_COORD)]))
    suite.add("03_boundary", "opposite_corners",
              block([(MAX_COORD, 0), (0, MAX_COORD)]))
    suite.add("03_boundary", "axis_extremes",
              block([(0, 0), (MAX_COORD, 0), (0, MAX_COORD), (MAX_COORD, MAX_COORD)]))
    suite.add("03_boundary", "one_far_many_near",
              block([(MAX_COORD, MAX_COORD)] * 500 + [(0, 0)]))
    suite.add("03_boundary", "unit_step",
              block([(0, 0), (1, 1)]))

    suite.add("04_structured", "sorted_line",
              block([(index * 1000, 0) for index in range(101)]))
    suite.add("04_structured", "reverse_line",
              block([((100 - index) * 1000, 0) for index in range(101)]))
    suite.add("04_structured", "all_equal",
              block([(50000, 50000)] * 1000))
    suite.add("04_structured", "duplicate_clusters",
              block([(3, 5), (3, 5), (3, 5), (5, 3), (0, 0), (0, 0)] * 20))
    suite.add("04_structured", "alternating",
              block([(0, MAX_COORD) if index % 2 == 0 else (MAX_COORD, 0)
                     for index in range(200)]))
    suite.add("04_structured", "two_clusters",
              block([(index % 50, index % 50) for index in range(500)] +
                    [(MAX_COORD - index % 50, MAX_COORD - index % 50)
                     for index in range(500)]))
    suite.add("04_structured", "staircase",
              block([(index * 100, index * 100) for index in range(200)]))

    suite.add("05_adversarial", "anti_diagonal",
              block([(index, MAX_COORD - index) for index in range(MAX_COORD + 1)]))
    suite.add("05_adversarial", "parabola",
              block([(index, (index * index) % (MAX_COORD + 1))
                     for index in range(MAX_COORD + 1)]))
    suite.add("05_adversarial", "far_clusters",
              block([(index % 1000, index % 1000) for index in range(50000)] +
                    [(MAX_COORD - index % 1000, MAX_COORD - index % 1000)
                     for index in range(50000)]))
    suite.add("05_adversarial", "exponential_gaps",
              block([(min(MAX_COORD, (1 << step) - 1), 0) for step in range(17)] +
                    [(MAX_COORD, 0)]))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_blocks)

    max_rng = random.Random(4242)
    max_points = [(MAX_COORD, MAX_COORD)] * 85000 + \
                 [(max_rng.randint(0, MAX_COORD), max_rng.randint(0, MAX_COORD))
                  for _ in range(15000)]
    suite.add("08_max_input", "full", block(max_points))

    suite.add("09_max_output", "widest_answer",
              block([(0, 0), (MAX_COORD, MAX_COORD), (50000, 50000)]))

    suite.add_many("10_format", [
        " 3 \n 0 0 \n 0 2 \n 2 0 \n",
        "3\n0\t0\n0\t2\n2\t0\n",
        "3\r\n0 0\r\n0 2\r\n2 0\r\n",
        "\n3\n\n0 0\n\n0 2\n\n2 0\n\n",
        "3\n0  0\n0   2\n2    0\n",
    ])

    suite.add_many("11_state", [
        block([(5, 7)] * 5000),
        block([(5, 7), (5, 7), (9, 11), (9, 11)] * 250),
        block([(index % 97, index % 89) for index in range(5000)]),
    ])

    suite.add_many("12_numeric", [
        block([(MAX_COORD, MAX_COORD), (MAX_COORD - 1, MAX_COORD - 1), (0, 0)]),
        block([(0, MAX_COORD), (MAX_COORD, 0), (1, 1)]),
        block([(MAX_COORD, MAX_COORD)] * 1000 + [(0, 0)]),
    ])

    long_rng = random.Random(777)
    suite.add("13_long_run", "many_points",
              block([(index, (index * 7919) % (MAX_COORD + 1))
                     for index in range(MAX_COORD)]))

    extreme_rng = random.Random(888)
    suite.add("14_extreme", "combined",
              block([(extreme_rng.randint(99000, MAX_COORD),
                      extreme_rng.randint(99000, MAX_COORD))
                     for _ in range(MAX_COORD)]))

    suite.add("15_envelope", "no_trailing_newline", "2\n0 0\n1 1", raw=True)
    suite.add("15_envelope", "leading_zeros", "0002\n000 000\n001 001\n", raw=True)
    suite.add("15_envelope", "tabs", "2\n0\t0\n1\t1\n", raw=True)
    suite.add("15_envelope", "carriage_returns", "2\r\n0 0\r\n1 1\r\n", raw=True)
    suite.add("15_envelope", "trailing_spaces", "2 \n0 0 \n1 1 \n", raw=True)
    suite.add("15_envelope", "blank_separators", "\n\n2\n\n0 0\n\n1 1\n\n", raw=True)

    memory_rng = random.Random(555)
    suite.add("17_memory", "max_points",
              block([(memory_rng.randint(0, MAX_COORD), memory_rng.randint(0, MAX_COORD))
                     for _ in range(MAX_COORD)]))

    suite.skip("16_recursion",
               "the octant sweep and Kruskal run in flat loops, so the statement has no recursive structure")
    suite.skip("18_precision",
               "the coordinates xi, yi are integers and the answer is an integer Manhattan distance, so the statement has no floating point")
    suite.skip("19_collision",
               "the solution uses an ordered map and array union-find, and the statement defines no hash keys")
    suite.skip("20_heuristic_trap",
               "Kruskal on the eight-octant candidate graph is exact, so the statement offers no heuristic choice")

    report = suite.write()
    print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")


if __name__ == "__main__":
    main()
