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


def even_radii(word):
    n = len(word)
    radii = [0] * (n + 1)
    for center in range(1, n):
        r = 0
        while center - r - 1 >= 0 and center + r < n and word[center - r - 1] == word[center + r]:
            r += 1
        radii[center] = r
    return radii


def partitionable(word):
    n = len(word)
    if n % 2:
        return False
    radii = even_radii(word)
    can = [False] * (n + 1)
    can[0] = True
    for end in range(2, n + 1, 2):
        for center in range(end // 2, end):
            start = 2 * center - end
            if can[start] and radii[center] >= end - center:
                can[end] = True
                break
    return can[n]


def recursive_ok(word):
    if not word:
        return True
    for end in range(2, len(word) + 1, 2):
        piece = word[:end]
        if piece == piece[::-1] and recursive_ok(word[end:]):
            return True
    return False


def cancels_to_empty(word):
    stack = []
    for ch in word:
        if stack and stack[-1] == ch:
            stack.pop()
        else:
            stack.append(ch)
    return not stack


def oracle(text):
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    count = int(lines[0])
    answers = []
    for index in range(count):
        word = lines[index + 1] if index + 1 < len(lines) else ""
        if word.endswith("\r"):
            word = word[:-1]
        answers.append("YES" if partitionable(word) else "NO")
    return "\n".join(answers) + "\n"


def word_block(words):
    return f"{len(words)}\n" + "".join(word + "\n" for word in words)


def even_palindrome(rng, half, alphabet="abcd"):
    left = "".join(rng.choice(alphabet) for _ in range(half))
    return left + left[::-1]


def tile_word(rng, alphabet="abcd", blocks=8):
    parts = []
    for _ in range(rng.randint(1, blocks)):
        parts.append(even_palindrome(rng, rng.randint(0, 12), alphabet))
    return "".join(parts)


def deceptive_word(rng, alphabet="abcdefgh"):
    inner = "".join(even_palindrome(rng, rng.randint(1, 3), alphabet)
                    for _ in range(rng.randint(2, 4)))
    letter = rng.choice(alphabet)
    return letter + inner + letter


def no_even_palindrome_prefix(word):
    for end in range(2, len(word) + 1, 2):
        if word[0] == word[end - 1]:
            return False
    return True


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
assert oracle("1\n\n") == "YES\n"
assert oracle("1\nabbcca\n") == "NO\n"
assert oracle("1\nabaabbba\n") == "NO\n"
assert oracle("2\nabccba\nabab\n") == "YES\nNO\n"
assert oracle("1\n" + "x" + "ab" * 20 + "\n") == "NO\n"

for length in range(0, 9):
    for tup in itertools.product("ab", repeat=length):
        word = "".join(tup)
        assert partitionable(word) == recursive_ok(word)

for word in ("abbcca", "abaabbba", "abbcca" * 2, "abaabbba" * 3):
    assert cancels_to_empty(word)
    assert not partitionable(word)

assert partitionable("abbaabba")
assert not partitionable("ab")
assert partitionable("aa" * 5)

suite = Suite("PALDR", oracle, ROOT)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    word_block(["a"]),
    word_block(["aa"]),
    word_block(["ab"]),
    word_block(["aaa"]),
    word_block(["aaab"]),
    word_block(["", "a", "aa", "ab", "aaa", "aaaa"]),
    word_block(["b", "bb", "bbb", "bbbb"]),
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
    word_block(["ab" * 499999 + "a"]),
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
    word_block([("abccba" * 10), ("aabb" * 10)]),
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
    word_block([("abbcca" * 16) + "aa"]),
    word_block([deceptive_word(random.Random(31), "ab")]),
    word_block([deceptive_word(random.Random(32), "abc")]),
])


def random_block(rng, count):
    words = []
    for _ in range(count):
        mode = rng.random()
        alphabet = "abcd"[: rng.randrange(2, 5)]
        if mode < 0.30:
            length = rng.randrange(0, 20)
            words.append("".join(rng.choice(alphabet) for _ in range(length)))
        elif mode < 0.65:
            length = rng.randrange(0, 220)
            words.append("".join(rng.choice(alphabet) for _ in range(length)))
        elif mode < 0.85:
            words.append(tile_word(rng, alphabet))
        else:
            words.append(deceptive_word(rng, alphabet))
    return word_block(words)


suite.random_cases(random_block, seeds=16, per_seed=50)


def exhaustive_blocks():
    for length in range(0, 10):
        words = ["".join(tup) for tup in itertools.product("ab", repeat=length)]
        for start in range(0, len(words), 64):
            yield f"b{length}_{start:04d}", word_block(words[start:start + 64])
    for length in range(1, 7):
        words = ["".join(tup) for tup in itertools.product("abc", repeat=length)]
        for start in range(0, len(words), 64):
            yield f"t{length}_{start:04d}", word_block(words[start:start + 64])


suite.exhaustive_cases(exhaustive_blocks)

max_random = random.Random(41)
max_words = [
    "aabb" * 250000,
    "ab" * 500000,
    "abcd" * 250000,
    "x" + "".join(max_random.choice("ab") for _ in range(999999)),
    even_palindrome(random.Random(42), 500000),
    "a" * 999999 + "b",
    "abcdefgh" * 125000,
    "aabb" * 250000,
]
max_expected = ["YES", "NO", "NO", "NO", "YES", "NO", "NO", "YES"]
assert all(len(word) == 1000000 for word in max_words)
assert no_even_palindrome_prefix(max_words[1])
assert no_even_palindrome_prefix(max_words[2])
assert no_even_palindrome_prefix(max_words[3])
assert no_even_palindrome_prefix(max_words[6])
assert max_words[4] == max_words[4][:500000] + max_words[4][:500000][::-1]
suite.add("08_max_input", "maxlen", word_block(max_words),
          expected="\n".join(max_expected) + "\n")

suite.add("09_max_output", "lines", word_block(["aa"] * 99),
          expected="YES\n" * 99)

suite.add_many("10_format", [
    "3\r\nmadam\r\naA\r\naabb\r\n",
    "3\nabba\nabbcca\naabb",
    "4\nmadam\r\naA\r\naabb\r\nabba",
    "3\n\nmadam\n\n",
    "4\n  \n a a \naa  aa\nabba\n",
    "2\nabba\nabba\n",
])

long_yes = "aabb" * 25000
long_no = "ab" * 50000
suite.add("11_state", "alternate", word_block(["aabb", "abab"] * 30))
suite.add("11_state", "deceptive_alternate", word_block(["abba", "abbcca"] * 30))
suite.add("11_state", "long_blocks", word_block([long_yes, long_no, long_yes, long_no]),
          expected="YES\nNO\nYES\nNO\n")
suite.add("11_state", "mixed_blocks", word_block([long_yes, "abbcca", long_no, "abccba", long_yes]),
          expected="YES\nNO\nNO\nYES\nYES\n")
suite.add("11_state", "short_long", word_block(["a", long_yes, "a", long_no, "aa"] * 10),
          expected="NO\nYES\nNO\nNO\nYES\n" * 10)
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
assert no_even_palindrome_prefix("1234" * 250000)

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
