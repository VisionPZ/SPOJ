# RECTMAT — Rectangles in a Matrix (SPOJ)

Problem URL: https://www.spoj.com/problems/RECTMAT/

## Problem

You receive multiple test cases until end of file. Each line contains three integers $n$, $m$, and $k$ ($1 \le n, m \le 1000$, $1 \le k \le 6$).

Count the unordered sets of $k$ pairwise disjoint, non-empty axis-aligned rectangles inside an $n \times m$ grid. Print each answer modulo $10^9 + 7$.

## Idea

Compress every valid set of $k$ rectangles by keeping only the row and column lines that form a rectangle boundary. This reduces the arrangement to a grid of $R$ row strips and $C$ column strips.

At most $2k$ row lines and $2k$ column lines define $k$ rectangles, so $R, C \le 2k - 1 \le 11$. Let $c_{k, R, C}$ count compressed arrangements that span all $R$ row strips and all $C$ column strips.

Choosing $R + 1$ strictly increasing row lines from $0 \dots n$ and $C + 1$ strictly increasing column lines from $0 \dots m$ expands each compressed layout back into the full matrix:

$$f_k(n, m) = \sum_{R=1}^{2k-1} \sum_{C=1}^{2k-1} c_{k, R, C} \binom{n+1}{R+1} \binom{m+1}{C+1}$$

Compute $f_k(n, m)$ for $1 \le n, m \le 11$ once at startup with a row-major frontier DP. Recover every $c_{k, R, C}$ by triangular subtraction over Pascal's triangle, then answer each query in $O(k^2)$ time.

## Why It Works

Each rectangle has a unique top-left cell $(r, c)$. The frontier DP maintains a base-3 array describing each column above the current cell:

- Digit `0` marks an empty column.
- Digit `1` marks the leftmost column of an active rectangle from the previous row.
- Digit `2` marks a continuation column of that active rectangle.

One boolean flag records whether a brand-new rectangle started on the current row extends into the next column. At digit `1`, the transition either keeps the active rectangle or erases its entire contiguous run before deciding the current cell.

Because each rectangle starts at one cell and terminates cleanly once dropped, the DP counts every unordered set of $k$ disjoint rectangles once. The binomial basis is lower-triangular because $\binom{n+1}{R+1} = 0$ for $R > n$ and $\binom{R+1}{R+1} = 1$, so forward subtraction recovers every coefficient $c_{k, R, C}$ uniquely.

For non-guillotine layouts such as the 4-rectangle pinwheel on a $3 \times 3$ grid, no single horizontal or vertical cut separates the rectangles. The frontier DP handles all active rectangles together and counts pinwheels without special cases.

## Code

At startup, `initCoefficients` runs the frontier DP for widths $1 \dots 11$ and extracts $c_{k, R, C}$ via two passes of triangular subtraction:

```nim
proc initCoefficients() =
  initComb()
  for width in 1 .. MaxDim:
    solveGridDp(width)
  var mid: array[MaxDim + 1, array[MaxDim + 1, uint32]]
  for k in 1 .. MaxK:
    for row in 1 .. MaxDim:
      for colSpan in 1 .. MaxDim:
        var val = waysGrid[k][row][colSpan].uint64
        for j in 1 ..< colSpan:
          let sub = (mid[row][j].uint64 * comb[colSpan + 1][j + 1].uint64) mod ModVal64
          val = (val + ModVal64 - sub) mod ModVal64
        mid[row][colSpan] = uint32(val)
    for rowSpan in 1 .. MaxDim:
      for colSpan in 1 .. MaxDim:
        var val = mid[rowSpan][colSpan].uint64
        for i in 1 ..< rowSpan:
          let sub = (coef[k][i][colSpan].uint64 * comb[rowSpan + 1][i + 1].uint64) mod ModVal64
          val = (val + ModVal64 - sub) mod ModVal64
        coef[k][rowSpan][colSpan] = uint32(val)
```

Each query sums the compressed coefficients weighted by precomputed binomial values modulo $10^9 + 7$:

```nim
proc answerQuery(rows, cols, rects: int): uint32 =
  if rows * cols < rects:
    return 0'u32
  let maxR = if rows < 2 * rects - 1: rows else: 2 * rects - 1
  let maxC = if cols < 2 * rects - 1: cols else: 2 * rects - 1
  var total: uint64 = 0'u64
  for rowSpan in 1 .. maxR:
    let rowWays = comb[rows + 1][rowSpan + 1].uint64
    var inner: uint64 = 0'u64
    for colSpan in 1 .. maxC:
      let coeffVal = coef[rects][rowSpan][colSpan]
      if coeffVal != 0'u32:
        inner = (inner + coeffVal.uint64 * comb[cols + 1][colSpan + 1].uint64) mod ModVal64
    total = (total + rowWays * inner) mod ModVal64
  return uint32(total)
```

## Complexity

The table summarizes the time and space costs for maximum grid side $N = 1000$, maximum rectangle count $K = 6$, and query count $Q$.

| Phase | Time | Space |
| --- | --- | --- |
| Binomial table | $O(N \cdot K)$ | $O(N \cdot K)$ |
| Frontier DP precomputation | $O(K \cdot S \cdot D^2)$ | $O(K \cdot S + 3^D)$ |
| Coefficient extraction | $O(K \cdot D^3)$ | $O(K \cdot D^2)$ |
| Answering $Q$ queries | $O(Q \cdot K^2)$ | $O(1)$ per query |

Here $D = 2K - 1 = 11$ and $S = 24{,}416$ valid column profiles at width $11$. Precomputation runs in constant time independent of $N$ and $Q$.
