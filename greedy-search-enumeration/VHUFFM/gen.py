#!/usr/bin/env python3
import heapq
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent

SAMPLE_IN = """2 5 5 10 20 25 40
2 5 4 2 2 1 1
3 7 20 5 8 5 12 6 9
4 6 10 23 18 25 9 12
0
"""

SAMPLE_OUT = """Set 1; average length 2.10
    A: 1100
    B: 1101
    C: 111
    D: 10
    E: 0

Set 2; average length 2.20
    A: 11
    B: 00
    C: 01
    D: 100
    E: 101

Set 3; average length 1.69
    A: 1
    B: 00
    C: 20
    D: 01
    E: 22
    F: 02
    G: 21

Set 4; average length 1.32
    A: 32
    B: 1
    C: 0
    D: 2
    E: 31
    F: 33

"""


def encode_heap(radix, freqs):
    symbol_count = len(freqs)
    padded_count = symbol_count
    while (padded_count - 1) % (radix - 1) != 0:
        padded_count += 1
    heap = []
    serial = 0
    for symbol_pos, freq in enumerate(freqs):
        heapq.heappush(heap, (freq, symbol_pos, serial, ("leaf", symbol_pos)))
        serial += 1
    for fictitious_pos in range(symbol_count, padded_count):
        heapq.heappush(heap, (0, fictitious_pos, serial, ("leaf", None)))
        serial += 1
    while len(heap) > 1:
        chosen = [heapq.heappop(heap) for _ in range(radix)]
        children = []
        for digit, item in enumerate(chosen):
            children.append((digit, item[3]))
        combined = (sum(item[0] for item in chosen),
                    min(item[1] for item in chosen), serial, ("node", children))
        serial += 1
        heapq.heappush(heap, combined)
    codes = [""] * symbol_count

    def walk(node, prefix):
        if node[0] == "leaf":
            if node[1] is not None:
                codes[node[1]] = prefix
        else:
            for digit, child in node[1]:
                walk(child, prefix + str(digit))

    walk(heap[0][3], "")
    return codes


def encode_slow(radix, freqs):
    symbol_count = len(freqs)
    padded_count = symbol_count
    while (padded_count - 1) % (radix - 1) != 0:
        padded_count += 1
    nodes = []
    for symbol_pos, freq in enumerate(freqs):
        nodes.append([freq, symbol_pos, ("leaf", symbol_pos)])
    for fictitious_pos in range(symbol_count, padded_count):
        nodes.append([0, fictitious_pos, ("leaf", None)])
    while len(nodes) > 1:
        nodes.sort(key=lambda item: (item[0], item[1]))
        group = nodes[:radix]
        rest = nodes[radix:]
        children = [(digit, group[digit][2]) for digit in range(radix)]
        combined_freq = sum(item[0] for item in group)
        combined_earliest = min(item[1] for item in group)
        rest.append([combined_freq, combined_earliest, ("node", children)])
        nodes = rest
    codes = [""] * symbol_count

    def walk(node, prefix):
        if node[0] == "leaf":
            if node[1] is not None:
                codes[node[1]] = prefix
        else:
            for digit, child in node[1]:
                walk(child, prefix + str(digit))

    walk(nodes[0][2], "")
    return codes


def oracle(text):
    tokens = text.split()
    cursor = 0
    lines = []
    case_number = 0
    while True:
        radix = int(tokens[cursor])
        cursor += 1
        if radix == 0:
            break
        symbol_count = int(tokens[cursor])
        cursor += 1
        freqs = [int(token) for token in tokens[cursor:cursor + symbol_count]]
        cursor += symbol_count
        case_number += 1
        codes = encode_heap(radix, freqs)
        weighted = sum(freq * len(code) for freq, code in zip(freqs, codes))
        total = sum(freqs)
        lines.append("Set %d; average length %.2f" % (case_number, weighted / total))
        for symbol_pos, code in enumerate(codes):
            lines.append("    %s: %s" % (chr(65 + symbol_pos), code))
        lines.append("")
    return "\n".join(lines) + "\n"


assert oracle(SAMPLE_IN) == SAMPLE_OUT
assert encode_heap(2, [5, 7, 8, 15]) == ["110", "111", "10", "0"]
assert encode_heap(3, [5, 7, 8, 15]) == ["11", "12", "0", "2"]
assert encode_heap(4, [10, 23, 18, 25, 9, 12]) == ["32", "1", "0", "2", "31", "33"]

rng = random.Random(20261129)
for _ in range(300):
    radix = rng.randint(2, 5)
    symbol_count = rng.randint(2, 7)
    freqs = [rng.randint(1, 9) for _ in range(symbol_count)]
    assert encode_heap(radix, freqs) == encode_slow(radix, freqs)


def write(name, cases):
    input_text = "".join(" ".join(map(str, case)) + "\n" for case in cases) + "0\n"
    (ROOT / "in" / f"{name}.txt").write_text(input_text)
    (ROOT / "out" / f"{name}.out").write_text(oracle(input_text))


def build():
    write("2_edges", [
        (2, 2, 1, 1), (2, 3, 1, 1, 1), (3, 2, 5, 7), (4, 2, 5, 7),
        (5, 3, 1, 1, 1), (10, 2, 999, 999), (2, 26, *([5] * 26)),
        (10, 26, *([999] * 26)), (3, 7, 20, 5, 8, 5, 12, 6, 9),
    ])
    write("3_wide", [
        (radix, 26, *[((symbol_pos * 37 + radix * 11) % 999) + 1 for symbol_pos in range(26)])
        for radix in range(2, 11)
    ])
    random_cases = []
    for _ in range(120):
        radix = rng.randint(2, 10)
        symbol_count = rng.randint(2, 26)
        random_cases.append((radix, symbol_count, *[rng.randint(1, 999) for _ in range(symbol_count)]))
    write("4_random", random_cases)
    io_cases = []
    for case_pos in range(1500):
        radix = (case_pos % 9) + 2
        io_cases.append((radix, 26, *[rng.randint(1, 999) for _ in range(26)]))
    write("5_io", io_cases)


(ROOT / "in").mkdir(exist_ok=True)
(ROOT / "out").mkdir(exist_ok=True)
write("1_sample", [(2, 5, 5, 10, 20, 25, 40), (2, 5, 4, 2, 2, 1, 1),
                   (3, 7, 20, 5, 8, 5, 12, 6, 9), (4, 6, 10, 23, 18, 25, 9, 12)])
build()
