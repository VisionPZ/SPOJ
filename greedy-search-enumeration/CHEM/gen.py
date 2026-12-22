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

CODE = "CHEM"
SAMPLE = "6 5\n00010\n01000\n10101\n10100\n00011\n00101\n\n0 0\n"
MAX_COLUMNS = 400
MAX_ROWS = 400
MAX_SQUARE_BYTES = 160412
MAX_SQUARE_OUTPUT = 1492


def parse_cases(text):
    cases = []
    pos = 0
    length = len(text)
    while True:
        while pos < length and not text[pos].isdigit():
            pos += 1
        chemist = 0
        while pos < length and text[pos].isdigit():
            chemist = chemist * 10 + int(text[pos])
            pos += 1
        while pos < length and not text[pos].isdigit():
            pos += 1
        mixture = 0
        while pos < length and text[pos].isdigit():
            mixture = mixture * 10 + int(text[pos])
            pos += 1
        if chemist == 0 and mixture == 0:
            break
        rows = []
        for _ in range(chemist):
            row = [0] * mixture
            read = 0
            while read < mixture and pos < length:
                char = text[pos]
                if char == "1":
                    row[read] = 1
                    read += 1
                elif char == "0":
                    read += 1
                pos += 1
            rows.append(row)
        cases.append(rows)
    return cases


def valid_orders(rows):
    mixture = len(rows[0]) if rows else 0
    found = []
    for permutation in itertools.permutations(range(mixture)):
        if permutation[0] != 0:
            continue
        valid = True
        for row in rows:
            started = False
            finished = False
            for column in permutation:
                if row[column]:
                    if finished:
                        valid = False
                        break
                    started = True
                elif started:
                    finished = True
            if not valid:
                break
        if valid:
            found.append(permutation)
            if len(found) > 1:
                return found
    return found


def oracle(text):
    lines = []
    for rows in parse_cases(text):
        orders = valid_orders(rows)
        assert len(orders) == 1, rows
        lines.append(" ".join(str(column + 1) for column in orders[0]))
    return "\n".join(lines) + "\n"


def render(rows):
    lines = [f"{len(rows)} {len(rows[0]) if rows else 0}"]
    for row in rows:
        lines.append("".join("1" if bit else "0" for bit in row))
    return "\n".join(lines) + "\n"


def block(rows_list, gap="", terminator="0 0\n"):
    return gap.join(render(rows) for rows in rows_list) + terminator


def expected_text(orders):
    return "\n".join(" ".join(str(value) for value in order) for order in orders) + "\n"


def hidden_order(rng, mixture):
    tail = list(range(2, mixture + 1))
    rng.shuffle(tail)
    return [1] + tail


def chain_intervals(mixture):
    return [(position, position + 1) for position in range(mixture - 1)]


def build_rows(order, intervals):
    mixture = len(order)
    rows = []
    for left, right in intervals:
        row = [0] * mixture
        for position in range(left, right + 1):
            row[order[position] - 1] = 1
        rows.append(row)
    return rows


def chain_case(rng, mixture, chemist, extras=()):
    order = hidden_order(rng, mixture)
    intervals = chain_intervals(mixture)
    intervals.extend(extras)
    while len(intervals) < chemist:
        left = rng.randint(0, mixture - 1)
        right = rng.randint(left, mixture - 1)
        intervals.append((left, right))
    intervals = intervals[:chemist]
    return build_rows(order, intervals), order


def random_small(rng):
    mixture = rng.randint(2, 4)
    chemist = rng.randint(max(1, mixture - 1), 7)
    order = hidden_order(rng, mixture)
    attempts = 0
    while attempts < 6:
        intervals = []
        while len(intervals) < chemist:
            left = rng.randint(0, mixture - 1)
            right = rng.randint(left, mixture - 1)
            intervals.append((left, right))
        rows = build_rows(order, intervals)
        if len(valid_orders(rows)) == 1:
            return rows
        attempts += 1
    intervals = chain_intervals(mixture)
    while len(intervals) < chemist:
        left = rng.randint(0, mixture - 1)
        right = rng.randint(left, mixture - 1)
        intervals.append((left, right))
    return build_rows(order, intervals)


def space_digits(text):
    lines = []
    for line in text.split("\n"):
        if line and all(char in "01" for char in line):
            lines.append(" ".join(line))
        else:
            lines.append(line)
    return "\n".join(lines)


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=MAX_SQUARE_BYTES,
                  max_output_bytes=MAX_SQUARE_OUTPUT)

    assert oracle(SAMPLE) == "1 3 5 4 2\n"
    for mixture in range(2, 8):
        rng = random.Random(99 + mixture)
        order = hidden_order(rng, mixture)
        rows = build_rows(order, chain_intervals(mixture))
        assert valid_orders(rows) == [tuple(value - 1 for value in order)]

    suite.sample(SAMPLE)

    suite.add("02_tiny", "one_zero", block([[[0]]]))
    suite.add("02_tiny", "one_one", block([[[1]]]))
    suite.add("02_tiny", "pair_first", block([[[1, 0]]]))
    suite.add("02_tiny", "pair_last", block([[[0, 1]]]))
    suite.add("02_tiny", "pair_both", block([[[1, 1]]]))
    suite.add("02_tiny", "split_three", block([[[1, 0, 1]]]))

    tall = [[1 if index % 3 == 0 else 0] for index in range(MAX_ROWS)]
    suite.add("03_boundary", "tall_single_column", block([tall]))
    rng = random.Random(3001)
    rows, order = chain_case(rng, MAX_COLUMNS, MAX_ROWS, extras=[(0, MAX_COLUMNS - 1)])
    suite.add("03_boundary", "max_square", block([rows]), expected=expected_text([order]))

    structured_shapes = {
        "sorted_prefix": [(0, position) for position in range(1, 12)],
        "reverse_suffix": [(48 - position, 59) for position in range(1, 12)],
        "nested": [(position, 59 - position) for position in range(0, 8)],
        "alternating": [(position, position) for position in range(0, 12)],
        "clustered": [(10 * cluster, 10 * cluster + 9) for cluster in range(6)],
    }
    for index, (label, extras) in enumerate(structured_shapes.items()):
        rng = random.Random(4001 + index)
        rows, order = chain_case(rng, 60, 80, extras=extras)
        suite.add("04_structured", label, block([rows]), expected=expected_text([order]))

    rng = random.Random(5001)
    rows, order = chain_case(rng, 100, 400, extras=[(0, position) for position in range(1, 100)])
    suite.add("05_adversarial", "growing_open_rows", block([rows]), expected=expected_text([order]))
    rng = random.Random(5002)
    extras = [(position, position) for position in range(0, MAX_COLUMNS)] + [(0, MAX_COLUMNS - 1)]
    rows, order = chain_case(rng, MAX_COLUMNS, MAX_ROWS, extras=extras)
    suite.add("05_adversarial", "full_row_and_singletons", block([rows]), expected=expected_text([order]))
    rng = random.Random(5003)
    extras = [(0, 49)] * 300
    rows, order = chain_case(rng, 50, 400, extras=extras)
    suite.add("05_adversarial", "many_identical_full_rows", block([rows]), expected=expected_text([order]))

    for seed in range(32):
        rng = random.Random(20260000 + seed * 7919)
        cases = [random_small(rng) for _ in range(200)]
        suite.add("06_random", f"s{seed:02d}", block(cases), seed=seed)

    def exhaustive_inputs():
        for chemist in range(2, 4):
            for mixture in range(1, 4):
                for mask in range(1 << (chemist * mixture)):
                    rows = []
                    for row_index in range(chemist):
                        row = []
                        for column_index in range(mixture):
                            bit = (mask >> (row_index * mixture + column_index)) & 1
                            row.append(bit)
                        rows.append(row)
                    if len(valid_orders(rows)) != 1:
                        continue
                    yield f"c{chemist}e{mixture}m{mask}", block([rows])

    suite.exhaustive_cases(exhaustive_inputs)

    rng = random.Random(8001)
    rows, order = chain_case(rng, MAX_COLUMNS, MAX_ROWS, extras=[(0, MAX_COLUMNS - 1)])
    suite.add("08_max_input", "square_full_row", block([rows]), expected=expected_text([order]))

    rng = random.Random(9001)
    rows_a, order_a = chain_case(rng, MAX_COLUMNS, MAX_ROWS)
    rows_b, order_b = chain_case(rng, MAX_COLUMNS, MAX_ROWS)
    suite.add("09_max_output", "two_squares", block([rows_a, rows_b]),
              expected=expected_text([order_a, order_b]))

    rng = random.Random(10001)
    rows_a, order_a = chain_case(rng, 5, 7)
    rows_b, order_b = chain_case(rng, 5, 7)
    base = block([rows_a, rows_b])
    format_expected = expected_text([order_a, order_b])
    suite.add("10_format", "crlf", base.replace("\n", "\r\n"), raw=True, expected=format_expected)
    suite.add("10_format", "trailing_spaces", base.replace("\n", " \n"), raw=True,
              expected=format_expected)
    suite.add("10_format", "blank_lines", base.replace("\n", "\n\n"), raw=True,
              expected=format_expected)
    suite.add("10_format", "leading_blank", "\n\n" + base, raw=True, expected=format_expected)
    suite.add("10_format", "tabs", base.replace(" ", "\t"), raw=True,
              expected=format_expected)
    suite.add("10_format", "spaced_digits", space_digits(base), raw=True,
              expected=format_expected)

    rng = random.Random(11001)
    rows_a, order_a = chain_case(rng, 6, 8)
    rows_b, order_b = chain_case(rng, 6, 8)
    suite.add("11_state", "same_three", block([rows_a] * 3),
              expected=expected_text([order_a] * 3))
    suite.add("11_state", "mixed_blocks", block([rows_a, rows_b, rows_a, rows_b]),
              expected=expected_text([order_a, order_b, order_a, order_b]))

    rng = random.Random(12001)
    rows, order = chain_case(rng, MAX_COLUMNS, MAX_ROWS)
    suite.add("12_numeric", "max_indices", block([rows]), expected=expected_text([order]))
    suite.add("12_numeric", "single_column_many_rows",
              block([[[1] for _ in range(MAX_ROWS)]]))
    identity_order = list(range(1, MAX_COLUMNS + 1))
    identity_rows = build_rows(identity_order, chain_intervals(MAX_COLUMNS) + [(0, MAX_COLUMNS - 1)])
    suite.add("12_numeric", "identity_order", block([identity_rows]),
              expected=expected_text([identity_order]))

    rng = random.Random(13001)
    cases = []
    orders = []
    for _ in range(8):
        rows, order = chain_case(rng, MAX_COLUMNS, MAX_ROWS)
        cases.append(rows)
        orders.append(order)
    suite.add("13_long_run", "eight_squares", block(cases), expected=expected_text(orders))

    rng = random.Random(14001)
    cases = []
    orders = []
    for _ in range(4):
        rows, order = chain_case(rng, MAX_COLUMNS, MAX_ROWS, extras=[(0, MAX_COLUMNS - 1)])
        cases.append(rows)
        orders.append(order)
    cases.append([[1] for _ in range(MAX_ROWS)])
    orders.append([1])
    suite.add("14_extreme", "combined_maxima", block(cases), expected=expected_text(orders))

    rng = random.Random(15001)
    rows_a, order_a = chain_case(rng, 5, 6)
    rows_b, order_b = chain_case(rng, 4, 6)
    envelope_expected = expected_text([order_a, order_b])
    standard = block([rows_a, rows_b])
    suite.add("15_envelope", "no_trailing_newline", standard.rstrip("\n"), raw=True,
              expected=envelope_expected)
    suite.add("15_envelope", "crlf_all", standard.replace("\n", "\r\n"), raw=True,
              expected=envelope_expected)
    suite.add("15_envelope", "tabs_and_spaces", standard.replace(" ", "\t").replace("\n", "  \r\n"),
              raw=True, expected=envelope_expected)
    header = f"{len(rows_a)} {len(rows_a[0])}"
    padded_header = f"00{len(rows_a)} 000{len(rows_a[0])}"
    suite.add("15_envelope", "leading_zeros_header",
              block([rows_a]).replace(header, padded_header, 1), raw=True,
              expected=expected_text([order_a]))
    suite.add("15_envelope", "blank_separators", "\n\n" + standard.replace("\n", "\n\n"),
              raw=True, expected=envelope_expected)

    suite.skip("16_recursion",
               "the scan is an iterative loop over at most 400 columns with no recursive call")
    suite.skip("18_precision",
               "every value is an integer count or column index; the statement has no floating point")
    suite.skip("19_collision",
               "column sets are fixed seq bit words indexed by row; no hash container is used")

    rng = random.Random(17001)
    rows, order = chain_case(rng, MAX_COLUMNS, MAX_ROWS)
    suite.add("17_memory", "largest_tables", block([rows]), expected=expected_text([order]))

    trap_order = [1, 3, 2, 5, 4]
    trap_rows = build_rows(trap_order, chain_intervals(5) + [(0, 2), (2, 4)])
    assert valid_orders(trap_rows) == [tuple(value - 1 for value in trap_order)]
    suite.add("20_heuristic_trap", "distractor_after_first", block([trap_rows]),
              expected=expected_text([trap_order]))

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
