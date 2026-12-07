#!/usr/bin/env python3
import itertools
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for ancestor in ROOT.parents:
    toolsDirectory = ancestor / "skills" / "spoj" / "tools"
    if (toolsDirectory / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(toolsDirectory))
        break
from spoj_hardcases import Suite

MAX_STRING_LENGTH = 1000000
MAX_INPUT_BYTES = 2000004
MAX_OUTPUT_BYTES = 396
SMALL_BLOCK_STEPS = tuple(range(2, 34, 2))
BLOCK_COUNTS = (1, 2, 3, 4, 5, 6, 8, 10, 12, 16, 20, 25, 32, 40, 50)
DIRECT_DP_LIMIT = 4000


def expand_even_radii(word):
    length = len(word)
    radii = [0] * (length + 1)
    for center in range(1, length):
        reach = 0
        while center - 1 - reach >= 0 and center + reach < length and word[center - 1 - reach] == word[center + reach]:
            reach += 1
        radii[center] = reach
    return radii


def tileable_by_partition_search(word):
    length = len(word)
    if length == 0 or length % 2:
        return False
    radii = expand_even_radii(word)
    reachable = [False] * (length + 1)
    reachable[0] = True
    for end in range(2, length + 1, 2):
        for center in range(end // 2, end):
            start = 2 * center - end
            if reachable[start] and radii[center] >= end - center:
                reachable[end] = True
                break
    return reachable[length]


def tileable_by_recursive_cut(word):
    if not word:
        return True
    for end in range(2, len(word) + 1, 2):
        piece = word[:end]
        if piece == piece[::-1] and tileable_by_recursive_cut(word[end:]):
            return True
    return False


def uniform_stride_palindromes(word):
    length = len(word)
    for step in SMALL_BLOCK_STEPS:
        if length % step:
            continue
        if all(word[offset::step] == word[step - 1 - offset::step] for offset in range(step // 2)):
            return True
    return False


def few_palindromic_blocks(word):
    length = len(word)
    for blockCount in BLOCK_COUNTS:
        if length % blockCount:
            continue
        step = length // blockCount
        if step % 2:
            continue
        if all(word[index * step:(index + 1) * step] == word[index * step:(index + 1) * step][::-1] for index in range(blockCount)):
            return True
    return False


def certified_verdict(word):
    length = len(word)
    if length == 0 or length % 2:
        return "NO"
    if word == word[::-1]:
        return "YES"
    if word[0::2] == word[1::2]:
        return "YES"
    if uniform_stride_palindromes(word):
        return "YES"
    if few_palindromic_blocks(word):
        return "YES"
    if word[0] not in word[1::2]:
        return "NO"
    return ""


def decide_word(word):
    certificate = certified_verdict(word)
    if certificate:
        return certificate == "YES"
    if len(word) > DIRECT_DP_LIMIT:
        raise AssertionError(f"no certificate for a {len(word)} character word")
    return tileable_by_partition_search(word)


def oracle(text):
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    digits = ""
    for symbol in text:
        if symbol.isdigit():
            digits += symbol
        elif digits:
            break
    count = int(digits) if digits else 0
    verdicts = []
    for index in range(count):
        word = lines[index + 1] if index + 1 < len(lines) else ""
        if word.endswith("\r"):
            word = word[:-1]
        verdicts.append("YES\n" if decide_word(word) else "NO\n")
    return "".join(verdicts)


def word_block(words):
    return str(len(words)) + "\n" + "".join(word + "\n" for word in words)


def even_palindrome(rng, halfLength, alphabet="abcd"):
    left = "".join(rng.choice(alphabet) for _ in range(halfLength))
    return left + left[::-1]


def tiled_word(rng, alphabet="abcd", blocks=8):
    pieces = []
    for _ in range(rng.randint(1, blocks)):
        pieces.append(even_palindrome(rng, rng.randint(0, 6), alphabet))
    return "".join(pieces)


def deceptive_word(rng, alphabet="abcdefgh"):
    inner = "".join(even_palindrome(rng, rng.randint(1, 3), alphabet) for _ in range(rng.randint(2, 4)))
    letter = rng.choice(alphabet)
    return letter + inner + letter


def non_palindromic_prefix(word):
    return all(word[0] != word[end - 1] for end in range(2, len(word) + 1, 2))


SAMPLE = """3
madam
aA
aabb
"""
SAMPLE_OUT = """NO
NO
YES
"""

assert oracle(SAMPLE) == SAMPLE_OUT
assert oracle("1\naabb\n") == "YES\n"
assert oracle("1\n\n") == "NO\n"
assert oracle("2\n\naa\n") == "NO\nYES\n"
assert oracle("1\nabbcca\n") == "NO\n"
assert oracle("1\nabaabbba\n") == "NO\n"
assert oracle("2\nabccba\nabab\n") == "YES\nNO\n"
assert oracle("1\n" + "x" + "ab" * 20 + "\n") == "NO\n"
assert oracle("0\n") == ""

for length in range(0, 12):
    for symbols in itertools.product("ab", repeat=length):
        word = "".join(symbols)
        assert tileable_by_partition_search(word) == (bool(word) and tileable_by_recursive_cut(word)), word
        certificate = certified_verdict(word)
        if certificate:
            assert (certificate == "YES") == tileable_by_partition_search(word), word

for length in range(0, 8):
    for symbols in itertools.product("abc", repeat=length):
        word = "".join(symbols)
        assert tileable_by_partition_search(word) == (bool(word) and tileable_by_recursive_cut(word)), word

assert not decide_word("")
assert decide_word("abbaabba")
assert not decide_word("ab")
assert decide_word("aa" * 5)
assert not decide_word("abbcca")

suite = Suite("PALDR", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_BYTES, max_output_bytes=MAX_OUTPUT_BYTES)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    word_block(["a"]),
    word_block(["aa"]),
    word_block(["ab"]),
    word_block(["aaa"]),
    word_block(["aaab"]),
    word_block(["", "a", "aa", "ab", "aaa", "aaaa"]),
    word_block(["b", "bb", "bbb", "bbbb"]),
    word_block(["baab", "baaab", "aabbaa"]),
])

suite.add_many("03_boundary", [
    word_block([""] * 2),
    word_block(["ab"] * 2),
    word_block(["aa"] * 3),
    word_block(["a" * 7 + "b" + "a" * 7]),
    word_block(["abccba"]),
    word_block(["abccba", "a"]),
    word_block(["abcd" * 25]),
    word_block(["ab" * 31]),
    word_block(["ab" * 49999 + "a"]),
    word_block(["a" * 2001]),
])

suite.add_many("04_structured", [
    word_block(["a" * 64]),
    word_block(["ab" * 32]),
    word_block(["abc" * 21]),
    word_block(["aabb" * 16]),
    word_block(["abba" * 16]),
    word_block(["abbcca" * 10]),
    word_block(["abcdefgh" * 8]),
    word_block(["zyxwvuts" * 8]),
    word_block(["a" * 20 + "b" * 20 + "c" * 20 + "d" * 20]),
    word_block([even_palindrome(random.Random(3), 40), even_palindrome(random.Random(4), 40)]),
    word_block(["abccba" * 10, "aabb" * 10]),
    word_block(["abcdef" * 11, "fedcba" * 11]),
])

suite.add_many("05_adversarial", [
    word_block(["abbcca"]),
    word_block(["abaabbba"]),
    word_block(["abbcca" * 2]),
    word_block(["abbcca" * 5]),
    word_block(["abaabbba" * 3]),
    word_block(["abccba", "abbcca"]),
    word_block(["abbcca", "abccba"]),
    word_block(["aabbaa" * 4]),
    word_block(["a" * 400]),
    word_block(["ab" * 200]),
    word_block([even_palindrome(random.Random(11), 250)]),
    word_block(["abbcca" * 16 + "aa"]),
    word_block([deceptive_word(random.Random(31), "ab")]),
    word_block([deceptive_word(random.Random(32), "abc")]),
    word_block([deceptive_word(random.Random(33), "ab"), deceptive_word(random.Random(34), "ab")]),
])


def random_block(rng, count):
    words = []
    for _ in range(count):
        mode = rng.random()
        alphabet = "abcd"[: rng.randrange(2, 5)]
        if mode < 0.28:
            length = rng.randrange(0, 20)
            words.append("".join(rng.choice(alphabet) for _ in range(length)))
        elif mode < 0.60:
            length = rng.randrange(0, 120)
            words.append("".join(rng.choice(alphabet) for _ in range(length)))
        elif mode < 0.85:
            words.append(tiled_word(rng, alphabet))
        else:
            words.append(deceptive_word(rng, alphabet))
    return word_block(words)


suite.random_cases(random_block, seeds=32, per_seed=96)


def exhaustive_blocks():
    for length in range(0, 11):
        words = ["".join(symbols) for symbols in itertools.product("ab", repeat=length)]
        for start in range(0, len(words), 64):
            yield f"b{length}_{start:04d}", word_block(words[start:start + 64])
    for length in range(1, 7):
        words = ["".join(symbols) for symbols in itertools.product("abc", repeat=length)]
        for start in range(0, len(words), 64):
            yield f"t{length}_{start:04d}", word_block(words[start:start + 64])
    for length in range(1, 5):
        words = ["".join(symbols) for symbols in itertools.product("abcd", repeat=length)]
        for start in range(0, len(words), 64):
            yield f"q{length}_{start:04d}", word_block(words[start:start + 64])


suite.exhaustive_cases(exhaustive_blocks)

max_yes = "aabb" * (MAX_STRING_LENGTH // 4)
max_yes_palindrome = max_yes[: MAX_STRING_LENGTH // 2] + max_yes[: MAX_STRING_LENGTH // 2][::-1]
max_no = "ab" * (MAX_STRING_LENGTH // 2)
max_no_wide = "abcdefgh" * (MAX_STRING_LENGTH // 8)
max_run_pairs = "abba" * (MAX_STRING_LENGTH // 4)
assert len(max_yes) == MAX_STRING_LENGTH
assert len(max_yes_palindrome) == MAX_STRING_LENGTH
assert len(max_no) == MAX_STRING_LENGTH
assert len(max_no_wide) == MAX_STRING_LENGTH
assert len(max_run_pairs) == MAX_STRING_LENGTH
assert max_yes_palindrome == max_yes_palindrome[::-1]
assert non_palindromic_prefix(max_no)
assert non_palindromic_prefix(max_no_wide)
for max_word in (max_yes, max_yes_palindrome, max_no, max_no_wide, max_run_pairs):
    assert certified_verdict(max_word), max_word[:16]

suite.add("08_max_input", "two_maximum_strings",
          word_block([max_yes_palindrome, max_no]))

suite.add("09_max_output", "ninety_nine_verdicts",
          word_block(["aa"] * 99), expected="YES\n" * 99)

suite.add_many("10_format", [
    "3\r\nmadam\r\naA\r\naabb\r\n",
    "3\nabba\nabbcca\naabb",
    "4\nmadam\r\naA\r\naabb\r\nabba",
    "3\n\nmadam\n\n",
    "4\n  \n a a \naa  aa\nabba\n",
    "2\nabba\nabba\n",
    "0\n",
    "1\nabba\n\n\n",
    "2\nabba\n\n",
])

long_yes = "aabb" * 25000
long_no = "ab" * 50000
suite.add("11_state", "alternate", word_block(["aabb", "abab"] * 30))
suite.add("11_state", "deceptive_alternate", word_block(["abba", "abbcca"] * 30))
suite.add("11_state", "long_blocks", word_block([long_yes, long_no, long_yes, long_no]),
          expected="YES\nNO\nYES\nNO\n")
suite.add("11_state", "mixed_blocks", word_block([long_yes, "abbcca", long_no, "abccba", long_yes]),
          expected="YES\nNO\nNO\nYES\nYES\n")
suite.add("11_state", "short_long", word_block(["a", long_yes, "a", long_no, "aa"] * 5),
          expected="NO\nYES\nNO\nNO\nYES\n" * 5)
suite.add("11_state", "shrinking", word_block(
    ["aabb" * 40, "ab", "a", "aabb" * 40 + "ab", "", "aa", "ab" * 60, "aabb" * 40]))
suite.add("11_state", "repeat", word_block([even_palindrome(random.Random(21), 30)] * 40))

suite.add_many("12_numeric", [
    word_block(["1234", "1221", "0", "00", "99999999", "123321"]),
    word_block(["10" * 50]),
    word_block(["01" * 50]),
    word_block(["1234" * 25, "1221" * 25]),
    word_block(["00" + "11", "0123456789" * 3]),
])
suite.add("12_numeric", "nines", word_block(["9" * 100000]), expected="YES\n")
suite.add("12_numeric", "digits_max", word_block(["1234" * 250000]), expected="NO\n")
assert non_palindromic_prefix("1234" * 250000)

suite.add("13_long_run", "two_maximum_runs",
          word_block([max_run_pairs, max_no_wide]))

long_case_words = []
for index in range(99):
    family = index % 5
    if family == 0:
        long_case_words.append("ab" * 5048)
    elif family == 1:
        long_case_words.append("aabb" * 2524)
    elif family == 2:
        long_case_words.append("a" * 10096)
    elif family == 3:
        long_case_words.append("abcd" * 2524)
    else:
        long_case_words.append("abccba" * 1682 + "abccba")
assert len(long_case_words) == 99
for long_word in long_case_words:
    assert certified_verdict(long_word) in ("YES", "NO")
suite.add("14_extreme", "max_count_max_length",
          word_block(long_case_words))

suite.add_many("15_envelope", [
    "1\r\nabba\r\n",
    "2\nabba",
    "02\nabba\nab\n",
    "1\n\taa\t\n",
    "1\n  \n",
    "2\r\nabba\r\n",
    "1\nabba \n",
    "1\nABCD\n",
    "3\nabba\n\r\nabbcca\n",
    "1\n" + "aa" * 40000 + "\r\n",
    " 2\nabba\nab\n",
    "2 \nabba\nab\n",
    "2\nabba\r\nab\r\n",
    "1\nabba\r\n\r\n",
])

suite.add("17_memory", "two_maximum_allocations",
          word_block([max_no, max_yes]))

collision_words = []
for index in range(48):
    collision_words.append("a" * (index + 1) + "b" * (48 - index))
    collision_words.append("ab" * (index + 1))
suite.add("19_collision", "clustered_keys", word_block(collision_words))

suite.add_many("20_heuristic_trap", [
    word_block(["abbcca" * 7]),
    word_block(["abbcca" * 160]),
    word_block(["abaabbba" * 4]),
    word_block(["abaabbba" * 130]),
    word_block(["aabbaa" * 2 + "ab" + "aabbaa" * 2]),
    word_block(["abccba" * 3 + "abbcca" + "abccba" * 3]),
])

suite.skip("16_recursion",
           "statement gives one flat line per case, so no nested recursion depth exists")
suite.skip("18_precision",
           "statement output is one YES or NO word per line, with no decimal or rounding values")

report = suite.write()
print(f"{report['case_count']} cases across {len(set(case['class'] for case in report['cases']))} classes")
