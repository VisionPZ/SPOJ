#!/usr/bin/env python3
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

CODE = "EDDIST"
SAMPLE = "4 abcadef\n1000 zero\n0 zero\n-1 *\n"
ALPHABET = "abcdefghijklmnopqrstuvwxyz"


def next_row(distance, letter, word):
    n = len(word)
    row = [0] * (n + 1)
    row[0] = distance[0] + 1
    best = row[0]
    for index in range(1, n + 1):
        value = distance[index] + 1
        insertion = row[index - 1] + 1
        if insertion < value:
            value = insertion
        substitution = distance[index - 1] + (0 if word[index - 1] == letter else 1)
        if substitution < value:
            value = substitution
        row[index] = value
        if value < best:
            best = value
    return row, best


def solve_one(budget, word):
    n = len(word)
    distance = list(range(n + 1))
    answer = []
    while distance[n] > budget:
        for letter in ALPHABET:
            row, row_minimum = next_row(distance, letter, word)
            if row_minimum <= budget:
                distance = row
                answer.append(letter)
                break
    return "".join(answer)


def oracle(text):
    tokens = text.split()
    index = 0
    lines = []
    while index < len(tokens):
        budget = int(tokens[index])
        index += 1
        if budget == -1:
            break
        word = tokens[index]
        index += 1
        lines.append(solve_one(budget, word))
    return "\n".join(lines) + "\n"


def edit_distance(first, second):
    previous = list(range(len(second) + 1))
    for i, a in enumerate(first, start=1):
        current = [i]
        for j, b in enumerate(second, start=1):
            current.append(min(previous[j] + 1, current[j - 1] + 1,
                               previous[j - 1] + (0 if a == b else 1)))
        previous = current
    return previous[-1]


def exhaustive_answer(budget, word):
    letters = sorted(set(word) | {"a"})
    best = None
    limit = len(word) + budget
    stack = [""]
    while stack:
        candidate = stack.pop()
        if best is not None and candidate >= best:
            continue
        if edit_distance(word, candidate) <= budget:
            if best is None or candidate < best:
                best = candidate
        if len(candidate) < limit:
            for letter in reversed(letters):
                extension = candidate + letter
                if best is None or extension < best:
                    stack.append(extension)
    return best


def case_text(budget, word):
    return f"{budget} {word}\n"


def random_block(rng, per_seed):
    parts = []
    for _ in range(4):
        length = rng.randint(1, per_seed)
        word = "".join(rng.choice(ALPHABET[:rng.choice([2, 3, 5, 26])]) for _ in range(length))
        budget = rng.randint(0, min(8, length + 3))
        parts.append(case_text(budget, word))
    return "".join(parts) + "-1 *\n"


def exhaustive_inputs():
    cases = []
    for length in (1, 2, 3, 4):
        for mask in range(3 ** length):
            digits = []
            value = mask
            for _ in range(length):
                digits.append("abc"[value % 3])
                value //= 3
            word = "".join(digits)
            for budget in (0, 1, 2):
                cases.append(case_text(budget, word))
    return [("small_space", "".join(cases) + "-1 *\n")]


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=1210, max_output_bytes=1210)

    assert oracle(SAMPLE) == "aaaaaadef\n\nzero\n"
    rng = random.Random(7)
    for _ in range(200):
        length = rng.randint(1, 5)
        word = "".join(rng.choice("abc") for _ in range(length))
        budget = rng.randint(0, 3)
        expected = exhaustive_answer(budget, word)
        got = solve_one(budget, word)
        assert got == expected, (budget, word, got, expected)
        assert edit_distance(word, got) <= budget

    suite.sample(SAMPLE)

    suite.add("02_tiny", "zero_budget_single", case_text(0, "a") + "-1 *\n")
    suite.add("02_tiny", "zero_budget_last_letter", case_text(0, "z") + "-1 *\n")
    suite.add("02_tiny", "huge_budget", case_text(1000, "a") + "-1 *\n")
    suite.add("02_tiny", "one_budget", case_text(1, "a") + "-1 *\n")

    suite.add("03_boundary", "max_budget_max_length",
              case_text(1000, "".join(ALPHABET[i % 26] for i in range(1200))) + "-1 *\n")
    suite.add("03_boundary", "zero_budget_max_length",
              case_text(0, "".join(ALPHABET[i % 26] for i in range(1200))) + "-1 *\n")

    suite.add("04_structured", "all_a", case_text(5, "a" * 500) + "-1 *\n")
    suite.add("04_structured", "all_z", case_text(5, "z" * 500) + "-1 *\n")
    suite.add("04_structured", "ascending", case_text(10, ALPHABET) + "-1 *\n")
    suite.add("04_structured", "descending", case_text(10, ALPHABET[::-1]) + "-1 *\n")

    suite.add("05_adversarial", "half_budget",
              case_text(600, "".join(ALPHABET[(i * 7) % 26] for i in range(1200))) + "-1 *\n")
    suite.add("05_adversarial", "tight_budget",
              case_text(3, "zyxwvutsrqponmlkjihgfedcba" * 4) + "-1 *\n")

    suite.random_cases(random_block, seeds=32, per_seed=30)

    suite.exhaustive_cases(exhaustive_inputs)

    suite.add("08_max_input", "maximum_word",
              case_text(1000, "".join(ALPHABET[(i * 11) % 26] for i in range(1200))) + "-1 *\n")
    suite.add("09_max_output", "longest_answer",
              case_text(1000, "z" * 1200) + "-1 *\n")

    suite.add("10_format", "extra_spaces", "4   abcadef\n-1  *\n")
    suite.add("10_format", "blank_lines", "\n4 abcadef\n\n-1 *\n")
    suite.add("10_format", "carriage_returns", "4 abcadef\r\n-1 *\r\n")
    suite.add("10_format", "tabs", "4\tabcadef\n-1\t*\n")

    suite.add("11_state", "same_case_twice",
              case_text(3, "abcabc") * 2 + "-1 *\n")
    suite.add("11_state", "mixed_blocks",
              case_text(0, "abc") + case_text(5, "abc") + case_text(0, "abc") + "-1 *\n")

    suite.add("12_numeric", "max_budget", case_text(1000, "y" * 1200) + "-1 *\n")
    suite.add("12_numeric", "zero_budget", case_text(0, "m" * 1200) + "-1 *\n")

    suite.add("13_long_run", "repeated_maximum",
              "".join(case_text(700, "".join(ALPHABET[(i * 5) % 26] for i in range(1200)))
                      for _ in range(3)) + "-1 *\n")

    suite.add("14_extreme", "combined_maxima",
              "".join(case_text(1000, "".join(ALPHABET[(i * 3) % 26] for i in range(1200)))
                      for _ in range(2)) + "-1 *\n")

    suite.add("15_envelope", "no_trailing_newline",
              "4 abcadef\n-1 *".rstrip("\n"), raw=True)
    suite.add("15_envelope", "leading_zeros", "0004 abcadef\n-1 *\n")
    suite.add("15_envelope", "one_token_per_line", "4\nabcadef\n-1\n*\n")
    suite.add("15_envelope", "crlf_tabs", "4\tabcadef\r\n-1\t*\r\n")
    suite.add("15_envelope", "many_blank_lines", "\n\n\n4 abcadef\n\n\n-1 *\n\n")

    suite.add("17_memory", "maximum_word_memory",
              case_text(999, "".join(ALPHABET[(i * 13) % 26] for i in range(1200))) + "-1 *\n")

    suite.skip("16_recursion",
               "the solution builds the answer iteratively; there is no recursive call")
    suite.skip("18_precision",
               "all costs are small non-negative integers; there is no floating point")
    suite.skip("19_collision",
               "the solution scans an array of edit distances; no hash container is involved")
    suite.skip("20_heuristic_trap",
               "the greedy choice is justified by an exact lower bound, so no trap exists")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
