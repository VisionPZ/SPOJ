#!/usr/bin/env python3
import random
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent.parent
for candidate in (REPO_ROOT / "skills" / "spoj" / "tools", REPO_ROOT / "bin"):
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


def pair_code(text):
    return (ord(text[0]) - 97) * 26 + (ord(text[1]) - 97)


def compact_graph(words):
    edges = []
    index = {}
    for word in words:
        if len(word) < 2:
            continue
        source = pair_code(word[:2])
        target = pair_code(word[-2:])
        if source not in index:
            index[source] = len(index)
        if target not in index:
            index[target] = len(index)
        edges.append((index[source], index[target], len(word)))
    return edges, len(index)


def positive_cycle(edges, vertex_count, shift):
    if not edges:
        return False
    distance = [0.0] * vertex_count
    for _ in range(vertex_count):
        changed = False
        for source, target, length in edges:
            candidate = distance[source] + length - shift
            if candidate > distance[target] + 1e-9:
                distance[target] = candidate
                changed = True
        if not changed:
            return False
    return True


def format_average(value):
    scaled = int(value * 100.0 + 1e-4)
    return f"{scaled // 100}.{scaled % 100:02d}"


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
    lines = []
    for words in parse(text):
        edges, vertex_count = compact_graph(words)
        if not positive_cycle(edges, vertex_count, 0.0):
            lines.append("No solution.")
            continue
        low, high = 0.0, float(max(length for _, _, length in edges))
        for _ in range(50):
            middle = (low + high) / 2.0
            if positive_cycle(edges, vertex_count, middle):
                low = middle
            else:
                high = middle
        lines.append(format_average(low))
    return "".join(line + "\n" for line in lines)


def brute(words):
    edges, vertex_count = compact_graph(words)
    if vertex_count == 0:
        return "No solution."
    adjacent = [[] for _ in range(vertex_count)]
    for source, target, length in edges:
        adjacent[source].append((target, length))
    best = None

    def walk(start, current, visited, total, count):
        nonlocal best
        for target, length in adjacent[current]:
            if target == start:
                average = Fraction(total + length, count)
                if best is None or average > best:
                    best = average
            elif target not in visited and target > start:
                visited.add(target)
                walk(start, target, visited, total + length, count + 1)
                visited.remove(target)

    for start in range(vertex_count):
        walk(start, start, {start}, 0, 1)
    if best is None:
        return "No solution."
    scaled = (best.numerator * 100) // best.denominator
    return f"{scaled // 100}.{scaled % 100:02d}"


def make_input(blocks):
    parts = []
    for words in blocks:
        parts.append(str(len(words)) + "\n")
        for word in words:
            parts.append(word + "\n")
    parts.append("0\n")
    return "".join(parts)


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
assert oracle(make_input([[self_loop("ab", length) if length != 3 else "aaa" for length in range(2, 60)]])) == "59.00\n"
assert oracle(make_input([["ab", "bc", "ca"]])) == "2.00\n"
assert oracle(make_input([path_words])) == "No solution.\n"
assert brute(["abc", "bcab"]) == "3.50"
assert brute(["a"]) == "No solution."
assert brute(["aba", "bab"]) == "3.00"
assert brute(["abc", "bca", "cab"]) == "3.00"

assert format_average(Fraction(2029, 676)) == "3.00"
assert format_average(Fraction(1000, 1)) == "1000.00"

rng_check = random.Random(7)
for _ in range(40):
    check_words = []
    for _ in range(rng_check.randint(1, 6)):
        length = rng_check.randint(1, 6)
        check_words.append("".join(rng_check.choice("abc") for _ in range(length)))
    check_input = make_input([check_words])
    if oracle(check_input) != brute(check_words) + "\n":
        raise RuntimeError(f"oracle mismatch on {check_words}")

suite = Suite("WORDRING", oracle, ROOT)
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

suite.random_cases(random_blocks, seeds=16, per_seed=50)

exhaustive_pool = ["c", "d", "cc", "cd", "dc", "dd", "ccd", "cdd", "ddc", "dcc"]


def exhaustive_blocks():
    import itertools
    subset_blocks = []
    for size in range(1, 5):
        for combination in itertools.combinations(exhaustive_pool, size):
            subset_blocks.append(list(combination))
    for start in range(0, len(subset_blocks), 25):
        chunk = subset_blocks[start:start + 25]
        yield f"g{start // 25:02d}", make_input(chunk)


suite.exhaustive_cases(exhaustive_blocks)

max_words = []
for index in range(100000):
    code = index % 676
    pair = chr(97 + code // 26) + chr(97 + code % 26)
    max_words.append(pair + "a" * 6 + pair)
assert oracle(make_input([max_words[:10]])) == "10.00\n"
suite.add("08_max_input", "max_edges", make_input([max_words]), expected="10.00\n")

many_blocks = [["abc"] for _ in range(40000)]
assert oracle(make_input([["abc"]] * 3)) == "No solution.\n" * 3
suite.add("09_max_output", "many_blocks", make_input(many_blocks),
          expected="No solution.\n" * 40000)

crlf_sample = SAMPLE.replace("\n", "\r\n")
suite.add_many("10_format", [
    crlf_sample,
    "3\nintercommunicational\nalkylbenzenesulfonate\ntetraiodophenolphthalein\n\n2\nabc\nbcab\n\n0\n",
    "\n\n" + SAMPLE + "\n\n",
    "003\nintercommunicational\nalkylbenzenesulfonate\ntetraiodophenolphthalein\n0\n",
    "3\r\nintercommunicational\r\nalkylbenzenesulfonate\r\ntetraiodophenolphthalein\r\n\r\n2\r\nabc\r\nbcab\r\n\r\n0\r\n",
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

report = suite.write()
print(f"{report['case_count']} cases across {len(set(c['class'] for c in report['cases']))} classes")
