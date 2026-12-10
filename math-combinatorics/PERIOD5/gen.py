#!/usr/bin/env python3
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while not (REPO / "skills/spoj/tools/spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills/spoj/tools"))
from spoj_hardcases import Suite

MAX_SIZE = 257
MAX_QUERY = 10 ** 9 - 1


def value_at(components, position):
    return sum(component[position % len(component)] for component in components)


def render(components, size, queries):
    lines = [str(size)]
    lines.append(" ".join(str(value_at(components, position)) for position in range(size * size)))
    lines.append(" ".join(str(position) for position in queries))
    return "\n".join(lines) + "\n"


def expected_text(components, size, queries):
    return " ".join(str(value_at(components, position)) for position in queries) + "\n"


def random_components(rng, size, count, magnitude):
    components = []
    for _ in range(count):
        period = rng.randint(1, size)
        components.append([rng.randint(-magnitude, magnitude) for _ in range(period)])
    return components


SAMPLE_SIZE = 3
SAMPLE_COMPONENTS = [[10], [5, -8], [0, 1, 2]]
SAMPLE_QUERIES = [10, 100, 1000, 10000, 100000, 1000000, 10000000, 100000000, 1000000000]
SAMPLE_INPUT = render(SAMPLE_COMPONENTS, SAMPLE_SIZE, SAMPLE_QUERIES)
SAMPLE_OUT = "16 16 16 16 16 16 16 16 16\n"
assert SAMPLE_INPUT == """3
15 3 17 2 16 4 15 3 17
10 100 1000 10000 100000 1000000 10000000 100000000 1000000000
"""
assert expected_text(SAMPLE_COMPONENTS, SAMPLE_SIZE, SAMPLE_QUERIES) == SAMPLE_OUT


def case(components, size, queries):
    assert len(queries) == size * size, (size, len(queries))
    return render(components, size, queries), expected_text(components, size, queries)


def build_max_case(seed, constant_value=None):
    rng = random.Random(seed)
    size = MAX_SIZE
    if constant_value is None:
        components = random_components(rng, size, size, 3000000)
    else:
        components = [[constant_value]]
    queries = [rng.randint(0, MAX_QUERY) for _ in range(size * size)]
    return case(components, size, queries)


def build_random_case(rng):
    size = rng.randint(2, 20)
    components = random_components(rng, size, rng.randint(1, size), 1000000)
    queries = [rng.randint(0, MAX_QUERY) for _ in range(size * size)]
    return case(components, size, queries)


def build_exhaustive():
    cases = []
    for value in range(-2, 3):
        for query in (0, 1, 10):
            text, out = case([[value]], 1, [query])
            cases.append((f"v{value}q{query}", text, out))
    small_sets = [
        [[3]],
        [[3], [1, -2]],
        [[1], [3]],
        [[-1, 2], [0, 5]],
        [[7], [-6]],
        [[1, 1], [1, -1]],
    ]
    for index, components in enumerate(small_sets):
        queries = [0, 1, 2, 3]
        text, out = case(components, 2, queries)
        cases.append((f"s{index}", text, out))
    return cases


def build():
    suite = Suite("PERIOD5", lambda text: "", ROOT, level=2,
                  max_input_bytes=1450000, max_output_bytes=730000)
    suite.add("01_sample", "sample", SAMPLE_INPUT, expected=SAMPLE_OUT)

    text, out = case([[5]], 1, [0])
    suite.add("02_tiny", "single_period", text, expected=out)
    text, out = case([[0], [0]], 2, [0, 1, 2, 3])
    suite.add("02_tiny", "zero_periods", text, expected=out)

    text, out = case([[MAX_QUERY], [1]], 2, [0, MAX_QUERY, 1, 3])
    suite.add("03_boundary", "max_query", text, expected=out)
    components = [[999999999], [-999999999], [0]]
    text, out = case(components, 3, [0, 1, 2, MAX_QUERY, 999999999, 3, 4, 5, 6])
    suite.add("03_boundary", "max_values", text, expected=out)

    text, out = case([[7]] * 20, 20, [index for index in range(400)])
    suite.add("04_structured", "constant", text, expected=out)
    components = [list(range(period)) for period in range(1, 21)]
    text, out = case(components, 20, [index * 37 for index in range(400)])
    suite.add("04_structured", "nested_periods", text, expected=out)
    components = [[1, -1], [2, 2, 2, -2], [-3, 0, 3]]
    text, out = case(components, 5, [index for index in range(25)])
    suite.add("04_structured", "alternating", text, expected=out)

    text, out = build_max_case(11)
    suite.add("05_adversarial", "full_random", text, expected=out)

    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        text, out = build_random_case(rng)
        suite.add("06_random", f"s{seed:02d}", text, expected=out, seed=seed)

    for label, text, out in build_exhaustive():
        suite.add("07_exhaustive", label, text, expected=out)

    text, out = build_max_case(1)
    suite.add("08_max_input", "max_random", text, expected=out)
    text, out = build_max_case(2, constant_value=999999999)
    suite.add("09_max_output", "max_values", text, expected=out)

    text, out = case([[1, 2, 3]], 3, [0, 1, 2, 3, 4, 5, 6, 7, 8])
    suite.add("10_format", "crlf_tabs", text.replace("\n", "\r\n") + "\r\n", expected=out)
    text, out = case([[4]], 2, [0, 1, 2, 3])
    suite.add("10_format", "blank_separators", "\n\n" + text.replace("\n", "\n\n") + "\n", expected=out)

    text, out = case([[3], [4]], 2, [0, 0, 0, 0])
    suite.add("11_state", "repeated_queries", text, expected=out)
    text, out = case([[1, 2], [3], [4, 5, 6]], 3, [0, 1, 2, 0, 1, 2, 0, 1, 2])
    suite.add("11_state", "repeated_block", text, expected=out)

    text, out = case([[MAX_QUERY // 3], [MAX_QUERY // 4]], 2, [0, 1, 2, MAX_QUERY])
    suite.add("12_numeric", "large_sum", text, expected=out)
    components = [[-1000000000 + index] for index in range(100)]
    text, out = case(components, 10, [index for index in range(100)])
    suite.add("12_numeric", "negative_values", text, expected=out)

    text, out = build_max_case(3)
    suite.add("13_long_run", "full_random", text, expected=out)
    components = [[3800000]] * MAX_SIZE
    queries = [MAX_QUERY - index for index in range(MAX_SIZE * MAX_SIZE)]
    text, out = case(components, MAX_SIZE, queries)
    suite.add("14_extreme", "combined_maxima", text, expected=out)

    text, out = case([[5], [6]], 2, [0, 1, 2, 3])
    suite.add("15_envelope", "no_trailing_newline", text.rstrip("\n"), expected=out, raw=True)
    text, out = case([[7]], 1, [0])
    suite.add("15_envelope", "tabs_crlf", "\t1\r\n\r\n7\r\n\t0\r\n", expected=out)

    memory_text, memory_out = build_max_case(4)
    suite.add("17_memory", "max_tables", memory_text, expected=memory_out)
    suite.skip("16_recursion", "the input is three flat lines and the polynomial pipeline is iterative")
    suite.skip("18_precision", "all values and answers are exact integers with no floating-point arithmetic")
    suite.skip("19_collision", "the statement has no hash container and the transform uses a fixed prime field")
    suite.skip("20_heuristic_trap", "the periodic split is exact and no greedy or approximate choice exists")

    report = suite.write()
    print(f"PERIOD5 suite cases={report['case_count']} classes={len(report['classes'])}")


if __name__ == "__main__":
    build()
