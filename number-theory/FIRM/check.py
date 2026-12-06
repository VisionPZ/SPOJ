#!/usr/bin/env python3
import sys


def minimum_days(permutation):
    visited = [False] * len(permutation)
    maximum = 1
    has_pair = False
    for start in range(len(permutation)):
        if visited[start]:
            continue
        length = 0
        current = start
        while not visited[current]:
            visited[current] = True
            length += 1
            current = permutation[current]
        maximum = max(maximum, length)
        if length == 2:
            has_pair = True
    if maximum == 1:
        return 0
    if maximum == 2:
        return 1
    return 2


def main():
    if len(sys.argv) != 3:
        print("usage: check.py input.txt candidate.txt")
        return 2
    with open(sys.argv[1], encoding="ascii") as input_file:
        tokens = input_file.read().split()
    with open(sys.argv[2], encoding="ascii") as candidate_file:
        lines = [line.strip() for line in candidate_file.read().splitlines() if line.strip()]
    position = 0
    dealer_count = int(tokens[position])
    position += 1
    required = [int(tokens[position + index]) - 1 for index in range(dealer_count)]
    position += dealer_count
    if not lines:
        print("empty output")
        return 1
    try:
        days = int(lines[0])
    except ValueError:
        print("first line is not a day count")
        return 1
    expected = minimum_days(required)
    if days != expected:
        print(f"day count {days} does not match minimum {expected}")
        return 1
    if len(lines) < days + 1:
        print("missing day lines")
        return 1
    holdings = list(range(dealer_count))
    for day in range(days):
        parts = lines[day + 1].split()
        if not parts:
            print(f"day {day + 1} is empty")
            return 1
        count = int(parts[0])
        if len(parts) != count + 1:
            print(f"day {day + 1} declares {count} exchanges but lists {len(parts) - 1}")
            return 1
        involved = set()
        for token in parts[1:]:
            if token.count("-") != 1:
                print(f"day {day + 1} has invalid exchange {token!r}")
                return 1
            first_text, second_text = token.split("-")
            first = int(first_text) - 1
            second = int(second_text) - 1
            if not (0 <= first < dealer_count and 0 <= second < dealer_count):
                print(f"day {day + 1} exchange out of range")
                return 1
            if first == second:
                print(f"day {day + 1} exchanges a dealer with himself")
                return 1
            if first in involved or second in involved:
                print(f"day {day + 1} reuses dealer")
                return 1
            involved.add(first)
            involved.add(second)
            holdings[first], holdings[second] = holdings[second], holdings[first]
    if holdings != required:
        print("final holdings do not match the required owners")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
