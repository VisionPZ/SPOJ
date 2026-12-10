# TRICOUNT — Counting Triangles (SPOJ)

<https://www.spoj.com/problems/TRICOUNT/>

## Problem

Count all triangles (of every size and orientation) inside the triangular arrangement of level N. Input is T levels, N up to 10^6; answers fit in 64 bits. Source limit is 500 bytes.

| item | bound |
|---|---|
| test cases T | up to 10000 |
| level N | 1 to 10^6 |
| source limit | 500 bytes |
| judge limit | 1 s, 1536 MB, 500 B source |

Sample:

```
3
1
2
3
```

Output:

```
1
5
13
```

## Idea

A level-N triangle contains upward triangles and downward ones. Counting by side length gives

- upward: `sum (N-k+1)(N-k+2)/2` for k = 1..N
- downward: `sum (N-2k+1)(N-2k+2)/2` for k = 1..N/2

Both sums collapse to the single closed form `floor(N(N+2)(2N+1)/8)`, evaluated directly per case.

## Why It Works

1. An upward triangle of side k has its top corner on one of `(N-k+1)(N-k+2)/2` grid points.
2. A downward triangle of side k fits only when `N >= 2k`, with `(N-2k+1)(N-2k+2)/2` placements.
3. The two arithmetic sums simplify exactly to `N(N+2)(2N+1)/8`, rounded down.
4. `N <= 10^6` makes the product at most about `2 * 10^18`, which fits a signed 64-bit integer.

| term | meaning |
|---|---|
| `n` | level of the biggest triangle |
| `n*(n+2)*(2*n+1)/8` | integer division, which is the floor |

## Code

```nim
import strutils
let tokens = stdin.readAll.splitWhitespace
var position = 1
var output = ""
for _ in 0 ..< parseInt(tokens[0]):
  let level = int64(parseInt(tokens[position]))
  position += 1
  output.add $((level * (level + 2) * (2 * level + 1)) div 8)
  output.add '\n'
stdout.write output
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |
| all cases | O(T) | O(1) |

| measure | Big O |
|---|---|
| time | O(T) |
| space | O(1) |
