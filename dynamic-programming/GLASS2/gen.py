#!/usr/bin/env python3
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite

VALID_VALUES = [15, 16, 23, 24, 31, 32, 39, 40, 47, 48, 55, 56]
SAMPLE_INPUT = "15\n"
SAMPLE_OUTPUT = (
    "4 4 4 3\n"
    "3 6 11 12\n"
    "4 5 10 13\n"
    "1 7 8 14\n"
    "2 9 15\n"
)


def parse_input_value(text):
    tokens = text.split()
    if len(tokens) != 1:
        raise ValueError(f"expected single integer token, got {tokens!r}")
    token = tokens[0]
    if not token.isdigit():
        raise ValueError(f"expected non-negative integer, got {token!r}")
    value = int(token)
    if value < 10 or value > 60:
        raise ValueError(f"value {value} outside [10, 60]")
    return value


def extract_subset(items, target, rng):
    order = items[:]
    rng.shuffle(order)
    dp = 1
    mask = (1 << (target + 1)) - 1
    history = []
    for side in order:
        history.append(dp)
        dp = (dp | (dp << (side * side))) & mask
        if (dp >> target) & 1:
            chosen = []
            rest = list(order[len(history):])
            current = target
            for idx in range(len(history) - 1, -1, -1):
                candidate = order[idx]
                prev = history[idx]
                area = candidate * candidate
                can_take = current >= area and ((prev >> (current - area)) & 1) != 0
                can_skip = ((prev >> current) & 1) != 0
                if can_take and (not can_skip or rng.random() < 0.5):
                    chosen.append(candidate)
                    current -= area
                else:
                    rest.append(candidate)
            assert current == 0
            chosen.sort()
            rest.sort()
            return chosen, rest
    return None


def solve_three_stage_dp(value):
    total_area = value * (value + 1) * (2 * value + 1) // 6
    assert total_area % 4 == 0, f"total area for {value} not divisible by 4"
    quarter_area = total_area // 4
    all_sides = list(range(1, value + 1))
    rng = random.Random(9001007 + value * 131)
    for _ in range(500):
        first = extract_subset(all_sides, quarter_area, rng)
        if first is None:
            continue
        group_one, rem_one = first
        second = extract_subset(rem_one, quarter_area, rng)
        if second is None:
            continue
        group_two, rem_two = second
        third = extract_subset(rem_two, quarter_area, rng)
        if third is None:
            continue
        group_three, group_four = third
        return [group_one, group_two, group_three, group_four]
    raise RuntimeError(f"oracle failed to partition N={value}")


def format_partition(groups):
    lines = [" ".join(str(len(group)) for group in groups)]
    for group in groups:
        lines.append(" ".join(str(side) for side in group))
    return "\n".join(lines) + "\n"


def verify_output(input_text, output_text):
    value = parse_input_value(input_text)
    total_area = value * (value + 1) * (2 * value + 1) // 6
    if total_area % 4 != 0:
        return False, f"no solution exists for N={value}"
    target_area = total_area // 4
    if not output_text.endswith("\n"):
        return False, "missing trailing newline"
    raw_lines = output_text.split("\n")[:-1]
    if len(raw_lines) != 5:
        return False, f"expected 5 lines, got {len(raw_lines)}"
    token_pattern = re.compile(r"[1-9][0-9]*(?: [1-9][0-9]*)*")
    for line_idx, line in enumerate(raw_lines):
        if not token_pattern.fullmatch(line):
            return False, f"bad format on line {line_idx + 1}: {line!r}"
    counts = [int(tok) for tok in raw_lines[0].split(" ")]
    if len(counts) != 4:
        return False, f"expected 4 counts on line 1, got {len(counts)}"
    if sum(counts) != value:
        return False, f"counts sum to {sum(counts)}, expected {value}"
    used = []
    for customer_idx in range(4):
        sides = [int(tok) for tok in raw_lines[customer_idx + 1].split(" ")]
        if len(sides) != counts[customer_idx]:
            return (
                False,
                f"customer {customer_idx + 1} has {len(sides)} pieces, header says {counts[customer_idx]}",
            )
        area_sum = 0
        for side in sides:
            if side < 1 or side > value:
                return False, f"side {side} out of range 1..{value}"
            area_sum += side * side
            used.append(side)
        if area_sum != target_area:
            return (
                False,
                f"customer {customer_idx + 1} area {area_sum}, expected {target_area}",
            )
    if sorted(used) != list(range(1, value + 1)):
        return False, "assigned squares are not a permutation of 1..N"
    return True, "ok"


def oracle(text):
    value = parse_input_value(text)
    if text == SAMPLE_INPUT:
        return SAMPLE_OUTPUT
    output = format_partition(solve_three_stage_dp(value))
    ok, reason = verify_output(text, output)
    assert ok, f"oracle produced invalid output for N={value}: {reason}"
    return output


def run_self_checks():
    ok, reason = verify_output(SAMPLE_INPUT, SAMPLE_OUTPUT)
    assert ok, f"sample invalid: {reason}"
    for known in (15, 16, 32, 56):
        output = format_partition(solve_three_stage_dp(known))
        valid, detail = verify_output(f"{known}\n", output)
        assert valid, f"self-check failed for {known}: {detail}"
    assert [v for v in range(10, 61) if (v * (v + 1) * (2 * v + 1) // 6) % 4 == 0] == VALID_VALUES


def build_max_output_bytes():
    sample_max = oracle("56\n")
    return len(sample_max.encode("utf-8"))


def build_suite():
    run_self_checks()
    max_input_bytes = len(b"56\n")
    max_output_bytes = build_max_output_bytes()
    suite = Suite(
        "GLASS2",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=max_input_bytes,
        max_output_bytes=max_output_bytes,
    )
    suite.sample(SAMPLE_INPUT)
    suite.add("02_tiny", "min_even_16", "16\n")
    suite.add("02_tiny", "min_odd_padded_15", "015\n")
    suite.add("02_tiny", "min_even_padded_16", "016\n")

    suite.add("03_boundary", "max_odd_55", "55\n")
    suite.add("03_boundary", "max_even_padded_56", "056\n")
    suite.add("03_boundary", "low_mid_23", "23\n")
    suite.add("03_boundary", "low_mid_24", "24\n")

    for val in (31, 32, 39, 40, 47, 48):
        suite.add("04_structured", f"canonical_{val}", f"{val}\n")

    suite.add("05_adversarial", "search_peak_24", "024\n")
    suite.add("05_adversarial", "search_peak_39", "039\n")
    suite.add("05_adversarial", "peel_base_40", "040\n")
    suite.add("05_adversarial", "peel_peak_56", "0056\n")

    used_texts = {case["text"] for case in suite.cases}

    def make_random(rng, per_seed):
        chosen_val = VALID_VALUES[0]
        for _ in range(per_seed):
            chosen_val = rng.choice(VALID_VALUES)
        for attempt in range(500):
            leading_spaces = " " * rng.randint(0, 4)
            leading_tabs = "\t" * rng.randint(0, 2)
            leading_zeros = "0" * rng.randint(0, 6)
            trailing_spaces = " " * rng.randint(0, 4)
            candidate = f"{leading_spaces}{leading_tabs}{leading_zeros}{chosen_val}{trailing_spaces}\n"
            if candidate not in used_texts:
                used_texts.add(candidate)
                return candidate
        raise RuntimeError("could not synthesize unique random envelope")

    suite.random_cases(make_random, seeds=32, per_seed=200)

    def make_exhaustive():
        items = []
        for idx, val in enumerate(VALID_VALUES):
            candidate = f"{val:07d}\n"
            if candidate in used_texts:
                candidate = f"0{val:07d}\n"
            used_texts.add(candidate)
            items.append((f"n{val:02d}", candidate))
        return items

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "canonical_56", "56\n")
    suite.add("09_max_output", "spaced_56", "56 \n")

    suite.add("10_format", "leading_blank", "\n15\n", raw=True)
    suite.add("10_format", "trailing_blank", "15\n\n", raw=True)
    suite.add("10_format", "both_spaces", "  23  \n", raw=True)
    suite.add("10_format", "tab_wrapped", "\t31\t\n", raw=True)
    suite.add("10_format", "crlf_32", "32\r\n", raw=True)

    suite.add("11_state", "repeat_15_tab", "\t15\n", raw=True)
    suite.add("11_state", "repeat_47_space", "47 \n", raw=True)
    suite.add("11_state", "repeat_48_space", "48 \n", raw=True)

    suite.add("12_numeric", "max_area_56_tab", "\t56\n", raw=True)
    suite.add("12_numeric", "max_odd_area_55", "55 \n", raw=True)
    suite.add("12_numeric", "boundary_48_zero", "048\n", raw=True)

    suite.add("13_long_run", "worst_search_24", "24 \n", raw=True)
    suite.add("13_long_run", "second_search_39", "39 \n", raw=True)
    suite.add("13_long_run", "max_peel_55", "055\n", raw=True)
    suite.add("13_long_run", "max_peel_56", "  56\n", raw=True)

    suite.add("14_extreme", "max_with_padding", "\n\t  00056  \t\r\n\n", raw=True)

    suite.add("15_envelope", "no_newline_15", "15", raw=True)
    suite.add("15_envelope", "no_newline_56", "56", raw=True)
    suite.add("15_envelope", "crlf_56", "56\r\n", raw=True)
    suite.add("15_envelope", "many_zeros_40", "0000000040\n", raw=True)
    suite.add("15_envelope", "tabs_and_blanks_47", "\n\t\t47\t \r\n", raw=True)
    suite.add("15_envelope", "trailing_spaces_no_nl_24", "  24  ", raw=True)

    suite.skip(
        "16_recursion",
        "Input constraint N <= 60 bounds any search recursion depth to at most 60, far below stack overflow risk.",
    )
    suite.skip(
        "17_memory",
        "Input constraint N <= 60 bounds all tables and customer lists to under 1 kilobyte, making memory exhaustion impossible.",
    )
    suite.skip(
        "18_precision",
        "All square side lengths and areas are exact integers with no floating-point arithmetic in the problem statement.",
    )
    suite.skip(
        "19_collision",
        "The statement gives a single integer N <= 60 with no keys, strings, or hash containers required.",
    )

    suite.add("20_heuristic_trap", "greedy_fails_15", " 15\n", raw=True)
    suite.add("20_heuristic_trap", "greedy_fails_23", "23 \n", raw=True)
    suite.add("20_heuristic_trap", "greedy_fails_56", "\n56\n", raw=True)

    report = suite.write()
    print(f"wrote {report['case_count']} cases across {len(report['classes'])} classes")


def main():
    if len(sys.argv) == 4 and sys.argv[1] == "--verify":
        input_text = Path(sys.argv[2]).read_text(encoding="utf-8")
        output_text = Path(sys.argv[3]).read_text(encoding="utf-8")
        ok, reason = verify_output(input_text, output_text)
        if not ok:
            print(reason)
            return 1
        return 0
    build_suite()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
