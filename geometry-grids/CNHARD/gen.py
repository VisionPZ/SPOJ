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

FULL_TURN = 36000
CLOSE_TIME = 864000
BRUTE_FORCE_LIMIT = 14
LETTERS = "abcdefghijklmnopqrstuvwxyz"


def parse_angle(token):
    if "." in token:
        whole, fraction = token.split(".", 1)
        fraction = (fraction + "00")[:2]
    else:
        whole, fraction = token, "00"
    return int(whole) * 100 + int(fraction)


def read_cases(text):
    tokens = text.split()
    position = 0
    test_count = int(tokens[position])
    position += 1
    cases = []
    for _ in range(test_count):
        landmark_count = int(tokens[position])
        position += 1
        angles = []
        for _ in range(landmark_count):
            position += 1
            angles.append(parse_angle(tokens[position]))
            position += 1
        charge = int(tokens[position])
        position += 1
        cases.append((angles, charge))
    return cases


def solve_case_brute(angles, charge):
    ordered = sorted(angles)
    count = len(ordered)
    charge_ticks = charge * 100
    minimum_gap = (charge_ticks + 11) // 12
    best = None
    for start in range(count):
        distance = []
        for offset in range(count):
            source = start + offset
            if source >= count:
                distance.append(ordered[source - count] + FULL_TURN - ordered[start])
            else:
                distance.append(ordered[source] - ordered[start])
        for mask in range(1 << (count - 1)):
            last_one = -1
            last_two = -1
            first_two = -1
            feasible = True
            for index in range(count):
                color = 1
                if index > 0 and ((mask >> (index - 1)) & 1) != 0:
                    color = 2
                if color == 1:
                    if last_one >= 0 and distance[index] - distance[last_one] < minimum_gap:
                        feasible = False
                        break
                    last_one = index
                else:
                    if first_two < 0:
                        first_two = index
                    if last_two >= 0 and distance[index] - distance[last_two] < minimum_gap:
                        feasible = False
                        break
                    last_two = index
            if not feasible:
                continue
            if last_two >= 0:
                if FULL_TURN + distance[first_two] - distance[last_one] < minimum_gap:
                    continue
                photo_time = 12 * (FULL_TURN + distance[last_two])
            else:
                photo_time = 12 * distance[count - 1]
            if photo_time + charge_ticks <= CLOSE_TIME:
                if best is None or photo_time < best:
                    best = photo_time
    return best


def solve_case(angles, charge):
    if charge > 8640:
        return None
    if len(angles) == 1:
        return 0
    ordered = sorted(angles)
    charge_ticks = charge * 100
    minimum_gap = (charge_ticks + 11) // 12
    gaps = [ordered[index] - ordered[index - 1] for index in range(1, len(ordered))]
    gaps.append(ordered[0] + FULL_TURN - ordered[-1])
    if min(gaps) >= minimum_gap:
        photo_time = 12 * (FULL_TURN - max(gaps))
        if photo_time + charge_ticks <= CLOSE_TIME:
            return photo_time
        return None
    counts = {}
    for angle in ordered:
        counts[angle] = counts.get(angle, 0) + 1
    if max(counts.values()) >= 3:
        return None
    if len(counts) == 1 and len(ordered) >= 3:
        return None
    if len(ordered) > BRUTE_FORCE_LIMIT:
        raise ValueError("oracle needs a formula-friendly large case")
    return solve_case_brute(ordered, charge)


def oracle(text):
    answers = []
    for angles, charge in read_cases(text):
        photo_time = solve_case(angles, charge)
        if photo_time is None:
            answers.append("not possible")
        else:
            answers.append(str((photo_time + charge * 100 + 99) // 100))
    return "\n".join(answers) + "\n"


def landmark_name(index):
    text = "site"
    for _ in range(3):
        text += LETTERS[index % 26]
        index //= 26
    return text


def angle_text(angle):
    return f"{angle // 100}.{angle % 100:02d}"


def make_case(angles, charge):
    lines = [str(len(angles))]
    for index, angle in enumerate(angles):
        lines.append(f"{landmark_name(index)} {angle_text(angle)}")
    lines.append(str(charge))
    return "\n".join(lines) + "\n"


def make_input(cases):
    return str(len(cases)) + "\n" + "".join(make_case(angles, charge) for angles, charge in cases)


def add_labelled(suite, case_class, items):
    for label, text in items:
        suite.add(case_class, label, text)


def make_random_block(rng, per_seed):
    cases = []
    for _ in range(per_seed):
        count = rng.randint(1, 8)
        mode = rng.random()
        if mode < 0.45:
            angles = [rng.randrange(0, 36001) for _ in range(count)]
        elif mode < 0.75:
            base = rng.randrange(0, 36000)
            angles = [(base + rng.randrange(0, 400)) % 36000 for _ in range(count)]
        elif mode < 0.9:
            angles = [rng.choice([0, 1, 100, 18000, 35999, 36000]) for _ in range(count)]
        else:
            angles = [rng.choice([0, 0, 1, 2, 18000]) for _ in range(count)]
        charge = rng.choice([0, 0, 1, 2, 3, 5, 10, 20, 50, 100, 500, 1000,
                             2000, 3000, 4300, 4320, 5000, 8640, 8641])
        cases.append((angles, charge))
    return make_input(cases)


def make_exhaustive_blocks():
    small_values = [0, 100, 200, 300, 400]
    cases = []
    for count in range(1, 6):
        for combination in itertools.combinations_with_replacement(small_values, count):
            for charge in (0, 1, 10):
                cases.append((list(combination), charge))
    yield "values", make_input(cases)

    wrap_values = [0, 50, 18000, 35950, 35999]
    cases = []
    for count in range(1, 5):
        for combination in itertools.combinations_with_replacement(wrap_values, count):
            for charge in (0, 1, 100):
                cases.append((list(combination), charge))
    yield "wrap", make_input(cases)

    binary_values = [0, 18000]
    cases = []
    for count in range(1, 9):
        for combination in itertools.combinations_with_replacement(binary_values, count):
            for charge in (0, 1, 10, 100):
                cases.append((list(combination), charge))
    yield "binary", make_input(cases)


def evenly_spaced(count, step, offset=0):
    return sorted((offset + index * step) % FULL_TURN for index in range(count))


sample_text = """1
5
CasaLoma 231.0
OntarioParliament 123.0
SkyDome 75.0
RoyalYorkHotel 340.0
PearsonAirport 165.0
10
"""

assert oracle(sample_text) == "3022\n"
assert solve_case([0, 10], 10) == 431880
assert solve_case([0, 0, 18000], 100) == 432000
assert solve_case([0, 1, 2], 100) is None

suite = Suite("CNHARD", oracle, ROOT)
suite.sample(sample_text)

add_labelled(suite, "02_tiny", [
    ("one", make_input([
        ([0], 0),
        ([18000], 1),
        ([35999], 8640),
        ([36000], 8641),
        ([0], 4320),
    ])),
    ("two", make_input([
        ([0, 0], 1),
        ([0, 1], 1),
        ([0, 1], 10),
        ([0, 18000], 10),
        ([0, 35999], 0),
        ([0, 36000], 1),
        ([0, 0], 4320),
        ([0, 0], 4321),
    ])),
    ("three", make_input([
        ([0, 0, 0], 1),
        ([0, 0, 100], 1),
        ([0, 12000, 24000], 10),
        ([0, 0, 18000], 1),
        ([0, 100, 200], 50),
    ])),
])

add_labelled(suite, "03_boundary", [
    ("one", make_input([
        (angles, charge)
        for angles in ([0], [35999], [36000])
        for charge in (0, 1, 8639, 8640, 8641)
    ])),
    ("two", make_input([
        ([0, 1], 0), ([0, 1], 1), ([0, 1], 4320), ([0, 1], 4321),
        ([0, 35999], 0), ([0, 35999], 1), ([0, 36000], 0), ([0, 36000], 1),
        ([18000, 35999], 10), ([1, 35999], 10), ([0, 18000], 8640),
        ([0, 0], 8640), ([0, 0], 8641),
    ])),
    ("maxn_even", make_input([
        (evenly_spaced(1000, 36), 0),
        (evenly_spaced(1000, 36), 1),
        (evenly_spaced(1000, 36), 2),
        (evenly_spaced(1000, 36), 3),
        (evenly_spaced(1000, 36), 4),
    ])),
    ("maxn_equal", make_input([
        ([0] * 1000, 0),
        ([0] * 1000, 1),
        ([35999] * 1000, 8640),
    ])),
    ("maxn_triple", make_input([
        ([index % 3 for index in range(1000)], 1),
        ([index % 3 for index in range(1000)], 100),
    ])),
])

add_labelled(suite, "04_structured", [
    ("sorted", make_input([
        ([100 * index for index in range(8)], 0),
        ([100 * index for index in range(8)], 1),
        ([100 * index for index in range(8)], 10),
    ])),
    ("reverse", make_input([
        ([100 * index for index in range(7, -1, -1)], 0),
        ([100 * index for index in range(7, -1, -1)], 1),
        ([100 * index for index in range(7, -1, -1)], 10),
    ])),
    ("equal", make_input([
        ([0, 0], 10),
        ([0] * 3, 1),
        ([0] * 5, 10),
        ([0] * 10, 100),
    ])),
    ("duplicates", make_input([
        ([0, 0, 10000, 10000, 20000, 20000], 0),
        ([0, 0, 10000, 10000, 20000, 20000], 1),
        ([0, 0, 10000, 10000, 20000, 20000], 100),
    ])),
    ("clusters", make_input([
        ([0, 1, 2, 10000, 10001, 20000, 20001, 35999], 1),
        ([0, 1, 2, 10000, 10001, 20000, 20001, 35999], 10),
        ([0, 1, 2, 10000, 10001, 20000, 20001, 35999], 100),
    ])),
    ("alternating", make_input([
        ([0, 18000, 1, 18001, 2, 18002], 1),
        ([0, 18000, 1, 18001, 2, 18002], 10),
        ([0, 18000, 1, 18001, 2, 18002], 100),
    ])),
    ("spread", make_input([
        ([0, 4500, 9000, 13500, 18000, 22500, 27000, 31500], 0),
        ([0, 4500, 9000, 13500, 18000, 22500, 27000, 31500], 1),
        ([0, 4500, 9000, 13500, 18000, 22500, 27000, 31500], 100),
        ([0, 4500, 9000, 13500, 18000, 22500, 27000, 31500], 4300),
    ])),
])

add_labelled(suite, "05_adversarial", [
    ("double_defer", make_input([
        ([0, 0, 25, 45, 95], 3),
        ([34210, 34210, 34235, 34255, 34305], 3),
        ([17815, 17815, 17826, 17831, 17911], 1),
    ])),
    ("close_pair", make_input([
        ([0, 1, 18000], 10),
        ([0, 1, 35999], 10),
        ([0, 10, 18000], 10),
    ])),
    ("triple_cluster", make_input([
        ([0, 1, 2], 100),
        ([0, 0, 1], 100),
        ([0, 1, 2, 3], 50),
    ])),
    ("duplicate_pair", make_input([
        ([0, 0, 18000], 100),
        ([0, 0, 18000], 4320),
        ([0, 0, 18000], 4321),
    ])),
    ("wrap_cluster", make_input([
        ([35999, 0, 1], 10),
        ([35990, 35995, 35999, 0, 5], 10),
        ([35999, 0, 0], 10),
    ])),
    ("two_clusters", make_input([
        ([0, 0, 1, 2, 18000, 18000, 18001, 18002], 10),
        ([0, 1, 2, 3, 18000, 18001, 18002, 18003], 100),
    ])),
    ("large_cluster", make_input([
        ([index % 3 for index in range(1000)], 100),
        ([index % 3 for index in range(999)], 10),
    ])),
    ("rounding", make_input([
        ([0, 1, 2], 0),
        ([0, 1, 2, 3, 4], 0),
        ([0, 1, 25, 26], 0),
        (evenly_spaced(100, 36), 0),
        (evenly_spaced(100, 36), 4),
    ])),
])

suite.random_cases(make_random_block, seeds=16, per_seed=60)
suite.exhaustive_cases(make_exhaustive_blocks)

suite.add("08_max_input", "even", make_input([
    (evenly_spaced(1000, 36), 0),
    (evenly_spaced(1000, 36), 1),
    (evenly_spaced(1000, 36), 2),
    (evenly_spaced(1000, 36), 3),
    (evenly_spaced(1000, 36), 4),
    (evenly_spaced(1000, 36, 5), 0),
    (evenly_spaced(1000, 36, 7), 1),
    (evenly_spaced(1000, 36, 11), 2),
    (evenly_spaced(1000, 36, 13), 3),
    (evenly_spaced(1000, 36, 17), 4),
]))

suite.add("09_max_output", "lines", make_input([
    ([angle], charge)
    for angle, charge in zip(
        [0, 1, 18000, 35999, 36000] * 600,
        [0, 1, 2, 10, 100, 1000, 4320, 8640, 8641] * 333 + [0, 1, 2],
    )
]))

format_crlf = (
    "3\r\n"
    "3\r\n"
    "alpha 0.00\r\n"
    "beta 0.01\r\n"
    "gamma 180.00\r\n"
    "10\r\n"
    "3\r\n"
    "alpha 0.00\r\n"
    "beta 0.00\r\n"
    "gamma 0.00\r\n"
    "1\r\n"
    "1\r\n"
    "lonely 180.00\r\n"
    "8640\r\n"
)
format_spaces = (
    "4\n\n"
    "3\n  alpha   0.00   \n   beta   0.01\n  gamma 180.00\n10\n\n"
    "2\n alpha 0.00\n beta 0.10\n 10\n"
    "3\n\n alpha 359.99\n beta 0.00\n gamma 0.01\n 1\n"
    "1\n lonely 360.00\n 0\n"
)
format_decimals = (
    "5\n"
    "3\n"
    "alpha 0\n"
    "bravo 1\n"
    "charlie 180\n"
    "10\n"
    "3\n"
    "delta 0.0\n"
    "echo 0.1\n"
    "foxtrot 359.9\n"
    "1\n"
    "2\n"
    "golf 75\n"
    "hotel 359.5\n"
    "10\n"
    "1\n"
    "india 360\n"
    "0\n"
    "2\n"
    "juliet 0.00\n"
    "kilo 0.01\n"
    "5\n"
)

add_labelled(suite, "10_format", [
    ("crlf", format_crlf),
    ("spaces", format_spaces),
    ("decimals", format_decimals),
])

add_labelled(suite, "11_state", [
    ("repeat", make_input([([0, 100, 200], 10)] * 12)),
    ("mixed", make_input([
        case
        for _ in range(6)
        for case in (([0, 1, 18000], 10), ([0, 100, 200, 300], 100))
    ])),
    ("sizes", make_input([
        ([0, 100, 200, 300, 400, 500][:count], charge)
        for count, charge in zip(range(1, 7), (0, 1, 10, 100, 1000, 4320))
    ])),
    ("charges", make_input([
        ([0, 100, 200, 35999], charge) for charge in range(13)
    ])),
])

add_labelled(suite, "12_numeric", [
    ("bounds", make_input([
        ([0], 8639),
        ([0], 8640),
        ([0], 8641),
        ([0, 0], 4319),
        ([0, 0], 4320),
        ([0, 0], 4321),
        ([0, 36000], 0),
        ([0, 36000], 1),
        ([0, 0, 18000], 4320),
        ([0, 0, 18000], 4321),
    ])),
    ("rounding", make_input([
        ([0, 10], 10),
        ([0, 20], 1),
        ([0, 0, 10], 1),
        ([0, 25, 45, 95], 3),
        ([1, 2, 3], 1),
        ([0, 1, 2, 3, 4], 2),
    ])),
    ("angles", make_input([
        ([0, 1, 35998, 35999, 36000], 0),
        ([0, 1, 35998, 35999, 36000], 1),
        ([0, 1, 35998, 35999, 36000], 10),
        ([35999] * 10, 0),
        ([35999] * 10, 1),
    ])),
    ("charge", make_input([
        ([0, 0, 25, 45, 95], charge)
        for charge in (0, 1, 2, 3, 4, 5, 10, 100, 4320, 4321)
    ])),
])

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
