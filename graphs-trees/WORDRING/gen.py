#!/usr/bin/env python3
import itertools
import random
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for parent in ROOT.parents:
    candidate = parent / "skills" / "spoj" / "tools"
    if (candidate / "spoj_hardcases.py").exists():
        sys.path.insert(0, str(candidate))
        break
from spoj_hardcases import Suite

SAMPLE = """3
intercommunicational
alkylbenzenesulfonate
tetraiodophenolphthalein
0
"""

alphabetSize = 26
pairVertexCount = alphabetSize * alphabetSize
MAX_INPUT_TARGET = 16 * 1024 * 1024
MAX_OUTPUT_TARGET = 2 * 1024 * 1024


def pair_code(text):
    return (ord(text[0]) - 97) * alphabetSize + (ord(text[1]) - 97)


def make_input(blocks):
    parts = []
    for words in blocks:
        parts.append(str(len(words)) + "\n")
        for word in words:
            parts.append(word + "\n")
    parts.append("0\n")
    return "".join(parts)


def compact_block(words):
    best = {}
    for word in words:
        if len(word) < 2:
            continue
        key = pair_code(word[:2]) * pairVertexCount + pair_code(word[-2:])
        length = len(word)
        if best.get(key, 0) < length:
            best[key] = length
    if not best:
        return None
    codes = set()
    for key in best:
        codes.add(key // pairVertexCount)
        codes.add(key % pairVertexCount)
    ordered = sorted(codes)
    position = {code: index for index, code in enumerate(ordered)}
    adjacency = [[] for _ in ordered]
    max_length = 0
    for key, length in best.items():
        source = position[key // pairVertexCount]
        target = position[key % pairVertexCount]
        adjacency[source].append((target, length))
        if length > max_length:
            max_length = length
    return adjacency, len(ordered), max_length


def has_positive_cycle(adjacency, vertex_count, mean):
    distance = [0.0] * vertex_count
    on_stack = [False] * vertex_count
    for start in range(vertex_count):
        if on_stack[start]:
            continue
        on_stack[start] = True
        stack = [(start, 0)]
        while stack:
            source, index = stack[-1]
            if index < len(adjacency[source]):
                stack[-1] = (source, index + 1)
                target, weight = adjacency[source][index]
                candidate = distance[source] + weight - mean
                if candidate > distance[target] + 1e-12:
                    distance[target] = candidate
                    if on_stack[target]:
                        return True
                    on_stack[target] = True
                    stack.append((target, 0))
            else:
                on_stack[source] = False
                stack.pop()
    return False


def format_truncated(value):
    scaled = int(value * 100.0 + 1e-6)
    return f"{scaled // 100}.{scaled % 100:02d}"


def solve_block(words):
    compact = compact_block(words)
    if compact is None:
        return "No solution."
    adjacency, vertex_count, max_length = compact
    if not has_positive_cycle(adjacency, vertex_count, 0.0):
        return "No solution."
    low = 0.0
    high = float(max_length)
    for _ in range(50):
        middle = (low + high) / 2.0
        if has_positive_cycle(adjacency, vertex_count, middle):
            low = middle
        else:
            high = middle
    return format_truncated(low)


def parse(text):
    tokens = text.split()
    cursor = 0
    cases = []
    while cursor < len(tokens):
        count = int(tokens[cursor])
        cursor += 1
        if count == 0:
            break
        cases.append(tokens[cursor:cursor + count])
        cursor += count
    return cases


def oracle(text):
    return "".join(solve_block(words) + "\n" for words in parse(text))


def brute(words):
    compact = compact_block(words)
    if compact is None:
        return "No solution."
    adjacency, vertex_count, _ = compact
    best = None

    def walk(start, current, total, count, visited):
        nonlocal best
        for target, length in adjacency[current]:
            if target == start:
                average = Fraction(total + length, count)
                if best is None or average > best:
                    best = average
            elif target not in visited and target > start:
                visited.add(target)
                walk(start, target, total + length, count + 1, visited)
                visited.remove(target)

    for start in range(vertex_count):
        walk(start, start, 0, 1, {start})
    if best is None:
        return "No solution."
    scaled = (best.numerator * 100) // best.denominator
    return f"{scaled // 100}.{scaled % 100:02d}"


def repeat_blocks(block_sequence):
    return make_input([words for words in block_sequence])


def random_blocks(rng, count):
    blocks = []
    for _ in range(count):
        words = []
        for _ in range(rng.randint(1, 6)):
            length = rng.randint(1, 8)
            words.append("".join(rng.choice("abcde") for _ in range(length)))
        blocks.append(words)
    return make_input(blocks)


def closed_walk(edge_count):
    walk = list(range(26)) + [0]
    used = set(zip(walk, walk[1:]))
    while len(walk) - 1 < edge_count:
        if edge_count - (len(walk) - 1) == 3:
            placed = False
            for vertex in range(26):
                if vertex not in walk:
                    continue
                for first in range(26):
                    for second in range(26):
                        triple = ((vertex, first), (first, second), (second, vertex))
                        if len({first, second, vertex}) < 3:
                            continue
                        if any(edge in used for edge in triple):
                            continue
                        at = walk.index(vertex)
                        walk = walk[:at + 1] + [first, second, vertex] + walk[at + 1:]
                        used.update(triple)
                        placed = True
                        break
                    if placed:
                        break
                if placed:
                    break
            if not placed:
                raise RuntimeError("no triangle insertion")
            continue
        placed = False
        for vertex in range(26):
            if vertex not in walk:
                continue
            for other in range(26):
                if other == vertex:
                    continue
                if (vertex, other) in used or (other, vertex) in used:
                    continue
                at = walk.index(vertex)
                walk = walk[:at + 1] + [other, vertex] + walk[at + 1:]
                used.add((vertex, other))
                used.add((other, vertex))
                placed = True
                break
            if placed:
                break
        if not placed:
            raise RuntimeError("no pair insertion")
    if len(walk) - 1 != edge_count:
        raise RuntimeError("wrong walk length")
    if len(set(zip(walk, walk[1:]))) != edge_count:
        raise RuntimeError("repeated pair")
    return walk


def cycle_words(total_length, edge_count):
    walk = closed_walk(edge_count)
    vertices = walk[:-1]
    base = total_length // edge_count
    extra = total_length - base * edge_count
    words = []
    for index in range(edge_count):
        first = vertices[index]
        second = vertices[(index + 1) % edge_count]
        third = vertices[(index + 2) % edge_count]
        length = base + (1 if index < extra else 0)
        prefix = chr(97 + first) + chr(97 + second)
        suffix = chr(97 + second) + chr(97 + third)
        if length == 3:
            word = prefix + chr(97 + third)
        else:
            word = prefix + "a" * (length - 4) + suffix
        if len(word) != length or word[:2] != prefix or word[-2:] != suffix:
            raise RuntimeError("bad cycle word")
        words.append(word)
    return words


def de_bruijn(order, width):
    sequence = []
    scratch = [0] * (order * width)

    def extend(position, period):
        if position > width:
            if width % period == 0:
                sequence.extend(scratch[1:period + 1])
            return
        scratch[position] = scratch[position - period]
        extend(position + 1, period)
        for value in range(scratch[position - period] + 1, order):
            scratch[position] = value
            extend(position + 1, position)

    extend(1, 1)
    return sequence


def de_bruijn_words(word_length):
    sequence = de_bruijn(26, 2)
    if len(sequence) != 676 or len({(sequence[i], sequence[(i + 1) % 676]) for i in range(676)}) != 676:
        raise RuntimeError("bad de Bruijn sequence")
    words = []
    for index in range(676):
        first = sequence[index]
        second = sequence[(index + 1) % 676]
        third = sequence[(index + 2) % 676]
        prefix = chr(97 + first) + chr(97 + second)
        suffix = chr(97 + second) + chr(97 + third)
        if word_length == 3:
            word = prefix + chr(97 + third)
        else:
            word = prefix + "a" * (word_length - 4) + suffix
        if len(word) != word_length or word[:2] != prefix or word[-2:] != suffix:
            raise RuntimeError("bad de Bruijn word")
        words.append(word)
    return words


def de_bruijn_cycle(word_length, long_word_length):
    words = de_bruijn_words(word_length)
    first = words[0]
    words[0] = first[:2] + "a" * (long_word_length - 4) + first[-2:]
    if words[0][:2] != first[:2] or words[0][-2:] != first[-2:]:
        raise RuntimeError("bad long de Bruijn word")
    return words


def self_loop(pair, length):
    if length == 2:
        return pair
    if length == 3:
        if pair[0] != pair[1]:
            raise RuntimeError("length three self loop needs equal letters")
        return pair[0] * 3
    return pair + "c" * (length - 4) + pair


def self_loop_word(pair_index, length):
    first = chr(97 + pair_index // alphabetSize)
    second = chr(97 + pair_index % alphabetSize)
    pair = first + second
    if length == 2:
        return pair
    if length == 3:
        return first * 3
    return pair + "a" * (length - 4) + pair


two_cycle = ["ab" + "c" * 996 + "ba", "ba" + "c" * 996 + "ab"]
three_cycle = ["abc", "bca", "cab"]
four_cycle = ["aab", "abb", "bba", "baa"]
alphabet_cycle = [chr(97 + i) + chr(97 + (i + 1) % 26) + chr(97 + (i + 2) % 26)
                  for i in range(26)]
path_walk = closed_walk(100)
path_words = []
for index in range(len(path_walk) - 2):
    first = path_walk[index]
    second = path_walk[index + 1]
    third = path_walk[index + 2]
    path_words.append(chr(97 + first) + chr(97 + second) + chr(97 + second) + chr(97 + third))

assert oracle(SAMPLE) == "21.66\n"
assert oracle(make_input([["a"]])) == "No solution.\n"
assert oracle(make_input([["aa"]])) == "2.00\n"
assert oracle(make_input([["abc", "bcab"]])) == "3.50\n"
assert oracle(make_input([["aba", "bab"]])) == "3.00\n"
assert oracle(make_input([three_cycle])) == "3.00\n"
assert oracle(make_input([["a", "a", "a"]])) == "No solution.\n"
assert oracle(make_input([["a" * 1000]])) == "1000.00\n"
assert oracle(make_input([["ab" + "c" * 996 + "ba", "ba" + "c" * 996 + "ab"]])) == "1000.00\n"
assert oracle(make_input([cycle_words(301, 100)])) == "3.01\n"
assert oracle(make_input([cycle_words(2167, 100)])) == "21.67\n"
assert oracle(make_input([cycle_words(601, 200)])) == "3.00\n"
assert oracle(make_input([cycle_words(1351, 200)])) == "6.75\n"
assert oracle(make_input([[self_loop("ab", length) if length != 3 else "aaa" for length in range(2, 60)]])) == "59.00\n"
assert oracle(make_input([["ab", "bc", "ca"]])) == "2.00\n"
assert oracle(make_input([path_words])) == "No solution.\n"
assert brute(["abc", "bcab"]) == "3.50"
assert brute(["a"]) == "No solution."
assert brute(["aa"]) == "2.00"
assert brute(["aba", "bab"]) == "3.00"
assert brute(["abc", "bca", "cab"]) == "3.00"

rng_check = random.Random(7)
for _ in range(250):
    check_words = []
    for _ in range(rng_check.randint(1, 6)):
        length = rng_check.randint(1, 6)
        check_words.append("".join(rng_check.choice("abc") for _ in range(length)))
    check_input = make_input([check_words])
    if oracle(check_input) != brute(check_words) + "\n":
        raise RuntimeError(f"oracle mismatch on {check_words}")

suite = Suite("WORDRING", oracle, ROOT, level=2,
              max_input_bytes=MAX_INPUT_TARGET,
              max_output_bytes=MAX_OUTPUT_TARGET)
suite.sample(SAMPLE)

suite.add_many("02_tiny", [
    make_input([["a"]]),
    make_input([["z"]]),
    make_input([["aa"]]),
    make_input([["ab"]]),
    make_input([["abc"]]),
    make_input([["abba"]]),
    make_input([["a", "b", "c"]]),
    make_input([["a", "bc", "cde"]]),
    make_input([["q", "abc", "bcab"]]),
    make_input([["abc", "bcab"]]),
    make_input([["aa", "bb"]]),
    make_input([["aa", "ab", "ba", "bb"]]),
    make_input([["a", "aa"]]),
    make_input([["aba", "bab"]]),
])

suite.add_many("03_boundary", [
    make_input([["a" * 1000]]),
    make_input([["z" * 1000]]),
    make_input([["a" * 999]]),
    make_input([["aaa"]]),
    make_input([two_cycle]),
    make_input([["ab" + "c" * 995 + "ba", "ba" + "c" * 996 + "ab"]]),
    make_input([["ab" + "c" * 994 + "ab"]]),
    make_input([["zz"]]),
    make_input([["ab", "ba"]]),
    make_input([["ab" + "c" * 996 + "cd"]]),
    make_input([["a" + "b" * 999]]),
    make_input([["ab" + "c" * 995 + "ab", "ba" + "c" * 994 + "ba"]]),
])

suite.add_many("04_structured", [
    make_input([alphabet_cycle]),
    make_input([list(reversed(alphabet_cycle))]),
    make_input([alphabet_cycle * 2]),
    make_input([["aa"] * 200]),
    make_input([["aa", "bb"] * 100]),
    make_input([four_cycle * 25]),
    make_input([path_words]),
    make_input([[self_loop("ab", length) for length in range(4, 24)]]),
    make_input([[self_loop("ab", length) for length in range(23, 3, -1)]]),
    make_input([["abc", "bca", "cab"] * 30]),
])

suite.add_many("05_adversarial", [
    make_input([["a"] * 100]),
    make_input([["a"] * 1000, ["abc", "bcab"]]),
    make_input([["a", "bc", "def"]]),
    make_input([["a", "ab"]]),
    make_input([[self_loop("ab", length) if length != 3 else "aaa"
                 for length in range(2, 52)]]),
    make_input([cycle_words(301, 100)]),
    make_input([three_cycle]),
    make_input([three_cycle + [self_loop("ab", 1000)]]),
    make_input([["abc", "cde", "efg"]]),
    make_input([["a", "aba", "bab"]]),
    make_input([["ab" + "d" * 994 + "ba", "ba" + "d" * 995 + "ab"]]),
])

suite.random_cases(random_blocks, seeds=32, per_seed=64)

exhaustive_pool = ["c", "d", "cc", "cd", "dc", "dd", "ccd", "cdd", "ddc", "dcc"]


def exhaustive_blocks():
    subset_blocks = []
    for size in range(1, 5):
        for combination in itertools.combinations(exhaustive_pool, size):
            subset_blocks.append(list(combination))
    for start in range(0, len(subset_blocks), 25):
        chunk = subset_blocks[start:start + 25]
        yield f"g{start // 25:02d}", make_input(chunk)


suite.exhaustive_cases(exhaustive_blocks)

max_word_length = 160
max_words = [self_loop_word(index % pairVertexCount, max_word_length) for index in range(100000)]
max_input_text = make_input([max_words])
assert len(max_input_text.encode("utf-8")) * 10 >= MAX_INPUT_TARGET * 9
suite.add("08_max_input", "max_words", max_input_text,
          expected=f"{max_word_length}.00\n")

no_solution_block = "1\nabc\n"
max_output_blocks = 150000
max_output_text = no_solution_block * max_output_blocks + "0\n"
max_output_expected = "No solution.\n" * max_output_blocks
assert len(max_output_expected.encode("utf-8")) * 10 >= MAX_OUTPUT_TARGET * 9
suite.add("09_max_output", "many_blocks", max_output_text, expected=max_output_expected)

crlf_sample = SAMPLE.replace("\n", "\r\n")
suite.add_many("10_format", [
    crlf_sample,
    "3\nintercommunicational\nalkylbenzenesulfonate\ntetraiodophenolphthalein\n\n2\nabc\nbcab\n\n0\n",
    "\n\n" + SAMPLE + "\n\n",
    "003\nintercommunicational\nalkylbenzenesulfonate\ntetraiodophenolphthalein\n0\n",
    "3\nintercommunicational  alkylbenzenesulfonate\ntetraiodophenolphthalein\n0\n",
])

suite.add_many("11_state", [
    repeat_blocks([["abc", "bcab"]] * 30),
    repeat_blocks([["abc", "bcab"], ["a"]] * 15),
    repeat_blocks([["aa"], ["abc"]] * 20),
    make_input([["a"] * 500, ["abc", "bcab"]]),
    repeat_blocks([alphabet_cycle, three_cycle, ["aa"], alphabet_cycle]),
    repeat_blocks([["aa"], ["abc", "bcab"], alphabet_cycle, ["zz"]] * 5),
])

suite.add_many("12_numeric", [
    make_input([["zz" + "c" * 996 + "zz"]]),
    make_input([["ab" + "e" * 996 + "ba", "ba" + "e" * 996 + "ab"]]),
    make_input([["ab" + "e" * 995 + "ba", "ba" + "e" * 996 + "ab"]]),
    make_input([de_bruijn_cycle(3, 4)]),
    make_input([de_bruijn_cycle(1000, 1000)]),
    make_input([["".join(chr(97 + code // 26) + chr(97 + code % 26) + "c" * 996
                        + chr(97 + code // 26) + chr(97 + code % 26))
                 for code in range(676)]]),
    make_input([cycle_words(2167, 100)]),
    make_input([[self_loop("ab", length) if length != 3 else "aaa"
                 for length in range(2, 1001)]]),
])

long_run_words = [self_loop_word(index % pairVertexCount, 30) for index in range(100000)]
suite.add("13_long_run", "two_max_blocks", make_input([long_run_words, long_run_words]),
          expected="30.00\n30.00\n")

extreme_words = [self_loop_word(index % pairVertexCount, 1000) for index in range(5000)]
suite.add("14_extreme", "max_length", make_input([extreme_words]), expected="1000.00\n")

suite.add("15_envelope", "no_final_newline",
          SAMPLE[:-1], expected="21.66\n", raw=True)
suite.add_many("15_envelope", [
    "3\nintercommunicational\talkylbenzenesulfonate\ntetraiodophenolphthalein\n0\n",
    "3\nintercommunicational  \nalkylbenzenesulfonate\t\ntetraiodophenolphthalein\t\n0\n",
    "\t\r\n3\r\nintercommunicational\r\nalkylbenzenesulfonate\r\ntetraiodophenolphthalein\r\n0\r\n",
])

chain_words = de_bruijn_words(3)[:-1]
suite.add("16_recursion", "long_chain", make_input([chain_words]))

memory_words = [self_loop_word(index % pairVertexCount, 20) for index in range(100000)]
suite.add("17_memory", "largest_block", make_input([memory_words]), expected="20.00\n")

suite.add_many("18_precision", [
    make_input([cycle_words(401, 100)]),
    make_input([cycle_words(997, 100)]),
    make_input([cycle_words(601, 200)]),
    make_input([cycle_words(1351, 200)]),
    make_input([cycle_words(1203, 200)]),
    make_input([[self_loop_word(code, 101) for code in range(pairVertexCount)]]),
])

suite.add_many("19_collision", [
    make_input([[self_loop_word(code, 7) for code in range(pairVertexCount)]]),
    make_input([["aa"] + [chr(97 + index // 26) + chr(97 + index % 26) + "b" for index in range(300)]]),
])

suite.add("20_heuristic_trap", "long_dead_end",
          make_input([["xy" + "z" * 996 + "ab", "abc", "bcab"]]))

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
