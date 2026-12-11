#!/usr/bin/env python3
import sys


def lcs_length(first, second):
    previous = [0] * (len(second) + 1)
    for i in range(1, len(first) + 1):
        current = [0] * (len(second) + 1)
        for j in range(1, len(second) + 1):
            if first[i - 1] == second[j - 1]:
                current[j] = previous[j - 1] + 1
            else:
                current[j] = max(previous[j], current[j - 1])
        previous = current
    return previous[len(second)]


def is_subsequence(needle, haystack):
    position = 0
    for character in haystack:
        if position < len(needle) and needle[position] == character:
            position += 1
    return position == len(needle)


def main():
    input_path, expected_path, got_path = sys.argv[1:4]
    pairs = [line.split() for line in open(input_path) if line.strip()]
    expected = [line.rstrip("\n") for line in open(expected_path) if line.strip()]
    got = [line.rstrip("\n") for line in open(got_path) if line.strip()]
    if len(expected) != len(pairs) or len(got) != len(pairs):
        return 1
    for pair, want, have in zip(pairs, expected, got):
        first, second = pair
        shortest = len(first) + len(second) - lcs_length(first, second)
        if len(want) != shortest or not is_subsequence(first, want) or not is_subsequence(second, want):
            return 1
        if len(have) != shortest or not is_subsequence(first, have) or not is_subsequence(second, have):
            return 1
    return 0


sys.exit(main())
