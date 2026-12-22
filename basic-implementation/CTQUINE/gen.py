#!/usr/bin/env python3
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
REPO = ROOT
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

SOURCE_PATH = ROOT / "solution.cpp"
SOURCE_BYTES = SOURCE_PATH.read_bytes()
SOURCE_TEXT = SOURCE_BYTES.decode("ascii")
SOURCE_LIMIT_SAFE = 29970


def ideal_tree_layout(line_count):
    rows = []
    block_height = 1
    row_in_block = 1
    for _ in range(line_count):
        width = 2 * row_in_block - 1
        rows.append((block_height, row_in_block, width))
        if row_in_block < block_height:
            row_in_block += 1
        else:
            block_height += 1
            row_in_block = 1
    max_radius = max(row for _, row, _ in rows)
    return [(h, r, w, max_radius - r, max_radius - r + w - 1) for h, r, w in rows]


def score_ctquine(source_bytes, output_bytes):
    if b"\r" in source_bytes or b"\r" in output_bytes:
        raise ValueError("CRLF line ending detected")
    if not source_bytes or not source_bytes.endswith(b"\n"):
        raise ValueError("source must be non-empty and end with LF")
    if output_bytes != source_bytes:
        raise ValueError("output bytes do not match source bytes")
    if b"//" in source_bytes or b"/*" in source_bytes:
        raise ValueError("forbidden comment sequence in source")
    text = source_bytes.decode("ascii")
    lines = text[:-1].split("\n")
    layout = ideal_tree_layout(len(lines))
    total_penalty = len(lines)
    position_penalty = 0
    empty_lines = 0
    has_relevant = False
    for line, (_, _, _, ideal_left, ideal_right) in zip(lines, layout):
        relevant = [idx for idx, ch in enumerate(line) if ch not in (" ", "\t")]
        if not relevant:
            empty_lines += 1
            total_penalty += 10
        else:
            has_relevant = True
            left_col = relevant[0]
            right_col = relevant[-1]
            diff = (left_col - ideal_left) ** 2 + (right_col - ideal_right) ** 2
            position_penalty += diff
            total_penalty += diff
    if not has_relevant:
        raise ValueError("source contains no relevant characters")
    return total_penalty, position_penalty, empty_lines, len(lines)


def check_oracle_constants():
    statement_example = (
        "   ;\n"
        "   ;\n"
        "  ;;;\n"
        "   ;\n"
        "  main(\n"
        " )  {;\n"
        "   ; \n"
        "  ; ;   \n"
        " /* */     \n"
        ";return\n"
        "   0\n"
        "  ;;}\n"
    ).encode("ascii")
    statement_no_comments = statement_example.replace(b"/*", b"##")
    penalty, pos_pen, empty_cnt, line_cnt = score_ctquine(
        statement_no_comments, statement_no_comments
    )
    assert (penalty, pos_pen, empty_cnt, line_cnt) == (16, 4, 0, 12)

    single = b"x\n"
    assert score_ctquine(single, single) == (1, 0, 0, 1)

    with_empty = b" \n x \n"
    assert score_ctquine(with_empty, with_empty) == (14, 2, 1, 2)

    rejected = False
    try:
        score_ctquine(b"a\n", b"b\n")
    except ValueError:
        rejected = True
    assert rejected

    crlf_rejected = False
    try:
        score_ctquine(b"a\r\n", b"a\r\n")
    except ValueError:
        crlf_rejected = True
    assert crlf_rejected


def verify_shipped_solution():
    assert len(SOURCE_BYTES) <= SOURCE_LIMIT_SAFE
    penalty, pos_pen, empty_cnt, line_cnt = score_ctquine(SOURCE_BYTES, SOURCE_BYTES)
    assert line_cnt == 91
    assert empty_cnt == 0
    assert pos_pen == 0
    assert penalty == 91


def oracle(_ignored_input):
    return SOURCE_TEXT


def main():
    check_oracle_constants()
    verify_shipped_solution()
    suite = Suite(
        "CTQUINE",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=1,
        max_output_bytes=len(SOURCE_BYTES),
    )

    suite.add("01_sample", "sample", "", raw=True)
    suite.add("02_tiny", "single_space", " ", raw=True)
    suite.add("02_tiny", "single_lf", "\n", raw=True)
    suite.add("02_tiny", "zero_char", "0", raw=True)
    suite.add("03_boundary", "nul_like_tilde", "~", raw=True)
    suite.add("03_boundary", "max_ascii", "\x7f", raw=True)
    suite.add("03_boundary", "at_sentinel", "@", raw=True)
    suite.add("04_structured", "sorted_digits", "0123456789\n")
    suite.add("04_structured", "reverse_digits", "9876543210\n")
    suite.add("04_structured", "repeated_semis", ";" * 64 + "\n")
    suite.add("04_structured", "alternating_ws", " \t \t \t\n", raw=True)
    suite.add("05_adversarial", "quine_like_cpp", "int main(){return 0;}\n")
    suite.add("05_adversarial", "fake_markers", "@@~~\"\"\\\\\n", raw=True)
    suite.add("05_adversarial", "tree_payload", "   ;\n   ;\n  ;;;\n", raw=True)

    def make_random_block(rng, per_seed):
        alphabet = "abcdefghijklmnopqrstuvwxyz0123456789 \t;{}@~\""
        return "".join(rng.choice(alphabet) for _ in range(per_seed)) + "\n"

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    def make_exhaustive():
        for code_val in range(ord("0"), ord("8")):
            yield f"ascii_{code_val}", chr(code_val) + "\n"

    suite.exhaustive_cases(make_exhaustive)

    suite.add("08_max_input", "one_byte", "X", raw=True)
    suite.add("08_max_input", "large_ignored", "ignored " * 512 + "\n", raw=True)
    suite.add("09_max_output", "full_quine_out", "output_check\n", raw=True)
    suite.add("10_format", "blank_lines", "\n\n\n", raw=True)
    suite.add("10_format", "leading_trailing_sp", "   abc   \n", raw=True)
    suite.add("10_format", "crlf_lines", "line1\r\nline2\r\n", raw=True)
    suite.add("11_state", "repeat_a", "state_case_1\nstate_case_1\n", raw=True)
    suite.add("11_state", "repeat_b", "state_case_2\nstate_case_2\n", raw=True)
    suite.add("12_numeric", "int64_max", "9223372036854775807\n", raw=True)
    suite.add("12_numeric", "neg_int64_min", "-9223372036854775808\n", raw=True)
    suite.add("13_long_run", "long_stdin", ("0123456789abcdef" * 256) + "\n", raw=True)
    suite.add("14_extreme", "mixed_extreme", ("9" * 1024) + "\t" + ("~" * 512) + "\r\n", raw=True)
    suite.add("15_envelope", "no_trailing_nl", "no_newline_at_eof", raw=True)
    suite.add("15_envelope", "leading_zeros_tab", "\t000000123   \r\n", raw=True)
    suite.add("15_envelope", "huge_single_token", "A" * 4096, raw=True)

    suite.skip(
        "16_recursion",
        "CTQUINE takes no input graph or tree and uses purely iterative loops with constant call depth",
    )
    suite.skip(
        "17_memory",
        "CTQUINE has no dynamic input size or heap allocation and stores only a fixed static string table",
    )
    suite.skip(
        "18_precision",
        "CTQUINE uses only integer column positions and exact squared integer differences with no floats",
    )
    suite.skip(
        "19_collision",
        "CTQUINE uses no hash container, map, or set and reads no keys from standard input",
    )
    suite.skip(
        "20_heuristic_trap",
        "CTQUINE is a fixed self-printing program with deterministic output and no greedy decision step",
    )

    suite.write()


if __name__ == "__main__":
    main()
