#!/usr/bin/env python3
import math
import sys


def closed(volume):
    return 3 * math.sqrt(3.0) / 2 * (4 * volume) ** (2 / 3)


def close(first, second):
    return abs(first - second) <= max(1e-6, 1e-6 * abs(second))


def main():
    input_path, expected_path, got_path = sys.argv[1:4]
    volumes = [int(token) for token in open(input_path).read().split()[1:]]
    expected = [float(line) for line in open(expected_path) if line.strip()]
    got = [float(line) for line in open(got_path) if line.strip()]
    if len(expected) != len(volumes) or len(got) != len(volumes):
        return 1
    for volume, want, have in zip(volumes, expected, got):
        exact = closed(volume)
        if not close(want, exact) or not close(have, exact):
            return 1
    return 0


sys.exit(main())
