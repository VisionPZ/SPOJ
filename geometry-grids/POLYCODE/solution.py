#!/usr/bin/env python3
import sys
import math

sys.set_int_max_str_digits(50000)

def pair_decode(z):
    w = (math.isqrt(8 * z + 1) - 1) // 2
    t = w * (w + 1) // 2
    y = z - t
    x = w - y
    return x, y

def polygon_area_twice(code):
    n, tuple_code = pair_decode(code)
    remaining = tuple_code
    vertex_codes = []
    for _ in range(n - 1):
        v, remaining = pair_decode(remaining)
        vertex_codes.append(v)
    vertex_codes.append(remaining)
    area_twice = 0
    prev_x, prev_y = pair_decode(vertex_codes[-1])
    for vc in vertex_codes:
        x, y = pair_decode(vc)
        area_twice += prev_x * y - x * prev_y
        prev_x, prev_y = x, y
    return abs(area_twice)

data = sys.stdin.buffer.read()
lines = data.decode().splitlines()
output_lines = []
for line in lines:
    line = line.strip()
    if line == '*' or not line:
        if line == '*':
            break
        continue
    code = int(line)
    area_twice = polygon_area_twice(code)
    whole_part = area_twice // 2
    fractional = (area_twice % 2) * 5
    output_lines.append(f"{whole_part}.{fractional}")

sys.stdout.write('\n'.join(output_lines))
sys.stdout.write('\n')