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

CODE = "KULE"
MAX_N = 100000

SAMPLE_INPUT = "3\nLEFT\nEQUAL\n"
SAMPLE_OUTPUT = "WEIGHT 1 1 2\nWEIGHT 1 1 3\nANSWER -2\n"


def fmt_weighing(left, right):
    return "WEIGHT %d %s %s" % (len(left), " ".join(map(str, left)), " ".join(map(str, right)))


def genuine_sphere(n, excluded):
    for sphere in range(1, n + 1):
        if sphere not in excluded:
            return sphere
    return 1


def replay(n, next_response):
    candidates = list(range(1, n + 1))
    queries = []
    heavy = []
    light = []
    while len(candidates) >= 2:
        count = len(candidates)
        group = max(1, (count + 1) // 3)
        left = candidates[:group]
        right = candidates[group:2 * group]
        rest = candidates[2 * group:]
        queries.append(fmt_weighing(left, right))
        outcome = next_response(left, right)
        if outcome == "EQUAL":
            candidates = rest
            if not candidates:
                candidates = left[:1]
        else:
            if outcome == "LEFT":
                heavy, light = left, right
            else:
                heavy, light = right, left
            break
    if not heavy and not light:
        if len(candidates) == 1:
            heavy = [candidates[0]]
            light = [candidates[0]]
        else:
            heavy = [1]
            light = [1]
    while len(heavy) + len(light) > 2:
        heavy_count = len(heavy)
        light_count = len(light)
        total = heavy_count + light_count
        target = (total + 1) // 3
        heavy_left = min(heavy_count // 2, (target + 1) // 2)
        light_left = min(light_count // 2, target - heavy_left)
        if heavy_left + light_left < target:
            heavy_left = min(heavy_count // 2, target - light_left)
        left = heavy[:heavy_left] + light[:light_left]
        right = heavy[heavy_left:2 * heavy_left] + light[light_left:2 * light_left]
        queries.append(fmt_weighing(left, right))
        outcome = next_response(left, right)
        if outcome == "LEFT":
            heavy, light = heavy[:heavy_left], light[light_left:2 * light_left]
        elif outcome == "RIGHT":
            heavy, light = heavy[heavy_left:2 * heavy_left], light[:light_left]
        else:
            heavy, light = heavy[2 * heavy_left:], light[2 * light_left:]
    if len(heavy) + len(light) == 1:
        if heavy:
            answer = heavy[0]
        else:
            answer = -light[0]
    elif len(heavy) == 1 and len(light) == 1 and heavy[0] == light[0]:
        suspect = heavy[0]
        honest = genuine_sphere(n, [suspect])
        left, right = [suspect], [honest]
        queries.append(fmt_weighing(left, right))
        outcome = next_response(left, right)
        answer = suspect if outcome == "LEFT" else -suspect
    elif len(heavy) == 2:
        first, second = heavy
        left, right = [first], [second]
        queries.append(fmt_weighing(left, right))
        outcome = next_response(left, right)
        answer = first if outcome == "LEFT" else second
    elif len(light) == 2:
        first, second = light
        left, right = [first], [second]
        queries.append(fmt_weighing(left, right))
        outcome = next_response(left, right)
        answer = -first if outcome == "RIGHT" else -second
    else:
        heavy_suspect = heavy[0]
        light_suspect = light[0]
        honest = genuine_sphere(n, [heavy_suspect, light_suspect])
        left, right = [heavy_suspect], [honest]
        queries.append(fmt_weighing(left, right))
        outcome = next_response(left, right)
        answer = heavy_suspect if outcome == "LEFT" else -light_suspect
    return queries, answer


def physical_judge(n, hidden, direction):
    def weigh(left, right):
        assert len(left) == len(right) and left
        assert len(set(left)) == len(left) and len(set(right)) == len(right)
        assert not (set(left) & set(right))
        assert all(1 <= sphere <= n for sphere in left + right)

        def weight(sphere):
            if sphere != hidden:
                return 1
            return 2 if direction == "h" else 0

        left_weight = sum(weight(sphere) for sphere in left)
        right_weight = sum(weight(sphere) for sphere in right)
        if left_weight > right_weight:
            return "LEFT"
        if left_weight < right_weight:
            return "RIGHT"
        return "EQUAL"
    return weigh


def interaction(n, hidden, direction):
    responses = []
    respond = physical_judge(n, hidden, direction)

    def next_response(left, right):
        outcome = respond(left, right)
        responses.append(outcome)
        return outcome

    queries, answer = replay(n, next_response)
    assert answer == (hidden if direction == "h" else -hidden), (n, hidden, direction, answer)
    return queries, answer, responses


def expected_text(queries, answer):
    return "\n".join(queries) + "\nANSWER %d\n" % answer


def render_input(n, responses, style="plain"):
    number = str(n)
    lines = list(responses)
    separator = "\n"
    tail = "\n"
    if style == "spaces":
        number = "  %s  " % number
        lines = ["  %s  " % line for line in lines]
    elif style == "blank_lines":
        number = "\n%s\n" % number
        separator = "\n\n"
        tail = "\n\n"
    elif style == "crlf":
        separator = "\r\n"
        tail = "\r\n"
    elif style == "tabs":
        lines = ["\t%s\t" % line for line in lines]
    elif style == "no_final_newline":
        tail = ""
    elif style == "leading_zeros":
        number = "0" * 3 + number
    elif style == "trailing_spaces":
        lines = ["%s  " % line for line in lines]
    elif style == "mixed":
        number = "\n  %s\t" % number
        lines = ["\t%s  " % line for line in lines]
        separator = "\r\n"
        tail = "\n"
    return "%s\n%s%s" % (number, separator.join(lines), tail)


def oracle(text):
    tokens = text.split()
    n = int(tokens[0])
    position = [1]

    def next_response(left, right):
        outcome = tokens[position[0]]
        position[0] += 1
        return outcome

    queries, answer = replay(n, next_response)
    return expected_text(queries, answer)


def case(n, hidden, direction, style="plain"):
    queries, answer, responses = interaction(n, hidden, direction)
    text = render_input(n, responses, style)
    expected = expected_text(queries, answer)
    assert oracle(text) == expected, (n, hidden, direction, style)
    return text


assert oracle(SAMPLE_INPUT) == SAMPLE_OUTPUT
assert case(3, 2, "l") == SAMPLE_INPUT
for small_n in range(3, 10):
    for small_hidden in range(1, small_n + 1):
        for small_direction in ("h", "l"):
            small_queries, small_answer, small_responses = interaction(small_n, small_hidden, small_direction)
            assert oracle(render_input(small_n, small_responses)) == expected_text(small_queries, small_answer)

MAX_OUTPUT_CONFIG = (MAX_N, 22001, "l")
MAX_INPUT_CONFIG = (MAX_N, 99999, "l")
max_output_bytes = len(expected_text(*interaction(*MAX_OUTPUT_CONFIG)[:2]))
max_input_bytes = len(render_input(MAX_N, interaction(*MAX_INPUT_CONFIG)[2]))

suite = Suite(CODE, oracle, ROOT, level=2,
              max_input_bytes=max_input_bytes, max_output_bytes=max_output_bytes)

suite.sample(SAMPLE_INPUT)


def add_labeled(cls, items):
    for label, text in items:
        suite.add(cls, label, text)


add_labeled("02_tiny", [
    ("n3_heavy1", case(3, 1, "h")),
    ("n3_light1", case(3, 1, "l")),
    ("n3_heavy2", case(3, 2, "h")),
    ("n3_heavy3", case(3, 3, "h")),
    ("n3_light3", case(3, 3, "l")),
])

add_labeled("03_boundary", [
    ("n8_heavy1", case(8, 1, "h")),
    ("n8_light8", case(8, 8, "l")),
    ("maxn_heavy1", case(MAX_N, 1, "h")),
    ("maxn_light1", case(MAX_N, 1, "l")),
    ("maxn_heavy_last", case(MAX_N, MAX_N, "h")),
])

add_labeled("04_structured", [
    ("power9_mid", case(9, 5, "h")),
    ("power27_mid", case(27, 14, "l")),
    ("power81_edges", case(81, 1, "l")),
    ("power243_mid", case(243, 121, "h")),
    ("remainder10_last", case(10, 10, "h")),
    ("remainder11_last", case(11, 11, "l")),
    ("remainder12_first", case(12, 1, "h")),
    ("remainder8_mid", case(8, 4, "l")),
])

add_labeled("05_adversarial", [
    ("worst_path_a", case(MAX_N, 751, "l")),
    ("worst_path_b", case(MAX_N, 1001, "h")),
    ("worst_path_c", case(MAX_N, 50000, "h")),
])

RESERVED = set()
RESERVED.add((3, 2, "l"))
for n in range(4, 8):
    for hidden in range(1, n + 1):
        for direction in ("h", "l"):
            RESERVED.add((n, hidden, direction))
for config in [(3, 1, "h"), (3, 1, "l"), (3, 2, "h"), (3, 3, "h"), (3, 3, "l"),
               (8, 1, "h"), (8, 8, "l"), (8, 4, "l"),
               (9, 5, "h"), (27, 14, "l"), (81, 1, "l"), (243, 121, "h"),
               (10, 10, "h"), (11, 11, "l"), (12, 1, "h"),
               (MAX_N, 1, "h"), (MAX_N, 1, "l"), (MAX_N, MAX_N, "h"),
               (MAX_N, 751, "l"), (MAX_N, 1001, "h"), (MAX_N, 50000, "h"),
               MAX_INPUT_CONFIG, MAX_OUTPUT_CONFIG,
               (MAX_N, MAX_N, "l"), (MAX_N, MAX_N - 1, "h"),
               (64, 32, "h"), (64, 32, "l"),
               (MAX_N, 2, "h"), (MAX_N, 2, "l"), (MAX_N, MAX_N - 2, "l"),
               (MAX_N, 1501, "h"), (MAX_N, MAX_N - 3, "l"),
               (MAX_N, 50001, "l")]:
    RESERVED.add(config)
used = set(RESERVED)
for seed in range(32):
    rng = random.Random(20260000 + seed * 7919)
    for item in range(200):
        while True:
            roll = rng.random()
            if roll < 0.05:
                n = rng.randint(300, 3000)
            elif roll < 0.30:
                n = rng.randint(30, 300)
            else:
                n = rng.randint(3, 60)
            hidden = rng.randint(1, n)
            direction = rng.choice("hl")
            key = (n, hidden, direction)
            if key not in used:
                used.add(key)
                break
        suite.add("06_random", "s%02d_%03d" % (seed, item), case(n, hidden, direction), seed=seed)

def exhaustive_cases():
    for n in range(4, 8):
        for hidden in range(1, n + 1):
            for direction in ("h", "l"):
                yield "n%d_%d_%s" % (n, hidden, direction), case(n, hidden, direction)

suite.exhaustive_cases(exhaustive_cases)

suite.add("08_max_input", "longest_transcript", case(*MAX_INPUT_CONFIG))
suite.add("09_max_output", "widest_transcript", case(*MAX_OUTPUT_CONFIG))

add_labeled("10_format", [
    ("spaces", case(50, 25, "h", "spaces")),
    ("blank_lines", case(50, 25, "h", "blank_lines")),
    ("crlf", case(50, 25, "h", "crlf")),
    ("tabs", case(50, 25, "h", "tabs")),
    ("mixed", case(50, 25, "h", "mixed")),
])

add_labeled("11_state", [
    ("long_equal_run", case(MAX_N, MAX_N, "l")),
    ("long_equal_run_heavy", case(MAX_N, MAX_N - 1, "h")),
    ("repeated_pair", case(64, 32, "h")),
    ("repeated_pair_light", case(64, 32, "l")),
])

add_labeled("12_numeric", [
    ("answer_plus_two", case(MAX_N, 2, "h")),
    ("answer_minus_two", case(MAX_N, 2, "l")),
    ("answer_minus_near_max", case(MAX_N, MAX_N - 2, "l")),
])

suite.add("13_long_run", "twelve_weighings", case(MAX_N, 1501, "h"))
suite.add("14_extreme", "combined_maxima", case(MAX_N, MAX_N - 3, "l"))

add_labeled("15_envelope", [
    ("crlf", case(12, 5, "h", "crlf")),
    ("leading_zeros", case(12, 5, "h", "leading_zeros")),
    ("tabs", case(12, 5, "h", "tabs")),
    ("trailing_spaces", case(12, 5, "h", "trailing_spaces")),
])
suite.add("15_envelope", "no_final_newline", case(12, 5, "h", "no_final_newline"), raw=True)

suite.add("17_memory", "max_spheres", case(MAX_N, 50001, "l"))

suite.skip("16_recursion", "The search keeps flat lists and loops; the statement has no recursive structure.")
suite.skip("18_precision", "Sphere ids and counts are integers; the statement has no floating point.")
suite.skip("19_collision", "Lists are indexed by position; no hash container is involved.")
suite.skip("20_heuristic_trap", "Every split is exact: the response keeps only consistent states, so no greedy choice can be wrong.")

report = suite.write()
print("%d cases across %d classes, %d seeds" % (
    report["case_count"],
    len(set(entry["class"] for entry in report["cases"])),
    report["random_seed_count"]))
