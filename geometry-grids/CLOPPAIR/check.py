#!/usr/bin/env python3
import math
import sys


def parse(text):
    tokens = text.split()
    count = int(tokens[0])
    return [(int(tokens[1 + 2 * index]), int(tokens[2 + 2 * index])) for index in range(count)]


def minimum_distance(points):
    order = sorted(range(len(points)), key=lambda index: (points[index][0], points[index][1]))
    active = []
    best = None
    left = 0
    for position, index in enumerate(order):
        x, y = points[index]
        if best is not None:
            while left < position:
                dx = x - points[order[left]][0]
                if dx * dx <= best:
                    break
                active.remove((points[order[left]][1], order[left]))
                left += 1
        window = math.isqrt(best) + 1 if best is not None else None
        for entry in active:
            if window is not None:
                if entry[0] < y - window:
                    continue
                if entry[0] > y + window:
                    break
            other = entry[1]
            dx = x - points[other][0]
            dy = y - points[other][1]
            candidate = dx * dx + dy * dy
            if best is None or candidate < best:
                best = candidate
        active.append((y, index))
        active.sort()
    if best is None:
        best = sum((points[0][axis] - points[1][axis]) ** 2 for axis in range(2))
    return best


def valid_pair(line, points, best):
    parts = line.split()
    if len(parts) != 3:
        return False
    first, second = int(parts[0]), int(parts[1])
    if not (0 <= first < second < len(points)):
        return False
    dx = points[first][0] - points[second][0]
    dy = points[first][1] - points[second][1]
    if dx * dx + dy * dy != best:
        return False
    printed = float(parts[2])
    return abs(printed - math.sqrt(best)) <= 5e-7


def main():
    input_path, expected_path, got_path = sys.argv[1:4]
    points = parse(open(input_path).read())
    best = minimum_distance(points)
    expected = [line.rstrip("\n") for line in open(expected_path) if line.strip()]
    got = [line.rstrip("\n") for line in open(got_path) if line.strip()]
    if len(expected) != 1 or len(got) != 1:
        return 1
    if not valid_pair(expected[0], points, best):
        return 1
    if not valid_pair(got[0], points, best):
        return 1
    return 0


sys.exit(main())
