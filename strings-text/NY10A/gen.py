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

SAMPLE = ("4\n1\nHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHH\n"
          "2\nTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT\n"
          "3\nHHTTTHHTTTHTHHTHHTTHTTTHHHTHTTHTTHTTTHTH\n"
          "4\nHTHTHHHTHHHTHTHHHHTTTHTTTTTHHTTTTHTHHHHT\n")

TRIPLES = ("TTT", "TTH", "THT", "THH", "HTT", "HTH", "HHT", "HHH")


def counts(tosses):
    result = {triple: 0 for triple in TRIPLES}
    for index in range(len(tosses) - 2):
        result[tosses[index:index + 3]] += 1
    return result


def oracle(text):
    tokens = text.split()
    position = 0
    datasets = int(tokens[position])
    position += 1
    lines = []
    for _ in range(datasets):
        number = int(tokens[position])
        tosses = tokens[position + 1]
        position += 2
        tally = counts(tosses)
        lines.append(str(number) + " " + " ".join(str(tally[t]) for t in TRIPLES))
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE) == (
    "1 0 0 0 0 0 0 0 38\n"
    "2 38 0 0 0 0 0 0 0\n"
    "3 4 7 6 4 7 4 5 1\n"
    "4 6 3 4 5 3 6 5 6\n")


def document(tosses_list):
    text = f"{len(tosses_list)}\n"
    for index, tosses in enumerate(tosses_list):
        text += f"{index + 1}\n{tosses}\n"
    return text


generator = random.Random(20261220)
MAX_TOSSES = ["".join(generator.choice("HT") for _ in range(40)) for _ in range(1000)]
MAX_INPUT = document(MAX_TOSSES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)
MAX_OUTPUT = document(["HHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHH"] * 1000)
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("NY10A", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(["H" * 40]),
    document(["T" * 40]),
    document(["HTH" * 13 + "H"]),
])
suite.add_many("03_boundary", [
    document(["H" * 40, "T" * 40]),
    document(["HT" * 20]),
    document(["TH" * 20]),
])
suite.add_many("04_structured", [
    document(["".join("HTTH"[(index + shift) % 4] for index in range(40))
              for shift in range(4)]),
    document(["H" * index + "T" * (40 - index) for index in range(0, 41, 5)]),
    document([("HHH" + "TTT") * 6 + "HHTT"]),
])
suite.add_many("05_adversarial", [
    document(["HHH" + "HTT" * 12 + "H"]),
    document(["TTT" + "THH" * 12 + "T"]),
    document(["THT" * 13 + "T"]),
])
suite.random_cases(lambda rng, count: document(
    ["".join(rng.choice("HT") for _ in range(40)) for _ in range(rng.randint(1, count))]),
    seeds=32, per_seed=10)


def exhaustive_blocks():
    triples = list(TRIPLES)
    docs = [[triple + "HHT" * 12 + "T"] for triple in triples]
    docs += [[triple * 12 + "HTHT"] for triple in triples]
    for index, doc in enumerate(docs):
        yield f"g{index:03d}", document(doc)


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "thousand_datasets", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "thousand_max_lines", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    " 1 \n 1 \n HTHTHTHTHTHTHTHTHTHTHTHTHTHTHTHTHTHTHTHT \n",
    "1\r\n1\r\nHTHTHTHTHTHTHTHTHTHTHTHTHTHTHTHTHTHTHTHT\r\n",
    "1\n\t1\n\tHTHTHTHTHTHTHTHTHTHTHTHTHTHTHTHTHTHTHTHT\n",
])
suite.add_many("11_state", [
    document(["HTHT" * 10, "HTHT" * 10]),
    document(["HTHT" * 10, "THTH" * 10]),
])
suite.add("12_numeric", "largest_dataset_number",
          "2\n1000\n" + "H" * 40 + "\n999\n" + "T" * 40 + "\n")
suite.add("13_long_run", "thousand_equal",
          document(["HT" * 20] * 1000))
suite.add("14_extreme", "combined_maxima",
          document(["H" * 40] * 500 + ["T" * 40] * 500))
suite.add("15_envelope", "no_final_newline", "1\n1\n" + "H" * 40, raw=True)
suite.add("15_envelope", "trailing_spaces", "1 \n1 \n" + "H" * 40 + " \n")
suite.skip("16_recursion", "a single left-to-right scan of forty characters")
suite.skip("17_memory", "one 64-byte buffer and eight counters")
suite.skip("18_precision", "the counters are small exact integers")
suite.add("19_collision", "all_triples", document([triple + "TH" * 18 + "H" for triple in TRIPLES]))
suite.add("20_heuristic_trap", "overlapping_windows",
          document(["H" * 40, "HHTHHTHHT" * 4 + "HHTH"]))

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
