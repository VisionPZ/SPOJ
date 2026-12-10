#!/usr/bin/env python3
import io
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

MAX_LENGTH = 1000
MAX_QUERIES = 1_000_000
MAX_INPUT_BYTES = 12_000_000
MAX_OUTPUT_BYTES = 5_000_000
LETTERS = "ACGU"


def field_masks():
    masks = [0] * (MAX_LENGTH + 1)
    value = 0
    for length in range(1, MAX_LENGTH + 1):
        value |= 1 << (2 * (length - 1))
        masks[length] = value
    return masks


FIELD_MASKS = field_masks()


def packed(strand, codes):
    value = 0
    for index, letter in enumerate(strand):
        value |= codes[letter] << (2 * index)
    return value


def oracle(text):
    tokens = text.split()
    first = tokens[1]
    second = tokens[2]
    query_count = int(tokens[3])
    codes = {letter: code for code, letter in enumerate(sorted(set(first) | set(second)))}
    if len(codes) > 4:
        raise ValueError("alphabet wider than four letters")
    first_word = packed(first, codes)
    second_word = packed(second, codes)
    answers = []
    remembered = {}
    cursor = 4
    for _ in range(query_count):
        first_start = int(tokens[cursor]) - 1
        second_start = int(tokens[cursor + 1]) - 1
        region_length = int(tokens[cursor + 2])
        cursor += 3
        key = (first_start, second_start, region_length)
        answer = remembered.get(key)
        if answer is None:
            difference = (first_word >> (2 * first_start)) ^ (second_word >> (2 * second_start))
            mismatches = ((difference | (difference >> 1)) & FIELD_MASKS[region_length]).bit_count()
            answer = str(region_length - mismatches)
            remembered[key] = answer
        answers.append(answer)
    return "\n".join(answers) + "\n"


def brute(text):
    tokens = text.split()
    first = tokens[1]
    second = tokens[2]
    query_count = int(tokens[3])
    answers = []
    cursor = 4
    for _ in range(query_count):
        first_start = int(tokens[cursor]) - 1
        second_start = int(tokens[cursor + 1]) - 1
        region_length = int(tokens[cursor + 2])
        cursor += 3
        matches = 0
        for offset in range(region_length):
            if first[first_start + offset] == second[second_start + offset]:
                matches += 1
        answers.append(str(matches))
    return "\n".join(answers) + "\n"


def case_text(first, second, queries, query_count=None, line_sep="\n", value_sep=" "):
    assert 1 <= len(first) <= MAX_LENGTH and len(first) == len(second)
    count = len(queries) if query_count is None else query_count
    out = io.StringIO()
    out.write(str(len(first)) + line_sep)
    out.write(first + line_sep)
    out.write(second + line_sep)
    out.write(str(count) + line_sep)
    chunk = []
    seen = 0
    for first_start, second_start, region_length in queries:
        if seen >= count:
            break
        assert 1 <= region_length <= len(first)
        assert 1 <= first_start and first_start + region_length - 1 <= len(first)
        assert 1 <= second_start and second_start + region_length - 1 <= len(second)
        seen += 1
        chunk.append(f"{first_start}{value_sep}{second_start}{value_sep}{region_length}{line_sep}")
        if len(chunk) >= 100000:
            out.write("".join(chunk))
            chunk.clear()
    out.write("".join(chunk))
    return out.getvalue()


def random_strand(rng, length, alphabet=LETTERS):
    return "".join(rng.choice(alphabet) for _ in range(length))


def padded_case(first, second, queries):
    lines = [str(len(first)).zfill(4), first, second, str(len(queries)).zfill(7)]
    for first_start, second_start, region_length in queries:
        lines.append(f"{first_start:04d} {second_start:04d} {region_length:04d}")
    return "\n".join(lines) + "\n"


def repeated_case(first, second, query_line, repeat_count, declared_count=None):
    declared = repeat_count if declared_count is None else declared_count
    return (str(len(first)) + "\n" + first + "\n" + second + "\n" +
            str(declared) + "\n" + query_line * repeat_count)


SAMPLE = """7
AUGCAAG
GGAUGCG
2
1 3 4
6 1 2
"""
SAMPLE_OUT = """4
1
"""

assert oracle(SAMPLE) == SAMPLE_OUT
assert brute(SAMPLE) == SAMPLE_OUT
assert oracle("1\nA\nU\n1\n1 1 1\n") == "0\n"
assert oracle("4\nAAAA\nAAUA\n2\n1 1 4\n2 2 3\n") == "3\n2\n"
assert oracle("5\nAUGCA\nAUGCA\n3\n1 1 5\n2 2 4\n1 3 3\n") == "5\n4\n0\n"

validate_rng = random.Random(20261300)
for _ in range(40):
    probe_length = validate_rng.randint(1, 24)
    probe_first = random_strand(validate_rng, probe_length, "AUGC")
    probe_second = random_strand(validate_rng, probe_length, "AUGC")
    probe_queries = []
    for _ in range(validate_rng.randint(1, 12)):
        probe_span = validate_rng.randint(1, probe_length)
        probe_limit = probe_length - probe_span + 1
        probe_queries.append((validate_rng.randint(1, probe_limit),
                              validate_rng.randint(1, probe_limit), probe_span))
    probe_text = case_text(probe_first, probe_second, probe_queries)
    assert oracle(probe_text) == brute(probe_text)

suite = Suite("RETRO", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    case_text("A", "A", [(1, 1, 1)] * 2),
    case_text("A", "U", [(1, 1, 1)] * 3),
    case_text("AU", "UA", [(1, 1, 1), (2, 2, 1), (1, 1, 2), (2, 1, 1), (1, 2, 1)]),
    case_text("AUG", "AUG", [(1, 1, 3), (1, 2, 2), (2, 1, 2), (3, 3, 1), (1, 1, 1)]),
    case_text("ACGU", "UGCA", [(1, 1, 1), (2, 2, 1), (3, 3, 1), (4, 4, 1), (1, 1, 4), (2, 2, 3), (1, 2, 3)]),
    case_text("G", "C", [(1, 1, 1)]),
])

boundary_rng = random.Random(20261201)
boundary_first = random_strand(boundary_rng, MAX_LENGTH)
boundary_second = random_strand(boundary_rng, MAX_LENGTH)
suite.add_many("03_boundary", [
    case_text("C", "G", [(1, 1, 1)]),
    case_text("A" * MAX_LENGTH, "A" * MAX_LENGTH, [(1, 1, MAX_LENGTH)]),
    case_text(boundary_first, boundary_second, [(MAX_LENGTH, MAX_LENGTH, 1)]),
    case_text(boundary_first, boundary_second, [(1, MAX_LENGTH, 1)]),
    case_text(boundary_first, boundary_second, [(MAX_LENGTH, 1, 1)]),
    case_text(boundary_first, boundary_second, [(1, 1, MAX_LENGTH - 1), (2, 2, MAX_LENGTH - 1)]),
    case_text("AU", "UA", [(1, 1, 2)]),
    case_text(boundary_first, boundary_second, [(1, 1, 1), (2, 2, 1), (MAX_LENGTH - 1, 1, 2)]),
])

structured_rng = random.Random(20261202)
clustered = ("A" * 100 + "C" * 100) * 5
suite.add_many("04_structured", [
    case_text("A" * MAX_LENGTH, "A" * MAX_LENGTH,
              [(position, position, MAX_LENGTH - position + 1) for position in (1, 2, 250, 500, 999, 1000)]),
    case_text("AU" * 500, "UA" * 500, [(1, 1, 100), (2, 2, 100), (1, 2, 100), (500, 501, 300)]),
    case_text("AUGC" * 250, "UGCA" * 250, [(1, 1, 400), (2, 2, 400), (1, 3, 400), (4, 4, 400)]),
    case_text(clustered, clustered, [(1, 1, 500), (1, 201, 500), (101, 101, 300), (150, 250, 100)]),
    case_text("A" * 1000, "A" * 500 + "U" + "A" * 499,
              [(1, 1, 500), (1, 1, 501), (500, 500, 501), (1, 1, 1000), (501, 501, 500)]),
    case_text("ACGU" * 250, ("ACGU" * 250)[::-1], [(1, 1, 1000), (1, 1000, 1), (250, 250, 500)]),
    case_text("ACGU" * 250, "GUAC" * 250, [(1, 1, 1000), (2, 3, 997), (4, 1, 997)]),
    case_text(structured_rng.choice(["ACGU", "AGGU", "ACUU"]) * 250,
              structured_rng.choice(["CAUG", "UCGA", "GCAU"]) * 250,
              [(1, 1, 1000), (101, 301, 600), (1, 601, 400), (401, 401, 600)]),
])

adversarial_rng = random.Random(20261203)
adversarial_first = random_strand(adversarial_rng, MAX_LENGTH)
adversarial_second = random_strand(adversarial_rng, MAX_LENGTH)


def adversarial_queries(count):
    for index in range(count):
        span = MAX_LENGTH - (index % 900)
        limit = MAX_LENGTH - span + 1
        yield (1 + adversarial_rng.randrange(limit), 1 + adversarial_rng.randrange(limit), span)


suite.add("05_adversarial", "long_spans",
          case_text(adversarial_first, adversarial_second, adversarial_queries(150_000),
                    query_count=150_000))


def random_block(rng, per_seed):
    length = rng.choice([rng.randint(1, 8), rng.randint(9, 120), rng.randint(121, 600), MAX_LENGTH])
    alphabet = rng.choice(["AU", "ACGU", "ACGU", "AUG"])
    first = random_strand(rng, length, alphabet)
    second = random_strand(rng, length, alphabet)
    query_count = rng.randint(1, per_seed)
    queries = []
    for _ in range(query_count):
        if rng.random() < 0.4:
            span = rng.randint(1, min(length, 8))
        else:
            span = rng.randint(1, length)
        limit = length - span + 1
        queries.append((rng.randint(1, limit), rng.randint(1, limit), span))
    return case_text(first, second, queries)


suite.random_cases(random_block, seeds=32, per_seed=120)


def exhaustive_cases():
    letters = "AU"
    for length in range(1, 4):
        strands = ["".join(product) for product in itertools.product(letters, repeat=length)]
        queries = [(first_start, second_start, span)
                   for span in range(1, length + 1)
                   for first_start in range(1, length - span + 2)
                   for second_start in range(1, length - span + 2)]
        for first_index, first in enumerate(strands):
            for second_index, second in enumerate(strands):
                text = case_text(first, second, queries)
                assert oracle(text) == brute(text)
                yield f"n{length}_{first_index}{second_index}", text


suite.exhaustive_cases(exhaustive_cases)

max_input_rng = random.Random(20261204)
suite.add("08_max_input", "dense_lines",
          repeated_case("A" * MAX_LENGTH, "C" * MAX_LENGTH,
                        f"{MAX_LENGTH} {MAX_LENGTH} 1\n", MAX_QUERIES))

suite.add("09_max_output", "full_matches",
          repeated_case("A" * MAX_LENGTH, "A" * MAX_LENGTH,
                        f"1 1 {MAX_LENGTH}\n", MAX_QUERIES))

format_rng = random.Random(20261205)
format_first = random_strand(format_rng, 50)
format_second = random_strand(format_rng, 50)
format_queries = [(1, 1, 50), (2, 3, 40), (25, 1, 26), (50, 50, 1)]
suite.add_many("10_format", [
    case_text(format_first, format_second, format_queries, line_sep="\r\n"),
    case_text(format_first, format_second, format_queries, value_sep="   "),
    case_text(format_first, format_second, format_queries, line_sep="\r\n", value_sep="  "),
    ("50  \n" + format_first + "  \n" + format_second + "\n  4\n" +
     "  1   1   50  \n2 3 40\n25  1 26\n50 50   1\n"),
])

state_first = random_strand(random.Random(20261206), 100)
state_second = random_strand(random.Random(20261207), 100)
suite.add_many("11_state", [
    case_text(state_first, state_second, [(1, 1, 3)] * 500 + [(2, 1, 2)] * 500 + [(1, 1, 3)] * 500),
    case_text(state_first, state_second, [(1, 1, 100)] * 10),
    case_text(state_first, state_second, [(1, 1, 100)] * 2000),
    case_text(state_first, state_second, [(1, 1, 1), (10, 10, 1), (100, 1, 1)] * 400),
])

numeric_first = "A" * MAX_LENGTH
suite.add_many("12_numeric", [
    case_text(numeric_first, numeric_first,
              [(1, 1, 1000), (1000, 1000, 1), (1, 1000, 1), (1000, 1, 1), (1, 1, 999), (2, 2, 999)]),
    case_text(numeric_first, "C" * MAX_LENGTH, [(1, 1, 1000), (500, 500, 501), (1000, 1000, 1)]),
    case_text(numeric_first, "U" + "A" * 999, [(1, 1, 1), (2, 2, 999), (1, 1, 1000), (1, 2, 999)]),
    case_text(numeric_first, numeric_first, [(1, 1, 1000)] * 1000),
])

suite.add("13_long_run", "single_positions",
          repeated_case(adversarial_first, adversarial_second, "1 1 1\n", MAX_QUERIES))

suite.add("14_extreme", "max_strand_and_queries",
          repeated_case(adversarial_first, adversarial_second,
                        "2 3 999\n3 2 998\n2 2 999\n3 3 998\n", MAX_QUERIES // 4,
                        declared_count=MAX_QUERIES))

envelope_rng = random.Random(20261208)
envelope_first = random_strand(envelope_rng, 64)
envelope_second = random_strand(envelope_rng, 64)
envelope_queries = [(1, 1, 64), (2, 5, 60), (64, 64, 1), (17, 3, 48)]
suite.add("15_envelope", "no_final_newline",
          case_text(envelope_first, envelope_second, envelope_queries).rstrip("\n"), raw=True)
suite.add("15_envelope", "tab_separators",
          case_text(envelope_first, envelope_second, envelope_queries, value_sep="\t"))
suite.add("15_envelope", "leading_zeros",
          padded_case(envelope_first, envelope_second, envelope_queries))
suite.add("15_envelope", "trailing_spaces",
          case_text(envelope_first, envelope_second, envelope_queries, line_sep="  \n"))

trap_first = "AU" * 500
trap_second = "UA" * 500
suite.add("20_heuristic_trap", "equal_letter_counts",
          case_text(trap_first, trap_second,
                    [(1, 1, 1000), (1, 1, 998), (2, 2, 998), (3, 1, 997)]))

suite.add("17_memory", "largest_table",
          repeated_case(random_strand(random.Random(20261209), MAX_LENGTH),
                        random_strand(random.Random(20261210), MAX_LENGTH),
                        f"1 1 {MAX_LENGTH}\n", 200_000))

suite.add("19_collision", "clustered_repeats",
          case_text("A" * 500 + "C" * 500, "A" * 500 + "C" * 500,
                    [(1, 1, 1000), (250, 250, 751), (500, 500, 501), (501, 1, 500)]))

suite.skip("16_recursion", "the statement defines no recursion; the suffix table is filled by two flat loops over at most 1000 positions")
suite.skip("18_precision", "every value is an exact integer match count between 0 and 1000, so no floating point rounding exists")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
