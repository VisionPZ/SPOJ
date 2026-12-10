#!/usr/bin/env python3
import itertools
import math
import random
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

FREE = 0
UP = 1
DOWN = 2


def build_counter(word):
    counts = [0] * 26
    for character in word:
        counts[ord(character) - 97] += 1

    @lru_cache(maxsize=None)
    def count(state, last, direction):
        if sum(state) == 0:
            return 1
        total = 0
        for letter in range(26):
            remaining = state[letter]
            if remaining == 0:
                continue
            if direction == UP and letter <= last:
                continue
            if direction == DOWN and letter >= last:
                continue
            if direction == FREE and last >= 0 and letter == last:
                continue
            if last < 0:
                next_direction = FREE
            elif direction == FREE:
                next_direction = DOWN if letter > last else UP
            else:
                next_direction = UP if direction == DOWN else DOWN
            next_state = state[:letter] + (remaining - 1,) + state[letter + 1:]
            total += count(next_state, letter, next_direction)
        return total

    return count


def start_state(word):
    counts = [0] * 26
    for character in word:
        counts[ord(character) - 97] += 1
    return tuple(counts)


def total_with(counter, word):
    return counter(start_state(word), -1, FREE)


def total_zigzags(word):
    return total_with(build_counter(word), word)


def unrank_with(counter, word, rank):
    state = start_state(word)
    result = []
    last = -1
    direction = FREE
    remaining_total = rank
    for position in range(len(word)):
        for letter in range(26):
            remaining = state[letter]
            if remaining == 0:
                continue
            if direction == UP and letter <= last:
                continue
            if direction == DOWN and letter >= last:
                continue
            if direction == FREE and last >= 0 and letter == last:
                continue
            if last < 0:
                next_direction = FREE
            elif direction == FREE:
                next_direction = DOWN if letter > last else UP
            else:
                next_direction = UP if direction == DOWN else DOWN
            next_state = state[:letter] + (remaining - 1,) + state[letter + 1:]
            branch = counter(next_state, letter, next_direction)
            if remaining_total > branch:
                remaining_total -= branch
            else:
                result.append(chr(97 + letter))
                state = next_state
                last = letter
                direction = next_direction
                break
        else:
            raise ValueError(f"rank {rank} beyond total for {word}")
    return "".join(result)


def unrank(word, rank):
    return unrank_with(build_counter(word), word, rank)


def zigzag(word):
    if len(word) <= 1:
        return True
    steps = []
    for index in range(len(word) - 1):
        if word[index] == word[index + 1]:
            return False
        steps.append(word[index] < word[index + 1])
    return all(steps[index] != steps[index - 1] for index in range(1, len(steps)))


def oracle(text):
    answers = []
    for line in text.splitlines():
        parts = line.split()
        if not parts:
            continue
        word = parts[0]
        divisor = int(parts[1])
        counter = build_counter(word)
        total = total_with(counter, word)
        rank = divisor
        while rank <= total:
            answers.append(unrank_with(counter, word, rank))
            rank += divisor
        answers.append(str(total))
        answers.append("")
    return "\n".join(answers) + "\n" if answers else ""


SAMPLE = "j 1\nabc 2\naaabc 1\naaabb 2\naaaaaaaaaaaaaaaaabbbbbbbbbbbbbbbcccdd 123456\naaaaaaaaabbbbbbbbbcccccccccddddddddd 1000000000\n"
SAMPLE_OUT = "j\n1\n\nbac\ncab\n4\n\nabaca\nacaba\n2\n\n1\n\n"
assert oracle(SAMPLE).startswith(SAMPLE_OUT)
assert oracle("abc 1\n") == "acb\nbac\nbca\ncab\n4\n\n"
assert oracle("aabcc 1\n") == "acacb\nacbca\nbacac\nbcaca\ncabac\ncacab\n6\n\n"
assert zigzag("acb") and not zigzag("abc")
checker = random.Random(20270000)
for _ in range(120):
    length = checker.randint(1, 7)
    word = "".join(sorted(checker.choice("abcd") for _ in range(length)))
    ordered = sorted(set("".join(items) for items in itertools.permutations(word)))
    good = [item for item in ordered if zigzag(item)]
    assert total_zigzags(word) == len(good)
    divisor = checker.randint(1, 5)
    selected = [item for position, item in enumerate(good, 1)
                if position % divisor == 0]
    for position, item in zip(range(divisor, total_zigzags(word) + 1, divisor), selected):
        assert unrank(word, position) == item


def format_case(word, divisor):
    return f"{word} {divisor}\n"


def count_for(word):
    return total_zigzags(word)


def safe_divisor(word, rng):
    total = count_for(word)
    limit = 360
    if total <= limit:
        return 1
    return max(rng.randint(1, max(1, total // 40)), math.ceil(total / limit))


def random_word(rng, length):
    letters = "abcde"[:rng.randint(2, 5)]
    return "".join(sorted(rng.choice(letters) for _ in range(length)))


def random_block(rng, per_seed):
    cases = []
    for _ in range(15):
        word = random_word(rng, rng.randint(1, 12))
        cases.append((word, safe_divisor(word, rng)))
    return "".join(format_case(word, divisor) for word, divisor in cases)


def exhaustive_blocks():
    blocks = []
    seen = set()
    reserved = {("a", 1), ("j", 1), ("j", 2), ("ab", 1), ("aa", 1)}
    for length in range(1, 4):
        for letters in itertools.product("abc", repeat=length):
            word = "".join(sorted(letters))
            for divisor in (1, 2):
                if (word, divisor) in reserved or (word, divisor) in seen:
                    continue
                if word[0] == "c" and (length, divisor) != (3, 1):
                    continue
                seen.add((word, divisor))
                label = f"w{word}d{divisor}"
                blocks.append((label, format_case(word, divisor)))
    return blocks


sample_cases = [
    ("j", 1), ("abc", 2), ("aaabc", 1), ("aaabb", 2),
    ("aaaaaaaaaaaaaaaaabbbbbbbbbbbbbbbcccdd", 123456),
    ("aaaaaaaaabbbbbbbbbcccccccccddddddddd", 1000000000),
]
assert "".join(format_case(word, divisor) for word, divisor in sample_cases) == SAMPLE

big_words = [
    ("a" * 32 + "b" * 20 + "c" * 12, 1),
    ("a" * 32 + "b" * 16 + "c" * 16, 1),
    ("a" * 24 + "b" * 20 + "c" * 20, 1),
    ("a" * 32 + "b" * 24 + "c" * 8, 1),
    ("a" * 28 + "b" * 20 + "c" * 16, 1),
    ("a" * 22 + "b" * 21 + "c" * 21, 1),
]
max_rng = random.Random(20270001)
max_cases = []
for word, divisor in big_words:
    max_cases.append((word, safe_divisor(word, max_rng)))
for _ in range(9):
    word = "".join(sorted("a" * max_rng.randint(18, 30) +
                          "b" * max_rng.randint(14, 24) +
                          "c" * max_rng.randint(4, 20)))
    if len(word) > 64:
        word = word[:64]
    max_cases.append((word, safe_divisor(word, max_rng)))
max_input_text = "".join(format_case(word, divisor) for word, divisor in max_cases)

output_word = "a" * 32 + "b" * 16 + "c" * 16
output_total = total_zigzags(output_word)
output_divisor = math.ceil(output_total / 360)
output_text = format_case(output_word, output_divisor)
output_expected = oracle(output_text)
assert len(output_expected.splitlines()) <= 365

suite = Suite("ZZPERM2", oracle, ROOT, level=2,
              max_input_bytes=len(max_input_text.encode()),
              max_output_bytes=len(output_expected.encode()))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    "a 1\n",
    "j 1\n",
    "j 2\n",
    "ab 1\n",
    "aa 1\n",
])

suite.add_many("03_boundary", [
    "a 1000000000\n",
    "zz 1\n",
    "a" * 64 + " 1000000000\n",
    "ab 1000000000\n",
    "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaabbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb 999999999\n",
])

structured_rng = random.Random(20270003)
structured_words = [
    "a" * 32 + "b" * 32,
    "a" * 21 + "b" * 21 + "c" * 22,
    "abcdefghijkl",
    "a" * 63 + "b",
    "a" * 32 + "b" * 31 + "c",
    "ab" * 32,
]
structured = [format_case(word, safe_divisor(word, structured_rng))
              for word in structured_words]
suite.add_many("04_structured", structured)

adversarial_rng = random.Random(20270002)
adversarial_words = [
    "a" * 32 + "b" * 20 + "c" * 12,
    "a" * 32 + "b" * 20 + "c" * 12,
    "a" * 32 + "b" * 20 + "c" * 12,
    "a" * 24 + "b" * 20 + "c" * 20,
]
adversarial = []
for word in adversarial_words:
    divisor = safe_divisor(word, adversarial_rng)
    while any(format_case(word, divisor) == existing for existing in adversarial):
        divisor += 1
    adversarial.append(format_case(word, divisor))
suite.add_many("05_adversarial", adversarial)

for seed in range(32):
    rng = random.Random(20265000 + seed * 7919)
    suite.add("06_random", f"s{seed:02d}", random_block(rng, 200), seed=seed)

suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "fifteen_words", max_input_text)
suite.add("09_max_output", "many_ranks", output_text)

suite.add_many("10_format", [
    SAMPLE.replace("\n", "\r\n"),
    "\n\n" + SAMPLE.replace("\n", "\n\n"),
    "\n".join("  " + line + "   " for line in SAMPLE.splitlines()) + "\n",
])

suite.add_many("11_state", [
    SAMPLE + SAMPLE,
    "abc 1\nabc 1\nabc 1\n",
    "aaabb 1\naaabb 2\naaabb 1\n",
])

numeric_rng = random.Random(20270004)
suite.add_many("12_numeric", [
    format_case("abcdefghijkl", safe_divisor("abcdefghijkl", numeric_rng)),
    format_case("a" * 32 + "b" * 20 + "c" * 12,
                safe_divisor("a" * 32 + "b" * 20 + "c" * 12, numeric_rng)),
    format_case("a" * 32 + "b" * 16 + "c" * 16, 1000000000),
])

long_cases = []
for _ in range(15):
    word = "".join(sorted("a" * max_rng.randint(18, 30) +
                          "b" * max_rng.randint(14, 24) +
                          "c" * max_rng.randint(4, 20)))
    long_cases.append((word[:64], safe_divisor(word[:64], max_rng)))
suite.add("13_long_run", "fifteen_big",
          "".join(format_case(word, divisor) for word, divisor in long_cases))
extreme_cases = [(word, safe_divisor(word, max_rng)) for word, _ in big_words]
extreme_cases += long_cases[:9]
suite.add("14_extreme", "fifteen_max",
          "".join(format_case(word, divisor) for word, divisor in extreme_cases))

suite.add("15_envelope", "no_final_newline", SAMPLE.rstrip("\n"), raw=True)
suite.add("15_envelope", "crlf_no_final_newline",
          SAMPLE.rstrip("\n").replace("\n", "\r\n"), raw=True)
suite.add("15_envelope", "tabs_no_final_newline",
          SAMPLE.rstrip("\n").replace(" ", "\t"), raw=True)
suite.add("15_envelope", "huge_leading_zeros",
          "j 0000000000000001\n", raw=True)

suite.add("17_memory", "full_word", format_case("a" * 22 + "b" * 21 + "c" * 21, safe_divisor("a" * 22 + "b" * 21 + "c" * 21, max_rng)))

suite.skip("16_recursion",
           "The counting recursion follows the word length, capped at sixty-four letters by the statement, far below any stack limit.")
suite.skip("18_precision",
           "Ranks, divisors and permutation totals are all integers; the statement has no floating-point quantity.")
suite.skip("19_collision",
           "Memo keys are packed count-vector states derived from the input word, not user-chosen hash keys; no adversarial key family exists.")
suite.skip("20_heuristic_trap",
           "Both counting and unranking enumerate the exact recurrence without a greedy or approximate choice.")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
