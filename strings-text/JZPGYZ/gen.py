#!/usr/bin/env python3
import itertools
import random
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = (
    "3 3\n"
    "hi,I'mChuYuXun..YouaresohandsomethatIfallinlovewithyou\n"
    "butIloveSevenk..you'dbettergoaway\n"
    "55555555555\n"
    "ChuYuXun\n"
    "you\n"
    "55555555\n"
)


def split_lines(text):
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return [line[:-1] if line.endswith("\r") else line for line in lines]


def oracle(text):
    lines = split_lines(text)
    header = lines[0].split()
    n = int(header[0])
    q = int(header[1])
    documents = lines[1:1 + n]
    queries = lines[1 + n:1 + n + q]
    children = [{}]
    fail = [0]
    terminals = []
    for query in queries:
        node = 0
        for character in query:
            nxt = children[node].get(character)
            if nxt is None:
                nxt = len(children)
                children[node][character] = nxt
                children.append({})
                fail.append(0)
            node = nxt
        terminals.append(node)
    queue = deque()
    for child in children[0].values():
        fail[child] = 0
        queue.append(child)
    while queue:
        node = queue.popleft()
        for character, child in children[node].items():
            fallback = fail[node]
            while fallback and character not in children[fallback]:
                fallback = fail[fallback]
            fail[child] = children[fallback].get(character, 0)
            queue.append(child)
    matched = [0] * len(children)
    last = [-1] * len(children)
    for identifier, document in enumerate(documents):
        node = 0
        for character in document:
            while node and character not in children[node]:
                node = fail[node]
            node = children[node].get(character, 0)
            current = node
            while last[current] != identifier:
                last[current] = identifier
                matched[current] += 1
                if current == 0:
                    break
                current = fail[current]
    results = []
    for index, query in enumerate(queries):
        results.append(str(n if not query else matched[terminals[index]]))
    return "".join(result + "\n" for result in results)


def brute(text):
    lines = split_lines(text)
    header = lines[0].split()
    n = int(header[0])
    q = int(header[1])
    documents = lines[1:1 + n]
    queries = lines[1 + n:1 + n + q]
    results = []
    for query in queries:
        results.append(str(sum(1 for document in documents if query in document)))
    return "".join(result + "\n" for result in results)


assert oracle(SAMPLE) == "1\n2\n1\n"
for trial in range(300):
    generator = random.Random(9000 + trial)
    alphabet = generator.choice(["ab", "abc", "a"])
    texts = [
        "".join(generator.choice(alphabet) for _ in range(generator.randint(0, 6)))
        for _ in range(generator.randint(1, 4))
    ]
    asks = [
        "".join(generator.choice(alphabet) for _ in range(generator.randint(0, 4)))
        for _ in range(generator.randint(1, 5))
    ]
    sample = "\n".join([f"{len(texts)} {len(asks)}"] + texts + asks) + "\n"
    assert oracle(sample) == brute(sample), sample


def document(texts, queries):
    lines = [f"{len(texts)} {len(queries)}"]
    lines.extend(texts)
    lines.extend(queries)
    return "\n".join(lines) + "\n"


generator = random.Random(20261214)
MAX_TEXTS = ["".join(generator.choice("abc") for _ in range(10)) for _ in range(10000)]
MAX_QUERIES = ["".join(generator.choice("abc") for _ in range(6)) for _ in range(60000)]
MAX_INPUT = document(MAX_TEXTS, MAX_QUERIES)
MAX_INPUT_EXPECTED = oracle(MAX_INPUT)

MAX_OUTPUT = document(["a" * 10 for _ in range(10000)], ["a" for _ in range(60000)])
MAX_OUTPUT_EXPECTED = oracle(MAX_OUTPUT)
assert len(MAX_INPUT.encode("ascii")) == 530012
assert len(MAX_OUTPUT_EXPECTED.encode("ascii")) == 360000

EXTREME = document(["a" * 10 for _ in range(10000)], ["a" * 6 for _ in range(60000)])
EXTREME_EXPECTED = oracle(EXTREME)
assert len(EXTREME.encode("ascii")) == 530012
assert len(EXTREME_EXPECTED.encode("ascii")) == 360000

suite = Suite("JZPGYZ", oracle, ROOT, level=2,
              max_input_bytes=len(MAX_INPUT.encode("ascii")),
              max_output_bytes=len(MAX_OUTPUT_EXPECTED.encode("ascii")))
suite.sample(SAMPLE)
suite.add_many("02_tiny", [
    document(["a"], ["a"]),
    document(["a"], ["b"]),
    document(["ab"], ["b"]),
    document(["ab"], ["ba"]),
    document([""], ["a"]),
    document(["a"], [""]),
    document(["", ""], ["", "a"]),
])
suite.add_many("03_boundary", [
    document(["a" * 100000], ["a"]),
    document(["a" * 100000], ["a" * 100000]),
    document(["a"], ["a" * 360000]),
    document(["ab"] * 10000, ["ab"]),
    document(["a"], ["aa"]),
    document(["z"], ["z"]),
])
structured_words = ["abc", "abc", "abd", "ab", "b", "zzz"]
suite.add_many("04_structured", [
    document(sorted(structured_words), ["ab", "abc", "z", "zzz", "b"]),
    document(sorted(structured_words, reverse=True), ["ab", "abc", "z", "zzz", "b"]),
    document(["same"] * 100, ["same", "sam", "ame", "x"]),
    document(["ababab", "bababa", "abab", "baba"], ["abab", "baba", "aba", "bab"]),
])
suite.add_many("05_adversarial", [
    document(["a" * 10] * 10000, ["a" * 10, "a" * 9, "a" * 9 + "b", "a" * 6]),
    document(["a" * 100000], ["a" * 99999 + "b", "a" * 99999, "a" * 50000]),
    document(["ab" * 50000], ["ab" * 49999 + "a", "ba" * 49999 + "b", "a" * 1000]),
    document(["x" + "y" * 99] * 100, ["y" * 50, "xy" * 50]),
])


def random_block(rng, count):
    alphabet = rng.choice(["ab", "abc", "a", "abcd"])
    texts = [
        "".join(rng.choice(alphabet) for _ in range(rng.randint(1, 25)))
        for _ in range(rng.randint(1, 6))
    ]
    queries = [
        "".join(rng.choice(alphabet) for _ in range(rng.randint(1, 8)))
        for _ in range(rng.randint(1, 8))
    ]
    return document(texts, queries)


suite.random_cases(random_block, seeds=32, per_seed=20)


def exhaustive_blocks():
    small = ["", "a", "b", "aa", "ab", "ba", "bb"]
    yield "pairs", document(small, small)
    triples = ["".join(chars) for chars in itertools.product("ab", repeat=3)]
    yield "triples", document(triples, triples)
    yield "mixed", document(["a", "aa", "aaa"], ["a", "aa", "aaa", "aaaa", ""])


suite.exhaustive_cases(exhaustive_blocks)
suite.add("08_max_input", "full_limits", MAX_INPUT, expected=MAX_INPUT_EXPECTED)
suite.add("09_max_output", "all_answers_max", MAX_OUTPUT, expected=MAX_OUTPUT_EXPECTED)
suite.add_many("10_format", [
    "  3   3  \nabc\nabd\nbcd\nab\nb\nbc\n",
    document(["a b", "bc"], ["a b", "b", " "]),
    document(["", "abc"], ["", "bc"]),
])
suite.add_many("11_state", [
    document(["abc", "abc"], ["abc", "abc", "b"]),
    document(["abc"] * 100, ["abc"] * 10),
    document(["x", "y"], ["x", "y", "x", "y"]),
])
suite.add_many("12_numeric", [
    document(["a"] * 10000, ["a"]),
    document(["0"] * 10000, ["0", "00"]),
    document(["9" * 10] * 10000, ["9"]),
])
suite.add_many("13_long_run", [
    document(["a" * 100000], ["a" * 50000]),
    document(["ab" * 50000], ["ab" * 10000]),
    document(["b" + "a" * 99999], ["a" * 99999]),
])
suite.add("14_extreme", "both_maxima", EXTREME, expected=EXTREME_EXPECTED)
suite.add("15_envelope", "no_final_newline",
          document(["abc", "abd"], ["ab", "d"]).rstrip("\n"), raw=True)
suite.add("15_envelope", "tabs", "2\t2\nab\nb\nb\na\n")
suite.add("15_envelope", "crlf",
          document(["abc", "bcd"], ["bc", "ab"]).replace("\n", "\r\n"), raw=True)
suite.add("15_envelope", "leading_zeros", "02 02\nab\ncd\nb\nd\n")
suite.skip("16_recursion", "the suffix array is built by an iterative doubling loop")
suite.add("17_memory", "wide_suffix_array",
          document(["ab" * 5] * 10000, ["z"] * 60000))
suite.skip("18_precision", "only integer counts are computed, with no floating point")
suite.add_many("19_collision", [
    document(["a" * k + "b" for k in (1, 2, 4, 8, 16, 32)] * 10,
             ["a" * 16, "a" * 32 + "b", "a" * 33]),
    document(["ab" * 50] * 100, ["ab" * 25, "ba" * 25]),
])
suite.add_many("20_heuristic_trap", [
    document(["aaa"], ["aa", "aaa", "aaaa"]),
    document(["ababab"], ["abab", "bab", "ababa"]),
    document(["abcabcabc"], ["abcabc", "bcabc", "cabc"]),
    document(["xabc", "abcx", "abc"], ["abc"]),
])

report = suite.write()
print(f"{report['case_count']} cases across "
      f"{len(set(case['class'] for case in report['cases']))} classes")
