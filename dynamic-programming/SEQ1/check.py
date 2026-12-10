#!/usr/bin/env python3
import sys


def parse_input(path):
    cases = []
    for line in open(path):
        parts = line.split()
        if len(parts) == 7:
            cases.append(tuple(int(part) for part in parts))
    return cases


def valid(sequence, case):
    n, a0, b0, l0, a1, b1, l1 = case
    if len(sequence) != n or any(character not in '01' for character in sequence):
        return False
    zeros = [0]
    for character in sequence:
        zeros.append(zeros[-1] + (character == '0'))
    for start in range(n - l0 + 1):
        count = zeros[start + l0] - zeros[start]
        if not a0 <= count <= b0:
            return False
    for start in range(n - l1 + 1):
        ones = l1 - (zeros[start + l1] - zeros[start])
        if not a1 <= ones <= b1:
            return False
    return True


def main():
    input_path, expected_path, got_path = sys.argv[1:4]
    cases = parse_input(input_path)
    expected = [line.strip() for line in open(expected_path) if line.strip()]
    got = [line.strip() for line in open(got_path) if line.strip()]
    if len(expected) != len(cases) or len(got) != len(cases):
        return 1
    for case, want, have in zip(cases, expected, got):
        if want == "-1":
            if have != "-1":
                return 1
            continue
        if have == "-1":
            return 1
        if not valid(want, case) or not valid(have, case):
            return 1
    return 0


sys.exit(main())
