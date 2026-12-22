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

CODE = "MGLAR10"
SAMPLE = """6
plant
ant
cant
decant
deca
an
2
supercalifragilisticexpialidocious
rag
0
"""


def case_answer(strings):
    by_length = {}
    for text in strings:
        by_length.setdefault(len(text), []).append(text)
    buckets = {}
    highest = 0
    answer = 0
    for length in sorted(by_length):
        pending = []
        for text in by_length[length]:
            best = 0
            for value in range(highest, 0, -1):
                if value <= best:
                    break
                for other in buckets.get(value, ()):
                    if other in text:
                        best = value
                        break
            current = best + 1
            if current > answer:
                answer = current
            pending.append((current, text))
        for current, text in pending:
            buckets.setdefault(current, []).append(text)
            if current > highest:
                highest = current
    return answer


def brute_answer(strings):
    values = {}
    answer = 0
    for text in sorted(strings, key=len):
        best = 0
        for other, value in values.items():
            if value > best and other in text:
                best = value
        values[text] = best + 1
        if best + 1 > answer:
            answer = best + 1
    return answer


def oracle(text):
    tokens = text.split()
    cursor = 0
    lines = []
    while cursor < len(tokens):
        count = int(tokens[cursor])
        cursor += 1
        if count == 0:
            break
        strings = tokens[cursor:cursor + count]
        cursor += count
        lines.append(str(case_answer(strings)))
    if not lines:
        return ""
    return "\n".join(lines) + "\n"


def case_text(strings):
    return f"{len(strings)}\n" + "\n".join(strings) + "\n"


def single(strings):
    return case_text(strings) + "0\n"


def many(cases):
    return "".join(case_text(strings) for strings in cases) + "0\n"


def distinct_strings(rng, count, length, alphabet="abcdefghijklmnopqrstuvwxyz"):
    seen = set()
    result = []
    while len(result) < count:
        text = "".join(rng.choice(alphabet) for _ in range(length))
        if text in seen:
            continue
        seen.add(text)
        result.append(text)
    return result


def chain_ten():
    return ["a" * step for step in range(1, 11)]


def random_block(rng, per_seed):
    cases = []
    remaining = per_seed
    while remaining > 0:
        count = rng.randint(1, min(remaining, 60))
        alphabet = "ab" if rng.random() < 0.4 else "abcdefghijklmnopqrstuvwxyz"
        max_length = rng.choice([1, 3, 10, 40, 120])
        space = sum(len(alphabet) ** size for size in range(1, max_length + 1))
        count = min(count, space)
        seen = set()
        strings = []
        while len(strings) < count:
            text = "".join(rng.choice(alphabet) for _ in range(rng.randint(1, max_length)))
            if text in seen:
                continue
            seen.add(text)
            strings.append(text)
        cases.append(strings)
        remaining -= count
    return many(cases)


def exhaustive_inputs():
    pool = ["a", "b", "aa", "ab", "ba", "bb", "aaa", "aab"]
    subsets = []
    for mask in range(1, 1 << len(pool)):
        subsets.append([pool[index] for index in range(len(pool)) if (mask >> index) & 1])
    for start in range(0, len(subsets), 64):
        yield f"chunk_{start:03d}", many(subsets[start:start + 64])


def main():
    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=1000000, max_output_bytes=30000)

    assert oracle(SAMPLE) == "4\n2\n"
    assert case_answer(["plant", "ant", "cant", "decant", "deca", "an"]) == 4
    assert case_answer(["supercalifragilisticexpialidocious", "rag"]) == 2
    assert case_answer(["a", "aa", "bcd", "aabcd"]) == 3
    for seed in range(80):
        rng = random.Random(seed)
        pool = set()
        while len(pool) < 12:
            pool.add("".join(rng.choice("ab") for _ in range(rng.randint(1, 5))))
        strings = sorted(pool)
        assert case_answer(strings) == brute_answer(strings), strings

    suite.sample(SAMPLE)

    suite.add("02_tiny", "single_letter", single(["a"]))
    suite.add("02_tiny", "two_letters", single(["a", "b"]))
    suite.add("02_tiny", "single_z", single(["z"]))
    suite.add("02_tiny", "terminator_only", "0\n", raw=True)

    suite.add("03_boundary", "max_length_single", single(["a" * 1000]))
    suite.add("03_boundary", "max_count_short",
              single(distinct_strings(random.Random(9), 10000, 3)))
    suite.add("03_boundary", "one_below_max_length", single(["a" * 999]))
    suite.add("03_boundary", "max_length_z", single(["z" * 1000]))

    suite.add("04_structured", "nested_prefixes", single(["a", "ab", "abc", "abcd", "abcde"]))
    suite.add("04_structured", "reverse_nested", single(["abcde", "abcd", "abc", "ab", "a"]))
    suite.add("04_structured", "equal_length_set",
              single(distinct_strings(random.Random(10), 40, 8)))
    suite.add("04_structured", "clustered_by_letter",
              single(["a", "aa", "b", "bb", "c", "cc", "ab", "bc", "ac"]))
    suite.add("04_structured", "duplicate_strings", single(["abc"] * 5))

    suite.add("05_adversarial", "chain_of_thousand",
              single(["a" * step for step in range(1, 1001)]))
    suite.add("05_adversarial", "shared_prefix_family",
              single([("a" * 999) + chr(98 + index % 25) for index in range(25)]
                     + ["a" * 500 + "b" * 500, "a" * 999]))
    suite.add("05_adversarial", "alternating_windows",
              single(["ab" * 500, "ba" * 499 + "b", "ab" * 499 + "a"]))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    suite.add("08_max_input", "ten_thousand_hundreds",
              single(distinct_strings(random.Random(90210), 10000, 100)))

    suite.add("09_max_output", "ten_thousand_answers",
              many([chain_ten() for _ in range(10000)]))

    suite.add("10_format", "extra_spaces", " 3 \n ab \n b \n abc \n 0 \n")
    suite.add("10_format", "tabs", "3\tab\tb\tabc\t0\t")
    suite.add("10_format", "carriage_returns", "3\r\nab\r\nb\r\nabc\r\n0\r\n")
    suite.add("10_format", "blank_lines", "\n3\n\nab\n\nb\nabc\n\n0\n\n")
    suite.add("10_format", "repeated_cases", many([["a", "aa"], ["a", "aa"]]))

    suite.add("11_state", "same_case_twice", many([chain_ten(), chain_ten()]))
    suite.add("11_state", "mixed_blocks",
              many([["a" * step for step in range(1, 50)],
                    distinct_strings(random.Random(6), 30, 10),
                    ["a" * step for step in range(1, 50)]]))

    suite.add("12_numeric", "max_chain_b", single(["b" * step for step in range(1, 1001)]))
    suite.add("12_numeric", "answer_one", single(distinct_strings(random.Random(8), 100, 10)))
    suite.add("12_numeric", "deep_fail_links",
              single(["ab" * step for step in range(1, 200)] + ["b" * 400]))

    suite.add("13_long_run", "two_large_cases",
              many([distinct_strings(random.Random(1), 5000, 100),
                    ["a" * step for step in range(1, 1001)]]))

    extreme = []
    long_group = distinct_strings(random.Random(7), 9900, 100)
    long_group.append("b" * 1000)
    extreme.append(long_group + ["a" * step for step in range(1, 21)])
    extreme.extend(chain_ten() for _ in range(50))
    suite.add("14_extreme", "combined_maxima", many(extreme))

    suite.add("15_envelope", "no_trailing_newline", "2\nab\na", raw=True)
    suite.add("15_envelope", "huge_token_no_newline", "1\n" + "a" * 1000, raw=True)
    suite.add("15_envelope", "leading_zero_count", "03\nab\nb\nabc\n0\n")
    suite.add("15_envelope", "trailing_spaces", "2\nab\nb\n0\n   ", raw=True)
    suite.add("15_envelope", "crlf_tabs", "1\r\nab\r\n0\r\n", raw=True)
    suite.add("15_envelope", "blank_only_separators", "\n\n2\n\nab\n\nb\n\n0\n\n")

    suite.add("17_memory", "million_nodes_binary",
              single(distinct_strings(random.Random(3), 10000, 100, "ab")))

    suite.add("20_heuristic_trap", "longest_is_not_best", single(["a", "aa", "bcd", "aabcd"]))

    suite.skip("16_recursion",
               "the automaton runs in a flat BFS queue, and the statement caps a string at 1000 letters")
    suite.skip("18_precision",
               "the program counts chain lengths with exact integers; the statement has no floating point")
    suite.skip("19_collision",
               "the automaton stores transitions in a dense indexed array; no hash container is used")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
