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

CODE = "NECKDEC"
SAMPLE = "5\n0\n0101\n0001\n0010\n11101111011\n"


def is_necklace(text):
    return all(text <= text[index:] + text[:index] for index in range(len(text)))


def brute_decompose(text):
    length = len(text)
    solutions = []
    for mask in range(1 << (length - 1)):
        parts = []
        start = 0
        for index in range(length - 1):
            if (mask >> index) & 1:
                parts.append(text[start:index + 1])
                start = index + 1
        parts.append(text[start:])
        if not all(is_necklace(part) for part in parts):
            continue
        valid = True
        for index in range(len(parts) - 1):
            if not parts[index + 1] < parts[index]:
                valid = False
                break
            if is_necklace(parts[index] + parts[index + 1]):
                valid = False
                break
        if valid:
            solutions.append(parts)
    assert len(solutions) == 1, (text, solutions)
    return solutions[0]


def duval_decompose(text):
    factors = []
    index = 0
    length = len(text)
    while index < length:
        ahead = index + 1
        match = index
        while ahead < length and text[match] <= text[ahead]:
            if text[match] < text[ahead]:
                match = index
            else:
                match += 1
            ahead += 1
        while index <= match:
            factors.append(text[index:index + ahead - match])
            index += ahead - match
    grouped = []
    last = ""
    for factor in factors:
        if grouped and last == factor:
            grouped[-1] += factor
        else:
            grouped.append(factor)
        last = factor
    return grouped


def render(parts):
    return "".join(f"({part})" for part in parts)


def oracle(text):
    tokens = text.split()
    count = int(tokens[0])
    lines = []
    for index in range(count):
        value = tokens[1 + index]
        if len(value) <= 12:
            lines.append(render(brute_decompose(value)))
        else:
            lines.append(render(duval_decompose(value)))
    return "\n".join(lines) + "\n"


def case_text(strings):
    return f"{len(strings)}\n" + "\n".join(strings) + "\n"


def random_block(rng, per_seed):
    strings = []
    for _ in range(20):
        length = rng.randint(1, 100)
        bias = rng.choice([0.2, 0.5, 0.8])
        strings.append("".join("1" if rng.random() < bias else "0" for _ in range(length)))
    return case_text(strings)


def exhaustive_inputs():
    strings = []
    for length in range(1, 9):
        for mask in range(1 << length):
            strings.append(format(mask, f"0{length}b"))
    return [("all_binary_up_to_eight", case_text(strings))]


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=100000, max_output_bytes=100000)

    assert oracle(SAMPLE) == "(0)\n(0101)\n(0001)\n(001)(0)\n(111)(01111)(011)\n"
    for length in range(1, 9):
        for mask in range(1 << length):
            value = format(mask, f"0{length}b")
            assert brute_decompose(value) == duval_decompose(value), value

    suite.sample(SAMPLE)

    suite.add("02_tiny", "single_zero", case_text(["0"]))
    suite.add("02_tiny", "single_one", case_text(["1"]))
    suite.add("02_tiny", "double_zero", case_text(["00"]))
    suite.add("02_tiny", "mixed_pair", case_text(["01", "10"]))

    suite.add("03_boundary", "all_zero_hundred", case_text(["0" * 100]))
    suite.add("03_boundary", "all_one_hundred", case_text(["1" * 100]))
    suite.add("03_boundary", "alternating_hundred", case_text(["01" * 50]))

    suite.add("04_structured", "periodic", case_text(["001" * 33, "0001" * 25, "10" * 50]))
    suite.add("04_structured", "sorted", case_text(["0" * 20 + "1" * 20, "1" * 20 + "0" * 20]))
    suite.add("04_structured", "nested_powers", case_text(["1", "11", "1111", "11111111"]))

    suite.add("05_adversarial", "big_drop", case_text(["1" * 50 + "0" * 50]))
    suite.add("05_adversarial", "many_ones_then_mixed", case_text(["1" * 90 + "0101010101"]))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    rng = random.Random(2048)
    max_strings = ["".join(rng.choice("01") for _ in range(100)) for _ in range(1000)]
    suite.add("08_max_input", "thousand_strings", case_text(max_strings))
    suite.add("09_max_output", "thousand_more_strings", case_text(max_strings[::-1][:990]))

    suite.add("10_format", "extra_spaces", " 5 \n 0 \n 0101 \n 0001 \n 0010 \n 11101111011 \n")
    suite.add("10_format", "tabs", "5\n0\n0101\n0001\n0010\n11101111011\n".replace("\n", "\t"))
    suite.add("10_format", "carriage_returns", "5\r\n0\r\n0101\r\n0001\r\n0010\r\n11101111011\r\n")
    suite.add("10_format", "blank_lines", "\n5\n\n0\n\n0101\n0001\n0010\n11101111011\n\n")

    suite.add("11_state", "same_twice", case_text(["0010", "0010"]))
    suite.add("11_state", "mixed_blocks", case_text(["0010", "0101", "0010", "0101"]))
    suite.add("11_state", "repeat_many", case_text(["11101111011"] * 10))

    suite.add("12_numeric", "almost_all_zero", case_text(["0" * 99 + "1"]))
    suite.add("12_numeric", "almost_all_one", case_text(["1" * 99 + "0"]))
    suite.add("12_numeric", "double_alternating", case_text(["0011" * 25, "1100" * 25]))

    suite.add("13_long_run", "hundred_strings", case_text(max_strings[:100]))

    suite.add("14_extreme", "combined_maxima",
              case_text(["0" * 100, "1" * 100] * 500))

    suite.add("15_envelope", "no_trailing_newline",
              "1\n0101", raw=True)
    suite.add("15_envelope", "leading_zeros",
              "0001\n000101\n")
    suite.add("15_envelope", "one_per_line",
              "1\n11101111011\n")
    suite.add("15_envelope", "crlf_tabs",
              "1\r\n0101\r\n")
    suite.add("15_envelope", "many_blank_lines",
              "\n\n1\n\n0101\n\n")

    suite.add("17_memory", "many_long_strings",
              case_text(["".join(rng.choice("01") for _ in range(100)) for _ in range(1000)]))

    suite.skip("16_recursion",
               "the solution runs Duval algorithm in flat loops; there is no recursive call")
    suite.skip("18_precision",
               "the solution compares characters and counts lengths; there is no floating point")
    suite.skip("19_collision",
               "the factors live in a seq indexed by position; no hash container is involved")
    suite.skip("20_heuristic_trap",
               "Duval algorithm is exact, and the grouping step is forced by uniqueness")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
