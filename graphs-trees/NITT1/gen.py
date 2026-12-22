#!/usr/bin/env python3
from __future__ import annotations

import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite


def brute_force_single(pattern: str) -> int:
    length = len(pattern)
    counts = [pattern.count("1"), pattern.count("2"), pattern.count("3")]
    max_count = max(counts)
    if max_count > 2 * (length - max_count + 1):
        return -1
    best = -1
    current = [0] * length

    def dfs(pos: int, last: int, run_len: int, matches: int) -> None:
        nonlocal best
        if matches + (length - pos) <= best:
            return
        if pos == length:
            if matches > best:
                best = matches
            return
        orig = ord(pattern[pos]) - 49
        for router in range(3):
            if counts[router] == 0:
                continue
            if router == last and run_len == 2:
                continue
            counts[router] -= 1
            next_run = run_len + 1 if router == last else 1
            next_matches = matches + (1 if router == orig else 0)
            current[pos] = router
            dfs(pos + 1, router, next_run, next_matches)
            counts[router] += 1

    dfs(0, -1, 0, 0)
    return best


def run_switch_oracle_single(pattern: str) -> int:
    length = len(pattern)
    if length == 0:
        return 0
    arr = [ord(ch) - 49 for ch in pattern]
    totals = [arr.count(0), arr.count(1), arr.count(2)]
    max_count = max(totals)
    if max_count > 2 * (length - max_count + 1):
        return -1

    prefix = [[0] * (length + 1) for _ in range(3)]
    for router in range(3):
        p = prefix[router]
        for idx, value in enumerate(arr):
            p[idx + 1] = p[idx] + (1 if value == router else 0)

    memo: dict[tuple[int, int, int, int], int] = {}

    def solve(rem0: int, rem1: int, rem2: int, prev: int) -> int:
        if rem0 == 0 and rem1 == 0 and rem2 == 0:
            return 0
        key = (rem0, rem1, rem2, prev)
        cached = memo.get(key)
        if cached is not None:
            return cached
        pos = length - (rem0 + rem1 + rem2)
        best = -1
        rems = (rem0, rem1, rem2)
        for router in range(3):
            if router == prev:
                continue
            available = rems[router]
            if available == 0:
                continue
            p = prefix[router]
            max_run = 2 if available >= 2 else 1
            for run_len in range(1, max_run + 1):
                if router == 0:
                    sub = solve(rem0 - run_len, rem1, rem2, router)
                elif router == 1:
                    sub = solve(rem0, rem1 - run_len, rem2, router)
                else:
                    sub = solve(rem0, rem1, rem2 - run_len, router)
                if sub >= 0:
                    gain = p[pos + run_len] - p[pos]
                    score = sub + gain
                    if score > best:
                        best = score
        memo[key] = best
        return best

    return solve(totals[0], totals[1], totals[2], -1)


def greedy_left_swap(pattern: str) -> int:
    arr = list(pattern)
    n = len(arr)
    counts = [arr.count("1"), arr.count("2"), arr.count("3")]
    if max(counts) > 2 * (n - max(counts) + 1):
        return -1
    for i in range(2, n):
        if arr[i] == arr[i - 1] == arr[i - 2]:
            swapped = False
            for j in range(i + 1, n):
                if arr[j] != arr[i]:
                    arr[i], arr[j] = arr[j], arr[i]
                    swapped = True
                    break
            if not swapped:
                for j in range(i - 1, -1, -1):
                    if arr[j] != arr[i]:
                        arr[i], arr[j] = arr[j], arr[i]
                        break
    valid = all(not (arr[i] == arr[i - 1] == arr[i - 2]) for i in range(2, n))
    if not valid:
        return -1
    return sum(1 for a, b in zip(pattern, arr) if a == b)


def oracle(text: str) -> str:
    tokens = text.split()
    if not tokens:
        return ""
    case_count = int(tokens[0])
    out_lines: list[str] = []
    for idx in range(1, min(len(tokens), case_count + 1)):
        out_lines.append(str(run_switch_oracle_single(tokens[idx])))
    return "\n".join(out_lines) + ("\n" if out_lines else "")


def format_case(strings: list[str]) -> str:
    return f"{len(strings)}\n" + "\n".join(strings) + "\n"


def sanity_checks() -> None:
    assert run_switch_oracle_single("111222333") == 6
    assert run_switch_oracle_single("11111111322") == 7
    assert run_switch_oracle_single("111") == -1
    assert run_switch_oracle_single("11112") == 3
    for sample in ("1", "11", "111", "112", "1112", "11112", "11122", "111222", "111222333", "22233311"):
        assert run_switch_oracle_single(sample) == brute_force_single(sample), sample


def build_balanced(length: int, offset: int) -> str:
    chars = []
    for idx in range(length):
        chars.append(str(((idx + offset) % 3) + 1))
    return "".join(chars)


def build_runs(counts: tuple[int, int, int], order: tuple[str, str, str]) -> str:
    return order[0] * counts[0] + order[1] * counts[1] + order[2] * counts[2]


def make_random_block(rng: random.Random, count: int) -> str:
    strings: list[str] = []
    for _ in range(count):
        mode = rng.randrange(4)
        length = rng.randint(1, 50)
        if mode == 0:
            s = "".join(rng.choice("123") for _ in range(length))
        elif mode == 1:
            alphabet = rng.choice(["12", "13", "23"])
            s = "".join(rng.choice(alphabet) for _ in range(length))
        elif mode == 2:
            maj = rng.choice("123")
            others = [ch for ch in "123" if ch != maj]
            c_maj = min(length, rng.randint(max(1, (2 * length) // 3 - 2), length))
            pool = [maj] * c_maj + [rng.choice(others) for _ in range(length - c_maj)]
            rng.shuffle(pool)
            s = "".join(pool)
        else:
            c0 = rng.randint(0, length)
            c1 = rng.randint(0, length - c0)
            c2 = length - c0 - c1
            s = "1" * c0 + "2" * c1 + "3" * c2
            if rng.randrange(2):
                pool = list(s)
                rng.shuffle(pool)
                s = "".join(pool)
        strings.append(s)
    return format_case(strings)


def make_exhaustive_cases() -> list[tuple[str, str]]:
    cases: list[tuple[str, str]] = []
    for length in (1, 2, 3):
        all_strs = ["".join(p) for p in itertools.product("123", repeat=length)]
        cases.append((f"len{length}_all", format_case(all_strs)))
    all_len4 = ["".join(p) for p in itertools.product("123", repeat=4)]
    for part_idx in range(3):
        chunk = all_len4[part_idx * 27 : (part_idx + 1) * 27]
        cases.append((f"len4_part{part_idx}", format_case(chunk)))
    all_bin5 = ["".join(p) for p in itertools.product("12", repeat=5)]
    cases.append(("bin5_all", format_case(all_bin5)))
    all_bin6_a = ["".join(p) for p in itertools.product("12", repeat=6)]
    cases.append(("bin6_first", format_case(all_bin6_a[:32])))
    cases.append(("bin6_second", format_case(all_bin6_a[32:])))
    return cases


def find_greedy_traps() -> list[str]:
    rng = random.Random(20261222)
    traps: list[str] = []
    seen: set[str] = set()
    for fixed in ("111222333", "11111111322", "1112223", "111232111", "11112112333"):
        if greedy_left_swap(fixed) < run_switch_oracle_single(fixed):
            traps.append(fixed)
            seen.add(fixed)
    while len(traps) < 40:
        length = rng.randint(6, 18)
        s = "".join(rng.choice("123") for _ in range(length))
        if s in seen:
            continue
        opt = run_switch_oracle_single(s)
        if opt < 0:
            continue
        grd = greedy_left_swap(s)
        if grd < opt:
            traps.append(s)
            seen.add(s)
    return traps


def main() -> None:
    sanity_checks()
    suite = Suite(
        "NITT1",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=2043,
        max_output_bytes=120,
    )

    suite.sample("2\n111222333\n11111111322\n")

    suite.add("02_tiny", "single_chars", format_case(["1", "2", "3", "11", "22", "33", "12", "23", "31"]))
    suite.add("02_tiny", "triples", format_case(["111", "222", "333", "112", "121", "211", "123", "321"]))
    suite.add("02_tiny", "zero_cases", "0\n")

    suite.add(
        "03_boundary",
        "feasibility_edges",
        format_case([
            "1" * 34 + "2" * 8 + "3" * 8,
            "1" * 35 + "2" * 8 + "3" * 7,
            "2" * 34 + "1" * 16,
            "2" * 35 + "1" * 15,
            "3" * 34 + "1" * 10 + "2" * 6,
            "3" * 35 + "1" * 10 + "2" * 5,
            "1" * 50,
            "2" * 50,
            "3" * 50,
            "1" * 49 + "2",
            "1" * 48 + "23",
            "1" * 33 + "2" * 17,
            "1" * 32 + "2" * 18,
            "1" * 4 + "2",
            "1" * 5 + "2",
            "1" * 6 + "22",
            "1" * 7 + "22",
            "1" * 8 + "232",
            "1" * 9 + "232",
            "1" * 25 + "2" * 25,
        ]),
    )
    suite.add(
        "03_boundary",
        "single_char_exact_fit",
        format_case(["1" * 34 + "2" * 16, "2" * 34 + "3" * 16, "3" * 34 + "1" * 16, "1" * 50]),
    )

    suite.add(
        "04_structured",
        "sorted_and_runs",
        format_case([
            "1" * 17 + "2" * 17 + "3" * 16,
            "3" * 16 + "2" * 17 + "1" * 17,
            "1" * 10 + "2" * 10 + "3" * 10 + "1" * 10 + "2" * 10,
            "112233" * 8 + "11",
            "123" * 16 + "12",
            "321" * 16 + "32",
            "111222333" * 5 + "11122",
            "111122223333" * 4 + "11",
            "12" * 25,
            "23" * 25,
            "31" * 25,
            "1122" * 12 + "11",
            "1133" * 12 + "33",
            "2233" * 12 + "22",
            "1" * 25 + "2" * 25,
            "2" * 25 + "1" * 25,
        ]),
    )

    suite.add(
        "05_adversarial",
        "dense_blocks_len50",
        format_case([
            "1" * 17 + "2" * 17 + "3" * 16,
            "1" * 17 + "3" * 17 + "2" * 16,
            "2" * 17 + "1" * 17 + "3" * 16,
            "2" * 17 + "3" * 17 + "1" * 16,
            "3" * 17 + "1" * 17 + "2" * 16,
            "3" * 17 + "2" * 17 + "1" * 16,
            "1" * 16 + "2" * 17 + "3" * 17,
            "11111" * 4 + "22222" * 3 + "33333" * 3,
            "1" * 20 + "2" * 15 + "3" * 15,
            "1" * 22 + "2" * 14 + "3" * 14,
            "1" * 24 + "2" * 13 + "3" * 13,
            "1" * 26 + "2" * 12 + "3" * 12,
            "1" * 28 + "2" * 11 + "3" * 11,
            "1" * 30 + "2" * 10 + "3" * 10,
            "1" * 32 + "2" * 9 + "3" * 9,
            "1" * 34 + "2" * 8 + "3" * 8,
            "2" * 34 + "1" * 8 + "3" * 8,
            "3" * 34 + "1" * 8 + "2" * 8,
            "1" * 34 + "2" * 15 + "3",
            "1" * 34 + "3" * 15 + "2",
        ]),
    )

    suite.random_cases(make_random_block, seeds=32, per_seed=40)

    suite.exhaustive_cases(make_exhaustive_cases)

    max_in_strings = [build_runs((17, 17, 16), ("1", "2", "3")) if i % 2 == 0 else build_balanced(50, i) for i in range(40)]
    suite.add("08_max_input", "forty_len50", format_case(max_in_strings))

    max_out_strings = [
        ("1" * 35 + "2" * 8 + "3" * 7) if i % 2 == 0 else ("1" * 17 + "2" * 17 + "3" * 16)
        for i in range(40)
    ]
    suite.add("09_max_output", "forty_twodigit", format_case(max_out_strings))

    suite.add(
        "10_format",
        "spaces_and_blanks",
        "  4  \n\n  111222333  \n\n\n\t11111111322\t\n   111   \n  11112  \n",
        raw=True,
        expected="6\n7\n-1\n3\n",
    )
    suite.add(
        "10_format",
        "crlf_layout",
        "3\r\n111222333\r\n\r\n11111111322\r\n111111\r\n",
        raw=True,
        expected="6\n7\n-1\n",
    )

    suite.add(
        "11_state",
        "mixed_after_impossible",
        format_case([
            "1" * 50,
            "1" * 17 + "2" * 17 + "3" * 16,
            "2" * 50,
            "1",
            "3" * 50,
            "12",
            "1" * 35 + "2" * 8 + "3" * 7,
            "1" * 34 + "2" * 8 + "3" * 8,
            "1" * 17 + "2" * 17 + "3" * 16,
            "2" * 17 + "3" * 17 + "1" * 16,
            "1" * 17 + "2" * 17 + "3" * 16,
        ]),
    )
    suite.add("11_state", "repeated_identical", format_case(["111222333"] * 40))

    suite.add(
        "12_numeric",
        "min_and_max_answers",
        format_case([
            "1" * 50,
            "1" * 35 + "2" * 8 + "3" * 7,
            "123" * 16 + "12",
            "112233" * 8 + "11",
            "1" * 17 + "2" * 17 + "3" * 16,
            "1" * 34 + "2" * 8 + "3" * 8,
            "1" * 2 + "2" * 2 + "3" * 2,
            "1" * 3 + "2" * 3,
            "1" * 4 + "2" * 2,
            "1" * 5 + "2" * 2,
            "1" * 6 + "2" * 2,
            "1" * 7 + "2" * 2,
        ]),
    )

    long_run_strings = [
        build_runs((17, 17, 16), (("1", "2", "3"), ("2", "3", "1"), ("3", "1", "2"), ("1", "3", "2"))[i % 4])
        for i in range(40)
    ]
    suite.add("13_long_run", "forty_worst_balanced", format_case(long_run_strings))

    extreme_strings = []
    for i in range(40):
        c0 = 16 + (i % 3)
        c1 = 17 - (i % 2)
        c2 = 50 - c0 - c1
        s = ("1" * c0) + ("2" * c1) + ("3" * c2)
        if i % 5 == 0:
            s = ("1" * 34) + ("2" * 8) + ("3" * 8)
        elif i % 5 == 1:
            s = ("1" * 35) + ("2" * 8) + ("3" * 7)
        extreme_strings.append(s)
    suite.add("14_extreme", "forty_max_combined", format_case(extreme_strings))

    suite.add(
        "15_envelope",
        "no_trailing_newline_leading_zeros",
        "0003\r\n\t 111222333 \t\r\n\r\n   11111111322   \n\t111112",
        raw=True,
        expected="6\n7\n-1\n",
    )
    suite.add(
        "15_envelope",
        "tabs_and_blank_separators",
        "002\n\n\t \t\n111222333\n\t\r\n333222111",
        raw=True,
        expected="6\n6\n",
    )

    suite.skip(
        "16_recursion",
        "The solution runs an iterative bottom-up count DP over at most 50 rooms with zero recursion.",
    )

    mem_strings = [
        ("1" * (16 + (i % 2))) + ("2" * (17 - (i % 2))) + ("3" * 17)
        if i % 2 == 0
        else ("2" * 25) + ("1" * 25)
        for i in range(40)
    ]
    suite.add("17_memory", "max_dp_table_states", format_case(mem_strings))

    suite.skip(
        "18_precision",
        "Inputs are discrete router digits 1 to 3 and outputs are exact integers with no floating-point math.",
    )
    suite.skip(
        "19_collision",
        "The DP uses a flat count-indexed array of 4056 integers with no hash table or hash set anywhere.",
    )

    suite.add("20_heuristic_trap", "greedy_left_swap_fails", format_case(find_greedy_traps()))

    suite.write()


if __name__ == "__main__":
    main()
