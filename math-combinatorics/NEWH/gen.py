#!/usr/bin/env python3
from decimal import Decimal, getcontext
import math
import pathlib
import sys

getcontext().prec = 60

ROOT = pathlib.Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

PI_DEC = Decimal(
    "3.1415926535897932384626433832795028841971693993751058209749445923"
)
TWO_PI_DEC = PI_DEC * 2
HALF_PI_DEC = PI_DEC / 2
DEG_TO_RAD_DEC = PI_DEC / Decimal(180)
ZERO = Decimal(0)
ONE = Decimal(1)
TOL_SQ = Decimal("1e-50")
MAX_INPUT_BYTES = 600000
MAX_OUTPUT_BYTES = 300000


def sin_cos_dec(angle_rad):
    x = angle_rad % TWO_PI_DEC
    if x > PI_DEC:
        x -= TWO_PI_DEC
    sign_cos = ONE
    if x > HALF_PI_DEC:
        x = PI_DEC - x
        sign_cos = -ONE
    elif x < -HALF_PI_DEC:
        x = -PI_DEC - x
        sign_cos = -ONE
    x2 = x * x
    s_term = x
    s_sum = x
    c_term = ONE
    c_sum = ONE
    k = 1
    limit = Decimal("1e-55")
    while True:
        c_term = -c_term * x2 / Decimal((2 * k - 1) * (2 * k))
        s_term = -s_term * x2 / Decimal((2 * k) * (2 * k + 1))
        c_sum += c_term
        s_sum += s_term
        if abs(c_term) < limit and abs(s_term) < limit:
            break
        k += 1
    return s_sum, c_sum * sign_cos


def unit_vec_dec(lat_deg, lon_deg):
    if lat_deg == 90:
        return ZERO, ZERO, ONE
    if lat_deg == -90:
        return ZERO, ZERO, -ONE
    lon_mod = lon_deg % Decimal(360)
    slat, clat = sin_cos_dec(lat_deg * DEG_TO_RAD_DEC)
    slon, clon = sin_cos_dec(lon_mod * DEG_TO_RAD_DEC)
    return clat * clon, clat * slon, slat


def visible_by_segment_dec(radius, h_throne, u_throne, h_obj, u_obj):
    if h_throne < ZERO:
        h_throne = ZERO
    if h_obj < ZERO:
        h_obj = ZERO
    if radius <= ZERO:
        return True
    if h_throne == ZERO and h_obj == ZERO:
        return u_throne[0] == u_obj[0] and u_throne[1] == u_obj[1] and u_throne[2] == u_obj[2] or (
            abs(u_throne[0] - u_obj[0]) <= Decimal("1e-50")
            and abs(u_throne[1] - u_obj[1]) <= Decimal("1e-50")
            and abs(u_throne[2] - u_obj[2]) <= Decimal("1e-50")
        )
    r1 = radius + h_throne
    r2 = radius + h_obj
    p1 = (r1 * u_throne[0], r1 * u_throne[1], r1 * u_throne[2])
    p2 = (r2 * u_obj[0], r2 * u_obj[1], r2 * u_obj[2])
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    dz = p2[2] - p1[2]
    vv = dx * dx + dy * dy + dz * dz
    if vv == ZERO:
        return True
    t = -(p1[0] * dx + p1[1] * dy + p1[2] * dz) / vv
    if t < ZERO:
        t = ZERO
    elif t > ONE:
        t = ONE
    qx = p1[0] + t * dx
    qy = p1[1] + t * dy
    qz = p1[2] + t * dz
    q_sq = qx * qx + qy * qy + qz * qz
    r_sq = radius * radius
    if q_sq >= r_sq:
        return True
    return r_sq - q_sq <= r_sq * TOL_SQ


def unit_vec_float(lat_deg, lon_deg):
    if abs(lat_deg) == 90.0:
        return 0.0, 0.0, 1.0 if lat_deg > 0 else -1.0
    lat_r = math.radians(lat_deg)
    lon_r = math.radians(lon_deg % 360.0)
    clat = math.cos(lat_r)
    return clat * math.cos(lon_r), clat * math.sin(lon_r), math.sin(lat_r)


def visible_by_segment_float(radius, h_throne, u_throne, h_obj, u_obj):
    if h_throne < 0.0:
        h_throne = 0.0
    if h_obj < 0.0:
        h_obj = 0.0
    if radius <= 0.0:
        return True
    dot = u_throne[0] * u_obj[0] + u_throne[1] * u_obj[1] + u_throne[2] * u_obj[2]
    if dot > 1.0:
        dot = 1.0
    elif dot < -1.0:
        dot = -1.0
    if h_throne == 0.0 and h_obj == 0.0:
        return u_throne == u_obj or (
            abs(u_throne[0] - u_obj[0]) == 0.0
            and abs(u_throne[1] - u_obj[1]) == 0.0
            and abs(u_throne[2] - u_obj[2]) == 0.0
        )
    s1 = h_throne / radius
    s2 = h_obj / radius
    r1 = 1.0 + s1
    r2 = 1.0 + s2
    vv = r1 * r1 + r2 * r2 - 2.0 * r1 * r2 * dot
    if vv <= 0.0:
        return True
    num = r1 * (r1 - r2 * dot)
    if num <= 0.0 or num >= vv:
        return True
    t = num / vv
    qx = r1 * u_throne[0] + t * (r2 * u_obj[0] - r1 * u_throne[0])
    qy = r1 * u_throne[1] + t * (r2 * u_obj[1] - r1 * u_throne[1])
    qz = r1 * u_throne[2] + t * (r2 * u_obj[2] - r1 * u_throne[2])
    q_sq = qx * qx + qy * qy + qz * qz
    if q_sq >= 1.0:
        return True
    if 1.0 - q_sq <= 1e-12:
        return None
    return False


def oracle(text):
    raw_lines = text.splitlines()
    tokens = []
    for line in raw_lines:
        stripped = line.strip()
        if stripped:
            tokens.append(stripped)
    if len(tokens) < 2:
        return ""
    diameter_str = tokens[0]
    throne_parts = tokens[1].split()
    radius_dec = Decimal(diameter_str) / Decimal(2)
    h_throne_dec = Decimal(throne_parts[0])
    lat_throne_dec = Decimal(throne_parts[1])
    lon_throne_dec = Decimal(throne_parts[2])
    u_throne_dec = unit_vec_dec(lat_throne_dec, lon_throne_dec)
    use_fast = len(tokens) > 400
    if use_fast:
        radius_f = float(diameter_str) * 0.5
        h_throne_f = float(throne_parts[0])
        u_throne_f = unit_vec_float(float(throne_parts[1]), float(throne_parts[2]))
    visible = []
    for line in tokens[2:]:
        idx = 0
        length = len(line)
        fields = []
        for _ in range(3):
            while idx < length and line[idx] in (" ", "\t"):
                idx += 1
            start = idx
            while idx < length and line[idx] not in (" ", "\t"):
                idx += 1
            fields.append(line[start:idx])
        while idx < length and line[idx] in (" ", "\t"):
            idx += 1
        name = line[idx:].rstrip(" \t\r")
        if use_fast:
            h_f = float(fields[0])
            u_f = unit_vec_float(float(fields[1]), float(fields[2]))
            res = visible_by_segment_float(radius_f, h_throne_f, u_throne_f, h_f, u_f)
            if res is None:
                res = visible_by_segment_dec(
                    radius_dec,
                    h_throne_dec,
                    u_throne_dec,
                    Decimal(fields[0]),
                    unit_vec_dec(Decimal(fields[1]), Decimal(fields[2])),
                )
        else:
            res = visible_by_segment_dec(
                radius_dec,
                h_throne_dec,
                u_throne_dec,
                Decimal(fields[0]),
                unit_vec_dec(Decimal(fields[1]), Decimal(fields[2])),
            )
        if res:
            visible.append(name)
    visible.sort()
    return "".join(name + "\n" for name in visible)


def run_oracle_asserts():
    sample = (
        "20000.0\n"
        "100.0 45.0 100.0\n"
        "2.0 46.0 99.0 Cat\n"
        "20.0 -45.0 260.0 House\n"
        "5.0 45.1 100.2 Blueberry Bush\n"
    )
    assert oracle(sample) == "Blueberry Bush\nCat\n"
    tangent = (
        "2.0\n"
        "1.0 0.0 0.0\n"
        "1.0 0.0 120.0 East Tangent\n"
        "1.0 0.0 120.001 East Beyond\n"
        "1.0 30.0 0.0 North Close\n"
    )
    assert oracle(tangent) == "East Tangent\nNorth Close\n"
    polar = (
        "1000.0\n"
        "0.0 90.0 10.0\n"
        "0.0 90.0 250.0 Same Pole\n"
        "0.0 89.9 10.0 Slightly Off\n"
        "0.0 -90.0 10.0 Opposite Pole\n"
    )
    assert oracle(polar) == "Same Pole\n"
    assert oracle("100.0\n10.0 0.0 0.0\n") == ""


def make_name(rng, words_min=1, words_max=3, len_min=3, len_max=9):
    alphabet = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
    word_count = rng.randint(words_min, words_max)
    parts = []
    for _ in range(word_count):
        size = rng.randint(len_min, len_max)
        word = rng.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ") + "".join(
            rng.choice(alphabet) for _ in range(size - 1)
        )
        parts.append(word)
    return " ".join(parts)


def fmt_num(rng, value):
    mode = rng.randint(0, 3)
    if mode == 0:
        return f"{value:.6f}".rstrip("0").rstrip(".") or "0"
    if mode == 1:
        return f"{value:.3f}"
    if mode == 2 and value >= 0:
        return f"+{value:.4f}"
    return f"{value:.8f}"


def make_random_block(rng, per_seed):
    diameter = 10.0 ** rng.uniform(0.0, 7.0)
    radius = diameter * 0.5
    if rng.random() < 0.15:
        h_throne = 0.0
    elif rng.random() < 0.2:
        h_throne = radius * (10.0 ** rng.uniform(-6.0, 3.0))
    else:
        h_throne = radius * rng.uniform(0.001, 0.5)
    lat_throne = rng.choice([-90.0, 90.0, 0.0]) if rng.random() < 0.15 else rng.uniform(-90.0, 90.0)
    lon_throne = rng.choice([0.0, 360.0, 180.0]) if rng.random() < 0.15 else rng.uniform(0.0, 360.0)
    lines = [
        f"{diameter:.6f}",
        f"{h_throne:.6f} {lat_throne:.6f} {lon_throne:.6f}",
    ]
    alpha_t = math.atan(math.sqrt((h_throne / radius) * (2.0 + h_throne / radius))) if h_throne <= radius else math.acos((radius / h_throne) / (1.0 + radius / h_throne))
    for _ in range(per_seed):
        roll = rng.random()
        if roll < 0.45:
            h_obj = 0.0 if rng.random() < 0.2 else radius * (10.0 ** rng.uniform(-5.0, 1.0))
            alpha_o = 0.0 if h_obj == 0.0 else (
                math.atan(math.sqrt((h_obj / radius) * (2.0 + h_obj / radius)))
                if h_obj <= radius
                else math.acos((radius / h_obj) / (1.0 + radius / h_obj))
            )
            max_deg = min(179.5, math.degrees(alpha_t + alpha_o))
            if max_deg > 0.01:
                offset = rng.uniform(-0.95 * max_deg, 0.95 * max_deg)
                lat_obj = max(-90.0, min(90.0, lat_throne + offset * rng.uniform(-1.0, 1.0)))
                lon_obj = (lon_throne + offset * rng.uniform(-1.0, 1.0)) % 360.0
            else:
                lat_obj = lat_throne
                lon_obj = lon_throne
        elif roll < 0.55:
            h_obj = radius * rng.uniform(0.001, 0.2)
            lat_obj = rng.choice([-90.0, 90.0, 0.0])
            lon_obj = rng.choice([0.0, 360.0, 180.0])
        else:
            h_obj = radius * (10.0 ** rng.uniform(-5.0, 2.0))
            lat_obj = rng.uniform(-90.0, 90.0)
            lon_obj = rng.uniform(0.0, 360.0)
        name = make_name(rng)
        lines.append(f"{fmt_num(rng, h_obj)} {lat_obj:.6f} {lon_obj:.6f} {name}")
    return "\n".join(lines) + "\n"


def make_exhaustive():
    cases = []
    for h_t in (0, 1):
        for h_o in (0, 1):
            for dlon in (0, 60, 120, 180):
                label = f"ht{h_t}_ho{h_o}_lon{dlon}"
                text = (
                    "2.0\n"
                    f"{h_t}.0 0.0 0.0\n"
                    f"{h_o}.0 0.0 {dlon}.0 Probe\n"
                )
                cases.append((label, text))
    return cases


def build_max_input():
    lines = ["20000.0", "100.0 10.0 20.0"]
    size = sum(len(line) + 1 for line in lines)
    idx = 0
    while size < 570000:
        is_vis = (idx % 3 == 0)
        lat = 10.0 + (idx % 50) * 0.05 if is_vis else -50.0 + (idx % 40) * 0.2
        lon = 20.0 + (idx % 60) * 0.05 if is_vis else 200.0 + (idx % 80) * 0.2
        name = f"Obj{chr(65 + (idx % 26))}{chr(65 + ((idx // 26) % 26))}{chr(65 + ((idx // 676) % 26))} {chr(97 + ((idx * 7) % 26)) * 6}"
        line = f"12.345 {lat:.4f} {lon:.4f} {name}"
        if size + len(line) + 1 > 595000:
            break
        lines.append(line)
        size += len(line) + 1
        idx += 1
    return "\n".join(lines) + "\n"


def build_max_output():
    lines = ["100.0", "500.0 0.0 0.0"]
    size = sum(len(line) + 1 for line in lines)
    out_size = 0
    idx = 0
    alpha = "abcdefghijklmnopqrstuvwxyz"
    upper = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    while out_size < 285000 and size < 595000:
        lat = ((idx * 13) % 100 - 50) * 0.1
        lon = ((idx * 29) % 100 - 50) * 0.1
        tag = (
            upper[(idx * 7) % 26]
            + upper[(idx * 11 + 3) % 26]
            + alpha[(idx * 17 + 5) % 26]
            + alpha[(idx * 19 + 9) % 26]
            + alpha[(idx * 23 + 1) % 26]
        )
        name = f"{tag} Horizon Visible Landmark"
        line = f"50.0 {lat:.2f} {lon:.2f} {name}"
        if size + len(line) + 1 > 595000:
            break
        lines.append(line)
        size += len(line) + 1
        out_size += len(name) + 1
        idx += 1
    return "\n".join(lines) + "\n"


def build_long_run():
    lines = ["20000.0", "250.0 45.0 180.0"]
    alpha = "abcdefghijklmnopqrstuvwxyz"
    size = sum(len(line) + 1 for line in lines)
    horizon_deg = math.degrees(math.acos(10000.0 / 10250.0))
    idx = 0
    while size < 560000:
        delta = horizon_deg - 0.001 if (idx % 2 == 0) else horizon_deg + 0.001
        lat = 45.0 + delta
        lon = 180.0
        name = f"Horizon {alpha[idx % 26]}{alpha[(idx // 26) % 26]}{alpha[(idx // 676) % 26]} Marker"
        line = f"0.0 {lat:.6f} {lon:.6f} {name}"
        lines.append(line)
        size += len(line) + 1
        idx += 1
    return "\n".join(lines) + "\n"


def build_combined_extreme():
    lines = ["2000000.0", "150000.0 89.5 359.5"]
    upper = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    alpha = "abcdefghijklmnopqrstuvwxyz"
    size = sum(len(line) + 1 for line in lines)
    out_size = 0
    idx = 0
    while size < 580000 and out_size < 280000:
        if idx % 4 == 0:
            h_obj = 1e-3
            lat = 89.0 + (idx % 10) * 0.05
            lon = (idx % 360) * 1.0
        elif idx % 4 == 1:
            h_obj = 500000.0
            lat = 10.0 + (idx % 50) * 0.5
            lon = 100.0 + (idx % 100) * 0.5
        elif idx % 4 == 2:
            h_obj = 0.0
            lat = 80.0 + (idx % 10) * 0.5
            lon = (350.0 + (idx % 20)) % 360.0
        else:
            h_obj = 5000.0
            lat = -85.0
            lon = 180.0
        prefix = "ZZZZZZZZ"
        suffix = (
            upper[(25 - (idx % 26))]
            + upper[(25 - ((idx // 26) % 26))]
            + alpha[(25 - ((idx // 676) % 26))]
        )
        name = f"{prefix} {suffix} Extreme"
        line = f"{h_obj:.6f} {lat:.6f} {lon:.6f} {name}"
        lines.append(line)
        size += len(line) + 1
        if idx % 4 != 3:
            out_size += len(name) + 1
        idx += 1
    return "\n".join(lines) + "\n"


def build_memory_case():
    lines = ["1000.0", "2000.0 0.0 0.0"]
    size = sum(len(line) + 1 for line in lines)
    idx = 0
    while size < 550000:
        name = f"Item {'A' * (idx % 30 + 1)} {chr(65 + idx % 26)}{chr(97 + (idx // 26) % 26)}"
        line = f"100.0 {(idx % 180 - 90) * 0.2:.3f} {(idx % 360 - 180) * 0.2:.3f} {name}"
        lines.append(line)
        size += len(line) + 1
        idx += 1
    return "\n".join(lines) + "\n"


def main():
    run_oracle_asserts()
    suite = Suite(
        "NEWH",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )
    suite.sample(
        "20000.0\n"
        "100.0 45.0 100.0\n"
        "2.0 46.0 99.0 Cat\n"
        "20.0 -45.0 260.0 House\n"
        "5.0 45.1 100.2 Blueberry Bush\n"
    )
    suite.add("02_tiny", "no_objects", "20000.0\n100.0 45.0 100.0\n")
    suite.add("02_tiny", "one_visible", "20000.0\n10.0 0.0 0.0\n0.0 0.0 0.0 Rock\n")
    suite.add("02_tiny", "one_hidden", "20000.0\n10.0 0.0 0.0\n0.0 0.0 180.0 Far Rock\n")
    suite.add("02_tiny", "zero_heights_same", "20000.0\n0.0 12.5 34.5\n0.0 12.5 34.5 Pebble\n")
    suite.add("02_tiny", "zero_heights_apart", "20000.0\n0.0 12.5 34.5\n0.0 12.5 34.6 Pebble\n")

    suite.add(
        "03_boundary",
        "poles_and_wrap",
        "1000.0\n0.0 90.0 0.0\n"
        "0.0 90.0 0.0 Pole Zero\n"
        "0.0 90.0 180.0 Pole Half\n"
        "0.0 90.0 360.0 Pole Full\n"
        "0.0 -90.0 0.0 South Pole\n"
        "0.0 89.99 45.0 Near North\n",
    )
    suite.add(
        "03_boundary",
        "south_pole_throne",
        "2000.0\n100.0 -90.0 123.0\n"
        "0.0 -90.0 300.0 Same South\n"
        "0.0 -75.0 0.0 Close South\n"
        "0.0 -60.0 200.0 Far South\n"
        "10.0 90.0 0.0 North Pole\n",
    )
    suite.add(
        "03_boundary",
        "prime_meridian_wrap",
        "20000.0\n50.0 0.0 0.0\n"
        "0.0 0.0 359.0 West One\n"
        "0.0 0.0 360.0 Exact Wrap\n"
        "0.0 0.0 1.0 East One\n"
        "0.0 0.0 350.0 West Far\n"
        "0.0 0.0 10.0 East Far\n",
    )
    suite.add(
        "03_boundary",
        "antipodal_line",
        "100.0\n50.0 45.0 100.0\n"
        "50.0 -45.0 280.0 Exact Antipode\n"
        "50.0 -44.0 280.0 Near Antipode\n"
        "50.0 45.0 280.0 Same Lat Opp Lon\n",
    )
    suite.add(
        "03_boundary",
        "exact_tangent_120",
        "2.0\n1.0 0.0 0.0\n"
        "1.0 0.0 120.0 Lon Tangent\n"
        "1.0 0.0 240.0 Lon Tangent West\n"
        "1.0 0.0 120.01 Lon Hidden\n"
        "1.0 30.0 0.0 Lat Inside\n",
    )

    suite.add(
        "04_structured",
        "already_sorted",
        "20000.0\n200.0 0.0 0.0\n"
        "10.0 0.0 0.1 Alpha\n"
        "10.0 0.0 0.2 Bravo\n"
        "10.0 0.0 0.3 Charlie\n"
        "10.0 0.0 0.4 Delta\n",
    )
    suite.add(
        "04_structured",
        "reverse_sorted",
        "20000.0\n200.0 0.0 0.0\n"
        "10.0 0.0 0.1 Zulu\n"
        "10.0 0.0 0.2 Yankee\n"
        "10.0 0.0 0.3 Xray\n"
        "10.0 0.0 0.4 Whiskey\n",
    )
    suite.add(
        "04_structured",
        "duplicate_names",
        "20000.0\n100.0 0.0 0.0\n"
        "5.0 0.0 0.5 Twin\n"
        "5.0 0.0 180.0 Twin\n"
        "5.0 0.0 0.6 Twin\n"
        "5.0 0.0 0.4 Alpha\n"
        "5.0 0.0 0.7 Alpha\n",
    )
    suite.add(
        "04_structured",
        "multi_word_names",
        "20000.0\n100.0 0.0 0.0\n"
        "5.0 0.0 0.1 Cat\n"
        "5.0 0.0 0.2 Cat A\n"
        "5.0 0.0 0.3 Cat House\n"
        "5.0 0.0 0.4 Cat  Double Space\n",
    )
    suite.add(
        "04_structured",
        "alternating_visibility",
        "1000.0\n10.0 0.0 0.0\n"
        + "".join(
            f"0.0 0.0 {1.0 if i % 2 == 0 else 170.0} Item {chr(90 - i)}\n"
            for i in range(26)
        ),
    )

    suite.add(
        "05_adversarial",
        "prefix_sort_trap",
        "20000.0\n500.0 0.0 0.0\n"
        + "".join(
            f"50.0 0.0 0.1 {'A' * 60}{chr(90 - i)}\n" for i in range(26)
        )
        + "".join(
            f"50.0 0.0 0.1 {'A' * k}\n" for k in range(25, 0, -1)
        ),
    )
    suite.add(
        "05_adversarial",
        "all_hidden",
        "10000.0\n1.0 0.0 0.0\n"
        + "".join(
            f"1.0 0.0 {90.0 + i * 0.2:.2f} Hidden {chr(65 + (i % 26))}{chr(97 + ((i // 26) % 26))}\n"
            for i in range(200)
        ),
    )
    suite.add(
        "05_adversarial",
        "all_visible_reverse",
        "10000.0\n5000.0 0.0 0.0\n"
        + "".join(
            f"5000.0 0.0 {i * 0.1:.2f} {chr(90 - (i % 26))}{chr(90 - ((i // 26) % 26))} Vis\n"
            for i in range(200)
        ),
    )
    suite.add(
        "05_adversarial",
        "mixed_case_order",
        "20000.0\n100.0 0.0 0.0\n"
        "5.0 0.0 0.1 apple\n"
        "5.0 0.0 0.1 Banana\n"
        "5.0 0.0 0.1 cherry\n"
        "5.0 0.0 0.1 Apricot\n"
        "5.0 0.0 0.1 zebra\n"
        "5.0 0.0 0.1 Zebra\n",
    )

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "max_input", build_max_input())
    suite.add("09_max_output", "max_output", build_max_output())

    crlf_in = (
        "20000.0\r\n"
        "100.0 45.0 100.0\r\n"
        "2.0 46.0 99.0 Cat\r\n"
        "20.0 -45.0 260.0 House\r\n"
        "5.0 45.1 100.2 Blueberry Bush\r\n"
    )
    suite.add("10_format", "crlf_lines", crlf_in, expected="Blueberry Bush\nCat\n", raw=True)
    suite.add(
        "10_format",
        "leading_plus_and_no_frac",
        "+20000\n+100 +45. -0.0\n5 45.1 .5 Plus Item\n.5 45.2 0.2 Dot Leading\n",
    )
    suite.add(
        "10_format",
        "blank_lines_between",
        "\n20000.0\n\n100.0 45.0 100.0\n\n2.0 46.0 99.0 Cat\n\n\n5.0 45.1 100.2 Dog\n\n",
    )
    suite.add(
        "10_format",
        "trailing_spaces",
        "20000.0   \n100.0 45.0 100.0  \n2.0 46.0 99.0 Cat   \n5.0 45.1 100.2 Bush  \n",
    )

    suite.add(
        "11_state",
        "repeated_identical_coords",
        "20000.0\n100.0 10.0 10.0\n"
        + "".join(f"5.0 10.5 10.5 Copy {chr(65 + i % 26)}\n" for i in range(50)),
    )
    suite.add(
        "11_state",
        "two_halves_mirror",
        "1000.0\n200.0 0.0 0.0\n"
        + "".join(
            f"50.0 {lat:.1f} 0.0 North {chr(65 + i)}\n50.0 {-lat:.1f} 0.0 South {chr(65 + i)}\n"
            for i, lat in enumerate([5, 15, 25, 35, 45, 55, 65, 75, 85])
        ),
    )

    suite.add(
        "12_numeric",
        "huge_planet_tiny_height",
        "1000000000000.0\n0.0001 0.0 0.0\n"
        "0.0001 0.0 0.0000001 Tiny Visible\n"
        "0.0001 0.0 0.00001 Tiny Hidden\n",
    )
    suite.add(
        "12_numeric",
        "tiny_planet_huge_height",
        "1.0\n1000000000.0 0.0 0.0\n"
        "1000000000.0 0.0 179.999999 Visible Near Antipode\n"
        "1000000000.0 0.0 179.99999999 Hidden Near Antipode\n"
        "1000000000.0 0.0 180.0 Exact Antipode\n",
    )
    suite.add(
        "12_numeric",
        "very_large_values",
        "1000000000000000000.0\n100000000000000000.0 0.0 0.0\n"
        "100000000000000000.0 0.0 60.0 Huge Visible\n"
        "100000000000000000.0 0.0 90.0 Huge Hidden\n",
    )
    suite.add(
        "12_numeric",
        "height_equals_radius",
        "10000.0\n5000.0 0.0 0.0\n"
        "5000.0 0.0 119.9 Just Inside\n"
        "5000.0 0.0 120.1 Just Outside\n"
        "5000.0 0.0 120.0 Exact Horizon\n",
    )

    suite.add("13_long_run", "long_run_near_horizon", build_long_run())
    suite.add("14_extreme", "combined_extreme", build_combined_extreme())

    no_nl = "20000.0\n100.0 0.0 0.0\n5.0 0.0 1.0 Last Line"
    suite.add("15_envelope", "no_trailing_newline", no_nl, expected="Last Line\n", raw=True)
    lead_zero = "0020000.0\t\n00100.0\t+000.0\t000.0\n0005.0\t000.5\t000.5\tZero Lead\n"
    suite.add("15_envelope", "leading_zeros_and_tabs", lead_zero, expected="Zero Lead\n", raw=True)
    crlf_no_nl = "20000.0\r\n100.0 0.0 0.0\r\n5.0 0.0 1.0 No Final Newline"
    suite.add("15_envelope", "crlf_no_final_newline", crlf_no_nl, expected="No Final Newline\n", raw=True)
    long_name = "A" * 4000
    suite.add("15_envelope", "huge_name_token", f"20000.0\n100.0 0.0 0.0\n5.0 0.0 0.1 {long_name}\n")
    suite.add(
        "15_envelope",
        "huge_decimal_precision",
        "20000.123456789012345678901234567890123456\n"
        "100.987654321098765432109876543210987654 45.123456789012345678901234567890 100.234567890123456789012345678901\n"
        "5.111111111111111111111111111111111111 45.123456789012345678901234567891 100.234567890123456789012345678902 High Prec\n",
    )

    suite.skip(
        "16_recursion",
        "NEWH processes independent planet objects in a flat loop with no recursive graph or tree structure in the statement.",
    )
    suite.add("17_memory", "large_slice_allocation", build_memory_case())

    suite.add(
        "18_precision",
        "tiny_height_cancel",
        "200000000.0\n0.001 0.0 0.0\n"
        "0.0 0.0 0.00025 Inside Cancel\n"
        "0.0 0.0 0.00026 Outside Cancel\n",
    )
    h_throne = 100.0
    h_obj = 5.0
    r = 10000.0
    exact_deg = math.degrees(math.acos(r / (r + h_throne)) + math.acos(r / (r + h_obj)))
    spread_lines = ["20000.0", "100.0 0.0 0.0"]
    for idx, delta in enumerate([-1e-5, -1e-7, -1e-9, 1e-9, 1e-7, 1e-5]):
        tag = "In" if delta < 0 else "Out"
        spread_lines.append(f"5.0 0.0 {exact_deg + delta:.12f} Spread {tag} {chr(65 + idx)}")
    suite.add("18_precision", "near_tangent_spread", "\n".join(spread_lines) + "\n")
    suite.add(
        "18_precision",
        "near_antipode_giant",
        "2.0\n10000000.0 0.0 0.0\n"
        "10000000.0 0.0 179.99998 Inside Cap\n"
        "10000000.0 0.0 179.999995 Outside Cap\n",
    )
    suite.add(
        "18_precision",
        "polar_and_360_precision",
        "20000.0\n0.0 89.999999 359.999999\n"
        "0.0 89.999999 359.999999 Exact Same\n"
        "0.0 90.0 0.0 Tiny North\n"
        "0.0 89.999999 0.000001 Tiny East\n",
    )
    suite.add(
        "18_precision",
        "exact_tangent_pairs",
        "2.0\n1.0 30.0 0.0\n"
        "1.0 30.0 180.0 Exact Thirty\n"
        "1.0 30.0 180.0001 Past Thirty\n"
        "1.0 30.0 179.9999 Before Thirty\n",
    )

    suite.skip(
        "19_collision",
        "NEWH reads objects once, filters by horizon angle, and sorts visible names without any hash table or key lookup container.",
    )
    suite.skip(
        "20_heuristic_trap",
        "NEWH has an exact spherical horizon visibility formula and deterministic alphabetical sort with no greedy or heuristic choice.",
    )

    report = suite.write()
    print(
        f"wrote {report['case_count']} cases "
        f"in={report['max_input_bytes']}B/{MAX_INPUT_BYTES}B "
        f"out={report['max_output_bytes']}B/{MAX_OUTPUT_BYTES}B "
        f"seeds={report['random_seed_count']}"
    )


if __name__ == "__main__":
    main()
