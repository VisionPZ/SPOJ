# BTCODE_J — Grid Tiling (SPOJ)

Problem URL: https://www.spoj.com/problems/BTCODE_J/

## Problem

You receive $t$ test cases ($t \le 1000$). Each test case gives two integers $n$ and $k$ ($1 \le n \le 10^9$, $1 \le k \le 1000$).

Tile a $2 \times n$ courtyard using infinite copies of four shapes and their rotations: a $2 \times 2$ square, a $2 \times 1$ domino, an L-tromino, and a $1 \times 1$ square. Each tile has one of $k$ colors, and tiles that share an edge must differ in color.

Print the count of valid tilings modulo $10^9 + 7$. Corner-sharing tiles may match in color.

## Idea

Every tile has width at most $2$, so a column-by-column DP tracks only a tiny boundary. Only relative color equality matters between frontier cells, not concrete color names.

This reduces the DP to six states per column step:

- `FS` and `FD`: columns $1 \dots i$ are full, with matching or distinct colors in column $i$.
- `HS` and `HD`: one cell of column $i + 1$ is covered, matching or differing from the adjacent cell in column $i$.
- `PS` and `PD`: columns $1 \dots i + 1$ are full, delaying a jump of width $2$ by one step.

Because the transition weights depend only on $k$, binary matrix exponentiation jumps to column $n$ in $O(\log n)$ steps. For $k = 1$, only a single $2 \times 1$ tile ($n = 1$) or a single $2 \times 2$ tile ($n = 2$) works, so $n \ge 3$ gives $0$.

## Why It Works

No two edge-adjacent tiles share a color, so the tiles match the 4-connected monochromatic components of the coloring. Two cells in the same column share a horizontal edge, so they match in color if and only if one tile covers both.

When both orientations of a half-filled overhang are summed in `HS` and `HD`, every transition from `FS` or `FD` multiplies overhang counts by $2$. Leaving a half-filled overhang places a tile in the empty row cell, which touches both the overhang cell and its left neighbor.

That leaves $k - 1$ choices from `HS` and $k - 2$ choices from `HD`. The delayed states `PS` and `PD` convert width-2 placements into single-step matrix transitions, so the total count at column $n$ is `FS + FD`.

The transition multipliers stay below $2 \times 10^6$ for $k \le 1000$. Each dot product sums six products below $(10^9 + 7)^2$. That sum stays under $6.1 \times 10^{18}$ and fits inside an unsigned 64-bit integer before one modulo.

## Code

Two helpers multiply the row state vector and square the $6 \times 6$ transition matrix with one modulo per output cell:

```nim
proc mulVecMat(vec: StateVec, mat: TransMat): StateVec =
  var nextVec: StateVec
  for col in 0 ..< StateCount:
    var acc: uint64 = 0'u64
    for row in 0 ..< StateCount:
      acc += vec[row] * mat[row][col]
    nextVec[col] = acc mod ModVal
  return nextVec

proc mulMatMat(left: TransMat, right: TransMat): TransMat =
  var prod: TransMat
  for row in 0 ..< StateCount:
    for col in 0 ..< StateCount:
      var acc: uint64 = 0'u64
      for mid in 0 ..< StateCount:
        acc += left[row][mid] * right[mid][col]
      prod[row][col] = acc mod ModVal
  return prod
```

The solver handles $k = 1$ directly, builds the column-1 state vector and $6 \times 6$ transition matrix, and raises the matrix to $n - 1$:

```nim
  var exp = cols - 1'u64
  while exp > 0'u64:
    if (exp and 1'u64) != 0'u64:
      state = mulVecMat(state, base)
    exp = exp shr 1
    if exp > 0'u64:
      base = mulMatMat(base, base)

  return (state[0] + state[1]) mod ModVal
```

## Complexity

The table summarizes the runtime and memory bounds for $t$ test cases, grid length $n$, and fixed matrix size $S = 6$.

| Phase | Time | Space |
| --- | --- | --- |
| Input and output buffering | $O(t)$ | $O(1)$ |
| Per-query matrix exponentiation | $O(S^3 \log n)$ | $O(S^2)$ |
| Total over $t$ queries | $O(t \cdot S^3 \log n)$ | $O(1)$ |

With $S = 6$ and $\log_2 10^9 < 30$, each query performs fewer than $7000$ multiplications. Fixed-size arrays keep memory constant regardless of $t$, $n$, or $k$.
