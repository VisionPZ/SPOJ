#!/usr/bin/env python3
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

MAX_LENGTH = 73
MAX_INPUT_BYTES = 300000
MAX_OUTPUT_BYTES = 4000000

VERIFIED_COUNTS = (
    "1",
    "1",
    "2",
    "4",
    "4",
    "8",
    "24",
    "32",
    "40",
    "120",
    "296",
    "648",
    "1328",
    "3200",
    "9912",
    "25592",
    "55920",
    "143192",
    "510696",
    "1451296",
    "3497344",
    "10451824",
    "38570704",
    "118914992",
    "315235872",
    "1014824752",
    "3963684496",
    "13166130152",
    "37846301904",
    "130507967088",
    "533318630936",
    "1884550215976",
    "5800121391936",
    "21158113465976",
    "90567541913496",
    "338067146187024",
    "1108133518300512",
    "4252675867341584",
    "18945451090229632",
    "74250341774955936",
    "257148148674392752",
    "1032009647743958000",
    "4776537381650913456",
    "19563451130134939776",
    "71216650440776894752",
    "298154148754915127632",
    "1427854923572338657696",
    "6087438933717522530432",
    "23185534258894833484288",
    "100821801398466961491968",
    "498890222330199041922112",
    "2206875106796834596069888",
    "8760865325250366633996352",
    "39490602329798464414485840",
    "201294973031943364359120864",
    "921550660971604228859129664",
    "3801515895556228764420703872",
    "17706902160662958819309560128",
    "92854432014254348418723459568",
    "438964301896906753434739837880",
    "1876140484619443202391116574016",
    "9014516013409470941206553489504",
    "48537996899219740784099561304264",
    "236439355040189450689461606803400",
    "1044676629440649418549161295552144",
    "5166758662442423502438756845875288",
    "28529526597588013663682769688890232",
    "142950472687742928775089738744528288",
    "651605873054957814002140357718220864",
    "3312163046505744750908985121815458864",
    "18727728253621245783557877028654901328",
    "96376807649703672213296945717574631120",
    "452348474820824340182000126127320394448",
    "2359426280766373209695462199045978335696",
)


def count_graceful_backtrack(length):
    if length <= 1:
        return 1
    full_diff_mask = (1 << length) - 2
    total = 0

    def walk(last_value, used_values, used_diffs):
        nonlocal total
        if used_diffs == full_diff_mask:
            total += 1
            return
        for step in range(1, length):
            diff_bit = 1 << step
            if used_diffs & diff_bit:
                continue
            upper = last_value + step
            if upper <= length and not (used_values & (1 << upper)):
                walk(upper, used_values | (1 << upper), used_diffs | diff_bit)
            lower = last_value - step
            if lower >= 1 and not (used_values & (1 << lower)):
                walk(lower, used_values | (1 << lower), used_diffs | diff_bit)

    half = length // 2
    for start in range(1, half + 1):
        walk(start, 1 << start, 0)
    total *= 2
    if length % 2 == 1:
        mid = half + 1
        saved = total
        total = 0
        walk(mid, 1 << mid, 0)
        total += saved
    return total


assert count_graceful_backtrack(2) == 2
assert count_graceful_backtrack(3) == 4
assert count_graceful_backtrack(4) == 4
assert count_graceful_backtrack(5) == 8
for check_length in range(2, 11):
    assert count_graceful_backtrack(check_length) == int(VERIFIED_COUNTS[check_length])


def oracle(text):
    lines = []
    for token in re.findall(r"\d+", text):
        stripped = token.lstrip("0") or "0"
        if stripped == "0":
            break
        if len(stripped) <= 2:
            value = int(stripped)
            if value <= MAX_LENGTH:
                lines.append(VERIFIED_COUNTS[value])
    return ("\n".join(lines) + "\n") if lines else ""


def format_case(values, sep="\n", end_zero=True, trailing_newline=True):
    items = [str(v) for v in values]
    if end_zero:
        items.append("0")
    body = sep.join(items)
    if trailing_newline and body:
        body += "\n"
    return body


def main():
    suite = Suite(
        "SALTOS",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("2\n3\n4\n0\n")

    suite.add("02_tiny", "min_two_three", format_case([2, 3]))
    suite.add("02_tiny", "zero_only", "0\n")
    suite.add("02_tiny", "value_one", format_case([1]))
    suite.add("02_tiny", "pair_of_twos", format_case([2, 2]))

    suite.add("03_boundary", "small_edges", format_case([2, 3, 4, 5]))
    suite.add("03_boundary", "int64_edges", format_case([41, 42, 43, 44]))
    suite.add("03_boundary", "top_edges", format_case([71, 72, 73]))
    suite.add("03_boundary", "over_table", format_case([73, 74, 75, 2]))

    suite.add("04_structured", "ascending", format_case(range(2, 74)))
    suite.add("04_structured", "descending", format_case(range(73, 1, -1)))
    suite.add("04_structured", "all_73_short", format_case([73] * 100))
    suite.add("04_structured", "all_2_short", format_case([2] * 100))
    suite.add("04_structured", "alternating", format_case([2, 73] * 50))
    suite.add("04_structured", "even_only", format_case(range(2, 74, 2)))
    suite.add("04_structured", "odd_only", format_case(range(3, 74, 2)))
    suite.add("04_structured", "powers_of_two", format_case([2, 4, 8, 16, 32, 64]))

    suite.add("05_adversarial", "trailing_after_zero", "2\n73\n0\n5\n6\n7\n0\n")
    suite.add("05_adversarial", "multiples_of_ten", format_case([10, 20, 30, 40, 50, 60, 70]))
    suite.add("05_adversarial", "all_over_table_then_valid", format_case([100, 999, 74, 2, 73]))
    suite.add("05_adversarial", "repeated_max_digits", format_case([73, 72, 73, 72] * 250))

    def make_random(rng, count):
        values = []
        for idx in range(count):
            if idx % 5 == 0:
                values.append(rng.randint(2, 12))
            else:
                values.append(rng.randint(2, MAX_LENGTH))
        return format_case(values)

    suite.random_cases(make_random, seeds=32, per_seed=200)

    def make_exhaustive():
        for length in range(2, MAX_LENGTH + 1):
            yield f"k{length:02d}", f"{length}\n0\n"

    suite.exhaustive_cases(make_exhaustive)

    max_input_values = [(idx % 72) + 2 for idx in range(100000)]
    suite.add("08_max_input", "mixed_100k", format_case(max_input_values))

    suite.add("09_max_output", "all_73_100k", format_case([73] * 100000))
    suite.add("09_max_output", "alt_72_73_100k", format_case([72, 73] * 50000))

    suite.add("10_format", "blank_lines", "2\n\n3\n\n\n4\n\n0\n")
    suite.add("10_format", "spaces", "   2   \n  3\n4   \n  0  \n")
    suite.add("10_format", "crlf", "2\r\n3\r\n4\r\n73\r\n0\r\n", raw=True)
    suite.add("10_format", "same_line", "2 3 4 5 6 7 8 0\n")

    suite.add("11_state", "repeated_blocks", format_case([2, 3, 4, 73, 2, 3, 4, 73, 2, 3, 4, 73]))
    suite.add("11_state", "high_low_high", format_case([73, 2, 73, 2, 72, 3, 72]))
    suite.add("11_state", "two_zero_blocks", "5\n6\n0\n7\n8\n0\n")

    suite.add("12_numeric", "overflow_64_128", format_case([40, 41, 42, 43, 44, 71, 72, 73]))
    suite.add("12_numeric", "huge_skipped_token", "100000000000000000000000000000\n73\n0\n")
    suite.add("12_numeric", "all_big_lengths", format_case(range(50, 74)))

    suite.add("13_long_run", "high_range_100k", format_case([65 + (idx % 9) for idx in range(100000)]))
    suite.add("13_long_run", "all_72_100k", format_case([72] * 100000))

    extreme_lines = ["00073" if idx % 2 == 0 else "  73  " for idx in range(100000)]
    suite.add("14_extreme", "combined_100k_crlf", "\r\n".join(extreme_lines) + "\r\n0\r\n", raw=True)

    suite.add("15_envelope", "no_trailing_nl_zero", "2\n3\n73\n0", raw=True)
    suite.add("15_envelope", "no_trailing_nl_eof", "2\n3\n73", raw=True)
    suite.add("15_envelope", "leading_zeros", "00002\n00003\n00073\n00000\n")
    suite.add("15_envelope", "tabs_and_blanks", "\t2\t\n \t \n\t73\n\t0\t\n")
    suite.add("15_envelope", "huge_leading_zero_73", ("0" * 10000) + "73\n0\n")
    suite.add("15_envelope", "huge_leading_zero_stop", "5\n" + ("0" * 50000) + "\n6\n")

    suite.skip(
        "16_recursion",
        "SALTOS counts graceful permutations by length k with no recursive structure, graph, or tree input; the program performs an iterative table lookup with zero recursion.",
    )
    suite.add("17_memory", "multi_flush_70k", format_case([70, 71, 72, 73] * 17500))
    suite.skip(
        "18_precision",
        "SALTOS requires exact integer counts of graceful permutations with no floating-point input, rounding, tolerance, or division anywhere in the statement.",
    )
    suite.skip(
        "19_collision",
        "SALTOS maps each integer length k in 2..73 directly by dense array index without hash tables, maps, sets, or key-based containers.",
    )
    suite.skip(
        "20_heuristic_trap",
        "SALTOS asks for the exact count of graceful permutations of length k, not an optimization objective, greedy selection, or approximate score.",
    )

    report = suite.write()
    print(f"wrote {report['case_count']} cases across {len({c['class'] for c in report['cases']})} present classes")


if __name__ == "__main__":
    main()
