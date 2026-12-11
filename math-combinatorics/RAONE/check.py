#!/usr/bin/env python3
import sys


def main():
    input_path, expected_path, got_path = sys.argv[1:4]
    with open(input_path) as source:
        case_count = int(source.read().split()[0])
    with open(expected_path) as expected_file:
        expected = expected_file.read().split()
    with open(got_path) as got_file:
        got = got_file.read().split()
    if len(expected) != case_count or len(got) != case_count:
        return 1
    return 0 if expected == got else 1


sys.exit(main())
