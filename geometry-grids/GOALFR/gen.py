#!/usr/bin/env python3
import random
import sys
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = "2\n\n15.0 -20.0\n42.5 2.0 5.0\n\n20.0 11.0\n34.0 6.0 5.0\n"
MAX_CASES = 60000


def decimals(token):
    return max(0, -Decimal(token).as_tuple().exponent)


def blocked(bx, by, gx, gy, kx, ky, radius):
    dx = gx - bx
    dy = gy - by
    wx = kx - bx
    wy = ky - by
    len2 = dx * dx + dy * dy
    rr = radius * radius
    if len2 == 0:
        return wx * wx + wy * wy <= rr
    projection = wx * dx + wy * dy
    if projection <= 0:
        return wx * wx + wy * wy <= rr
    if projection >= len2:
        vx = kx - gx
        vy = ky - gy
        return vx * vx + vy * vy <= rr
    c = dx * wy - dy * wx
    return c * c <= rr * len2


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    position = 1
    lines = []
    for _ in range(count):
        raw = tokens[position:position + 5]
        position += 5
        places = max(2, max(decimals(token) for token in raw))
        scale = 10 ** places
        bx, by, kx, ky, radius = (int(Decimal(token) * scale) for token in raw)
        gx = int(Decimal("52.5") * scale)
        low = blocked(bx, by, gx, int(Decimal("-3.66") * scale), kx, ky, radius)
        high = blocked(bx, by, gx, int(Decimal("3.66") * scale), kx, ky, radius)
        lines.append("No goal..." if low and high else "Goal!")
    return "".join(line + "\n" for line in lines)


assert oracle(SAMPLE) == "Goal!\nNo goal...\n"


def num(value, places=1):
    return format(Decimal(value) / (Decimal(10) ** places), "f")


def whole(value):
    return format(Decimal(value), "f")


def document(cases):
    parts = [str(len(cases))]
    for case in cases:
        parts.append("")
        parts.append(f"{case[0]} {case[1]}")
        parts.append(f"{case[2]} {case[3]} {case[4]}")
    return "\n".join(parts) + "\n"


def one(bx, by, kx, ky, radius):
    return document([(bx, by, kx, ky, radius)])


docs = []
seen = set()


def add_doc(cls, label, text, raw=False, seed=""):
    body = text if raw else (text if text.endswith("\n") else text + "\n")
    if body in seen:
        raise ValueError(f"duplicate document {cls}/{label}")
    seen.add(body)
    docs.append({"cls": cls, "label": label, "text": body,
                 "expected": oracle(body), "raw": raw, "seed": seed})


add_doc("01_sample", "sample", SAMPLE)

add_doc("02_tiny", "empty", "0\n")
add_doc("02_tiny", "keeper_far", one("0.0", "0.0", "0.0", "30.0", "0.0"))
add_doc("02_tiny", "point_radius", one("0.0", "0.0", "10.0", "0.0", "0.0"))
add_doc("02_tiny", "tiny_radius_hit", one("0.0", "0.0", "10.0", "0.0", "1.0"))
add_doc("02_tiny", "keeper_on_ball", one("0.0", "0.0", "0.0", "0.0", "0.0"))
add_doc("02_tiny", "keeper_on_ball_reach", one("0.0", "0.0", "0.0", "0.0", "1.0"))

add_doc("03_boundary", "own_goal_line", one("-52.5", "0.0", "52.5", "0.0", "0.0"))
add_doc("03_boundary", "keeper_on_post", one("-52.5", "0.0", "52.5", "-3.66", "0.0"))
add_doc("03_boundary", "behind_goal_small", one("52.4", "0.0", "53.0", "0.0", "0.5"))
add_doc("03_boundary", "behind_goal_mid", one("52.4", "0.0", "53.0", "0.0", "0.6"))
add_doc("03_boundary", "goal_covered", one("0.0", "0.0", "52.5", "0.0", "3.66"))
add_doc("03_boundary", "goal_half_open", one("0.0", "0.0", "52.5", "0.0", "3.65"))
add_doc("03_boundary", "field_corner", one("-52.5", "-34.0", "52.5", "34.0", "0.0"))
add_doc("03_boundary", "huge_radius", one("-52.5", "-34.0", "0.0", "0.0", "1000000.0"))

add_doc("04_structured", "fan", document(
    [(num(x), "0.0", "30.0", "0.0", "2.0") for x in range(-50, 1, 5)]))
add_doc("04_structured", "covered", document(
    [(num(x), num(y), "26.0", "0.0", "30.0")
     for x, y in zip(range(-40, 41, 10), range(-20, 21, 5))]))
alternating = []
for index in range(12):
    if index % 2 == 0:
        alternating.append(("0.0", "0.0", "10.0", "0.0", "1.0"))
    else:
        alternating.append(("0.0", "0.0", "10.0", "0.0", "0.5"))
add_doc("04_structured", "alternating", document(alternating))
add_doc("04_structured", "reverse", document(
    [(num(x), "0.0", "30.0", "0.0", "2.0") for x in range(0, -51, -5)]))
add_doc("04_structured", "duplicates", document([("5.0", "5.0", "20.0", "0.0", "3.0")] * 6))

add_doc("05_adversarial", "behind_ball_free", one("-10.0", "0.0", "-20.0", "0.0", "9.9"))
add_doc("05_adversarial", "behind_ball_blocked", one("-10.0", "0.0", "-20.0", "0.0", "10.1"))
add_doc("05_adversarial", "beyond_goal_free", one("0.0", "0.0", "100.0", "0.0", "47.6"))
add_doc("05_adversarial", "beyond_goal_blocked", one("0.0", "0.0", "100.0", "0.0", "47.7"))
add_doc("05_adversarial", "inside_tangent_free", one("0.0", "0.0", "40.0", "0.0", "2.7818"))
add_doc("05_adversarial", "inside_tangent_blocked", one("0.0", "0.0", "40.0", "0.0", "2.7819"))
add_doc("05_adversarial", "start_tangent_blocked", one("-10.0", "0.0", "-20.0", "0.0", "10.0"))
add_doc("05_adversarial", "start_tangent_free", one("-10.0", "0.0", "-20.0", "0.0", "9.999"))


def random_case(rng):
    bx = num(rng.randint(-5250, 5250), 2)
    by = num(rng.randint(-3400, 3400), 2)
    kx = num(rng.randint(-7000, 7000), 2)
    ky = num(rng.randint(-5000, 5000), 2)
    roll = rng.random()
    if roll < 0.08:
        radius = whole(rng.randint(0, 200000))
    elif roll < 0.16:
        radius = num(rng.randint(0, 1000), 2)
    else:
        radius = num(rng.randint(0, 4000), 2)
    return (bx, by, kx, ky, radius)


for seed in range(32):
    rng = random.Random(20260000 + seed * 7919)
    add_doc("06_random", f"s{seed:02d}", document([random_case(rng) for _ in range(40)]),
            seed=f"{seed:02d}")

balls = [("0.0", "0.0"), ("10.0", "5.0"), ("50.0", "0.0"), ("40.0", "-10.0"), ("-20.0", "15.0")]
keepers = [("30.0", "0.0"), ("45.0", "2.0"), ("52.0", "0.0"), ("55.0", "0.0"), ("0.0", "20.0")]
radii = ["0.0", "1.0", "2.0", "5.0"]
combos = [(bx, by, kx, ky, r) for (bx, by) in balls for (kx, ky) in keepers for r in radii]
for start in range(0, len(combos), 10):
    add_doc("07_exhaustive", f"g{start:03d}", document(combos[start:start + 10]))

rng = random.Random(880001)
big = []
for _ in range(MAX_CASES):
    big.append((num(rng.randint(-5250, 5250), 2), num(rng.randint(-3400, 3400), 2),
                num(rng.randint(-7000, 7000), 2), num(rng.randint(-5000, 5000), 2),
                num(rng.randint(0, 4000), 2)))
add_doc("08_max_input", "full_field", document(big))

no_goal = [(num(index % 5000, 2), "0.0", "0.0", "0.0", "1000000000.0")
           for index in range(MAX_CASES)]
add_doc("09_max_output", "all_blocked", document(no_goal))

add_doc("10_format", "spaces", "  2 \n\n 15.0   -20.0 \n 42.5 2.0 5.0 \n\n20.0 11.0\n34.0 6.0 5.0\n")
add_doc("10_format", "tabs", "2\n\n15.0\t-20.0\n42.5\t2.0\t5.0\n\n20.0\t11.0\n34.0\t6.0\t5.0\n")
add_doc("10_format", "crlf", SAMPLE.replace("\n", "\r\n"))
add_doc("10_format", "blank_lines",
        "2\n\n\n15.0 -20.0\n\n42.5 2.0 5.0\n\n\n20.0 11.0\n34.0 6.0 5.0\n\n")

add_doc("11_state", "repeat", document([("0.0", "0.0", "10.0", "0.0", "1.0")] * 6))
add_doc("11_state", "alternate", document(
    [("0.0", "0.0", "10.0", "0.0", "1.0"), ("0.0", "0.0", "10.0", "0.0", "0.5")] * 3))

add_doc("12_numeric", "huge_radius", one("0.0", "0.0", "0.0", "0.0", "1000000000000000000.0"))
add_doc("12_numeric", "huge_coords", one("0.0", "0.0", "1000000.0", "1000000.0", "1.0"))
add_doc("12_numeric", "tiny_radius", one("0.0", "0.0", "26.25", "-1.83", "0.000000001"))
add_doc("12_numeric", "zero_radius_on_segment", one("0.0", "0.0", "26.25", "-1.83", "0.0"))

long_cases = []
for index in range(MAX_CASES):
    if index % 3 == 0:
        long_cases.append(("0.0", "0.0", "10.0", "0.0", "0.5"))
    elif index % 3 == 1:
        long_cases.append(("0.0", "0.0", "10.0", "0.0", "1.0"))
    else:
        long_cases.append(("-20.0", "5.0", "40.0", "-1.0", "0.0"))
add_doc("13_long_run", "cycle", document(long_cases))

extreme = [(num(-5250, 2), num(-3400, 2), num(index - 30000, 1), num(3000 - index, 1),
            "1000000000.0") for index in range(MAX_CASES)]
add_doc("14_extreme", "combined", document(extreme))

add_doc("15_envelope", "no_final_newline", "1\n\n0.0 0.0\n10.0 0.0 1.0", raw=True)
add_doc("15_envelope", "tabs", "1\n\n20.0\t11.0\n34.0\t6.0\t5.0\n")
add_doc("15_envelope", "crlf", "1\r\n\r\n20.0 11.0\r\n34.0 6.0 5.0\r\n")
add_doc("15_envelope", "trailing_spaces", "1\n\n20.0 11.0   \n34.0 6.0 5.0\t\n")

add_doc("18_precision", "fan_tangent_free", one("0.0", "0.0", "39.5", "0.0", "2.7470"))
add_doc("18_precision", "fan_tangent_blocked", one("0.0", "0.0", "39.5", "0.0", "2.7471"))
add_doc("18_precision", "endpoint_tangent_free", one("0.0", "0.0", "99.0", "0.0", "46.64"))
add_doc("18_precision", "endpoint_tangent_blocked", one("0.0", "0.0", "99.0", "0.0", "46.65"))
add_doc("18_precision", "long_decimals",
        one("0.123456789", "-0.987654321", "12.3456789", "45.6789012", "3.1415926535"))
add_doc("18_precision", "near_line", one("0.0", "0.0", "40.0", "0.0000001", "2.7818"))

add_doc("20_heuristic_trap", "angular_shadow_only", one("0.0", "0.0", "100.0", "0.0", "40.0"))
add_doc("20_heuristic_trap", "keeper_behind_ball", one("-11.0", "0.0", "-21.0", "0.0", "9.999"))
add_doc("20_heuristic_trap", "keeper_at_ball_tiny_radius", one("0.0", "0.0", "0.0", "0.0", "0.0001"))

max_input = max(len(doc["text"].encode("utf-8")) for doc in docs)
max_output = max(len(doc["expected"].encode("utf-8")) for doc in docs)

suite = Suite("GOALFR", oracle, ROOT, level=2,
              max_input_bytes=max_input, max_output_bytes=max_output)
for doc in docs:
    suite.add(doc["cls"], doc["label"], doc["text"], seed=doc["seed"],
              expected=doc["expected"], raw=doc["raw"])
suite.skip("16_recursion", "every case is one constant-time predicate, no recursion exists")
suite.skip("17_memory", "the solution holds one test case at a time, memory is constant in N")
suite.skip("19_collision", "no hashing, sorting or keyed container is used anywhere")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases'])) + len(report['skips'])} classes")
