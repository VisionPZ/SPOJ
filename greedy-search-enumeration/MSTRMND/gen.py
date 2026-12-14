#!/usr/bin/env python3
import itertools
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

CODES = list(itertools.product(range(1, 7), repeat=4))


def score(guess, secret):
    result = [-1, -1, -1, -1]
    used = [False, False, False, False]
    for index in range(4):
        if guess[index] == secret[index]:
            result[index] = 1
            used[index] = True
    for index in range(4):
        if result[index] == 1:
            continue
        for other in range(4):
            if not used[other] and secret[other] == guess[index]:
                result[index] = 0
                used[other] = True
                break
    return tuple(result)


def exact_count(guess, candidate):
    return sum(1 for index in range(4) if guess[index] == candidate[index])


def white_count(guess, candidate):
    shared = 0
    for color in range(1, 7):
        shared += min(guess.count(color), candidate.count(color))
    return shared - exact_count(guess, candidate)


def matches_counts(guess, feedback, candidate):
    exact_feedback = sum(1 for value in feedback if value == 1)
    white_feedback = sum(1 for value in feedback if value == 0)
    for index in range(4):
        if feedback[index] == 1 and candidate[index] != guess[index]:
            return False
    if exact_count(guess, candidate) != exact_feedback:
        return False
    return white_count(guess, candidate) == white_feedback


def matches_exact(guess, feedback, candidate):
    return all(feedback[index] != 1 or candidate[index] == guess[index]
               for index in range(4))


def refine(guess, feedback, candidates):
    remaining = [c for c in candidates if matches_counts(guess, feedback, c)]
    if not remaining:
        remaining = [c for c in candidates if matches_exact(guess, feedback, c)]
    if not remaining:
        remaining = [c for c in CODES if c != guess]
    return remaining


def interaction(secret):
    candidates = list(CODES)
    guesses = []
    feedback = []
    for _ in range(10):
        guess = candidates[0]
        guesses.append(guess)
        answer = score(guess, secret)
        feedback.append(answer)
        if answer == (1, 1, 1, 1):
            break
        candidates = refine(guess, answer, candidates)
    return feedback, guesses


def feedback_text(feedback):
    return "".join(" ".join(str(value) for value in line) + "\n" for line in feedback)


def guesses_text(guesses):
    return "".join(" ".join(str(value) for value in guess) + "\n" for guess in guesses)


def oracle(text):
    candidates = list(CODES)
    guesses = []
    lines = [line.split() for line in text.splitlines() if line.split()]
    for tokens in lines[:10]:
        guess = candidates[0]
        guesses.append(guess)
        feedback = tuple(int(token) for token in tokens)
        if feedback == (1, 1, 1, 1):
            break
        candidates = refine(guess, feedback, candidates)
    return guesses_text(guesses)


stats = {}
for secret in CODES:
    feedback, guesses = interaction(secret)
    stats[secret] = (len(guesses), len(feedback_text(feedback)),
                     len(guesses_text(guesses)))
assert max(value[0] for value in stats.values()) <= 10

MAX_INPUT = max(value[1] for value in stats.values())
MAX_OUTPUT = max(value[2] for value in stats.values())

suite = Suite("MSTRMND", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT, max_output_bytes=MAX_OUTPUT)
used = set()


def add_document(cls, label, text, expected, raw=False):
    assert oracle(text) == expected, (cls, label)
    suite.add(cls, label, text, expected=expected, raw=raw)


def add_secret(cls, label, secret):
    if secret in used:
        return False
    used.add(secret)
    feedback, guesses = interaction(secret)
    add_document(cls, label, feedback_text(feedback), guesses_text(guesses))
    return True


def pick(cls, label, key):
    secret = max((candidate for candidate in CODES if candidate not in used),
                 key=key)
    add_secret(cls, label, secret)
    return secret


SAMPLE_SECRET = (1, 1, 6, 2)
sample_feedback, sample_guesses = interaction(SAMPLE_SECRET)
assert oracle(feedback_text(sample_feedback)) == guesses_text(sample_guesses)
suite.sample(feedback_text(sample_feedback))
used.add(SAMPLE_SECRET)

pick("08_max_input", "widest_feedback", lambda s: stats[s][1])
pick("09_max_output", "widest_guesses", lambda s: stats[s][2])

for index, secret in enumerate(itertools.product(range(1, 4), repeat=4)):
    if secret in used:
        continue
    used.add(secret)
    feedback, guesses = interaction(secret)
    suite.add("07_exhaustive", f"g{index:03d}", feedback_text(feedback),
              expected=guesses_text(guesses))

for secret in [(6, 6, 6, 6), (4, 4, 4, 4), (6, 6, 6, 5), (5, 5, 6, 6)]:
    add_secret("02_tiny", f"t{secret[0]}{secret[1]}{secret[2]}{secret[3]}", secret)
for secret in [(1, 1, 1, 6), (6, 1, 1, 1), (1, 6, 6, 6), (6, 6, 6, 1)]:
    add_secret("03_boundary", f"b{secret[0]}{secret[1]}{secret[2]}{secret[3]}", secret)
for secret in [(4, 3, 2, 1), (1, 3, 5, 2), (2, 4, 6, 3), (5, 2, 5, 2), (3, 4, 3, 4)]:
    add_secret("04_structured", f"s{secret[0]}{secret[1]}{secret[2]}{secret[3]}", secret)
for index in range(5):
    pick("05_adversarial", f"hard{index}", lambda s: stats[s][0])


def random_block(rng, _count):
    while True:
        secret = rng.choice(CODES)
        if secret not in used:
            break
    used.add(secret)
    feedback, guesses = interaction(secret)
    text = feedback_text(feedback)
    assert oracle(text) == guesses_text(guesses)
    return text


suite.random_cases(random_block, seeds=32)

FORMAT_SECRET = max((candidate for candidate in CODES if candidate not in used),
                    key=lambda s: stats[s][1])
feedback, guesses = interaction(FORMAT_SECRET)
lines = [" ".join(str(value) for value in line) for line in feedback]
expected_guesses = guesses_text(guesses)
suite.add("10_format", "tabs",
          "\n".join("\t".join(str(value) for value in line)
                    for line in feedback) + "\n", expected=expected_guesses)
suite.add("10_format", "double_spaces",
          "\n".join("  ".join(str(value) for value in line)
                    for line in feedback) + "\n", expected=expected_guesses)
suite.add("10_format", "crlf", "\r\n".join(lines) + "\r\n",
          expected=expected_guesses)
suite.add("10_format", "indented",
          "\n".join("  " + line + "   " for line in lines) + "\n",
          expected=expected_guesses)


def two_games(label, first, second):
    feedback_a, guesses_a = interaction(first)
    feedback_b, _ = interaction(second)
    text = feedback_text(feedback_a) + feedback_text(feedback_b)
    expected = guesses_text(guesses_a)
    assert oracle(text) == expected
    suite.add("11_state", label, text, expected=expected)


two_games("second_game_ignored", (4, 4, 1, 1), (2, 5, 3, 6))
two_games("same_game_twice", (5, 1, 3, 2), (5, 1, 3, 2))


def miss_count(secret):
    return sum(1 for line in interaction(secret)[0] for value in line if value == -1)


def zero_count(secret):
    return sum(1 for line in interaction(secret)[0] for value in line if value == 0)


pick("12_numeric", "most_misses", miss_count)
pick("12_numeric", "most_whites", zero_count)
pick("13_long_run", "six_rounds", lambda s: stats[s][0])
pick("14_extreme", "combined_maxima", lambda s: stats[s][1] + stats[s][2])

ENVELOPE_SECRET = max((candidate for candidate in CODES if candidate not in used),
                      key=lambda s: stats[s][1])
feedback, guesses = interaction(ENVELOPE_SECRET)
lines = [" ".join(str(value) for value in line) for line in feedback]
expected_guesses = guesses_text(guesses)
suite.add("15_envelope", "no_final_newline", "\n".join(lines),
          expected=expected_guesses, raw=True)
suite.add("15_envelope", "blank_lines", "\n\n".join(lines) + "\n\n",
          expected=expected_guesses, raw=True)
suite.add("15_envelope", "leading_blank", "\n\n" + "\n".join(lines) + "\n",
          expected=expected_guesses, raw=True)
suite.add("15_envelope", "trailing_spaces",
          "\n".join(line + " " for line in lines) + "\n",
          expected=expected_guesses, raw=True)

suite.skip("16_recursion", "the protocol is a flat loop of at most ten rounds with no recursive structure")


def first_branch(secret):
    guess = CODES[0]
    feedback = score(guess, secret)
    return sum(1 for candidate in CODES if matches_counts(guess, feedback, candidate))


pick("17_memory", "largest_branch", first_branch)
suite.skip("18_precision", "every value is a small integer from -1 to 1 with no rounding or floating point")
suite.skip("19_collision", "the solver uses plain vectors and elementwise comparison, not hashing")
pick("20_heuristic_trap", "sixth_round", lambda s: stats[s][0])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
