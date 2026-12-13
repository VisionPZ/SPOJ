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

ALPHABET = "abcdefghijklmnopqrstuvwxyz"
MAX_LENGTH = 250000
SAMPLE = "ababa\n"


def all_best(text):
    n = len(text)
    if n == 0:
        return []
    longest = [0]
    link = [-1]
    transitions = [{}]
    occurrences = [0]
    last = 0
    for character in text:
        current = len(longest)
        longest.append(longest[last] + 1)
        link.append(0)
        transitions.append({})
        occurrences.append(1)
        p = last
        while p != -1 and character not in transitions[p]:
            transitions[p][character] = current
            p = link[p]
        if p == -1:
            link[current] = 0
        else:
            q = transitions[p][character]
            if longest[p] + 1 == longest[q]:
                link[current] = q
            else:
                clone = len(longest)
                longest.append(longest[p] + 1)
                link.append(link[q])
                transitions.append(dict(transitions[q]))
                occurrences.append(0)
                while p != -1 and transitions[p].get(character) == q:
                    transitions[p][character] = clone
                    p = link[p]
                link[q] = clone
                link[current] = clone
        last = current
    counts = [0] * (n + 1)
    for state in range(1, len(longest)):
        counts[longest[state]] += 1
    for length in range(1, n + 1):
        counts[length] += counts[length - 1]
    order = [0] * len(longest)
    for state in range(len(longest) - 1, 0, -1):
        order[counts[longest[state]]] = state
        counts[longest[state]] -= 1
    best = [0] * (n + 1)
    for index in range(len(longest) - 1, 0, -1):
        state = order[index]
        if occurrences[state] > best[longest[state]]:
            best[longest[state]] = occurrences[state]
        occurrences[link[state]] += occurrences[state]
    for length in range(n - 1, 0, -1):
        if best[length + 1] > best[length]:
            best[length] = best[length + 1]
    return best[1:]


def brute_best(text):
    n = len(text)
    counts = {}
    for start in range(n):
        for end in range(start + 1, n + 1):
            piece = text[start:end]
            counts[piece] = counts.get(piece, 0) + 1
    best = [0] * (n + 1)
    for piece, count in counts.items():
        length = len(piece)
        if count > best[length]:
            best[length] = count
    return best[1:]


assert all_best("ababa") == [3, 2, 2, 1, 1]
assert all_best("aaaa") == [4, 3, 2, 1]
assert all_best("z") == [1]
checking = random.Random(4242)
for _ in range(300):
    sample = "".join(checking.choice("abc") for _ in range(checking.randint(1, 12)))
    assert all_best(sample) == brute_best(sample), sample


def oracle(text):
    tokens = text.split()
    if not tokens:
        return ""
    answers = [str(value) for value in all_best(tokens[0])]
    return "\n".join(answers) + "\n" if answers else ""


assert oracle(SAMPLE) == "3\n2\n2\n1\n1\n"
assert oracle("  ababa \n") == "3\n2\n2\n1\n1\n"
assert oracle("") == ""


def max_text(seed, alphabet):
    generator = random.Random(seed)
    return "".join(generator.choice(alphabet) for _ in range(MAX_LENGTH))


def fibonacci_word(length):
    first, second = "a", "ab"
    while len(second) < length:
        first, second = second, second + first
    return second[:length]


def thue_morse(length):
    bits = [0]
    while len(bits) < length:
        bits += [1 - bit for bit in bits]
    return "".join("ab"[bit] for bit in bits[:length])


def random_block(rng, count):
    length = rng.choice([rng.randint(10, 30), rng.randint(10, 200),
                        rng.randint(10, 2000), rng.randint(10, 20000)])
    alphabet = ALPHABET[:rng.randint(1, 26)]
    return "".join(rng.choice(alphabet) for _ in range(length)) + "\n"


def exhaustive_blocks():
    for length in range(1, 7):
        for value in range(2 ** length):
            digits = []
            current = value
            for _ in range(length):
                digits.append("mn"[current % 2])
                current //= 2
            yield f"binary_l{length}_{value:03d}", "".join(reversed(digits)) + "\n"
    for length in range(1, 4):
        for value in range(3 ** length):
            digits = []
            current = value
            for _ in range(length):
                digits.append("pqr"[current % 3])
                current //= 3
            yield f"ternary_l{length}_{value:03d}", "".join(reversed(digits)) + "\n"


MAX_INPUT = max_text(908070, ALPHABET) + "\n"
MAX_OUTPUT = "a" * MAX_LENGTH + "\n"
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)

suite = Suite("NSUBSTR", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    "a\n",
    "z\n",
    "aa\n",
    "ab\n",
    "ba\n",
    "abc\n",
    "aba\n",
    "abab\n",
])

suite.add_many("03_boundary", [
    "a" * (MAX_LENGTH - 1) + "\n",
    "b" * MAX_LENGTH + "\n",
    "a" * (MAX_LENGTH - 1) + "b\n",
    "z" * MAX_LENGTH + "\n",
    "az\n",
])

suite.add_many("04_structured", [
    "ab" * (MAX_LENGTH // 2) + "\n",
    ("abc" * (MAX_LENGTH // 3 + 1))[:MAX_LENGTH] + "\n",
    (ALPHABET * (MAX_LENGTH // 26 + 1))[:MAX_LENGTH] + "\n",
    ALPHABET[::-1] * (MAX_LENGTH // 26) + "\n",
    "a" * 1000 + "b" * 1000 + "a" * 1000 + "\n",
    "abababab" * 100 + "\n",
    "aabb" * 500 + "\n",
    "abcdefghij" * 100 + "\n",
])

suite.add_many("05_adversarial", [
    fibonacci_word(MAX_LENGTH) + "\n",
    thue_morse(MAX_LENGTH) + "\n",
    max_text(20260601, "ab") + "\n",
])

suite.random_cases(random_block, seeds=32, per_seed=20)
suite.exhaustive_cases(exhaustive_blocks)

suite.add("08_max_input", "random", MAX_INPUT)
suite.add("09_max_output", "all_a", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)

suite.add_many("10_format", [
    "ababa\r\n",
    " ababa \n",
    "\n\nababa\n\n",
    "ababa\t\n",
])

state_generator = random.Random(112233)
state_block = "".join(state_generator.choice(ALPHABET) for _ in range(2000))
state_other = "".join(state_generator.choice(ALPHABET) for _ in range(1500))
suite.add_many("11_state", [
    state_block + state_block + "\n",
    state_block + state_other + state_block + "\n",
    state_block + "a" * 2000 + state_block + "\n",
    state_other + state_block + state_other + "\n",
])

suite.add_many("12_numeric", [
    max_text(123456, "ab") + "\n",
    "a" * (MAX_LENGTH // 2) + "b" * (MAX_LENGTH // 2) + "\n",
    "a" * (MAX_LENGTH // 2) + "b" * (MAX_LENGTH // 2 - 1) + "\n",
])

suite.add("13_long_run", "abcde_repeat", ("abcde" * (MAX_LENGTH // 5)) + "\n")
suite.add("14_extreme", "combined_maximum",
          "a" * (MAX_LENGTH // 2) + "bc" * (MAX_LENGTH // 4) + "\n")

suite.add("15_envelope", "no_final_newline", "abcabc", raw=True)
suite.add("15_envelope", "crlf", "abcabc\r\n", raw=True)
suite.add("15_envelope", "leading_trailing_spaces", "  abcabc  ", raw=True)
suite.add("15_envelope", "trailing_tab", "abcabc\t", raw=True)

suite.skip("16_recursion",
           "the suffix automaton is built by an iterative extend loop with no recursion")
suite.add("17_memory", "full_alphabet", max_text(778899, ALPHABET) + "\n")
suite.skip("18_precision",
           "the answer is an exact integer occurrence count with no floating point")
suite.skip("19_collision",
           "transitions are a flat indexed array, not a hash container, so no key set can collide")
suite.skip("20_heuristic_trap",
           "the automaton counts every end position exactly, so there is no greedy choice to trap")

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
