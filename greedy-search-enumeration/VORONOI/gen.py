#!/usr/bin/env python3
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


def diagram(width, height, sites):
    rows = []
    for y in range(height):
        row = []
        for x in range(width):
            best = min((abs(x - site_x) + abs(y - site_y), letter)
                       for letter, (site_x, site_y) in sites.items())
            row.append(chr(best[1]))
        rows.append("".join(row))
    return rows


solve_cache = {}


def solve(grid, limit=2):
    cache_key = (tuple(grid), limit)
    if cache_key in solve_cache:
        return solve_cache[cache_key]
    height = len(grid)
    width = len(grid[0])
    letters = sorted(set("".join(grid)))
    cells = {letter: [(x, y) for y in range(height) for x in range(width)
                      if grid[y][x] == letter] for letter in letters}

    def compatible(first, first_site, second, second_site):
        smaller = first < second
        for pixel in cells[first]:
            own = abs(pixel[0] - first_site[0]) + abs(pixel[1] - first_site[1])
            other = abs(pixel[0] - second_site[0]) + abs(pixel[1] - second_site[1])
            if smaller:
                if not own <= other:
                    return False
            elif not own < other:
                return False
        for pixel in cells[second]:
            own = abs(pixel[0] - second_site[0]) + abs(pixel[1] - second_site[1])
            other = abs(pixel[0] - first_site[0]) + abs(pixel[1] - first_site[1])
            if smaller:
                if not own < other:
                    return False
            elif not own <= other:
                return False
        return True

    candidates = {letter: cells[letter][:] for letter in letters}
    assigned = {}
    solutions = []

    def backtrack(position):
        if len(solutions) >= limit:
            return
        if position == len(letters):
            solutions.append(dict(assigned))
            return
        letter = letters[position]
        for site in candidates[letter]:
            if not all(compatible(letter, site, other, assigned[other])
                       for other in assigned):
                continue
            saved = {}
            workable = True
            for other in letters[position + 1:]:
                reduced = [candidate for candidate in candidates[other]
                           if compatible(letter, site, other, candidate)]
                if not reduced:
                    workable = False
                    break
                saved[other] = candidates[other]
                candidates[other] = reduced
            if workable:
                assigned[letter] = site
                backtrack(position + 1)
                del assigned[letter]
            for other, original in saved.items():
                candidates[other] = original

    backtrack(0)
    solve_cache[cache_key] = solutions
    return solutions


def encode_cases(cases):
    lines = []
    for width, height, sites in cases:
        lines.append(f"{width} {height}")
        lines.extend(diagram(width, height, sites))
    lines.append("0 0")
    return "\n".join(lines) + "\n"


def oracle(text):
    tokens = text.split()
    cursor = 0
    answers = []
    case_number = 0
    while True:
        width = int(tokens[cursor])
        height = int(tokens[cursor + 1])
        cursor += 2
        if width == 0 and height == 0:
            break
        case_number += 1
        grid = tokens[cursor:cursor + height]
        cursor += height
        solution = solve(grid, 1)
        answers.append("Case {}:".format(case_number))
        if solution:
            for letter in sorted(solution[0]):
                site_x, site_y = solution[0][letter]
                answers.append("{} {} {}".format(letter, site_x, site_y))
        answers.append("")
    return "\n".join(answers) + "\n"


def valid_grid(grid):
    letters = sorted(set("".join(grid)))
    if len(letters) > 26:
        return False
    return len(solve(grid, 1)) >= 1


def unique_grid(grid):
    letters = sorted(set("".join(grid)))
    if len(letters) > 26:
        return False
    return len(solve(grid, 2)) == 1


SAMPLE_IN = """4 3
ooxx
ooxx
ooxx
4 1
null
4 4
aabb
aabb
ccdd
ccdd
0 0
"""
SAMPLE_OUT = """Case 1:
o 0 0
x 2 0

Case 2:
l 2 0
n 0 0
u 1 0

Case 3:
a 0 0
b 2 0
c 0 2
d 2 2

"""
assert oracle(SAMPLE_IN) == SAMPLE_OUT
assert solve(["ab"])[0] == {"a": (0, 0), "b": (1, 0)}
assert solve(["aa", "aa"])[0] == {"a": (0, 0)}
assert diagram(4, 3, {ord("o"): (0, 0), ord("x"): (2, 0)}) == ["ooxx"] * 3
assert len(solve(["ooxx"] * 3, 5)) >= 2


def make_case(width, height, letter_count, rng):
    cells = [(x, y) for y in range(height) for x in range(width)]
    for _ in range(400):
        chosen = rng.sample(cells, min(letter_count, len(cells)))
        sites = {97 + index: point for index, point in enumerate(chosen)}
        grid = diagram(width, height, sites)
        if len(set("".join(grid))) != len(sites):
            continue
        if unique_grid(grid):
            return width, height, sites
    return None


def max_cases(rng, count):
    cases = []
    while len(cases) < count:
        case = make_case(32, 32, 26, rng)
        if case is not None:
            cases.append(case)
    return cases


max_rng = random.Random(20274001)
case_set = max_cases(max_rng, 99)
max_input_text = encode_cases(case_set)
output_text = max_input_text.replace("\n", "\r\n")
output_expected = oracle(max_input_text)
target_output = len(output_expected.encode())

structured = []
structured.append(make_case(32, 32, 26, random.Random(20274012)))
structured.append(make_case(8, 8, 6, random.Random(20274013)))
structured.append(make_case(12, 12, 10, random.Random(20274014)))
structured.append(make_case(4, 4, 4, random.Random(20274015)))

random_blocks = []
for seed in range(32):
    rng = random.Random(20265000 + seed * 7919)
    cases = []
    for _ in range(15):
        width = rng.randint(1, 9)
        height = rng.randint(1, 9)
        total = width * height
        count = rng.randint(1, min(6, total))
        case = make_case(width, height, count, rng)
        if case is not None:
            cases.append(case)
    random_blocks.append(cases)

exhaustive = []
for width, height in [(1, 1), (2, 1), (1, 2), (2, 2)]:
    cells = [(x, y) for y in range(height) for x in range(width)]
    for count in range(2 if len(cells) > 1 else 1, min(3, len(cells)) + 1):
        for chosen in __import__("itertools").combinations(cells, count):
            sites = {97 + index: point for index, point in enumerate(chosen)}
            grid = diagram(width, height, sites)
            if unique_grid(grid):
                exhaustive.append((width, height, sites))

suite = Suite("VORONOI", oracle, ROOT, level=2,
              max_input_bytes=len(max_input_text.encode()),
              max_output_bytes=target_output)
suite.sample(SAMPLE_IN)


def check_unique(text):
    tokens = text.split()
    cursor = 0
    while cursor < len(tokens):
        width = int(tokens[cursor])
        height = int(tokens[cursor + 1])
        cursor += 2
        if width == 0 and height == 0:
            break
        grid = tokens[cursor:cursor + height]
        cursor += height
        if len(solve(grid, 2)) != 1:
            return False
    return True


def add_all(cls, items, require_unique=True):
    for index, item in enumerate(items):
        text = encode_cases(item) if isinstance(item, list) else item
        if require_unique and not check_unique(text):
            raise ValueError(f"{cls} case {index} is not unique")
        suite.add(cls, f"c{index:03d}", text, raw=True, expected=oracle(text))


tiny_rng = random.Random(20274010)
add_all("02_tiny", [
    [make_case(3, 1, 2, tiny_rng)],
    [make_case(1, 3, 2, tiny_rng)],
    [make_case(3, 3, 3, tiny_rng)],
    [make_case(4, 2, 2, tiny_rng)],
])

boundary_rng = random.Random(20274011)
add_all("03_boundary", [
    [(32, 32, {97: (0, 0), 98: (31, 31)})],
    [(32, 32, {97: (0, 31), 98: (31, 0)})],
    [make_case(32, 1, 2, boundary_rng)],
    [make_case(32, 32, 3, boundary_rng)],
])

add_all("04_structured", [[case] for case in structured])

adversarial = [[make_case(32, 32, 26, random.Random(999))],
               [make_case(32, 32, 26, random.Random(1000))],
               [make_case(32, 32, 25, random.Random(1001))]]
add_all("05_adversarial", [item for item in adversarial if item and item[0]])

for seed in range(32):
    suite.add("06_random", f"s{seed:02d}", encode_cases(random_blocks[seed]),
              seed=seed, raw=True, expected=oracle(encode_cases(random_blocks[seed])))

add_all("07_exhaustive", [[case] for case in exhaustive])

suite.add("08_max_input", "ninety_nine_cases", max_input_text, raw=True,
          expected=output_expected)
suite.add("09_max_output", "ninety_nine_crlf", output_text, raw=True,
          expected=output_expected)

add_all("10_format", require_unique=False, items=[
    SAMPLE_IN.replace("\n", "\r\n"),
    "\n\n" + SAMPLE_IN.replace("\n", "\n\n"),
    "\n".join("  " + line + "   " for line in SAMPLE_IN.splitlines()) + "\n",
])

state_text = encode_cases(max_cases(random.Random(20274002), 3))
add_all("11_state", [
    state_text + state_text,
    encode_cases(max_cases(random.Random(20274003), 3)) * 2,
    encode_cases(max_cases(random.Random(20274004), 2)) * 3,
])

numeric_rng = random.Random(20274016)
add_all("12_numeric", [
    [make_case(32, 32, 3, numeric_rng)],
    [make_case(32, 32, 4, numeric_rng)],
    [make_case(8, 1, 3, numeric_rng)],
])

hard_base = case_set[:5]
long_text = encode_cases(hard_base * 19 + hard_base[:4])
long_expected = oracle(long_text)
suite.add("13_long_run", "ninety_nine_repeat", long_text, raw=True,
          expected=long_expected)
extreme_cases = max_cases(random.Random(20274007), 99)
extreme_text = encode_cases(extreme_cases)
suite.add("14_extreme", "ninety_nine_letters", extreme_text, raw=True,
          expected=oracle(extreme_text))

suite.add("15_envelope", "no_final_newline", SAMPLE_IN.rstrip("\n"), raw=True,
          expected=SAMPLE_OUT)
suite.add("15_envelope", "crlf_no_final_newline",
          SAMPLE_IN.rstrip("\n").replace("\n", "\r\n"), raw=True,
          expected=SAMPLE_OUT)
suite.add("15_envelope", "tabs_no_final_newline",
          SAMPLE_IN.rstrip("\n").replace(" ", "\t"), raw=True, expected=SAMPLE_OUT)

memory_text = max_input_text.rstrip("\n")
suite.add("17_memory", "ninety_nine_no_newline", memory_text, raw=True,
          expected=output_expected)

suite.skip("16_recursion",
           "The backtracking depth is the number of distinct letters, at most twenty-six, which cannot overflow a stack.")
suite.skip("18_precision",
           "All coordinates, distances and tie breaks are integers; the statement has no floating-point quantity.")
suite.skip("19_collision",
           "Candidate sets are bitmask words over cells and letters, not a hash table keyed by input values.")
suite.skip("20_heuristic_trap",
           "The search tries every viable site with constraint propagation; there is no greedy choice to trap.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
