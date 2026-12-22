#!/usr/bin/env python3
"""Level-2 hard-case suite generator for SPOJ RPLG."""
from __future__ import annotations

import itertools
import random
import string
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

LETTERS = string.ascii_letters
MAX_N = 10000
MAX_LINE_LEN = 1000


def is_ascii_alpha(value: str) -> bool:
    return bool(value) and all(ch in LETTERS for ch in value)


def solve_oracle(text: str) -> str:
    lines = text.split("\n")
    idx = 0
    total = len(lines)

    def read_int_line() -> int | None:
        nonlocal idx
        while idx < total:
            stripped = lines[idx].strip(" \t\r")
            idx += 1
            if stripped:
                return int(stripped)
        return None

    case_count = read_int_line()
    if case_count is None:
        return ""
    output: list[str] = []
    for case_num in range(1, case_count + 1):
        line_count = read_int_line()
        if line_count is None:
            break
        labels: dict[str, int] = {}
        gap_sum = 0
        for line_idx in range(line_count):
            raw_line = lines[idx] if idx < total else ""
            idx += 1
            stripped = raw_line.strip(" \t\r")
            if not stripped:
                continue
            if stripped.endswith(":"):
                candidate = stripped[:-1]
                if is_ascii_alpha(candidate):
                    labels[candidate] = line_idx
            elif stripped.endswith(";"):
                if len(stripped) >= 7 and stripped.startswith("goto") and stripped[4] in (" ", "\t"):
                    candidate = stripped[4:-1].lstrip(" \t")
                    if is_ascii_alpha(candidate) and candidate in labels:
                        gap_sum += line_idx - labels[candidate] - 1
        output.append(f"Scenario #{case_num}: {gap_sum}")
    return "\n".join(output) + ("\n" if output else "")


def format_case(scenarios: list[list[str]]) -> str:
    parts = [str(len(scenarios))]
    for lines in scenarios:
        parts.append(str(len(lines)))
        parts.extend(lines)
    return "\n".join(parts) + "\n"


def rand_label(rng: random.Random, min_len: int = 1, max_len: int = 12) -> str:
    length = rng.randint(min_len, max_len)
    return "".join(rng.choice(LETTERS) for _ in range(length))


def make_random_scenario(rng: random.Random, max_lines: int) -> list[str]:
    n = rng.randint(1, max_lines)
    lines: list[str] = []
    defined: list[str] = []
    pool = [rand_label(rng, 1, 8) for _ in range(rng.randint(1, 8))]
    pool.extend(["goto", "A", "a", "Ab", "aB"])
    decoys = [
        'printf("goto A;");',
        'cout << "goto a;";',
        "if (x < 0) goto A;",
        "GOTO A;",
        "A :",
        "goto A ;",
        "goto;",
        "goto ;",
        ":",
        "A_1:",
        "goto A_1;",
        "A1:",
        "goto A1;",
        "x = y + 1;",
        "A: B:",
        "goto A; // decoy",
        "   // comment",
    ]
    for idx in range(n):
        indent = " " * rng.randint(0, 8)
        trail = " " * rng.randint(0, 2)
        if idx == 0:
            lbl = rng.choice(pool)
            defined.append(lbl)
            lines.append(f"{indent}{lbl}:{trail}")
            continue
        roll = rng.random()
        if roll < 0.28:
            lbl = rng.choice(pool) if rng.random() < 0.7 else rand_label(rng, 1, 16)
            defined.append(lbl)
            lines.append(f"{indent}{lbl}:{trail}")
        elif roll < 0.62 and defined:
            lbl = rng.choice(defined)
            gap = " " * rng.randint(1, 3)
            lines.append(f"{indent}goto{gap}{lbl};{trail}")
        elif roll < 0.85:
            lines.append(f"{indent}{rng.choice(decoys)}{trail}")
        else:
            payload = "".join(rng.choice(LETTERS + "0123456789_;:() ") for _ in range(rng.randint(1, 20)))
            lines.append(f"{indent}{payload}")
    return lines


def make_random_block(rng: random.Random, per_seed: int) -> str:
    scenarios = [make_random_scenario(rng, per_seed) for _ in range(rng.randint(1, 6))]
    return format_case(scenarios)


def build_max_input_case() -> str:
    lines: list[str] = []
    half = MAX_N // 2
    labels: list[str] = []
    prefix_len = 994 - 6
    prefix = "A" * prefix_len
    for i in range(half):
        tag = f"{i:05d}"
        name = prefix + "".join(chr(ord("a") + int(d)) for d in tag)
        labels.append(name)
        lines.append(name + ":" + " " * (MAX_LINE_LEN - len(name) - 1))
    for i in range(half):
        name = labels[i]
        stmt = "goto " + name + ";"
        lines.append(stmt + " " * (MAX_LINE_LEN - len(stmt)))
    return format_case([lines])


def build_max_output_case() -> str:
    scenarios = [["A:", "goto A;"] for _ in range(5000)]
    return format_case(scenarios)


def build_long_run_case() -> str:
    scenarios: list[list[str]] = []
    for s in range(3):
        lines: list[str] = []
        lbl_a = "L" + chr(ord("a") + s)
        lbl_b = "L" + chr(ord("A") + s)
        lines.append(lbl_a + ":")
        lines.append(lbl_b + ":")
        for i in range(MAX_N - 2):
            if i % 3 == 0:
                lines.append("    goto " + lbl_a + ";")
            elif i % 3 == 1:
                lines.append("    goto " + lbl_b + ";")
            else:
                lines.append("    x = x + 1;")
        scenarios.append(lines)
    return format_case(scenarios)


def build_extreme_case() -> str:
    lines: list[str] = []
    max_lbl_len = 990
    base = "z" * (max_lbl_len - 5)
    names: list[str] = []
    for i in range(3000):
        tag = "".join(chr(ord("A") + ((i >> (4 * k)) & 15)) for k in range(5))
        name = base + tag
        names.append(name)
        indent = " " * (MAX_LINE_LEN - len(name) - 2)
        lines.append(f"{indent}{name}: ")
    for i in range(3000):
        name = names[2999 - i]
        indent = " " * (MAX_LINE_LEN - len(name) - 7)
        lines.append(f"{indent}goto {name};")
    for i in range(2000):
        name = names[i]
        lines.append(f"{' ' * 4}goto {name};" + " " * (MAX_LINE_LEN - len(name) - 11))
    for i in range(2000):
        lines.append(" " * 5 + "x" * 985 + "!;")
    return "\r\n".join([str(1), str(len(lines))] + lines) + "\r\n"


def build_memory_case() -> str:
    lines: list[str] = []
    prefix = "M" * 990
    for i in range(MAX_N - 1):
        suffix = "".join(chr(ord("a") + ((i >> (4 * k)) & 15)) for k in range(5))
        name = prefix + suffix
        lines.append(name + ":" + " " * (MAX_LINE_LEN - len(name) - 1))
    first = prefix + "aaaaa"
    lines.append("goto " + first + ";")
    return format_case([lines])


def build_collision_case() -> str:
    lines: list[str] = []
    prefix = "ab" * 485
    names: list[str] = []
    for i in range(5000):
        bits = f"{i:013b}"
        suffix = "".join("A" if b == "1" else "a" for b in bits)
        name = prefix + suffix
        names.append(name)
        lines.append(name + ":")
    for i in range(4999, -1, -1):
        lines.append("goto " + names[i] + ";")
    return format_case([lines])


def main() -> None:
    sample_text = (
        "3\n"
        "6\n"
        "A:\n"
        "      SPACES will InDeNt the CoDe\n"
        "      No TaBs ArE iN the >> test << data\n"
        "goto A;\n"
        "B:\n"
        "goto B;\n"
        "7\n"
        "B:\n"
        "A:\n"
        "cin >> n;\n"
        "    if(n<0) then\n"
        "       goto A;\n"
        "    else\n"
        "       goto B;\n"
        "7\n"
        "       A:\n"
        "         TumbaBicho:\n"
        "           printf(\"goto TumbaBicho\");\n"
        "       printf(\"goto TumbaBicho\");\n"
        "     goto TumbaBicho;\n"
        "AA:\n"
        "           goto A;\n"
    )
    max_input_case = build_max_input_case()
    max_output_case = build_max_output_case()

    suite = Suite(
        "RPLG",
        solve_oracle,
        ROOT,
        min_random_seeds=32,
        level=2,
        max_input_bytes=len(max_input_case.encode("utf-8")),
        max_output_bytes=len(solve_oracle(max_output_case).encode("utf-8")),
    )

    suite.sample(sample_text)

    suite.add("02_tiny", "single_code", format_case([["x = 1;"]]))
    suite.add("02_tiny", "single_label", format_case([["A:"]]))
    suite.add("02_tiny", "adjacent_pair", format_case([["A:", "goto A;"]]))
    suite.add("02_tiny", "single_gap", format_case([["A:", "noop", "goto A;"]]))
    suite.add("02_tiny", "two_tiny_cases", format_case([["a:"], ["Z:", "goto Z;"]]))

    max_lbl_def = "a" * 999
    max_lbl_goto = "Z" * 994
    suite.add("03_boundary", "single_char_extremes", format_case([
        ["a:", "z:", "A:", "Z:", "goto a;", "goto z;", "goto A;", "goto Z;"]
    ]))
    suite.add("03_boundary", "max_label_lengths", format_case([
        [max_lbl_def + ":", max_lbl_goto + ":", "goto " + max_lbl_goto + ";"]
    ]))
    suite.add("03_boundary", "max_n_single_jump", format_case([
        ["A:"] + ["noop"] * (MAX_N - 2) + ["goto A;"]
    ]))
    suite.add("03_boundary", "max_n_all_labels", format_case([
        [f"L{chr(97 + (i // 26) % 26)}{chr(97 + i % 26)}:" for i in range(MAX_N)]
    ]))
    suite.add("03_boundary", "max_indent_label_goto", format_case([
        [" " * 998 + "A:", " " * 993 + "goto A;"]
    ]))

    suite.add("04_structured", "case_sensitive", format_case([
        ["abc:", "ABC:", "Abc:", "aBc:", "goto abc;", "goto ABC;", "goto Abc;", "goto aBc;"]
    ]))
    suite.add("04_structured", "redefined_labels", format_case([
        ["A:", "x", "goto A;", "y", "A:", "z", "w", "goto A;", "A:", "goto A;"]
    ]))
    suite.add("04_structured", "label_named_goto", format_case([
        ["goto:", "line", "goto goto;", "goto:", "goto goto;"]
    ]))
    suite.add("04_structured", "alternating_pairs", format_case([
        [item for _ in range(50) for item in ("x:", "goto x;", "X:", "goto X;")]
    ]))
    suite.add("04_structured", "nested_labels", format_case([
        ["A:", "B:", "C:", "D:", "goto D;", "goto C;", "goto B;", "goto A;"]
    ]))
    suite.add("04_structured", "all_blank_lines", format_case([
        ["A:", "   ", " ", "     ", "goto A;"]
    ]))

    suite.add("05_adversarial", "decoys_galore", format_case([[
        "A:",
        'printf("goto A;");',
        'printf("A:");',
        "if(x) goto A;",
        "GOTO A;",
        "Goto A;",
        "gotoA;",
        "goto_A;",
        "A :",
        "goto A ;",
        "goto;",
        "goto ;",
        ":",
        "A_b:",
        "goto A_b;",
        "A1:",
        "goto A1;",
        "A: B:",
        "goto A; extra",
        "goto " + "a" * 990 + "!;",
        "a" * 990 + "!:",
        "goto A;",
    ]]))
    suite.add("05_adversarial", "deep_indent_decoys", format_case([[
        " " * 500 + "A:",
        " " * 500 + 'printf("goto A;");',
        " " * 500 + "goto A;  // no",
        " " * 500 + "goto A;",
    ]]))
    suite.add("05_adversarial", "many_bad_gotolikes", format_case([
        ["A:"] + ["goto " + "b" * 980 + "1;" for _ in range(500)] + ["goto A;"]
    ]))
    suite.add("05_adversarial", "prefix_confusion", format_case([[
        "a:", "aa:", "aaa:", "goto:", "gotos:", "got:",
        "goto a;", "goto aa;", "goto aaa;", "goto goto;", "goto gotos;", "goto got;"
    ]]))

    suite.random_cases(make_random_block, seeds=32, per_seed=40)

    tokens = ["A:", "a:", "goto A;", "goto a;", "x"]
    exhaustive_scenarios: list[list[str]] = []
    for t1 in ("A:", "a:"):
        for t2 in tokens:
            for t3 in tokens:
                if t2 == "goto a;" and t1 != "a:":
                    continue
                if t2 == "goto A;" and t1 != "A:":
                    continue
                if t3 == "goto a;" and "a:" not in (t1, t2):
                    continue
                if t3 == "goto A;" and "A:" not in (t1, t2):
                    continue
                exhaustive_scenarios.append([t1, t2, t3])
    suite.add("07_exhaustive", "all_valid_3line", format_case(exhaustive_scenarios))

    suite.add("08_max_input", "max_n_max_len", max_input_case)
    suite.add("09_max_output", "many_scenarios", max_output_case)

    suite.add(
        "10_format",
        "blank_lines_and_spaces",
        "  3  \n\n  4  \n  A:  \n  noop  \n  goto   A;  \n  x\n\n 2 \n  b:\n\tgoto\tb;\n\n  1  \n  c:\n",
        raw=True,
    )

    suite.add("11_state", "reused_labels_after_huge", format_case([
        ["L" + "".join(chr(97 + ((i >> (4 * k)) & 15)) for k in range(4)) + ":" for i in range(4000)],
        ["A:", "x", "y", "goto A;"],
        ["A:", "goto A;"],
        ["B:", "A:", "goto A;", "goto B;"],
        ["x", "y"],
    ]))

    suite.add("12_numeric", "max_possible_sum", format_case([
        ["A:"] + ["goto A;"] * (MAX_N - 1)
    ]))
    suite.add("12_numeric", "zero_and_one", format_case([
        ["A:", "goto A;"],
        ["A:", "x", "goto A;"],
    ]))
    suite.add("12_numeric", "three_digit_scenario_id", format_case([
        ["A:", "x", "goto A;"] for _ in range(105)
    ]))

    suite.add("13_long_run", "three_full_n", build_long_run_case())
    suite.add("14_extreme", "combined_maxima_crlf", build_extreme_case(), raw=True)

    suite.add(
        "15_envelope",
        "crlf_tabs_no_final_nl",
        "  2 \r\n3\r\n\tA:\t\r\n\tline\r\n\tgoto\t\tA;\t\r\n2\r\n  B:  \r\n  goto B;",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "empty_code_line",
        "1\n3\nA:\n\ngoto A;\n",
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "RPLG processes flat line sequences iteratively without graphs, trees, or recursion.",
    )
    suite.add("17_memory", "ten_thousand_long_labels", build_memory_case())
    suite.skip(
        "18_precision",
        "RPLG only sums non-negative integer line gaps with no floating-point or rounding arithmetic.",
    )
    suite.add("19_collision", "long_shared_prefix_antihash", build_collision_case())
    suite.skip(
        "20_heuristic_trap",
        "RPLG has an exact deterministic specification counting lines between each goto and its label; no heuristic or greedy choice exists.",
    )

    suite.write()


if __name__ == "__main__":
    main()
