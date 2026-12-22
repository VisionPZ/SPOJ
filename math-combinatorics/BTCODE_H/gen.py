#!/usr/bin/env python3
from decimal import Decimal, ROUND_HALF_EVEN, getcontext
from itertools import product
from pathlib import Path
import sys

getcontext().prec = 160

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT
while REPO_ROOT != REPO_ROOT.parent and not (REPO_ROOT / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO_ROOT = REPO_ROOT.parent
sys.path.insert(0, str(REPO_ROOT / "skills" / "spoj" / "tools"))

from spoj_hardcases import Suite

MAX_INPUT_BYTES = 203
MAX_OUTPUT_BYTES = 225
QUANT_STEP = Decimal("0.01")
POW_TWO = [Decimal(1 << depth) for depth in range(301)]
INV_POW_TWO = [Decimal(1) / POW_TWO[depth] for depth in range(301)]
ORACLE_CACHE = {}


def exact_expected_decimal(word_count: int, word_length: int) -> Decimal:
    total = Decimal(1)
    one = Decimal(1)
    for depth in range(1, word_length + 1):
        miss = (one - INV_POW_TWO[depth]) ** word_count
        total += POW_TWO[depth] * (one - miss)
    return total


def oracle_pair(word_count: int, word_length: int) -> str:
    key = (word_count, word_length)
    cached = ORACLE_CACHE.get(key)
    if cached is not None:
        return cached
    rounded = exact_expected_decimal(word_count, word_length).quantize(
        QUANT_STEP, rounding=ROUND_HALF_EVEN
    )
    text = f"{rounded:.2f}"
    ORACLE_CACHE[key] = text
    return text


def oracle(text: str) -> str:
    tokens = text.split()
    if not tokens:
        return ""
    test_count = int(tokens[0])
    out_lines = []
    pos = 1
    for _ in range(test_count):
        word_count = int(tokens[pos])
        word_length = int(tokens[pos + 1])
        pos += 2
        out_lines.append(oracle_pair(word_count, word_length))
    return "\n".join(out_lines) + "\n"


def brute_trie_expected(word_count: int, word_length: int) -> Decimal:
    alphabet = [
        "".join(bits) for bits in product(("0", "1"), repeat=word_length)
    ]
    total_nodes = 0
    total_tuples = 0
    for chosen_words in product(alphabet, repeat=word_count):
        prefixes = {""}
        for word in chosen_words:
            for depth in range(1, word_length + 1):
                prefixes.add(word[:depth])
        total_nodes += len(prefixes)
        total_tuples += 1
    return Decimal(total_nodes) / Decimal(total_tuples)


def format_case(pairs) -> str:
    lines = [str(len(pairs))]
    for word_count, word_length in pairs:
        lines.append(f"{word_count} {word_length}")
    return "\n".join(lines) + "\n"


def run_oracle_asserts() -> None:
    assert brute_trie_expected(1, 3) == Decimal(4)
    assert oracle_pair(1, 3) == "4.00"
    assert brute_trie_expected(2, 2) == Decimal("4.25")
    assert oracle_pair(2, 2) == "4.25"
    assert brute_trie_expected(2, 3) == Decimal("6.125")
    assert oracle_pair(2, 3) == "6.12"
    assert brute_trie_expected(3, 2) == Decimal("5.0625")
    assert oracle_pair(4, 1) == "2.88"


def build_suite() -> Suite:
    run_oracle_asserts()
    suite = Suite(
        "BTCODE_H",
        oracle,
        ROOT,
        level=2,
        max_input_bytes=MAX_INPUT_BYTES,
        max_output_bytes=MAX_OUTPUT_BYTES,
    )

    suite.sample("2\n1 3\n2 2\n")

    suite.add("02_tiny", "one_one", format_case([(1, 1)]))
    suite.add("02_tiny", "one_two", format_case([(1, 2)]))
    suite.add("02_tiny", "two_one", format_case([(2, 1)]))
    suite.add("02_tiny", "small_mix", format_case([(1, 1), (1, 2), (2, 1), (2, 2)]))

    suite.add("03_boundary", "min_n_max_l", format_case([(1, 300)]))
    suite.add("03_boundary", "max_n_min_l", format_case([(300, 1)]))
    suite.add("03_boundary", "single_max", format_case([(300, 300)]))
    suite.add(
        "03_boundary",
        "edge_pack",
        format_case(
            [
                (1, 1),
                (1, 2),
                (1, 9),
                (1, 10),
                (1, 52),
                (1, 53),
                (1, 54),
                (1, 55),
                (1, 299),
                (1, 300),
                (2, 53),
                (2, 54),
                (2, 300),
                (299, 1),
                (300, 1),
                (300, 2),
                (300, 9),
                (300, 10),
                (300, 52),
                (300, 53),
                (300, 54),
                (300, 55),
                (299, 300),
                (300, 299),
                (300, 300),
            ]
        ),
    )

    suite.add("04_structured", "equal_all", format_case([(100, 100)] * 25))
    suite.add(
        "04_structured",
        "diagonal_up",
        format_case([(step * 12, step * 12) for step in range(1, 26)]),
    )
    suite.add(
        "04_structured",
        "diagonal_down",
        format_case([(step * 12, step * 12) for step in range(25, 0, -1)]),
    )
    suite.add(
        "04_structured",
        "alternating_corners",
        format_case([(1, 300) if idx % 2 == 0 else (300, 1) for idx in range(25)]),
    )

    suite.add(
        "05_adversarial",
        "float_cancel_band",
        format_case([(300, 46 + idx) for idx in range(25)]),
    )
    suite.add(
        "05_adversarial",
        "branch_threshold",
        format_case([(276 + idx, 8 + (idx % 5)) for idx in range(25)]),
    )
    suite.add(
        "05_adversarial",
        "series_heavy",
        format_case([(300, 10 + idx) for idx in range(25)]),
    )

    def make_random_block(rng, per_seed):
        mode = per_seed
        pairs = []
        target_count = 25 if mode >= 25 else mode
        seed_choice = rng.randrange(4)
        for _ in range(target_count):
            if seed_choice == 0:
                word_count = rng.randint(1, 300)
                word_length = rng.randint(1, 300)
            elif seed_choice == 1:
                word_count = rng.randint(1, 40)
                word_length = rng.randint(1, 40)
            elif seed_choice == 2:
                word_count = rng.randint(1, 300)
                word_length = rng.randint(45, 75)
            else:
                word_count = rng.randint(200, 300)
                word_length = rng.randint(200, 300)
            pairs.append((word_count, word_length))
        return format_case(pairs)

    suite.random_cases(make_random_block, seeds=32, per_seed=25)

    suite.add(
        "07_exhaustive",
        "grid_1_to_5",
        format_case(
            [(word_count, word_length) for word_count in range(1, 6) for word_length in range(1, 6)]
        ),
    )
    suite.add(
        "07_exhaustive",
        "grid_n1_to_4_l6_to_10",
        format_case(
            [(word_count, word_length) for word_count in range(1, 5) for word_length in range(6, 11)]
        ),
    )

    suite.add("08_max_input", "all_300_300", format_case([(300, 300)] * 25))
    suite.add("09_max_output", "all_300_299", format_case([(300, 299)] * 25))

    suite.add(
        "10_format",
        "blank_lines",
        "\n2\n\n1 3\n\n2 2\n\n",
    )
    suite.add(
        "10_format",
        "extra_spaces",
        "   3   \n  1    3  \n   2   2\n 10    10   \n",
    )
    suite.add(
        "10_format",
        "leading_zeros_padded",
        "03\n001 003\n002 002\n050 060\n",
    )

    suite.add(
        "11_state",
        "repeated_identical",
        format_case([(17, 23)] * 25),
    )
    suite.add(
        "11_state",
        "ping_pong_min_max",
        format_case([(1, 1) if idx % 2 == 0 else (300, 300) for idx in range(25)]),
    )
    suite.add(
        "11_state",
        "sweep_down_then_up",
        format_case(
            [(300 - idx * 20, 300 - idx * 20) for idx in range(12)]
            + [(1 + idx * 23, 1 + idx * 23) for idx in range(13)]
        ),
    )

    suite.add(
        "12_numeric",
        "large_exact_integers",
        format_case(
            [(1, depth) for depth in range(276, 301)]
        ),
    )
    suite.add(
        "12_numeric",
        "n2_high_depths",
        format_case(
            [(2, depth) for depth in range(276, 301)]
        ),
    )
    suite.add(
        "12_numeric",
        "near_max_sum",
        format_case(
            [(300 - (idx // 5), 296 + (idx % 5)) for idx in range(25)]
        ),
    )

    suite.add(
        "13_long_run",
        "heavy_299_299",
        format_case([(299, 299)] * 25),
    )
    suite.add(
        "13_long_run",
        "heavy_298_300",
        format_case([(298, 300)] * 25),
    )

    suite.add(
        "14_extreme",
        "combined_max_row",
        format_case([(300, 276 + idx) for idx in range(25)]),
    )
    suite.add(
        "14_extreme",
        "combined_max_col",
        format_case([(276 + idx, 300) for idx in range(25)]),
    )

    suite.add("15_envelope", "no_trailing_newline", "2\n1 3\n2 2", raw=True)
    suite.add("15_envelope", "leading_zeros", "02\n001 003\n002 002\n", raw=True)
    suite.add("15_envelope", "tabs_separated", "2\t\n1\t3\n\t2\t\t2\t\n", raw=True)
    suite.add("15_envelope", "crlf_endings", "2\r\n1 3\r\n2 2\r\n", raw=True)
    suite.add("15_envelope", "spaces_and_blanks", "  2  \n \n 1   3 \n\t\n 2  2  \n", raw=True)

    suite.add(
        "18_precision",
        "exact_half_ties",
        format_case([(2, 3), (4, 1), (2, 2), (3, 2), (2, 4), (2, 5), (2, 6)]),
    )
    suite.add(
        "18_precision",
        "closest_non_tie",
        format_case([(88, 15), (87, 15), (89, 15), (88, 14), (88, 16)]),
    )
    suite.add(
        "18_precision",
        "cancel_depths_n1_to_n25",
        format_case([(word_count, 53 + (word_count % 5)) for word_count in range(1, 26)]),
    )

    suite.skip(
        "16_recursion",
        "Closed-form expectation sum over integer bounds N and L up to 300 uses zero recursion or graph traversal",
    )
    suite.skip(
        "17_memory",
        "Constant memory problem with only two integers N and L up to 300 per test case and at most 25 test cases",
    )
    suite.skip(
        "19_collision",
        "Input contains only integer counts N and L from 1 to 300 with no hash table or string key lookup required",
    )
    suite.skip(
        "20_heuristic_trap",
        "Exact mathematical expectation formula leaves no greedy decision, local optimum, or heuristic approximation",
    )

    suite.write()
    return suite


if __name__ == "__main__":
    build_suite()
