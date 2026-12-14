#!/usr/bin/env python3
import heapq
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

SAMPLE = (
    "2\n"
    "3 7\n3442211\n34$221X\n3442211\n"
    "3 7\n001000$\n$010X0$\n0010000\n"
)
INFINITY = float("inf")


def grid_distances(rows):
    height = len(rows)
    width = len(rows[0])
    start = None
    targets = []
    for r in range(height):
        for c in range(width):
            if rows[r][c] == "X":
                start = (r, c)
            elif rows[r][c] == "$":
                targets.append((r, c))
    if start is None:
        return None
    dist = [[INFINITY] * width for _ in range(height)]
    dist[start[0]][start[1]] = 0
    queue = [(0, start[0], start[1])]
    while queue:
        d, r, c = heapq.heappop(queue)
        if d != dist[r][c]:
            continue
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if not (0 <= nr < height and 0 <= nc < width):
                continue
            a = rows[r][c]
            b = rows[nr][nc]
            if a in "X$" or b in "X$":
                weight = 2
            else:
                difference = abs(ord(a) - ord(b))
                if difference > 1:
                    continue
                weight = 1 if difference == 0 else 3
            candidate = d + weight
            if candidate < dist[nr][nc]:
                dist[nr][nc] = candidate
                heapq.heappush(queue, (candidate, nr, nc))
    return [dist[r][c] for r, c in targets]


def floyd_distances(rows):
    height = len(rows)
    width = len(rows[0])
    nodes = [(r, c) for r in range(height) for c in range(width)]
    index = {node: i for i, node in enumerate(nodes)}
    size = len(nodes)
    dist = [[INFINITY] * size for _ in range(size)]
    for i in range(size):
        dist[i][i] = 0
    for r in range(height):
        for c in range(width):
            for dr, dc in ((1, 0), (0, 1)):
                nr, nc = r + dr, c + dc
                if nr >= height or nc >= width:
                    continue
                a = rows[r][c]
                b = rows[nr][nc]
                if a in "X$" or b in "X$":
                    weight = 2
                else:
                    difference = abs(ord(a) - ord(b))
                    if difference > 1:
                        continue
                    weight = 1 if difference == 0 else 3
                i = index[(r, c)]
                j = index[(nr, nc)]
                dist[i][j] = min(dist[i][j], weight)
                dist[j][i] = dist[i][j]
    for k in range(size):
        for i in range(size):
            if dist[i][k] == INFINITY:
                continue
            for j in range(size):
                candidate = dist[i][k] + dist[k][j]
                if candidate < dist[i][j]:
                    dist[i][j] = candidate
    start = next(index[node] for node in nodes if rows[node[0]][node[1]] == "X")
    return [dist[start][index[(r, c)]] for r, c in nodes if rows[r][c] == "$"]


def best_makespan(distances):
    count = len(distances)
    if count == 0:
        return 0
    d = sorted(distances, reverse=True)
    if count == 1:
        return d[0]
    prefix = [0] * (count + 1)
    for i in range(count):
        prefix[i + 1] = prefix[i] + d[i]
    suffix = [0] * (count + 1)
    for i in range(count - 1, -1, -1):
        suffix[i] = suffix[i + 1] + d[i]

    def feasible(limit):
        if limit < d[0]:
            return False
        for g in range(1, count):
            high = (limit + d[0]) // 2 - prefix[g]
            if high < 0:
                continue
            rest = suffix[g + 1]
            high = min(high, rest)
            low = max(rest - (limit - d[g]) // 2, 0)
            if low > high:
                continue
            bits = 1
            for value in d[g + 1:]:
                bits |= bits << value
            if (bits >> low) & ((1 << (high - low + 1)) - 1):
                return True
        return False

    low = 0
    high = 2 * prefix[count] - d[0]
    while low < high:
        middle = (low + high) // 2
        if feasible(middle):
            high = middle
        else:
            low = middle + 1
    return low


def brute_makespan(distances):
    count = len(distances)
    best = None
    for mask in range(1 << count):
        first = [distances[i] for i in range(count) if mask >> i & 1]
        second = [distances[i] for i in range(count) if not mask >> i & 1]
        a = 2 * sum(first) - max(first) if first else 0
        b = 2 * sum(second) - max(second) if second else 0
        value = max(a, b)
        if best is None or value < best:
            best = value
    return best


def greedy_makespan(distances):
    loads = [0, 0]
    sets = [[], []]
    for value in sorted(distances, reverse=True):
        side = 0 if loads[0] <= loads[1] else 1
        sets[side].append(value)
        loads[side] += value
    costs = [2 * sum(values) - max(values) if values else 0 for values in sets]
    return max(costs)


for trial in range(300):
    generator = random.Random(9100 + trial)
    count = generator.randint(0, 12)
    values = [generator.randint(1, 40) for _ in range(count)]
    assert best_makespan(values) == brute_makespan(values), values

for trial in range(120):
    generator = random.Random(4200 + trial)
    height = generator.randint(1, 4)
    width = generator.randint(1, 4)
    cells = [[generator.choice("019$") for _ in range(width)] for _ in range(height)]
    cells[generator.randrange(height)][generator.randrange(width)] = "X"
    rows = ["".join(row) for row in cells]
    fast = grid_distances(rows)
    slow = floyd_distances(rows)
    assert fast == slow, (rows, fast, slow)


def solve_case(rows):
    distances = grid_distances(rows)
    if distances is None or any(value == INFINITY for value in distances):
        return -1
    return best_makespan(distances)


def oracle(text):
    tokens = text.split()
    position = 0
    case_count = int(tokens[position])
    position += 1
    answers = []
    for _ in range(case_count):
        height = int(tokens[position])
        _width = int(tokens[position + 1])
        position += 2
        rows = tokens[position:position + height]
        position += height
        answers.append(str(solve_case(rows)))
    return "\n".join(answers) + "\n"


assert oracle(SAMPLE) == "8\n13\n"


def document(cases):
    text = f"{len(cases)}\n"
    for rows in cases:
        text += f"{len(rows)} {len(rows[0])}\n"
        for row in rows:
            text += row + "\n"
    return text


def place(base, start, targets):
    cells = [list(row) for row in base]
    cells[start[0]][start[1]] = "X"
    for r, c in targets:
        cells[r][c] = "$"
    return ["".join(row) for row in cells]


def random_grid(rng, height, width, buildings, heights="012"):
    cells = [[rng.choice(heights) for _ in range(width)] for _ in range(height)]
    positions = [(r, c) for r in range(height) for c in range(width)]
    rng.shuffle(positions)
    r, c = positions[0]
    cells[r][c] = "X"
    for r, c in positions[1:1 + buildings]:
        cells[r][c] = "$"
    return ["".join(row) for row in cells]


def comb_grid(building_count):
    height = 50
    width = 50
    cells = [["9"] * width for _ in range(height)]
    order = []
    for band in range(25):
        columns = range(width) if band % 2 == 0 else range(width - 1, -1, -1)
        for column in columns:
            order.append((2 * band, column))
        if 2 * band + 1 < height:
            connector = width - 1 if band % 2 == 0 else 0
            order.append((2 * band + 1, connector))
    for position, (r, c) in enumerate(order):
        cells[r][c] = str(position % 2)
    cells[order[0][0]][order[0][1]] = "X"
    for r, c in order[-building_count:]:
        cells[r][c] = "$"
    return ["".join(row) for row in cells]


generator = random.Random(20261214)
MAX_CASES = [random_grid(generator, 50, 50, 20, heights="01") for _ in range(30)]
MAX_INPUT = document(MAX_CASES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT_CASES = [comb_grid(20) for _ in range(30)]
MAX_OUTPUT = document(MAX_OUTPUT_CASES)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("DP", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))

suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    document([["X"]]),
    document([["X$"]]),
    document([["$X"]]),
    document([["X0"]]),
    document([["X9$"]]),
])

suite.add_many("03_boundary", [
    document([["X" + "0" * 49]]),
    document([["X"] + ["0"] * 49]),
    document([["X90$"]]),
    document([["X", "$"]]),
    document([["X" + "9" * 49]]),
])

ascending = [[str((r + c) % 10) for c in range(10)] for r in range(10)]
descending = [[str(9 - (r + c) % 10) for c in range(10)] for r in range(10)]
alternating = [[str((r + c) % 2) for c in range(10)] for r in range(10)]
equal = [["0"] * 10 for _ in range(10)]
striped = ["0123456789" for _ in range(10)]
suite.add_many("04_structured", [
    document([place(ascending, (0, 0), [(9, 9), (5, 5)])]),
    document([place(descending, (9, 0), [(0, 9), (4, 4)])]),
    document([place(alternating, (0, 0), [(9, 9), (4, 6)])]),
    document([place(equal, (0, 0), [(9, 9), (0, 9), (9, 0)])]),
    document([place(striped, (0, 0), [(5, 5)])]),
])

wall = [["0"] * 50 for _ in range(50)]
for r in range(49):
    wall[r][25] = "9"
wall_case = place(wall, (0, 0), [(0, 49)])
suite.add_many("05_adversarial", [
    document([wall_case]),
    document([comb_grid(1)]),
    document([["X" + "9" * 24 + "0" * 25]]),
])


def random_document(rng, count):
    cases = []
    for _ in range(count):
        height = rng.randint(1, 8)
        width = rng.randint(1, 8)
        buildings = rng.randint(0, min(6, height * width - 1))
        cases.append(random_grid(rng, height, width, buildings))
    return document(cases)


suite.random_cases(random_document, seeds=32, per_seed=3)


def exhaustive_blocks():
    pairs = ["X0", "X1", "X$", "X9", "0X", "1X", "$X", "9X"]
    yield "pairs_a", document([[pair] for pair in pairs[:4]])
    yield "pairs_b", document([[pair] for pair in pairs[4:]])
    triples = []
    for position in range(3):
        for a in "01$":
            for b in "01$":
                row = list("010")
                row[position] = "X"
                row[(position + 1) % 3] = a
                row[(position + 2) % 3] = b
                triples.append("".join(row))
    for index in range(0, len(triples), 9):
        yield f"triples_{index:02d}", document([[row] for row in triples[index:index + 9]])
    quads = []
    for first in "0$":
        for second in "0$":
            for third in "0$":
                quads.append(["X" + first, second + third])
    yield "quads", document(quads)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thirty_max_cases", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "thirty_combs", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

FORMAT_BASE = document([["X0$", "000", "0$0"]])
suite.add_many("10_format", [
    FORMAT_BASE.replace("\n", " \n"),
    FORMAT_BASE.replace("3 3", "3\t3"),
    FORMAT_BASE.replace("\n", "\n\n"),
    FORMAT_BASE.replace("3 3", "03 3"),
])

UNREACHABLE = ["X90$"]
REACHABLE = ["X0$0"]
suite.add_many("11_state", [
    document([UNREACHABLE, REACHABLE]),
    document([REACHABLE, UNREACHABLE, REACHABLE]),
    document([REACHABLE, REACHABLE]),
])

all_nines = place([["9"] * 50 for _ in range(50)], (0, 0), [(49, 49), (25, 25)])
checker = [[str((r + c) % 2 * 9) for c in range(10)] for r in range(10)]
checker_case = place(checker, (0, 1), [(0, 3)])
suite.add_many("12_numeric", [
    document([all_nines]),
    document([checker_case]),
    document([["X" + "8" * 49]]),
])

suite.add("13_long_run", "thirty_small", document([["X0$", "000", "0$0"]] * 30))
suite.add("14_extreme", "comb_twenty", document([comb_grid(20)]))

ENVELOPE_BASE = document([["X00$", "0000", "0$00"]])
suite.add("15_envelope", "no_final_newline", ENVELOPE_BASE[:-1], raw=True)
suite.add("15_envelope", "tabs", ENVELOPE_BASE.replace("3 4", "3\t4"))
suite.add("15_envelope", "trailing_spaces", ENVELOPE_BASE.replace("\n", "  \n"))
suite.add("15_envelope", "crlf", ENVELOPE_BASE.replace("\n", "\r\n"))

memory_grid = random_grid(random.Random(777001), 50, 50, 20, heights="012")
suite.add("17_memory", "max_alloc", document([memory_grid]))


def trap_case():
    for trial in range(4000):
        rng = random.Random(5100 + trial)
        count = rng.randint(4, 8)
        columns = sorted(rng.sample(range(1, 50), count))
        row = ["0"] * 50
        row[0] = "X"
        for column in columns:
            row[column] = "$"
        rows = ["".join(row)]
        distances = grid_distances(rows)
        if any(value == INFINITY for value in distances):
            continue
        if greedy_makespan(distances) > best_makespan(distances):
            return rows
    raise AssertionError("no heuristic trap found")


suite.add("20_heuristic_trap", "greedy_fails", document([trap_case()]))

suite.skip("16_recursion", "the grid search is an iterative Dijkstra, no recursion depth exists")
suite.skip("18_precision", "all path costs are small integers, exact in 32-bit arithmetic")
suite.skip("19_collision", "the solution uses no hashing, only arrays, a heap and bit masks")

assert max(len(case["text"].encode("utf-8")) for case in suite.cases) == len(MAX_INPUT.encode("ascii"))
assert max(len(case["expected"].encode("utf-8")) for case in suite.cases) == len(MAX_OUTPUT_EXPECTED.encode("ascii"))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
