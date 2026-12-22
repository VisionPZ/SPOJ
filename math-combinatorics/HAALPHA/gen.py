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

CODE = "HAALPHA"
MOD = 10009
ALPHABET = "abcdefghijklmnopqrstuvwxyz"
MAX_TERM_LENGTH = 4
MAX_DEGREE = 10
MAX_WORDS = 100
MAX_WORD_LENGTH = 50
MAX_TERMS = 5
MAX_CASES = 100

SAMPLE = (
    "2\n"
    "ehw+hwww 5\n"
    "6\n"
    "where\nwhen\nwhat\nwhether\nwho\nwhose\n"
    "a+e+i+o+u 3\n"
    "4\n"
    "apple\norange\nwatermelon\nbanana\n"
)
SAMPLE_OUTPUT = "Case #1: 15 1032 7522 6864 253\nCase #2: 12 96 576\n"


def letter_counts(word):
    counts = [0] * 26
    for ch in word:
        counts[ord(ch) - 97] += 1
    return counts


def parse(text):
    tokens = text.split()
    cursor = 0
    case_count = int(tokens[cursor])
    cursor += 1
    cases = []
    for _ in range(case_count):
        expression = tokens[cursor]
        cursor += 1
        max_degree = int(tokens[cursor])
        cursor += 1
        word_count = int(tokens[cursor])
        cursor += 1
        words = tokens[cursor:cursor + word_count]
        cursor += word_count
        cases.append((expression, max_degree, words))
    return cases


def moments_for(words):
    counts = [letter_counts(word) for word in words]
    cache = {}

    def moment(letters):
        key = tuple(sorted(letters))
        if key in cache:
            return cache[key]
        total = 0
        for count in counts:
            product = 1
            for letter in key:
                product *= count[letter]
            total += product
        cache[key] = total % MOD
        return cache[key]

    return moment


def solve_case(expression, max_degree, words):
    moment = moments_for(words)
    answers = [0] * (max_degree + 1)
    for term in expression.split("+"):
        letters = [ord(ch) - 97 for ch in term]
        for degree in range(1, max_degree + 1):
            total = 0
            for assignment in itertools.product(range(degree), repeat=len(letters)):
                groups = {}
                for position, slot in enumerate(assignment):
                    groups.setdefault(slot, []).append(letters[position])
                weight = pow(len(words), degree - len(groups), MOD)
                for group in groups.values():
                    weight = weight * moment(group) % MOD
                total += weight
            answers[degree] = (answers[degree] + total) % MOD
    return answers[1:]


def brute_case(expression, max_degree, words):
    terms = [[ord(ch) - 97 for ch in term] for term in expression.split("+")]
    answers = [0] * (max_degree + 1)
    for degree in range(1, max_degree + 1):
        total = 0
        for phrase in itertools.product(words, repeat=degree):
            counts = [0] * 26
            for word in phrase:
                for ch in word:
                    counts[ord(ch) - 97] += 1
            value = 0
            for letters in terms:
                product = 1
                for letter in letters:
                    product *= counts[letter]
                value += product
            total += value
        answers[degree] = total % MOD
    return answers[1:]


def oracle(text):
    lines = []
    for index, (expression, max_degree, words) in enumerate(parse(text), 1):
        answers = solve_case(expression, max_degree, words)
        lines.append(f"Case #{index}: " + " ".join(map(str, answers)))
    return "\n".join(lines) + "\n"


def make_input(cases):
    lines = [str(len(cases))]
    for expression, max_degree, words in cases:
        lines.append(f"{expression} {max_degree}")
        lines.append(str(len(words)))
        lines.extend(words)
    return "\n".join(lines) + "\n"


def random_words(rng, count, min_length, max_length, alphabet=ALPHABET):
    words = set()
    while len(words) < count:
        length = rng.randint(min_length, max_length)
        words.add("".join(rng.choice(alphabet) for _ in range(length)))
    return sorted(words)


def a_heavy_words(count, length):
    words = set()
    index = 0
    while len(words) < count:
        suffix = ""
        value = index
        while value > 0:
            suffix = chr(97 + value % 26) + suffix
            value //= 26
        index += 1
        if len(suffix) >= length:
            words.add(suffix[:length])
        else:
            words.add("a" * (length - len(suffix)) + suffix)
    return sorted(words)


def max_input_block(rng):
    cases = []
    for _ in range(MAX_CASES):
        words = random_words(rng, MAX_WORDS, MAX_WORD_LENGTH, MAX_WORD_LENGTH)
        cases.append(("a", 1, words))
    return make_input(cases)


def max_output_block(rng):
    cases = []
    for _ in range(MAX_CASES):
        word = "".join(rng.choice(ALPHABET) for _ in range(MAX_WORD_LENGTH))
        cases.append(("a+b+c+d+e", MAX_DEGREE, [word]))
    return make_input(cases)


def long_run_block(rng):
    cases = []
    for _ in range(8):
        words = random_words(rng, MAX_WORDS, MAX_WORD_LENGTH, MAX_WORD_LENGTH)
        cases.append(("aaaa+bbbb+cccc+dddd+eeee", MAX_DEGREE, words))
    return make_input(cases)


def extreme_block(rng):
    cases = []
    for _ in range(MAX_CASES):
        words = random_words(rng, MAX_WORDS, MAX_WORD_LENGTH, MAX_WORD_LENGTH)
        cases.append(("aa+bb+cc+dd+ee", MAX_DEGREE, words))
    return make_input(cases)


def memory_block(rng):
    cases = []
    for _ in range(MAX_CASES):
        words = random_words(rng, MAX_WORDS, MAX_WORD_LENGTH, MAX_WORD_LENGTH)
        cases.append(("z+y+x+w+v", MAX_DEGREE, words))
    return make_input(cases)


def random_block(rng, per_seed):
    cases = []
    for _ in range(25):
        word_count = rng.randint(1, 8)
        words = random_words(rng, word_count, 1, 6, "abcde")
        terms = []
        for _ in range(rng.randint(1, 3)):
            length = rng.randint(1, 3)
            terms.append("".join(sorted(rng.choice("abcde") for _ in range(length))))
        cases.append(("+".join(terms), rng.randint(1, 6), words))
    return make_input(cases)


def exhaustive_inputs():
    pool = ["q", "r", "qr"]
    expressions = ["q", "qr", "q+r"]
    for size in range(1, 4):
        for subset in itertools.combinations(pool, size):
            label_words = "_".join(subset)
            for max_degree in (2, 3):
                for expression_index, expression in enumerate(expressions):
                    yield (f"{label_words}_k{max_degree}_e{expression_index}",
                           make_input([(expression, max_degree, list(subset))]))


def main():
    assert oracle(SAMPLE) == SAMPLE_OUTPUT

    rng = random.Random(4242)
    for _ in range(80):
        pool = random_words(rng, rng.randint(1, 3), 1, 3, "ab")
        terms = []
        for _ in range(rng.randint(1, 2)):
            terms.append("".join(sorted(rng.choice("ab") for _ in range(rng.randint(1, 2)))))
        expression = "+".join(terms)
        max_degree = rng.randint(1, 3)
        assert solve_case(expression, max_degree, pool) == brute_case(expression, max_degree, pool), (
            expression, max_degree, pool)

    for size in range(1, 4):
        for subset in itertools.combinations(["q", "r", "qr"], size):
            for max_degree in (2, 3):
                for expression in ["q", "qr", "q+r"]:
                    assert solve_case(expression, max_degree, list(subset)) == \
                        brute_case(expression, max_degree, list(subset))

    suite = Suite(CODE, oracle, ROOT, level=2,
                  max_input_bytes=500000, max_output_bytes=6000)

    suite.sample(SAMPLE)

    suite.add("02_tiny", "single_letter", make_input([("a", 1, ["a"])]))
    suite.add("02_tiny", "single_z", make_input([("z", 1, ["z"])]))
    suite.add("02_tiny", "two_letter_term", make_input([("aa", 1, ["a"])]))
    suite.add("02_tiny", "two_words", make_input([("ab", 2, ["a", "b"])]))

    suite.add("03_boundary", "max_degree", make_input([("m", MAX_DEGREE, ["m"])]))
    suite.add("03_boundary", "max_word_and_term",
              make_input([("aaaa", 1, ["a" * MAX_WORD_LENGTH])]))
    suite.add("03_boundary", "max_words_and_terms",
              make_input([("aaaa+bbbb+cccc+dddd+eeee", MAX_DEGREE,
                          random_words(random.Random(31), MAX_WORDS, MAX_WORD_LENGTH, MAX_WORD_LENGTH))]))
    suite.add("03_boundary", "min_word_max_term",
              make_input([("abcd", MAX_DEGREE, ["a"])]))

    suite.add("04_structured", "sorted_words",
              make_input([("abc", 4, ["a", "aa", "aaa", "aaaa"])]))
    suite.add("04_structured", "reverse_words",
              make_input([("abc", 4, ["aaaa", "aaa", "aa", "a"])]))
    suite.add("04_structured", "all_equal_letters",
              make_input([("ab", 4, ["aaaa", "aaaaa", "aaaaaa"])]))
    suite.add("04_structured", "all_distinct",
              make_input([("abc", 4, ["a", "b", "c", "d", "e", "f"])]))
    suite.add("04_structured", "alternating",
              make_input([("ab", 4, ["ab", "ba", "abab", "baba", "aabb"])]))
    suite.add("04_structured", "clustered",
              make_input([("abc", 4, ["aaa", "aab", "aba", "abb", "baa", "bab"])]))

    adversarial_words = a_heavy_words(MAX_WORDS, MAX_WORD_LENGTH)
    suite.add("05_adversarial", "a_heavy",
              make_input([("aaaa+bbbb+cccc+dddd+eeee", MAX_DEGREE, adversarial_words)]))
    suite.add("05_adversarial", "a_heavy_repeat",
              make_input([("aaaa+bbbb+cccc+dddd+eeee", MAX_DEGREE, adversarial_words)] * 3))
    suite.add("05_adversarial", "single_term_max",
              make_input([("aaaa", MAX_DEGREE, adversarial_words)]))

    suite.random_cases(random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(exhaustive_inputs)

    suite.add("08_max_input", "full", max_input_block(random.Random(101)))
    suite.add("09_max_output", "full", max_output_block(random.Random(102)))

    suite.add("10_format", "extra_spaces", "1\n  a  3 \n 2 \n a b \n")
    suite.add("10_format", "tabs", "1\n\ta\t3\n2\na\tb\n")
    suite.add("10_format", "carriage_returns", "1\r\na 3\r\n2\r\na\r\nb\r\n")
    suite.add("10_format", "blank_lines", "\n\n1\n\na 3\n\n2\na b\n\n")
    suite.add("10_format", "repeated_cases", "2\na 1\n1\na\na 1\n1\na\n")

    suite.add("11_state", "same_twice", "2\nab 2\n2\na b\nab 2\n2\na b\n")
    suite.add("11_state", "mixed_blocks", "4\nab 2\n2\na b\nab 2\n2\na b\ncd 3\n2\nc d\ncd 3\n2\nc d\n")
    suite.add("11_state", "repeat_many",
              "10\n" + "ab 2\n2\na b\n" * 10)

    suite.add("12_numeric", "max_counts",
              make_input([("aaaa+bbbb", MAX_DEGREE, a_heavy_words(MAX_WORDS, MAX_WORD_LENGTH))]))
    suite.add("12_numeric", "mod_wrap",
              make_input([("zzzz+yyyy", MAX_DEGREE,
                          random_words(random.Random(77), MAX_WORDS, 1, MAX_WORD_LENGTH, "xyz"))]))
    suite.add("12_numeric", "long_products",
              make_input([("abcd", MAX_DEGREE,
                          random_words(random.Random(78), MAX_WORDS, 1, MAX_WORD_LENGTH))]))

    suite.add("13_long_run", "worst_shape", long_run_block(random.Random(103)))

    suite.add("14_extreme", "combined", extreme_block(random.Random(104)))

    suite.add("15_envelope", "no_trailing_newline", "1\na 1\n1\na", raw=True)
    suite.add("15_envelope", "tabs", "1\n\ta\t1\n\t1\n\tab\n")
    suite.add("15_envelope", "carriage_returns", "1\r\na 1\r\n1\r\nab\r\n")
    suite.add("15_envelope", "trailing_spaces", "1 \na 1 \n1 \nab \n")
    suite.add("15_envelope", "blank_separators", "\n1\n\na 1\n\n1\n\nab\n")
    suite.add("15_envelope", "long_token", "1\na 1\n1\n" + "a" * MAX_WORD_LENGTH + "\n")

    suite.add("17_memory", "max_dictionary", memory_block(random.Random(105)))

    suite.skip("16_recursion",
               "term length is at most 4, so the partition recursion depth is at most 4; the statement has no deeper recursion")
    suite.skip("18_precision",
               "the statement asks for exact integers modulo 10009; there is no floating point or rounding")
    suite.skip("19_collision",
               "the solution uses fixed arrays and no hash container; the statement has no key set that could collide")
    suite.skip("20_heuristic_trap",
               "every d-phrase is summed exactly; the statement has no greedy or approximate choice to trap")

    report = suite.write()
    print(f"generated {report['case_count']} cases with {report['random_seed_count']} seeds")


if __name__ == "__main__":
    main()
