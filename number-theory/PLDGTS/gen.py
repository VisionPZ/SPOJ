#!/usr/bin/env python3
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

PRIME_GAPS = [
    0, 1, 1, 9, 7, 3, 3, 19, 7, 7, 19, 3, 39, 37, 31, 37, 61, 3, 3, 51,
    39, 117, 9, 117, 7, 13, 67, 103, 331, 319, 57, 33, 49, 61, 193, 69, 67, 43, 133, 3,
    121, 109, 63, 57, 31, 9, 121, 33, 193, 9, 151, 121, 327, 171, 31, 21, 3, 279, 159, 19,
    7, 93, 447, 121, 57, 49, 49, 49, 99, 9, 33, 273, 39, 79, 207, 129, 133, 21, 93, 49,
    129, 13, 391, 27, 261, 103, 151, 373, 181, 31, 289, 79, 399, 153, 97, 151, 127, 469, 49, 289,
    267, 3, 117, 129, 267, 3, 79, 3, 19, 457, 7, 139, 207, 99, 271, 79, 93, 279, 709, 69,
    79, 87, 1119, 3, 753, 237, 679, 283, 387, 459, 1113, 63, 169, 21, 7, 1143, 91, 283, 273, 513,
    13, 129, 13, 81, 91, 73, 9, 987, 247, 183, 67, 901, 13, 87, 453, 189, 451, 583, 151, 187,
    303, 403, 133, 217, 1527, 559, 267, 27, 1323, 37, 63, 193, 441, 337, 691, 339, 151, 723, 261, 979,
    313, 217, 231, 999, 37, 927, 721, 163, 183, 181, 253, 57, 1153, 357, 951, 21, 39, 1107, 553, 153,
    357, 97, 9, 181, 409, 483, 561, 163, 469, 103, 1129, 829, 237, 1027, 321, 201, 499, 169, 2319, 601,
    427, 103, 7, 69, 139, 321, 229, 511, 37, 183, 753, 333, 1819, 151, 367, 213, 1081, 763, 691, 901,
    1723, 97, 27, 759, 411, 117, 733, 651, 123, 1291, 1227, 391, 1599, 43, 267, 37, 141, 273, 133, 153,
    49, 949, 741, 339, 1641, 261, 721, 1591, 501, 547, 361, 1191, 9, 663, 303, 693, 99, 1947, 273, 37,
    13, 33, 1059, 399, 133, 399, 189, 231, 99, 1627, 279, 13, 303, 1617, 627, 423, 349, 271, 919, 669,
    331, 531, 399, 237, 1549, 1089, 943, 657, 799, 1329, 733, 123, 81, 169, 2319, 1381, 627, 1159, 273, 1027,
    699, 103, 781, 1921, 301, 649, 507, 2253, 1203, 549, 583, 1449, 921, 2389, 81, 483, 631, 181, 1497, 447,
    1153, 831, 1243, 297, 1137, 1711, 2941, 103, 1557, 297, 133, 207, 1051, 1219, 1369, 129, 249, 21, 453, 693,
    513, 589, 471, 667, 99, 117, 33, 217, 213, 1273, 2781, 129, 429, 387, 169, 1633, 1399, 579, 1893, 759,
    387, 1939, 951, 291, 171, 1183, 763, 4449, 1617, 2241, 799, 477, 367, 453, 79, 109, 1321, 201, 829, 1311,
    69, 1449, 807, 223, 63, 627, 13, 1053, 543, 387, 67, 231, 7, 3, 81, 1119, 123, 1141, 1321, 117,
    1261, 129, 387, 1003, 627, 729, 3, 1443, 493, 957, 1587, 2059, 3901, 1609, 1149, 1081, 1743, 819, 537, 307,
    709, 669, 961, 4593, 79, 1363, 1249, 759, 193, 99, 2269, 451, 1761, 363, 277, 147, 567, 499, 217, 523,
    111, 777, 963, 3307, 639, 387, 1587, 363, 301, 31, 829, 1351, 1569, 99, 267, 217, 1723, 3391, 3603, 109,
    2941, 733, 177, 1707, 67, 4891, 2731, 439, 961, 2109, 379, 1609, 427, 1623, 657, 1021, 1749, 591, 1527, 153,
    961, 151, 1603, 523, 1713, 937, 493, 831, 1239, 657, 2523, 241, 231, 121, 2709, 2701, 79, 3157, 2323, 33,
    343, 6537, 1713, 2991, 781, 559, 1801, 1177, 243, 181, 913, 1203, 33, 673, 3943, 3759, 1647, 3061, 1353, 1687,
    2227, 733, 1677, 231, 1339, 649, 1291, 961, 487, 789, 2589, 817, 1699, 217, 937, 151, 2589, 1501, 2619, 1731,
    847, 1789, 207, 1131, 2691, 171, 609, 3129, 501, 769, 667, 1869, 2961, 549, 19, 183, 3117, 4791, 2743, 2881,
    789, 1581, 339, 2277, 829, 4419, 5049, 567, 267, 97, 169, 2247, 939, 1527, 789, 297, 1513, 4639, 421, 2161,
    543, 1443, 2271, 103, 861, 279, 1821, 681, 567, 853, 103, 487, 1411, 493, 2629, 319, 2877, 2607, 2853, 621,
    717, 613, 441, 1561, 187, 2203, 853, 3001, 2799, 19, 6883, 943, 37, 219, 2347, 879, 2739, 1107, 2323, 1269,
    1983, 3003, 1003, 1741, 909, 109, 721, 5629, 243, 609, 1999, 247, 6249, 1963, 1089, 843, 3159, 1791, 51, 937,
    1887, 313, 309, 6333, 3721, 123, 5289, 1423, 2593, 483, 187, 1207, 1383, 1291, 1347, 697, 39, 5593, 393, 399,
    2277, 237, 291, 1599, 2461, 1683, 3403, 849, 4057, 1063, 3297, 1939, 3759, 1227, 1239, 73, 61, 1657, 1633, 1279,
    7, 1377, 939, 157, 211, 1339, 1569, 349, 2931, 807, 171, 2359, 1029, 2299, 3117, 1861, 4369, 2901, 5863, 4807,
    469, 3321, 4017, 3841, 3987, 6861, 1263, 273, 2983, 819, 1441, 1111, 91, 741, 489, 1609, 5077, 5461, 2151, 61,
    283, 1533, 4143, 609, 679, 1279, 1413, 2457, 279, 823, 897, 283, 123, 283, 217, 2133, 1711, 2787, 1219, 531,
    253, 1237, 5029, 427, 231, 1971, 3907, 1131, 949, 681, 139, 63, 3589, 957, 2163, 33, 1777, 1503, 709, 3889,
    2847, 49, 541, 301, 111, 3529, 651, 3171, 139, 5613, 1191, 669, 751, 2661, 6789, 601, 4579, 1011, 187, 2409,
    1537, 2239, 3271, 1383, 1113, 1861, 301, 3339, 3301, 1159, 1591, 1687, 1387, 621, 861, 4417, 553, 1567, 633, 10443,
    433, 241, 453, 5691, 181, 2233, 1491, 7563, 1083, 4597, 2853, 1017, 5199, 99, 891, 79, 2809, 291, 247, 979,
    4683, 421, 1129, 217, 177, 271, 733, 357, 301, 987, 1021, 927, 633, 381, 4701, 151, 5359, 409, 3199, 457,
    2907, 2911, 1831, 1011, 3663, 1287, 2857, 1369, 2697, 907, 4519, 1473, 9621, 933, 2553, 9883, 691, 973, 829, 1423,
    1819, 241, 2839, 6181, 759, 5161, 79, 493, 1519, 1983, 699, 597, 271, 937, 2739, 1011, 1119, 609, 5839, 201,
    1873, 4011, 1683, 1021, 597, 4077, 403, 3871, 1113, 3567, 2191, 559, 2233, 1561, 909, 4087, 2809, 693, 3819, 1003,
    601, 1777, 357, 4389, 4797, 2101, 5733, 2287, 331, 1797, 159, 943, 6103, 1551, 97, 1939, 2479, 5199, 249, 3007,
    5047, 879, 829, 11467, 507, 1207, 4219, 2691, 607, 3681, 4273, 2061, 4827, 259, 1129, 2703, 4059, 1411, 973, 211,
    501, 1077, 1431, 597, 651, 2229, 4749, 687, 2557, 433, 303, 411, 67, 121, 5383, 4081, 961, 229, 1867, 2613,
    2989, 3831, 727, 2191, 1867, 1039, 997, 1771, 753, 1503, 1197, 547, 421, 7443, 831, 2013, 8823, 2437, 837, 7,
]

STATEMENT_FIRST_25 = [
    2, 1, 1, 9, 7, 3, 3, 9, 7, 7, 9, 3, 9, 7, 1, 7, 1, 3, 3, 1, 9, 7, 9, 7, 7
]


def is_prime_miller_rabin(candidate):
    if candidate < 2:
        return False
    for small in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if candidate == small:
            return True
        if candidate % small == 0:
            return False
    odd_part = candidate - 1
    shift = 0
    while odd_part % 2 == 0:
        odd_part //= 2
        shift += 1
    for base in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if base >= candidate:
            continue
        x = pow(base, odd_part, candidate)
        if x == 1 or x == candidate - 1:
            continue
        for _ in range(shift - 1):
            x = (x * x) % candidate
            if x == candidate - 1:
                break
        else:
            return False
    return True


def build_last_digits():
    assert len(PRIME_GAPS) == 1000
    digits = [2]
    for digit_count in range(2, 1001):
        gap = PRIME_GAPS[digit_count - 1]
        base = 10 ** (digit_count - 1)
        if digit_count <= 40:
            for offset in range(1, gap):
                assert not is_prime_miller_rabin(base + offset)
            assert is_prime_miller_rabin(base + gap)
        digits.append((base + gap) % 10)
    assert digits[:25] == STATEMENT_FIRST_25
    assert sum(digits[646:997]) == 1741
    assert sum(digits[735:823]) == 410
    assert sum(digits[631:928]) == 1487
    return digits


LAST_DIGITS = build_last_digits()


def range_sum_direct(left_bound, right_bound):
    total = 0
    for digit_count in range(left_bound, right_bound + 1):
        total += LAST_DIGITS[digit_count - 1]
    return total


def oracle(text):
    tokens = [int(tok) for tok in re.findall(r"\d+", text)]
    if not tokens:
        return ""
    case_count = tokens[0]
    lines = []
    pos = 1
    for _ in range(case_count):
        if pos + 1 >= len(tokens):
            break
        left_bound = tokens[pos]
        right_bound = tokens[pos + 1]
        pos += 2
        lines.append(str(range_sum_direct(left_bound, right_bound)))
    return "\n".join(lines) + ("\n" if lines else "")


def format_case(pairs):
    body = [str(len(pairs))]
    for left_bound, right_bound in pairs:
        body.append(f"{left_bound} {right_bound}")
    return "\n".join(body) + "\n"


def build_suite():
    suite = Suite(
        "PLDGTS",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=10005,
        max_output_bytes=5000,
    )
    suite.sample("3\n647 997\n736 823\n632 928\n")

    suite.add("02_tiny", "single_1", format_case([(1, 1)]))
    suite.add("02_tiny", "single_2", format_case([(2, 2)]))
    suite.add("02_tiny", "pair_1_2", format_case([(1, 2)]))
    suite.add("02_tiny", "pair_1_3", format_case([(1, 1), (1, 3)]))

    suite.add("03_boundary", "single_1000", format_case([(1000, 1000)]))
    suite.add("03_boundary", "full_1_1000", format_case([(1, 1000)]))
    suite.add(
        "03_boundary",
        "edges_and_groups",
        format_case([
            (1, 1),
            (1, 2),
            (2, 2),
            (2, 4),
            (4, 5),
            (5, 7),
            (997, 999),
            (998, 1000),
            (999, 1000),
            (1, 999),
            (2, 1000),
            (1000, 1000),
        ]),
    )
    suite.add("03_boundary", "thousand_ones", format_case([(1, 1)] * 1000))

    suite.add(
        "04_structured",
        "group_windows",
        format_case([(start, start + 2) for start in range(2, 1000, 3)]),
    )
    suite.add(
        "04_structured",
        "alternating_ends",
        format_case([(1, 1) if i % 2 == 0 else (1, 1000) for i in range(200)]),
    )
    suite.add(
        "04_structured",
        "shrinking_suffix",
        format_case([(left, 1000) for left in range(1, 1001)]),
    )
    suite.add(
        "04_structured",
        "growing_prefix",
        format_case([(1, right) for right in range(1, 1001)]),
    )
    suite.add(
        "04_structured",
        "fixed_width_7",
        format_case([(left, left + 6) for left in range(1, 995)]),
    )

    suite.add(
        "05_adversarial",
        "all_singletons_1_1000",
        format_case([(x, x) for x in range(1, 1001)]),
    )
    suite.add(
        "05_adversarial",
        "all_singletons_reversed",
        format_case([(x, x) for x in range(1000, 0, -1)]),
    )
    suite.add(
        "05_adversarial",
        "max_gap_neighborhood",
        format_case([(left, right) for left in range(935, 950) for right in range(left, 950)]),
    )

    def make_random(rng, count):
        pairs = []
        mode = rng.randint(0, 3)
        for _ in range(count):
            if mode == 0:
                left = rng.randint(1, 1000)
                right = rng.randint(left, 1000)
            elif mode == 1:
                left = rng.randint(1, 30)
                right = rng.randint(left, min(1000, left + rng.randint(0, 100)))
            elif mode == 2:
                right = rng.randint(970, 1000)
                left = rng.randint(max(1, right - rng.randint(0, 100)), right)
            else:
                left = rng.randint(1, 1000)
                right = left if rng.random() < 0.3 else rng.randint(left, 1000)
            pairs.append((left, right))
        return format_case(pairs)

    suite.random_cases(make_random, seeds=32, per_seed=200)

    suite.exhaustive_cases(lambda: [
        ("all_1_to_25", format_case([(a, b) for a in range(1, 26) for b in range(a, 26)])),
        ("all_976_to_1000", format_case([(a, b) for a in range(976, 1001) for b in range(a, 1001)])),
    ])

    suite.add("08_max_input", "thousand_1000_1000", format_case([(1000, 1000)] * 1000))
    suite.add("09_max_output", "thousand_1_1000", format_case([(1, 1000)] * 1000))

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "\n 3 \n\n  647   997 \n\n 736\t823\n  632   928  \n\n",
        raw=True,
    )
    suite.add(
        "10_format",
        "wide_spacing",
        "4\n   1   1   \n  1   1000  \n  1000   1000 \n  2  25  \n",
    )

    suite.add(
        "11_state",
        "repeated_sample",
        format_case([(647, 997), (736, 823), (632, 928)] * 100),
    )
    suite.add(
        "11_state",
        "mixed_repeat",
        format_case([(1, 1), (1, 1000), (2, 2), (999, 1000), (1, 1), (1000, 1000)] * 50),
    )

    suite.add(
        "12_numeric",
        "sum_thresholds",
        format_case([
            (1, 1),
            (2, 2),
            (1, 2),
            (1, 3),
            (1, 4),
            (1, 10),
            (1, 20),
            (1, 25),
            (1, 100),
            (1, 200),
            (1, 500),
            (1, 999),
            (1, 1000),
            (2, 1000),
        ]),
    )

    suite.add(
        "13_long_run",
        "thousand_wide_ranges",
        format_case([((i % 200) + 1, 1000 - (i % 100)) for i in range(1000)]),
    )
    suite.add(
        "14_extreme",
        "max_t_4digit_answers",
        format_case([(1 + (i % 150), 900 + (i % 101)) for i in range(1000)]),
    )

    suite.add(
        "15_envelope",
        "no_trailing_newline",
        "3\n647 997\n736 823\n632 928",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "crlf_tabs_leading_zeros",
        "0004\r\n\t0001\t0025 \r\n 0647   0997\r\n\r\n0736\t0823\r\n1000 1000\r\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "blank_only_separators",
        "2\n   \n1 1000\n\t\n1000 1000\n   \n",
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "The statement specifies independent intervals [a, b] up to 1000 with no recursive structure, graph, or tree.",
    )
    suite.skip(
        "17_memory",
        "The statement bounds T and x to at most 1000, so the maximum prefix table occupies about 8 KB with no heavy allocation.",
    )
    suite.skip(
        "18_precision",
        "All inputs and interval sums are exact integers between 1 and 5059 with no floating-point values or rounding rules.",
    )
    suite.skip(
        "19_collision",
        "The problem indexes integers 1 through 1000 directly inside a flat array without hash tables or string keys.",
    )
    suite.skip(
        "20_heuristic_trap",
        "Every query asks for an exact sum of F(x) over [a, b] with no greedy, approximate, or optimization choice.",
    )

    return suite


if __name__ == "__main__":
    suite = build_suite()
    report = suite.write()
    print(
        f"generated {report['case_count']} cases across "
        f"{len({c['class'] for c in report['cases']})} present classes "
        f"(level {report['suite_level']}, seeds={report['random_seed_count']})"
    )
