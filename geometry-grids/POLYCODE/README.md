# POLYCODE — Polygon Encoder (SPOJ)
<https://www.spoj.com/problems/POLYCODE/>

## Problem

A polygon's integer-coordinate vertices are packed into a single natural number using the Cantor pairing function. Given that encoded number, compute the polygon's area.

The encoding works in three layers:

- Each vertex (x, y) becomes P2(x, y) = ((x+y)(x+y+1))/2 + y.
- An n-tuple of vertex codes goes through P2 recursively: Pn(a1,…,an) = P2(a1, Pn-1(a2,…,an)).
- A list ‹v1,…,vn› becomes L = P2(n, Pn(v1,…,vn)).

The input gives one encoded polygon per line, then a terminal `*` line. The output is one area per line, one decimal place, truncated (not rounded).

| Item | Bound |
| --- | --- |
| Coordinates | natural numbers |
| Vertices per polygon | 3 or more |
| Encoded number | unbounded |
| Test cases | unspecified |
| Time limit | 3117 ms |
| Memory limit | 1536 MB |

Sample:

```
2141
206
157895330
*
```

```
1.0
0.5
1.0
```

`2141` decodes to triangle (1,1), (2,0), (0,0) with area 1.0. `206` decodes to triangle (1,1), (1,0), (0,0) with area 0.5. `157895330` decodes to the unit square with area 1.0.

## Idea

Unpack the number from the outside in. The Cantor pairing function is bijective, so each decode step recovers exactly two components. Start by decoding L to get the vertex count n and the tuple code. Then decode the tuple code n−1 times to recover each vertex code. Decode each vertex code to get (x, y). Finally run the shoelace formula over the vertices and truncate to one decimal place.

The process is linear in the number of vertices. No geometry library is needed — the shoelace works on integer arithmetic.

Takeaway: a recursive encoding scheme reverses into a sequence of inverse-pairing steps, each costing one integer square root and a few arithmetic ops.

## Why It Works

1. The Cantor pairing function P2 maps every ordered pair (x, y) of natural numbers to a unique natural number, and its inverse recovers both components. The formula is closed form: w = ⌊(√(8z+1)−1)/2⌋ recovers x+y, then y = z − w(w+1)/2 and x = w − y.
2. The n-tuple encoding nests n−1 calls to P2: Pn(a1,…,an) = P2(a1, P2(a2, … P2(a_{n−1}, a_n)…)). The outermost pair splits off a1; the inner pair splits a2; and so on until the innermost pair (a_{n−1}, a_n) is the base case with no further nesting.
3. The list encoding prepends the length: L = P2(n, Pn(…)). The outer decode gives n, and the inner decode recovers the vertex codes.
4. The shoelace formula computes twice the signed area as Σ(x_i · y_{i+1} − x_{i+1} · y_i) over the closed polygon. For integer coordinates, the result is an integer, so the area is an integer or half-integer. Truncating one decimal place means printing whole_part and either `.0` or `.5`.

These are the quantities in one decode and area pass:

| Term | Meaning |
| --- | --- |
| `z` | the current encoded number |
| `w` | floor((√(8z+1)−1)/2), the sum x+y of the hidden pair |
| `t` | w(w+1)/2, the triangular number below z |
| `y` | z − t, the second component of the pair |
| `x` | w − y, the first component of the pair |
| `n` | vertex count, from the outer decode |
| `tuple_code` | the encoded n-tuple, from the outer decode |
| `vertex_codes` | the list of vertex encodings P2(x_i, y_i) |
| `area_twice` | the absolute value of the shoelace sum |

A script evaluates the sample step by step:

```
2141: L decode -> n=3, tuple=61
  decode(61) -> v1=4, rest=6
  decode(6)  -> v2=3, rest=0
  v3=0
  vertex codes: [4, 3, 0]
  decode(4) -> (1,1), decode(3) -> (2,0), decode(0) -> (0,0)
  area_twice = 2, area = 1.0
```

The other samples follow the same pattern.

## Code

**Input.** One buffer holds everything, and the loop strips whitespace and stops at `*`.

```python
import sys
import math

sys.set_int_max_str_digits(50000)

def pair_decode(z):
    w = (math.isqrt(8 * z + 1) - 1) // 2
    t = w * (w + 1) // 2
    y = z - t
    x = w - y
    return x, y
```

The single `int(line)` call handles big integers up to whatever the judge sends. Cost is one pass over the input bytes.

**Pair decode.** The inverse of the Cantor pairing function.

```python
def pair_decode(z):
    w = (math.isqrt(8 * z + 1) - 1) // 2
    t = w * (w + 1) // 2
    y = z - t
    x = w - y
    return x, y
```

`math.isqrt` gives the exact integer square root, so all three operations stay in integer arithmetic. Cost is O(log z) for the isqrt, plus a few multiplications.

**Polygon decoder.** Recover all vertex codes, then compute the area.

```python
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
```

The loop runs n−1 times to split the n-tuple into its components. The trailing `remaining` is the last vertex code. The shoelace loop walks the vertex list in one pass, updating the running sum with each edge. Cost is (2n+1) pair decodes plus n arithmetic terms.

**Output.** Each area is integer or half-integer, so formatting is direct.

```python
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
```

`area_twice // 2` is the integer part, and `(area_twice % 2) * 5` is either 0 or 5. Output collects in a list and writes once.

## Complexity

| Phase | Time | Space |
| --- | --- | --- |
| Input parse | O(total input characters) | O(input size) |
| Decode one polygon | O(n · log M) where M is the max encoded value | O(n) |
| Shoelace area | O(n) | O(1) |
| Output | O(number of cases) | O(lines) |

| Measure | Big O |
| --- | --- |
| Time per polygon | O(n · log M) |
| Total time | O(sum of n_i · log M_i) |
| Working space | O(max n) |

The integer square root on a big integer dominates the per-vertex cost. The naive approach of constructing all intermediate decodings as Python strings would cost much more — the algorithm stays in integer arithmetic throughout.