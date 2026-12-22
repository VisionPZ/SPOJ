#!/usr/bin/env python3
import random
import sys
from fractions import Fraction
from itertools import permutations
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE
while REPO != REPO.parent and not (REPO / "skills" / "spoj" / "tools" / "spoj_hardcases.py").exists():
    REPO = REPO.parent
sys.path.insert(0, str(REPO / "skills" / "spoj" / "tools"))
from spoj_hardcases import Suite


def is_palindrome(word):
    return word == word[::-1]


def canonical_string(word):
    mapping = {}
    out = []
    nxt = 0
    for ch in word:
        if ch not in mapping:
            mapping[ch] = chr(ord("a") + nxt)
            nxt += 1
        out.append(mapping[ch])
    return "".join(out)


def count_signature(word):
    counts = {}
    for ch in word:
        counts[ch] = counts.get(ch, 0) + 1
    return tuple(sorted(counts.values(), reverse=True))


def exact_solve_fraction_full(signature):
    base = "".join(chr(ord("a") + idx) * cnt for idx, cnt in enumerate(signature))
    length = len(base)
    if length <= 1 or len(signature) == 1:
        return {canonical_string(base): Fraction(0)}
    total_swaps = length * (length - 1) // 2
    start = canonical_string(base)
    seen = {start}
    states = [start]
    stack = [start]
    while stack:
        current = stack.pop()
        chars = list(current)
        for left in range(length):
            for right in range(left + 1, length):
                chars[left], chars[right] = chars[right], chars[left]
                nxt = canonical_string("".join(chars))
                chars[left], chars[right] = chars[right], chars[left]
                if nxt not in seen:
                    seen.add(nxt)
                    states.append(nxt)
                    stack.append(nxt)
    non_pal = [s for s in states if not is_palindrome(s)]
    if not non_pal:
        return {s: Fraction(0) for s in states}
    index = {s: idx for idx, s in enumerate(non_pal)}
    size = len(non_pal)
    augmented = [[Fraction(0)] * (size + 1) for _ in range(size)]
    for row, word in enumerate(non_pal):
        augmented[row][row] = Fraction(total_swaps)
        augmented[row][size] = Fraction(total_swaps)
        chars = list(word)
        for left in range(length):
            for right in range(left + 1, length):
                chars[left], chars[right] = chars[right], chars[left]
                nxt = canonical_string("".join(chars))
                chars[left], chars[right] = chars[right], chars[left]
                col = index.get(nxt)
                if col is not None:
                    augmented[row][col] -= 1
    for col in range(size):
        pivot = None
        for row in range(col, size):
            if augmented[row][col] != 0:
                pivot = row
                break
        assert pivot is not None
        if pivot != col:
            augmented[col], augmented[pivot] = augmented[pivot], augmented[col]
        denom = augmented[col][col]
        for j in range(col, size + 1):
            augmented[col][j] /= denom
        for row in range(size):
            if row != col and augmented[row][col] != 0:
                factor = augmented[row][col]
                for j in range(col, size + 1):
                    augmented[row][j] -= factor * augmented[col][j]
    result = {s: Fraction(0) for s in states if is_palindrome(s)}
    for row, word in enumerate(non_pal):
        result[word] = augmented[row][size]
    return result


def oracle_pair_key(word):
    length = len(word)
    half = length // 2
    pairs = []
    for idx in range(half):
        a, b = word[idx], word[length - 1 - idx]
        pairs.append((a, b) if a <= b else (b, a))
    mid = word[half] if length % 2 == 1 else ""
    letters = sorted(set(word))
    best = None
    for perm in permutations(range(len(letters))):
        mp = {ch: perm[idx] for idx, ch in enumerate(letters)}
        mapped = []
        for a, b in pairs:
            x, y = mp[a], mp[b]
            mapped.append((x, y) if x <= y else (y, x))
        mapped.sort()
        cm = mp[mid] if mid else -1
        cand = (cm, tuple(mapped))
        if best is None or cand < best:
            best = cand
    return best


def exact_solve_signature_pair_oracle(signature):
    base = "".join(chr(ord("a") + idx) * cnt for idx, cnt in enumerate(signature))
    length = len(base)
    if length <= 1 or len(signature) == 1:
        return {oracle_pair_key(base): Fraction(0)}, {oracle_pair_key(base): base}
    total_swaps = length * (length - 1) // 2
    k0 = oracle_pair_key(base)
    seen = {k0: base}
    stack = [k0]
    while stack:
        key = stack.pop()
        chars = list(seen[key])
        for left in range(length):
            for right in range(left + 1, length):
                chars[left], chars[right] = chars[right], chars[left]
                nxt_word = "".join(chars)
                nxt_key = oracle_pair_key(nxt_word)
                chars[left], chars[right] = chars[right], chars[left]
                if nxt_key not in seen:
                    seen[nxt_key] = nxt_word
                    stack.append(nxt_key)
    non_pal = [k for k in seen if not is_palindrome(seen[k])]
    if not non_pal:
        return {k: Fraction(0) for k in seen}, seen
    index = {k: idx for idx, k in enumerate(non_pal)}
    size = len(non_pal)
    augmented = [[Fraction(0)] * (size + 1) for _ in range(size)]
    for row, key in enumerate(non_pal):
        augmented[row][row] = Fraction(total_swaps)
        augmented[row][size] = Fraction(total_swaps)
        chars = list(seen[key])
        for left in range(length):
            for right in range(left + 1, length):
                chars[left], chars[right] = chars[right], chars[left]
                nxt_key = oracle_pair_key("".join(chars))
                chars[left], chars[right] = chars[right], chars[left]
                col = index.get(nxt_key)
                if col is not None:
                    augmented[row][col] -= 1
    for col in range(size):
        pivot = None
        for row in range(col, size):
            if augmented[row][col] != 0:
                pivot = row
                break
        assert pivot is not None
        if pivot != col:
            augmented[col], augmented[pivot] = augmented[pivot], augmented[col]
        denom = augmented[col][col]
        for j in range(col, size + 1):
            augmented[col][j] /= denom
        for row in range(size):
            if row != col and augmented[row][col] != 0:
                factor = augmented[row][col]
                for j in range(col, size + 1):
                    augmented[row][j] -= factor * augmented[col][j]
    result = {k: Fraction(0) for k in seen if is_palindrome(seen[k])}
    for row, key in enumerate(non_pal):
        result[key] = augmented[row][size]
    return result, seen


SIGNATURE_CACHE = {}
ALL_REPS = []


def all_valid_signatures():
    def gen_parts(rem, max_v):
        if rem == 0:
            yield ()
            return
        for val in range(min(rem, max_v), 0, -1):
            for rest in gen_parts(rem - val, val):
                yield (val,) + rest

    sigs = []
    for length in range(1, 9):
        for part in gen_parts(length, length):
            if sum(x % 2 for x in part) <= 1:
                sigs.append(part)
    return sigs


def format_fraction_4(frac):
    scaled = frac * 10000
    integer_part = scaled.numerator // scaled.denominator
    remainder = Fraction(scaled.numerator % scaled.denominator, scaled.denominator)
    if remainder > Fraction(1, 2):
        integer_part += 1
    elif remainder == Fraction(1, 2) and (integer_part % 2 == 1):
        integer_part += 1
    whole = integer_part // 10000
    digits = integer_part % 10000
    return f"{whole}.{digits:04d}"


def build_oracle_cache():
    for sig in all_valid_signatures():
        table, reps = exact_solve_signature_pair_oracle(sig)
        if sum(sig) <= 7:
            full_table = exact_solve_fraction_full(sig)
            for word, expected in full_table.items():
                assert table[oracle_pair_key(word)] == expected
        else:
            for key, sample_word in reps.items():
                if is_palindrome(sample_word):
                    assert table[key] == 0
                    continue
                lhs = 28 * table[key]
                rhs = Fraction(28)
                chars = list(sample_word)
                for left in range(8):
                    for right in range(left + 1, 8):
                        chars[left], chars[right] = chars[right], chars[left]
                        rhs += table[oracle_pair_key("".join(chars))]
                        chars[left], chars[right] = chars[right], chars[left]
                assert lhs == rhs
        SIGNATURE_CACHE[sig] = table
        for word in reps.values():
            ALL_REPS.append((word, table[oracle_pair_key(word)]))


build_oracle_cache()

assert format_fraction_4(exact_solve_fraction_full((2, 1))[canonical_string("abb")]) == "3.0000"
assert format_fraction_4(exact_solve_fraction_full((4, 2, 1))[canonical_string("cbaabbb")]) == "59.3380"
assert exact_solve_fraction_full((4, 2, 1))[canonical_string("cbaabbb")] == Fraction(12817, 216)
assert SIGNATURE_CACHE[(2, 2, 2, 2)][oracle_pair_key("baabccdd")] == Fraction(1750, 13)
assert SIGNATURE_CACHE[(2, 2, 2, 1)][oracle_pair_key("aabbccd")] == Fraction(2485, 18)


def solve_word_exact(word):
    sig = count_signature(word)
    assert sum(x % 2 for x in sig) <= 1
    assert 1 <= len(word) <= 8
    return SIGNATURE_CACHE[sig][oracle_pair_key(word)]


def oracle(text):
    tokens = text.split()
    test_cases = int(tokens[0])
    assert len(tokens) == test_cases + 1
    lines = []
    for word in tokens[1:]:
        lines.append(format_fraction_4(solve_word_exact(word)))
    return "\n".join(lines) + ("\n" if lines else "")


def format_case(words):
    return f"{len(words)}\n" + "\n".join(words) + "\n"


def random_valid_word(rng, length=None):
    if length is None:
        length = rng.randint(1, 8)
    half = length // 2
    alphabet = "abcdefghijklmnopqrstuvwxyz"
    chars = []
    for _ in range(half):
        ch = rng.choice(alphabet)
        chars.append(ch)
        chars.append(ch)
    if length % 2 == 1:
        chars.append(rng.choice(alphabet))
    rng.shuffle(chars)
    return "".join(chars)


def relabel_word(word, rng):
    letters = sorted(set(word))
    chosen = rng.sample("abcdefghijklmnopqrstuvwxyz", len(letters))
    mp = dict(zip(letters, chosen))
    return "".join(mp[ch] for ch in word)


def make_random_block(rng, count):
    words = [random_valid_word(rng) for _ in range(count)]
    return format_case(words)


def make_exhaustive_cases():
    cases = []
    all_words = [word for word, _ in ALL_REPS]
    cases.append(("all_71_canonical_states", format_case(all_words)))
    n3_words = []
    for a in ("a", "b"):
        for b in ("a", "b"):
            for c in ("a", "b"):
                w = a + b + c
                if sum(x % 2 for x in count_signature(w)) <= 1:
                    n3_words.append(w)
    cases.append(("all_n3_binary", format_case(n3_words)))
    n4_words = []
    for a in ("a", "b"):
        for b in ("a", "b"):
            for c in ("a", "b"):
                for d in ("a", "b"):
                    w = a + b + c + d
                    if sum(x % 2 for x in count_signature(w)) <= 1:
                        n4_words.append(w)
    cases.append(("all_n4_binary", format_case(n4_words)))
    n5_words = []
    for mask in range(32):
        w = "".join("b" if (mask >> i) & 1 else "a" for i in range(5))
        if sum(x % 2 for x in count_signature(w)) <= 1:
            n5_words.append(w)
    cases.append(("all_n5_binary", format_case(n5_words)))
    return cases


def main():
    suite = Suite(
        "CODESPTF",
        oracle,
        HERE,
        level=2,
        max_input_bytes=90006,
        max_output_bytes=90000,
    )

    suite.sample("4\nb\nbb\nabb\ncbaabbb\n")

    suite.add("02_tiny", "single_a", format_case(["a"]))
    suite.add("02_tiny", "single_z", format_case(["z"]))
    suite.add("02_tiny", "pair_aa", format_case(["aa"]))
    suite.add("02_tiny", "triple_nonpal", format_case(["abb", "bba", "bab"]))
    suite.add("02_tiny", "length_4_nonpal", format_case(["aabb", "abba", "abab"]))

    suite.add("03_boundary", "all_lengths_pal", format_case(["a", "zz", "aba", "acca", "abcba", "abccba", "abcdcba", "abcddcba"]))
    suite.add("03_boundary", "all_lengths_nonpal", format_case(["a", "bb", "aab", "aabb", "aabbc", "aabbcc", "aabbccd", "aabbccdd"]))
    suite.add("03_boundary", "edge_alphabet", format_case(["yyyyzzzz", "zzyyzzxx", "wwxxyyww", "mmnnoopp", "aazzyyxx"]))
    suite.add("03_boundary", "single_max_len", format_case(["baabccdd"]))
    suite.add("03_boundary", "single_max_ans", format_case(["aabbccd"]))

    all_words = [word for word, _ in ALL_REPS]
    suite.add("04_structured", "all_states_sorted", format_case(sorted(all_words)))
    suite.add("04_structured", "all_states_reverse", format_case(list(reversed(sorted(all_words)))))
    suite.add("04_structured", "all_palindromes", format_case([w for w in all_words if is_palindrome(w)]))
    suite.add("04_structured", "all_nonpalindromes", format_case([w for w in all_words if not is_palindrome(w)]))
    suite.add("04_structured", "all_same_repeated", format_case(["baabccdd"] * 200))
    suite.add("04_structured", "alternating_pal_max", format_case(["abcddcba", "aabbccd"] * 250))
    suite.add("04_structured", "sample_cyclic", format_case(["cbaabbb"[i:] + "cbaabbb"[:i] for i in range(7)]))

    rng_adv = random.Random(20261111)
    suite.add("05_adversarial", "max_cases_all_states_shuffled", format_case([relabel_word(all_words[i % len(all_words)], rng_adv) for i in range(10000)]))
    suite.add("05_adversarial", "max_cases_4letter_len8", format_case([relabel_word("baabccdd", rng_adv) for _ in range(10000)]))

    suite.random_cases(make_random_block, seeds=32, per_seed=200)

    suite.exhaustive_cases(make_exhaustive_cases)

    rng_in = random.Random(20262222)
    suite.add("08_max_input", "t10000_len8_all_relabelled", format_case([relabel_word("baabccdd" if i % 2 == 0 else "aabbccdd", rng_in) for i in range(10000)]))
    suite.add("09_max_output", "t10000_max_value_138", format_case([relabel_word("aabbccd", rng_in) for _ in range(10000)]))

    suite.add("10_format", "blank_lines_and_spaces", "  4  \n\n  b  \n\n   bb\t\n  abb   \n\n\tcbaabbb  \n\n")
    suite.add("10_format", "multi_space_separators", "5\n   aabbccd  \n\n  baabccdd  \n   aaababc   \n\n  zzzzzzzz  \n  xxyyzzww  \n")

    interleaved = []
    for _ in range(25):
        interleaved.extend(["a", "aabbccd", "abb", "baabccdd", "cbaabbb", "zz", "aabbc", "xxyyzz"])
    suite.add("11_state", "interleaved_lengths", format_case(interleaved))
    suite.add("11_state", "repeated_fresh_partitions", format_case(["aabb", "aabbcc", "aabbccdd", "aabb", "aab", "aabbccd", "aaabb", "cbaabbb"] * 30))

    numeric_words = [
        "a",
        "aa",
        "abb",
        "aabbc",
        "aaabb",
        "aaaab",
        "aaaabb",
        "aabbcc",
        "aaaaaab",
        "aaaaabb",
        "aaaabbb",
        "aaababb",
        "cbaabbb",
        "aaacbba",
        "aabbbcc",
        "aabbccd",
        "aabbccdd",
        "baabccdd",
        "abcddcba",
        "caaabbac",
    ]
    suite.add("12_numeric", "all_rounding_shapes", format_case(numeric_words))

    rng_lr = random.Random(20263333)
    suite.add("13_long_run", "t10000_mixed_valid", format_case([random_valid_word(rng_lr) for _ in range(10000)]))
    suite.add("13_long_run", "t10000_state_cycle", format_case([all_words[i % len(all_words)] for i in range(10000)]))

    rng_ex = random.Random(20264444)
    extreme_words = [relabel_word("aabbccd" if i % 2 == 0 else "baabccdd", rng_ex) for i in range(10000)]
    suite.add("14_extreme", "t10000_max_len_and_max_ans", format_case(extreme_words))

    suite.add(
        "15_envelope",
        "leading_zeros_crlf_no_eof_nl",
        "0004\r\n\tb  \r\n  bb\r\n\r\nabb\t\r\n   cbaabbb",
        expected="0.0000\n0.0000\n3.0000\n59.3380\n",
        raw=True,
    )
    suite.add(
        "15_envelope",
        "leading_zeros_max_single",
        "00001  \r\n  aabbccd  ",
        expected="138.0556\n",
        raw=True,
    )

    suite.skip(
        "16_recursion",
        "String length is at most 8, so the reduced Markov graph has at most 7 states and uses iterative BFS and elimination with no recursion.",
    )
    suite.skip(
        "17_memory",
        "String length is at most 8 and there are only 71 canonical mirror-pair states across all valid partitions, bounding memory to a few kilobytes.",
    )

    closest = sorted(
        ALL_REPS,
        key=lambda item: abs((item[1] * 10000) - int(item[1] * 10000) - Fraction(1, 2)),
    )
    suite.add("18_precision", "closest_to_half_ulp", format_case([word for word, _ in closest]))

    rng_col = random.Random(20265555)
    collision_words = []
    alpha = "abcdefghijklmnopqrstuvwxyz"
    for shift in range(26):
        c0, c1, c2, c3 = alpha[shift], alpha[(shift + 1) % 26], alpha[(shift + 2) % 26], alpha[(shift + 3) % 26]
        collision_words.append(f"{c0}{c1}{c1}{c0}{c2}{c2}{c3}{c3}")
        collision_words.append(f"{c0}{c0}{c1}{c1}{c2}{c2}{c3}")
        collision_words.append(f"{c3}{c2}{c1}{c0}{c0}{c1}{c2}{c3}")
    for _ in range(500):
        collision_words.append(relabel_word(rng_col.choice(all_words), rng_col))
    suite.add("19_collision", "rotated_alphabets_same_keys", format_case(collision_words))

    trap_words = [
        "aabbccdd",
        "baabccdd",
        "caaabbac",
        "bacaabac",
        "cabbcad",
        "baadccb",
        "aabbccd",
        "baabccd",
        "aabdccb",
        "abaaabc",
        "acababa",
        "baaaabc",
        "aaacbba",
    ]
    suite.add("20_heuristic_trap", "same_mismatch_different_expectation", format_case(trap_words))

    report = suite.write()
    print(f"wrote {report['case_count']} cases, max_in={report['max_input_bytes']}, max_out={report['max_output_bytes']}")


if __name__ == "__main__":
    main()
