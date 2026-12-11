#!/usr/bin/env python3
import sys


def parse(text):
    tokens = text.split()
    count = int(tokens[0])
    values = []
    for index in range(count):
        b, c, d = (int(tokens[1 + 3 * index]), int(tokens[2 + 3 * index]),
                   int(tokens[3 + 3 * index]))
        values.append((b, c, d))
    return values


def read_numbers(path):
    numbers = []
    for line in open(path):
        if line.strip():
            try:
                numbers.append(int(line))
            except ValueError:
                return None
    return numbers


def main():
    input_path, expected_path, got_path = sys.argv[1:4]
    values = parse(open(input_path).read())
    expected = read_numbers(expected_path)
    got = read_numbers(got_path)
    if expected is None or got is None:
        return 1
    if len(expected) != len(values) or len(got) != len(values):
        return 1
    for (b, c, d), want, have in zip(values, expected, got):
        exact = 2 * c - b - d
        if want != exact or have != exact:
            return 1
    return 0


sys.exit(main())
