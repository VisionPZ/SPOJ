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

CODE = "SHOPPERS"
SAMPLE = "1\n4 4 2\n1111\n0100\n0100\n1100\n"
MAX_INPUT_BYTES = 200000
MAX_OUTPUT_BYTES = 3000


def parse_cases(text):
    position = 0
    length = len(text)

    def next_int():
        nonlocal position
        while position < length and not text[position].isdigit():
            position += 1
        value = 0
        while position < length and text[position].isdigit():
            value = value * 10 + (ord(text[position]) - 48)
            position += 1
        return value

    def next_bit():
        nonlocal position
        while position < length and text[position] not in "01":
            position += 1
        if position >= length:
            return 0
        bit = 1 if text[position] == "1" else 0
        position += 1
        return bit

    count = next_int()
    cases = []
    for _ in range(count):
        shopper_count = next_int()
        item_count = next_int()
        wanted = next_int()
        rows = []
        for _ in range(shopper_count):
            mask = 0
            for item in range(item_count):
                if next_bit():
                    mask |= 1 << item
            rows.append(mask)
        cases.append((shopper_count, item_count, wanted, rows))
    return cases


def count_matchings(shopper_count, item_count, wanted, rows):
    if wanted > shopper_count or wanted > item_count:
        return 0
    item_shoppers = [0] * item_count
    for shopper in range(shopper_count):
        liked = rows[shopper]
        for item in range(item_count):
            if liked >> item & 1:
                item_shoppers[item] |= 1 << shopper
    state_count = 1 << shopper_count
    counts = [0] * state_count
    counts[0] = 1
    for item in range(item_count):
        following = counts[:]
        shopper_set = item_shoppers[item]
        for mask in range(state_count):
            ways = counts[mask]
            if not ways:
                continue
            available = shopper_set & ~mask
            while available:
                bit = available & (-available)
                following[mask | bit] += ways
                available -= bit
        counts = following
    return sum(counts[mask] for mask in range(state_count)
               if bin(mask).count("1") == wanted)


def oracle(text):
    answers = [str(count_matchings(*case)) for case in parse_cases(text)]
    if not answers:
        return ""
    return "\n".join(answers) + "\n"


def encode(cases):
    parts = [f"{len(cases)}\n"]
    for shopper_count, item_count, wanted, rows in cases:
        parts.append(f"{shopper_count} {item_count} {wanted}\n")
        for row in rows:
            parts.append(row + "\n")
    return "".join(parts)


def binary_rows(n, m, rng, density):
    return ["".join("1" if rng.random() < density else "0" for _ in range(m))
            for _ in range(n)]


def all_ones(n, m):
    return ["1" * m for _ in range(n)]


def identity_rows(n):
    return ["".join("1" if item == shopper else "0" for item in range(n))
            for shopper in range(n)]


def exhaustive_files():
    for n in range(1, 4):
        for m in range(1, 4):
            cases = []
            for bits in range(1 << (n * m)):
                rows = [format((bits >> (shopper * m)) & ((1 << m) - 1), f"0{m}b")
                        for shopper in range(n)]
                for wanted in range(1, min(n, m) + 1):
                    cases.append((n, m, wanted, rows))
            yield f"n{n}_m{m}", encode(cases)


def random_block(rng, per_seed):
    cases = []
    for _ in range(per_seed):
        n = rng.randint(1, 6)
        m = rng.randint(1, 6)
        density = rng.choice([0.2, 0.5, 0.8])
        cases.append((n, m, rng.randint(1, 6), binary_rows(n, m, rng, density)))
    return encode(cases)


def build_max_input():
    rng = random.Random(8080)
    texts = []
    total = 0
    index = 0
    while total < 190000:
        index += 1
        n = 13 if index % 25 == 0 else rng.choice([2, 3, 4, 5, 6, 7, 8])
        density = rng.choice([0.3, 0.5, 0.7, 0.9])
        rows = binary_rows(n, 13, rng, density)
        text = f"{n} 13 {rng.randint(1, n)}\n" + "".join(row + "\n" for row in rows)
        texts.append(text)
        total += len(text)
    return f"{len(texts)}\n" + "".join(texts)


def build_max_output():
    cases = [(11, 13, 11, all_ones(11, 13)) for _ in range(280)]
    return encode(cases)


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)

    assert oracle(SAMPLE) == "14\n"
    assert oracle("1\n1 1 1\n1\n") == "1\n"
    assert oracle("1\n1 1 1\n0\n") == "0\n"
    assert oracle("1\n2 2 2\n11\n11\n") == "2\n"

    suite.sample(SAMPLE)

    suite.add("02_tiny", "single_liked", encode([(1, 1, 1, ["1"])]))
    suite.add("02_tiny", "single_unliked", encode([(1, 1, 1, ["0"])]))
    suite.add("02_tiny", "two_shoppers_one_item", encode([(2, 1, 1, ["1", "1"])]))
    suite.add("02_tiny", "one_shopper_two_items", encode([(1, 2, 1, ["10"])]))
    suite.add("02_tiny", "forced_pairing", encode([(2, 2, 2, ["10", "01"])]))
    suite.add("02_tiny", "square_complete", encode([(2, 2, 2, ["11", "11"])]))
    suite.add("02_tiny", "mixed_rows", encode([(3, 1, 1, ["1", "0", "1"])]))

    suite.add("03_boundary", "max_size_k_one", encode([(13, 13, 1, all_ones(13, 13))]))
    suite.add("03_boundary", "max_size_k_max", encode([(13, 13, 13, all_ones(13, 13))]))
    suite.add("03_boundary", "identity_k_max", encode([(13, 13, 13, identity_rows(13))]))
    suite.add("03_boundary", "empty_graph", encode([(13, 13, 1, ["0" * 13] * 13)]))
    suite.add("03_boundary", "k_above_shoppers", encode([(3, 5, 4, ["11111"] * 3)]))
    suite.add("03_boundary", "k_above_items", encode([(5, 3, 4, ["111"] * 5)]))
    suite.add("03_boundary", "max_size_k_six", encode([(13, 13, 6, all_ones(13, 13))]))

    rng = random.Random(404)
    suite.add("04_structured", "equal_rows",
              encode([(13, 13, 5, ["1011010101101"] * 13)]))
    suite.add("04_structured", "nested_rows",
              encode([(13, 13, 7, ["1" * (shopper + 1) + "0" * (12 - shopper)
                                  for shopper in range(13)])]))
    suite.add("04_structured", "reverse_nested_rows",
              encode([(13, 13, 5, ["0" * shopper + "1" * (13 - shopper)
                                  for shopper in range(13)])]))
    suite.add("04_structured", "alternating_rows",
              encode([(13, 13, 6, ["10" * 6 + "1" if shopper % 2 == 0 else "01" * 6 + "0"
                                  for shopper in range(13)])]))
    suite.add("04_structured", "duplicate_rows_bundle",
              encode([(13, 13, 4, binary_rows(13, 13, rng, 0.5)),
                      (13, 13, 4, binary_rows(13, 13, rng, 0.5))]))
    suite.add("04_structured", "sorted_degrees",
              encode([(13, 13, 6, ["0" * shopper + "1" * (13 - shopper)
                                  for shopper in range(13)])]))

    suite.add("05_adversarial", "complete_k_six",
              encode([(13, 13, 6, all_ones(13, 13)),
                      (13, 13, 8, all_ones(13, 13))]))
    suite.add("05_adversarial", "complete_k_seven",
              encode([(13, 13, 7, all_ones(13, 13))]))
    suite.add("05_adversarial", "near_complete_bundle",
              encode([(13, 13, 6, ["".join("0" if item == shopper % 13 else "1"
                                          for item in range(13))
                                   for shopper in range(13)]),
                      (13, 13, 7, ["".join("0" if item == shopper % 13 else "1"
                                          for item in range(13))
                                   for shopper in range(13)])]))
    suite.add("05_adversarial", "many_shoppers_one_item",
              encode([(13, 1, 1, ["1"] * 13)]))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_files)

    suite.add("08_max_input", "mixed", build_max_input())
    suite.add("09_max_output", "many_dense", build_max_output())

    suite.add("10_format", "blank_lines",
              "\n1\n\n4 4 2\n\n1111\n0100\n0100\n1100\n\n")
    suite.add("10_format", "extra_spaces",
              " 1 \n 4 4 2 \n 1111 \n 0100 \n 0100 \n 1100 \n")
    suite.add("10_format", "tabs",
              "1\n4\t4\t2\n1111\n0100\n0100\n1100\n")
    suite.add("10_format", "carriage_returns",
              "1\r\n4 4 2\r\n1111\r\n0100\r\n0100\r\n1100\r\n")
    suite.add("10_format", "spaced_row_characters",
              "1\n4 4 2\n1 1 1 1\n0 1 0 0\n0 1 0 0\n1 1 0 0\n")
    suite.add("10_format", "trailing_spaces",
              "1\n4 4 2  \n1111  \n0100  \n0100  \n1100  \n")
    suite.add("10_format", "repeated_cases",
              "2\n4 4 2\n1111\n0100\n0100\n1100\n4 4 2\n1111\n0100\n0100\n1100\n")

    suite.add("11_state", "same_case_twice",
              encode([(4, 4, 2, ["1111", "0100", "0100", "1100"])] * 3))
    suite.add("11_state", "alternating_k",
              encode([(13, 13, 6, all_ones(13, 13)),
                      (13, 13, 1, all_ones(13, 13))] * 8))
    suite.add("11_state", "mixed_blocks",
              encode([(4, 4, 2, ["1111", "0100", "0100", "1100"]),
                      (6, 6, 3, all_ones(6, 6)),
                      (4, 4, 2, ["1111", "0100", "0100", "1100"]),
                      (2, 2, 1, ["10", "01"])]))

    suite.add("12_numeric", "largest_counts",
              encode([(13, 13, 6, all_ones(13, 13)),
                      (13, 13, 7, all_ones(13, 13)),
                      (13, 13, 13, all_ones(13, 13))]))
    suite.add("12_numeric", "rectangular_max",
              encode([(12, 13, 12, all_ones(12, 13)),
                      (13, 12, 12, all_ones(13, 12))]))
    suite.add("12_numeric", "zero_answers",
              encode([(2, 2, 3, ["11", "11"]),
                      (3, 2, 3, ["11", "11", "11"])]))

    suite.add("13_long_run", "max_repeated",
              encode([(13, 13, 6, all_ones(13, 13))] * 150))
    suite.add("14_extreme", "combined_maxima",
              encode([(13, 13, 13, all_ones(13, 13))] * 100
                     + [(13, 13, 6, all_ones(13, 13))]))

    suite.add("15_envelope", "no_trailing_newline",
              "1\n4 4 2\n1111\n0100\n0100\n1100", raw=True)
    suite.add("15_envelope", "leading_zeros",
              "0001\n0004 0004 0002\n1111\n0100\n0100\n1100\n", raw=True)
    suite.add("15_envelope", "huge_single_token",
              "1\n4 4 2\n1111010001001100\n", raw=True)
    suite.add("15_envelope", "crlf_tabs",
              "1\r\n4\t4\t2\r\n1111\r\n0100\r\n0100\r\n1100\r\n", raw=True)
    suite.add("15_envelope", "blank_only_separators",
              "\n\n1\n\n4 4 2\n\n1111\n\n0100\n0100\n1100\n\n\n", raw=True)
    suite.add("15_envelope", "trailing_spaces_rows",
              "1\n4 4 2\n1111   \n0100\t\n0100 \n1100\n", raw=True)

    suite.add("17_memory", "max_state_table",
              encode([(13, 13, 6, binary_rows(13, 13, random.Random(1717), 0.6))]))

    suite.skip("16_recursion",
               "the matching DP is iterative over bitmasks; the statement defines no recursive structure")
    suite.skip("18_precision",
               "answers are exact integer counts; the statement has no floating-point values")
    suite.skip("19_collision",
               "the solution indexes arrays by bitmask and uses no hash container, so collisions cannot occur")
    suite.skip("20_heuristic_trap",
               "the subset DP counts every matching exactly; there is no greedy or approximate choice to trap")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
