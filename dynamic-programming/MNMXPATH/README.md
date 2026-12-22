# MNMXPATH — Min Max 01 Path (SPOJ)

Problem URL: https://www.spoj.com/problems/MNMXPATH/

## Problem

Given $T$ test cases (around $10$), each case provides two binary strings $A[1 \dots N]$ and $B[1 \dots M]$ ($1 \le N, M \le 100{,}000$). Cell $(i, j)$ in the $N \times M$ grid holds $A[i] \cdot B[j]$ gold coins.

A shortest path from $(1, 1)$ to $(N, M)$ moves only down or right and visits $N + M - 1$ cells. For each test case, print the maximum and minimum number of coins on any shortest path.

## Idea

Cell $(i, j)$ equals $1$ if and only if both $A[i] = 1$ and $B[j] = 1$. Let $s_A$ and $s_B$ count the `'1'` characters in $A$ and $B$.

If $s_A = 0$ or $s_B = 0$, every cell holds $0$, so both answers equal $0$. Otherwise, the maximum path value always equals $s_A + s_B - 1$.

For the minimum value when $s_A, s_B > 0$, handle three cases:

- If both strings lack `'0'`, every cell holds $1$, so the minimum is $N + M - 1$.
- If only $A$ lacks `'0'`, do all down moves inside a `'0'` column, giving $s_B$. Symmetrically, if only $B$ lacks `'0'`, the minimum is $s_A$.
- If both strings contain `'0'`, let $L_A, L_B$ count leading `'1'`s and $R_A, R_B$ count trailing `'1'`s. The minimum is $\min(L_A, L_B) + \min(R_A, R_B)$.

## Why It Works

For the maximum, assign each `'1'` row and `'1'` column its rank among `'1'` positions. Every step along a shortest path moves down or right, so consecutive `'1'` cells strictly increase the sum of their ranks.

That rank sum runs from $2$ to $s_A + s_B$, capping any path at $s_A + s_B - 1$ coins. Visit all $s_B$ `'1'` columns on the first `'1'` row, then the remaining $s_A - 1$ `'1'` rows.

For the minimum when both strings contain `'0'`, the top-left $L_A \times L_B$ subgrid holds all `'1'`s. Any shortest path must take at least $\min(L_A, L_B)$ steps inside it to reach the first `'0'` row or column.

Symmetrically, the bottom-right $R_A \times R_B$ subgrid holds all `'1'`s and costs at least $\min(R_A, R_B)$ coins. Because a `'0'` row and a `'0'` column separate the two corners, a zero-cost bridge always links the entry boundary to the exit boundary.

## Code

`scanBinaryStats` reads each binary token in place from the input buffer and records its length, `'1'` count, and extreme `'0'` positions:

```nim
proc scanBinaryStats(
  buf: string;
  pos: var int;
  bitLen: var int;
  oneCount: var int;
  firstZero: var int;
  lastZero: var int
): bool =
  let totalLen = buf.len
  while pos < totalLen and buf[pos] <= ' ':
    inc pos
  if pos >= totalLen:
    return false
  let startPos = pos
  var ones = 0
  var firstZ = -1
  var lastZ = -1
  while pos < totalLen and buf[pos] > ' ':
    let relIdx = pos - startPos
    if buf[pos] == '1':
      inc ones
    else:
      if firstZ == -1:
        firstZ = relIdx
      lastZ = relIdx
    inc pos
  bitLen = pos - startPos
  oneCount = ones
  firstZero = firstZ
  lastZero = lastZ
  return true
```

`computeMinMax` applies the closed-form maximum and minimum formulas from those four scalar statistics per string:

```nim
proc computeMinMax(
  rowLen, rowOnes, rowFirstZero, rowLastZero: int;
  colLen, colOnes, colFirstZero, colLastZero: int;
  maxVal, minVal: var int
) =
  if rowOnes == 0 or colOnes == 0:
    maxVal = 0
    minVal = 0
    return
  maxVal = rowOnes + colOnes - 1
  if rowFirstZero == -1 and colFirstZero == -1:
    minVal = rowLen + colLen - 1
  elif rowFirstZero == -1:
    minVal = colOnes
  elif colFirstZero == -1:
    minVal = rowOnes
  else:
    let leadRows = rowFirstZero
    let leadCols = colFirstZero
    let tailRows = rowLen - 1 - rowLastZero
    let tailCols = colLen - 1 - colLastZero
    let enterCost = if leadRows < leadCols: leadRows else: leadCols
    let exitCost = if tailRows < tailCols: tailRows else: tailCols
    minVal = enterCost + exitCost
```

## Complexity

The table summarizes the cost of processing each test case of dimensions $N$ and $M$, plus the full input buffer of size $S$.

| Phase | Time | Space |
| --- | --- | --- |
| Bulk input read | $O(S)$ | $O(S)$ |
| Per-case scan | $O(N + M)$ | $O(1)$ |
| Answer computation | $O(1)$ | $O(1)$ |
| Buffered output | $O(T)$ | $O(1)$ |

No grid is allocated in memory. Every test case runs in one linear pass over the characters of $A$ and $B$.
