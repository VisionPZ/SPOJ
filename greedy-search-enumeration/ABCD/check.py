#!/usr/bin/env python3
import sys


def valid(first, second):
    if len(second) != len(first):
        return False
    n = len(first) // 2
    counts = [0] * 4
    for a, b in zip(first, second):
        if a == b or not ('A' <= b <= 'D'):
            return False
        counts[ord(a) - 65] += 1
        counts[ord(b) - 65] += 1
    if any(count != n for count in counts):
        return False
    return all(second[index] != second[index - 1] for index in range(1, len(second)))


def tables(tokens):
    firsts = []
    position = 0
    while position < len(tokens):
        n = int(tokens[position])
        first = tokens[position + 1]
        position += 2
        if n < 1 or len(first) != 2 * n:
            return None
        if any(first[index] == first[index - 1] for index in range(1, len(first))):
            return None
        firsts.append(first)
    return firsts


def main():
    input_path, expected_path, got_path = sys.argv[1:4]
    firsts = tables(open(input_path).read().split())
    if not firsts:
        return 1
    expected = open(expected_path).read().split()
    got = open(got_path).read().split()
    if len(expected) != len(firsts) or len(got) != len(firsts):
        return 1
    for first, line in zip(firsts, expected):
        if not valid(first, line):
            return 1
    for first, line in zip(firsts, got):
        if not valid(first, line):
            return 1
    return 0


sys.exit(main())
