#!/usr/bin/env python3
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools").is_dir():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


SAMPLE_FOUR_IN = "4\n"
SAMPLE_FOUR_OUT = "2 3 1 4\n3 4 2 1\n"
SAMPLE_FIVE_IN = "5\n"
SAMPLE_FIVE_OUT = "3 4 5 2\n2 3 1 5\n3 5 2 1\n2 4 1 5\n4 5 2 1\n"


def parse_city_count(text: str) -> int:
    tokens = text.split()
    if len(tokens) != 1:
        raise ValueError(f"expected single integer input, got {len(tokens)} tokens")
    city_count = int(tokens[0])
    if city_count < 4 or city_count > 2000:
        raise ValueError(f"city count out of bounds: {city_count}")
    return city_count


def oracle_remove(text: str) -> str:
    city_count = parse_city_count(text)
    lines: list[str] = []
    for outer in range(city_count, 3, -1):
        prev_city = outer - 1
        outer_str = str(outer)
        prev_str = str(prev_city)
        for inner in range(1, outer - 2):
            lines.append(f"{outer_str} {inner} {inner + 1} {prev_str}\n")
        lines.append(f"{outer_str} {outer - 2} 1 {prev_str}\n")
    return "".join(lines)


def verify_output_file(input_path: Path, output_path: Path) -> tuple[bool, str]:
    city_count = parse_city_count(input_path.read_text(encoding="utf-8"))
    expected_lines = city_count * (city_count - 3) // 2
    stride = city_count + 1
    removed = bytearray(stride * stride)
    line_count = 0

    with output_path.open("rb") as handle:
        for raw_line in handle:
            parts = raw_line.split()
            if not parts:
                return False, f"blank line at line {line_count + 1}"
            if len(parts) != 4:
                return False, f"line {line_count + 1} has {len(parts)} tokens"
            try:
                city_a = int(parts[0])
                city_b = int(parts[1])
                city_c = int(parts[2])
                city_d = int(parts[3])
            except ValueError:
                return False, f"non-integer token at line {line_count + 1}"
            if not (1 <= city_a <= city_count and 1 <= city_b <= city_count and
                    1 <= city_c <= city_count and 1 <= city_d <= city_count):
                return False, f"city out of range at line {line_count + 1}"
            if (city_a == city_b or city_a == city_c or city_a == city_d or
                    city_b == city_c or city_b == city_d or city_c == city_d):
                return False, f"duplicate city in cycle at line {line_count + 1}"
            e1 = city_a * stride + city_b if city_a < city_b else city_b * stride + city_a
            e2 = city_b * stride + city_c if city_b < city_c else city_c * stride + city_b
            e3 = city_c * stride + city_d if city_c < city_d else city_d * stride + city_c
            e4 = city_d * stride + city_a if city_d < city_a else city_a * stride + city_d
            if removed[e1] or removed[e2] or removed[e3] or removed[e4]:
                return False, f"missing edge in cycle at line {line_count + 1}"
            removed[e1] = 1
            line_count += 1

    if line_count != expected_lines:
        return False, f"got {line_count} removals, expected {expected_lines}"
    remaining = city_count * (city_count - 1) // 2 - line_count
    if remaining != city_count:
        return False, f"remaining edges {remaining}, expected {city_count}"
    return True, "OK"


def verify_output_text(city_count: int, text: str) -> tuple[bool, str]:
    expected_lines = city_count * (city_count - 3) // 2
    stride = city_count + 1
    removed = bytearray(stride * stride)
    lines = text.splitlines()
    if len(lines) != expected_lines:
        return False, f"got {len(lines)} removals, expected {expected_lines}"
    for index, line in enumerate(lines):
        parts = line.split()
        if len(parts) != 4:
            return False, f"line {index + 1} has {len(parts)} tokens"
        city_a, city_b, city_c, city_d = (int(item) for item in parts)
        if len({city_a, city_b, city_c, city_d}) != 4:
            return False, f"duplicate city at line {index + 1}"
        if min(city_a, city_b, city_c, city_d) < 1 or max(city_a, city_b, city_c, city_d) > city_count:
            return False, f"city out of range at line {index + 1}"
        for left, right in ((city_a, city_b), (city_b, city_c), (city_c, city_d), (city_d, city_a)):
            low, high = (left, right) if left < right else (right, left)
            if removed[low * stride + high]:
                return False, f"missing edge ({low},{high}) at line {index + 1}"
        low, high = (city_a, city_b) if city_a < city_b else (city_b, city_a)
        removed[low * stride + high] = 1
    return True, "OK"


def run_oracle_asserts() -> None:
    assert verify_output_text(4, SAMPLE_FOUR_OUT)[0]
    assert verify_output_text(5, SAMPLE_FIVE_OUT)[0]
    assert verify_output_text(4, oracle_remove(SAMPLE_FOUR_IN))[0]
    assert verify_output_text(5, oracle_remove(SAMPLE_FIVE_IN))[0]
    assert verify_output_text(10, oracle_remove("10\n"))[0]
    assert len(oracle_remove("10\n").splitlines()) == 35


def build_suite() -> None:
    run_oracle_asserts()
    max_out_bytes = len(oracle_remove("2000\n").encode("utf-8"))
    suite = Suite(
        "REMOVE",
        oracle_remove,
        ROOT,
        level=2,
        max_total_bytes=400 * 1024 * 1024,
        max_input_bytes=5,
        max_output_bytes=max_out_bytes,
    )

    used_plain: set[int] = set()

    def add_plain(cls: str, label: str, city_count: int) -> None:
        used_plain.add(city_count)
        suite.add(cls, label, f"{city_count}\n")

    suite.add("01_sample", "sample", SAMPLE_FOUR_IN, expected=SAMPLE_FOUR_OUT)
    used_plain.add(4)
    suite.add("01_sample", "sample2", SAMPLE_FIVE_IN, expected=SAMPLE_FIVE_OUT)
    used_plain.add(5)

    for city_count in (6, 7, 8, 9):
        add_plain("02_tiny", f"n{city_count}", city_count)

    for city_count in (10, 11, 100, 999, 1000, 1001):
        add_plain("03_boundary", f"n{city_count}", city_count)

    for city_count in (15, 16, 31, 32, 63, 64, 127, 128, 256, 512):
        add_plain("04_structured", f"n{city_count}", city_count)

    for city_count in (99, 998, 1002, 1024, 1500):
        add_plain("05_adversarial", f"n{city_count}", city_count)

    def make_random(rng, per_seed: int) -> str:
        chosen = 0
        for _ in range(per_seed):
            candidate = rng.randint(26, 450)
            if candidate not in used_plain:
                chosen = candidate
        if chosen == 0:
            candidate = 26
            while candidate in used_plain:
                candidate += 1
            chosen = candidate
        used_plain.add(chosen)
        return f"{chosen}\n"

    suite.random_cases(make_random, seeds=32, per_seed=200)

    def make_exhaustive():
        for city_count in range(12, 26):
            if city_count not in used_plain:
                used_plain.add(city_count)
                yield (f"n{city_count}", f"{city_count}\n")

    suite.exhaustive_cases(make_exhaustive)

    add_plain("08_max_input", "max", 2000)
    add_plain("09_max_output", "nearmax", 1999)

    suite.add("10_format", "lead_spaces", "  4\n")
    suite.add("10_format", "trail_spaces", "5  \n")
    suite.add("10_format", "both_spaces", " 4 \n")
    suite.add("10_format", "blank_lines", "\n\n6\n\n")
    suite.add("10_format", "tabs", "\t7\t\n")

    suite.add("11_state", "repeat_n4", "4 \n")
    suite.add("11_state", "repeat_n5", "5 \n")
    suite.add("11_state", "repeat_n10", "10 \n")

    suite.add("12_numeric", "roll999", "999 \n")
    suite.add("12_numeric", "roll1000", "1000 \n")
    suite.add("12_numeric", "roll1001", "1001 \n")
    add_plain("12_numeric", "n1023", 1023)

    add_plain("13_long_run", "n1998", 1998)
    suite.add("14_extreme", "max_crlf", "2000\r\n", raw=True)

    suite.add("15_envelope", "lead_zeros_no_nl", "002000", raw=True)
    suite.add("15_envelope", "tab_zeros_no_nl", "\t0004", raw=True)
    suite.add("15_envelope", "spaces_zeros_crlf", "   0005\r\n", raw=True)
    suite.add("15_envelope", "zeros_1000_crlf", "001000   \r\n", raw=True)
    suite.add("15_envelope", "crlf_blank_prefix", "\r\n\r\n12\r\n", raw=True)

    suite.skip(
        "16_recursion",
        "the problem takes one integer N for K_N and iteratively removes 4-cycle edges with no recursion or tree depth",
    )
    add_plain("17_memory", "n1996", 1996)
    suite.skip(
        "18_precision",
        "all inputs and outputs are exact 1-based city integers from 1 to 2000 with no floating-point arithmetic",
    )
    suite.skip(
        "19_collision",
        "cities are contiguous integers 1 through N with no string keys or hash containers needed",
    )
    suite.skip(
        "20_heuristic_trap",
        "any valid sequence of N(N-3)/2 4-cycle edge removals is accepted so there is no suboptimal greedy trap",
    )

    suite.write()


def main() -> int:
    if len(sys.argv) == 4 and sys.argv[1] == "--verify":
        ok, message = verify_output_file(Path(sys.argv[2]), Path(sys.argv[3]))
        if not ok:
            print(message, file=sys.stderr)
            return 1
        return 0
    build_suite()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
