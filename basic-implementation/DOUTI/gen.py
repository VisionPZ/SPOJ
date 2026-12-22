#!/usr/bin/env python3
from bisect import bisect_right
import datetime
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

WEEKDAYS = (
    "Monday", "Tuesday", "Wednesday", "Thursday",
    "Friday", "Saturday", "Sunday",
)
MONTHS = (
    "", "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
)
MONTH_INDEX = {name: idx for idx, name in enumerate(MONTHS) if name}
STANDARD_MONTH_DAYS = (0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
MIN_YEAR = 1580
MAX_YEAR = 2105
ANCHOR_GREGORIAN = datetime.date(1582, 10, 15).toordinal()


def julian_leap(year):
    return year % 4 == 0


def julian_month_days(year, month):
    if month == 2 and julian_leap(year):
        return 29
    return STANDARD_MONTH_DAYS[month]


def julian_year_days(year):
    return 366 if julian_leap(year) else 365


def build_julian_table():
    starts = {}
    years = list(range(MIN_YEAR, MAX_YEAR + 1))
    days_before_anchor = 0
    for month in range(1, 10):
        days_before_anchor += julian_month_days(1582, month)
    days_before_anchor += 4
    start_1582 = ANCHOR_GREGORIAN - days_before_anchor
    starts[1582] = start_1582
    cursor = start_1582
    for year in range(1583, MAX_YEAR + 1):
        cursor += julian_year_days(year - 1)
        starts[year] = cursor
    cursor = start_1582
    for year in range(1581, MIN_YEAR - 1, -1):
        cursor -= julian_year_days(year)
        starts[year] = cursor
    year_list = [year for year in years]
    ordinal_list = [starts[year] for year in years]
    return starts, year_list, ordinal_list


JULIAN_YEAR_START, JULIAN_YEARS, JULIAN_ORDINALS = build_julian_table()


def julian_to_ordinal(year, month, day):
    if not (1 <= month <= 12):
        return None
    if not (1 <= day <= julian_month_days(year, month)):
        return None
    offset = 0
    for prior_month in range(1, month):
        offset += julian_month_days(year, prior_month)
    return JULIAN_YEAR_START[year] + offset + (day - 1)


def ordinal_to_julian(ordinal):
    idx = bisect_right(JULIAN_ORDINALS, ordinal) - 1
    year = JULIAN_YEARS[idx]
    remainder = ordinal - JULIAN_ORDINALS[idx]
    for month in range(1, 13):
        month_len = julian_month_days(year, month)
        if remainder < month_len:
            return year, month, remainder + 1
        remainder -= month_len
    raise AssertionError(f"ordinal out of Julian table: {ordinal}")


def gregorian_to_ordinal(year, month, day):
    try:
        return datetime.date(year, month, day).toordinal()
    except ValueError:
        return None


def ordinal_to_gregorian(ordinal):
    dt = datetime.date.fromordinal(ordinal)
    return dt.year, dt.month, dt.day


def weekday_of_ordinal(ordinal):
    return WEEKDAYS[datetime.date.fromordinal(ordinal).weekday()]


assert julian_to_ordinal(1582, 10, 4) == gregorian_to_ordinal(1582, 10, 14)
assert julian_to_ordinal(1582, 10, 5) == gregorian_to_ordinal(1582, 10, 15)
assert julian_to_ordinal(1752, 9, 2) == gregorian_to_ordinal(1752, 9, 13)
assert julian_to_ordinal(1752, 9, 3) == gregorian_to_ordinal(1752, 9, 14)
assert ordinal_to_julian(gregorian_to_ordinal(1992, 8, 29)) == (1992, 8, 16)
assert ordinal_to_julian(gregorian_to_ordinal(1900, 1, 1)) == (1899, 12, 20)
assert ordinal_to_gregorian(julian_to_ordinal(1991, 12, 19)) == (1992, 1, 1)


def format_gregorian(year, month, day):
    ordinal = gregorian_to_ordinal(year, month, day)
    return f"{weekday_of_ordinal(ordinal)} {day} {MONTHS[month]} {year}"


def format_julian(year, month, day, starred=False):
    ordinal = julian_to_ordinal(year, month, day)
    mark = "*" if starred else ""
    return f"{weekday_of_ordinal(ordinal)} {day}{mark} {MONTHS[month]} {year}"


def oracle(text):
    out_lines = []
    for raw_line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        stripped = raw_line.strip()
        if not stripped:
            continue
        if stripped == "#":
            break
        parts = stripped.split()
        assert len(parts) == 4, f"unexpected line: {raw_line!r}"
        weekday_name, day_text, month_name, year_text = parts
        day = int(day_text)
        month = MONTH_INDEX[month_name]
        year = int(year_text)
        g_ord = gregorian_to_ordinal(year, month, day)
        j_ord = julian_to_ordinal(year, month, day)
        is_g = g_ord is not None and weekday_of_ordinal(g_ord) == weekday_name
        is_j = j_ord is not None and weekday_of_ordinal(j_ord) == weekday_name
        assert is_g != is_j, f"ambiguous or invalid date: {raw_line!r}"
        if is_g:
            oy, om, od = ordinal_to_julian(g_ord)
            out_lines.append(f"{weekday_name} {od}* {MONTHS[om]} {oy}")
        else:
            oy, om, od = ordinal_to_gregorian(j_ord)
            out_lines.append(f"{weekday_name} {od} {MONTHS[om]} {oy}")
    return ("\n".join(out_lines) + "\n") if out_lines else ""


def wrap_case(lines, sep="\n", terminator="#\n"):
    if not lines:
        return terminator
    return sep.join(lines) + sep + terminator


def all_dates_in_range(start_year, end_year, include_gregorian=True, include_julian=True):
    lines = []
    for year in range(start_year, end_year + 1):
        for month in range(1, 13):
            max_day = julian_month_days(year, month)
            for day in range(1, max_day + 1):
                if include_gregorian:
                    g_ord = gregorian_to_ordinal(year, month, day)
                    if g_ord is not None:
                        lines.append(f"{weekday_of_ordinal(g_ord)} {day} {MONTHS[month]} {year}")
                if include_julian:
                    j_ord = julian_to_ordinal(year, month, day)
                    lines.append(f"{weekday_of_ordinal(j_ord)} {day} {MONTHS[month]} {year}")
    return lines


def all_gregorian_in_range(start_year, end_year):
    start_ord = datetime.date(start_year, 1, 1).toordinal()
    end_ord = datetime.date(end_year, 12, 31).toordinal()
    lines = []
    for ordinal in range(start_ord, end_ord + 1):
        dt = datetime.date.fromordinal(ordinal)
        lines.append(f"{WEEKDAYS[dt.weekday()]} {dt.day} {MONTHS[dt.month]} {dt.year}")
    return lines


def make_random_block(rng, count):
    lines = []
    for _ in range(count):
        year = rng.randint(1600, 2099)
        month = rng.randint(1, 12)
        if rng.randrange(2) == 0:
            day = rng.randint(1, julian_month_days(year, month))
            lines.append(format_julian(year, month, day))
        else:
            if month == 2:
                is_g_leap = (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0)
                max_day = 29 if is_g_leap else 28
            else:
                max_day = STANDARD_MONTH_DAYS[month]
            day = rng.randint(1, max_day)
            lines.append(format_gregorian(year, month, day))
    return wrap_case(lines)


def make_exhaustive_cases():
    cases = []
    for century in (1600, 1700, 1800, 1900, 2000):
        cases.append((f"century_{century}", wrap_case(all_dates_in_range(century, century))))
    cases.append(("year_1752", wrap_case(all_dates_in_range(1752, 1752))))
    cases.append(("year_2099", wrap_case(all_dates_in_range(2099, 2099))))
    start_window = []
    for day in range(1, 21):
        start_window.append(format_gregorian(1600, 1, day))
        start_window.append(format_julian(1600, 1, day))
    cases.append(("start_1600_jan", wrap_case(start_window)))
    end_window = []
    for day in range(15, 32):
        end_window.append(format_gregorian(2099, 12, day))
        end_window.append(format_julian(2099, 12, day))
    cases.append(("end_2099_dec", wrap_case(end_window)))
    leap_window = []
    for year in range(1600, 2100, 4):
        leap_window.append(format_julian(year, 2, 28))
        leap_window.append(format_julian(year, 2, 29))
        leap_window.append(format_julian(year, 3, 1))
        if gregorian_to_ordinal(year, 2, 29) is not None:
            leap_window.append(format_gregorian(year, 2, 28))
            leap_window.append(format_gregorian(year, 2, 29))
            leap_window.append(format_gregorian(year, 3, 1))
    cases.append(("all_leap_windows", wrap_case(leap_window)))
    return cases


def build_max_input_lines():
    return all_dates_in_range(1600, 2099, include_gregorian=True, include_julian=True)


def build_max_output_lines():
    return list(reversed(all_dates_in_range(1600, 2099, include_gregorian=True, include_julian=True)))


def build_long_run_lines():
    block = []
    for year in (1600, 1699, 1700, 1752, 1799, 1800, 1899, 1900, 1999, 2000, 2099):
        for month, day in ((1, 1), (1, 13), (2, 28), (3, 1), (9, 2), (9, 14), (12, 19), (12, 31)):
            block.append(format_gregorian(year, month, day))
            block.append(format_julian(year, month, day))
        block.append(format_julian(year, 2, 29) if julian_leap(year) else format_julian(year, 2, 27))
    target = 120000
    lines = []
    while len(lines) < target:
        lines.extend(block)
    return lines[:target]


def build_extreme_lines():
    edge_lines = [
        format_gregorian(1600, 1, 1),
        format_gregorian(1600, 1, 10),
        format_julian(1600, 1, 1),
        format_gregorian(1600, 2, 29),
        format_julian(1600, 2, 29),
        format_julian(1700, 2, 29),
        format_julian(1800, 2, 29),
        format_julian(1900, 2, 29),
        format_gregorian(2000, 2, 29),
        format_julian(2000, 2, 29),
        format_julian(2099, 12, 31),
        format_gregorian(2099, 12, 31),
        format_gregorian(1999, 9, 29),
        format_julian(1999, 9, 29),
    ]
    target = 120000
    lines = []
    while len(lines) < target:
        lines.extend(edge_lines)
    return lines[:target]


def main():
    max_in_text = wrap_case(build_max_input_lines())
    max_out_lines = build_max_output_lines()
    max_out_text = wrap_case(max_out_lines)
    max_out_expected = oracle(max_out_text)

    suite = Suite(
        "DOUTI",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=len(max_in_text.encode("utf-8")),
        max_output_bytes=len(max_out_expected.encode("utf-8")),
    )

    sample_text = (
        "Saturday 29 August 1992\n"
        "Saturday 16 August 1992\n"
        "Wednesday 19 December 1991\n"
        "Monday 1 January 1900\n"
        "#\n"
    )
    suite.sample(sample_text)

    suite.add("02_tiny", "empty", "#\n", raw=True, expected="")
    suite.add("02_tiny", "one_greg", wrap_case([format_gregorian(1992, 8, 29)]))
    suite.add("02_tiny", "one_jul", wrap_case([format_julian(1992, 8, 16)]))
    suite.add("02_tiny", "one_before_1600", wrap_case([format_gregorian(1600, 1, 1)]))
    suite.add("02_tiny", "one_after_2099", wrap_case([format_julian(2099, 12, 31)]))

    boundary_lines = [
        format_gregorian(1600, 1, 1),
        format_julian(1600, 1, 1),
        format_gregorian(1600, 1, 10),
        format_gregorian(1600, 1, 11),
        format_gregorian(1600, 2, 29),
        format_julian(1600, 2, 29),
        format_gregorian(1700, 2, 28),
        format_julian(1700, 2, 28),
        format_julian(1700, 2, 29),
        format_gregorian(1700, 3, 1),
        format_julian(1700, 3, 1),
        format_gregorian(1700, 3, 10),
        format_gregorian(1700, 3, 11),
        format_gregorian(1700, 3, 12),
        format_julian(1752, 9, 2),
        format_gregorian(1752, 9, 14),
        format_julian(1800, 2, 29),
        format_gregorian(1800, 3, 1),
        format_gregorian(1800, 3, 12),
        format_gregorian(1800, 3, 13),
        format_julian(1900, 2, 29),
        format_gregorian(1900, 3, 1),
        format_gregorian(1900, 3, 13),
        format_gregorian(1900, 3, 14),
        format_gregorian(2000, 2, 29),
        format_julian(2000, 2, 29),
        format_gregorian(2099, 12, 31),
        format_julian(2099, 12, 31),
        format_julian(2099, 12, 18),
        format_julian(2099, 12, 19),
    ]
    suite.add("03_boundary", "all_limits", wrap_case(boundary_lines))

    month_sweep = []
    for month in range(1, 13):
        last_g = 29 if month == 2 else STANDARD_MONTH_DAYS[month]
        month_sweep.append(format_gregorian(1996, month, 1))
        month_sweep.append(format_gregorian(1996, month, 15))
        month_sweep.append(format_gregorian(1996, month, last_g))
        month_sweep.append(format_julian(1996, month, 1))
        month_sweep.append(format_julian(1996, month, 15))
        month_sweep.append(format_julian(1996, month, julian_month_days(1996, month)))
    suite.add("04_structured", "all_months_and_days", wrap_case(month_sweep))

    alternating = []
    for year in range(1900, 2001):
        alternating.append(format_gregorian(year, 1, 1))
        alternating.append(format_julian(year, 1, 1))
        alternating.append(format_gregorian(year, 12, 31))
        alternating.append(format_julian(year, 12, 31))
    suite.add("04_structured", "alternating_century", wrap_case(alternating))

    all_equal = [format_gregorian(1999, 9, 29)] * 500
    suite.add("04_structured", "all_equal", wrap_case(all_equal))

    reverse_sorted = list(reversed(all_dates_in_range(1900, 1905)))
    suite.add("04_structured", "reverse_sorted", wrap_case(reverse_sorted))

    adv_lines = []
    for year in (1600, 1700, 1800, 1900, 2000):
        for month, max_day in ((2, 29), (3, 20)):
            start_day = 15 if month == 2 else 1
            for day in range(start_day, max_day + 1):
                g_ord = gregorian_to_ordinal(year, month, day)
                if g_ord is not None:
                    adv_lines.append(format_gregorian(year, month, day))
                if day <= julian_month_days(year, month):
                    adv_lines.append(format_julian(year, month, day))
    suite.add("05_adversarial", "century_feb_mar_shifts", wrap_case(adv_lines))

    adv_cross = []
    for year in (1600, 1700, 1800, 1900, 2000, 2099):
        for day in range(1, 16):
            adv_cross.append(format_gregorian(year, 1, day))
            adv_cross.append(format_julian(year, 1, day))
        for day in range(17, 32):
            adv_cross.append(format_gregorian(year, 12, day))
            adv_cross.append(format_julian(year, 12, day))
    suite.add("05_adversarial", "year_wrap_and_out_of_range", wrap_case(adv_cross))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)
    suite.exhaustive_cases(make_exhaustive_cases)

    suite.add("08_max_input", "all_dates_1600_2099", max_in_text, raw=True, expected=oracle(max_in_text))
    suite.add("09_max_output", "all_dates_reversed", max_out_text, raw=True, expected=max_out_expected)

    fmt_lines = [
        "  Saturday   29\tAugust   1992  ",
        "",
        "\tSaturday\t16\tAugust\t1992\t",
        "   ",
        "Wednesday  19  December  1991",
        "Monday 01 January 1900",
        "   Friday   09   February   1700   ",
    ]
    fmt_text = "\r\n".join(fmt_lines) + "\r\n#\r\n"
    suite.add("10_format", "crlf_tabs_spaces", fmt_text, raw=True, expected=oracle(fmt_text))

    state_block = [
        format_gregorian(1992, 8, 29),
        format_julian(1992, 8, 29),
        format_julian(1900, 2, 29),
        format_gregorian(1900, 1, 1),
        format_gregorian(1600, 1, 1),
        format_julian(2099, 12, 31),
    ]
    suite.add("11_state", "repeated_mixed_blocks", wrap_case(state_block * 50))

    numeric_lines = [
        format_gregorian(1600, 1, 1),
        format_julian(1600, 1, 1),
        format_gregorian(1600, 2, 29),
        format_julian(1600, 2, 29),
        format_julian(1700, 2, 29),
        format_julian(1800, 2, 29),
        format_julian(1900, 2, 29),
        format_gregorian(2000, 2, 29),
        format_julian(2000, 2, 29),
        format_gregorian(1999, 12, 31),
        format_gregorian(2000, 1, 1),
        format_julian(1999, 12, 31),
        format_julian(2000, 1, 1),
        format_gregorian(2099, 12, 31),
        format_julian(2099, 12, 31),
    ]
    suite.add("12_numeric", "century_and_leap_edges", wrap_case(numeric_lines))

    long_run_text = wrap_case(build_long_run_lines())
    suite.add("13_long_run", "repeated_boundaries_120k", long_run_text, raw=True, expected=oracle(long_run_text))

    extreme_text = wrap_case(build_extreme_lines())
    suite.add("14_extreme", "combined_edges_120k", extreme_text, raw=True, expected=oracle(extreme_text))

    no_nl_text = f"{format_gregorian(1992, 8, 29)}\n{format_julian(1991, 12, 19)}\n#"
    suite.add("15_envelope", "no_trailing_nl", no_nl_text, raw=True, expected=oracle(no_nl_text))

    trailing_after_hash = (
        f"{format_gregorian(1992, 8, 29)}\n"
        f"{format_julian(1900, 2, 29)}\n"
        "#\n"
        f"{format_gregorian(2000, 1, 1)}\n"
        "not a valid line\n"
    )
    suite.add("15_envelope", "trailing_after_hash", trailing_after_hash, raw=True, expected=oracle(trailing_after_hash))

    leading_zero_text = (
        "  Monday\t01\tJanuary\t1900  \n"
        "Tuesday 05 March 1700\r\n"
        "   #\t\r\n"
    )
    suite.add("15_envelope", "leading_zeros_and_hash_ws", leading_zero_text, raw=True, expected=oracle(leading_zero_text))

    mem_lines = all_gregorian_in_range(1900, 2099)
    mem_text = wrap_case(mem_lines)
    suite.add("17_memory", "two_hundred_years_greg", mem_text, raw=True, expected=oracle(mem_text))

    suite.skip(
        "16_recursion",
        "date conversion runs line by line with fixed arithmetic and no recursion in the statement",
    )
    suite.skip(
        "18_precision",
        "calendar dates and weekday indices are exact integers with no floating point in the statement",
    )
    suite.skip(
        "19_collision",
        "each date converts by closed-form calendar math with no hash table needed by the statement",
    )
    suite.skip(
        "20_heuristic_trap",
        "every input line has one unique calendar conversion with no greedy choice in the statement",
    )

    suite.write()


if __name__ == "__main__":
    main()
