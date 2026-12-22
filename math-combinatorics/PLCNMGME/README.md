# PLCNMGME — Place-name game (SPOJ)

Problem URL: https://www.spoj.com/problems/PLCNMGME/

## Problem

You receive an integer $N$ ($N \le 1000$) followed by $N$ city names. Each city name has length between $2$ and $10$ letters and starts and ends with a consonant.

Count the ways to pick $21$ cities so that each of the $21$ English consonants starts one city and ends one city. Print the answer modulo $100000007$.

## Idea

Only the first and last consonants of each city affect valid selections. Build a $21 \times 21$ count matrix $M$ where $M_{u,v}$ counts cities starting with consonant $u$ and ending with consonant $v$.

Choosing $21$ cities with one start per consonant and one end per consonant selects a bijection $\sigma$ from start consonants to end consonants. Each bijection contributes $\prod_{i=0}^{20} M_{i,\sigma(i)}$ city choices, so the answer equals the matrix permanent modulo $100000007$:

$$\operatorname{perm}(M) = \sum_{\sigma \in S_{21}} \prod_{i=0}^{20} M_{i,\sigma(i)} \pmod{100000007}$$

First eliminate forced rows and columns that hold a single nonzero entry, and return $0$ if any row or column is all zero. Then evaluate the reduced matrix permanent with Glynn's formula using a Gray-code walk over sign vectors.

## Why It Works

For an $m \times m$ matrix $M$, Glynn's formula fixes $\delta_0 = +1$. It sums over every vector $\delta \in \{+1\} \times \{-1, +1\}^{m-1}$:

$$\operatorname{perm}(M) = \frac{1}{2^{m-1}} \sum_{\delta} \left(\prod_{j=0}^{m-1} \delta_j\right) \prod_{i=0}^{m-1} \left(\sum_{j=0}^{m-1} \delta_j M_{i,j}\right)$$

Expanding the product collects $\delta_j^{c_j}$ for column $j$, where $c_j$ counts rows choosing column $j$. Summing over $\delta_j$ cancels every term with any odd exponent $c_j + 1$. Since $\sum_j c_j = m$, only $c_j = 1$ for every $j$ survives.

Stepping through $\delta_1, \dots, \delta_{m-1}$ in Gray-code order flips one column sign per step. Each flip shifts every row sum by $\pm 2 M_{i,j}$ and negates the sign.

Every row sum stays in $[-1000, 1000]$, so multiplying six row sums yields at most $10^{18}$ and fits in signed 64-bit integer range. Padding unused slots to $1$ keeps the four-chunk product overflow-free and reduces modular reductions per step from $21$ to $7$.

Because $100000007$ is prime, $2$ has modular inverse $50000004$. Multiplying the final remainder by $50000004^{m-1} \bmod 100000007$ divides by $2^{m-1}$.

## Code

The solver reads the cities into the $21 \times 21$ matrix and eliminates any zero or single-entry row or column before calling Glynn's loop:

```nim
    var row = 0
    while row < size:
      var nonzero = 0
      var onlyCol = 0
      for col in 0 ..< size:
        if mat[row][col] != 0:
          inc nonzero
          onlyCol = col
      if nonzero == 0:
        return 0'i64
      if nonzero == 1:
        factor = (factor * mat[row][onlyCol]) mod ModVal
        let last = size - 1
        if row != last:
          for col in 0 ..< size:
            mat[row][col] = mat[last][col]
        if onlyCol != last:
          for r in 0 ..< size:
            mat[r][onlyCol] = mat[r][last]
        dec size
        changed = true
        break
      inc row
```

The main loop updates one column by Gray code, evaluates the padded product in four overflow-free chunks, and alternates the sign:

```nim
  var step = 1
  while step < limit:
    let bitIdx = trailingZeros(step)
    let bitMask = 1 shl bitIdx
    let col = bitIdx + 1
    mask = mask xor bitMask
    if (mask and bitMask) != 0:
      for r in 0 ..< size:
        rowSum[r] -= twoCol[col][r]
    else:
      for r in 0 ..< size:
        rowSum[r] += twoCol[col][r]
    let p0 = (rowSum[0] * rowSum[1] * rowSum[2] * rowSum[3] * rowSum[4] * rowSum[5]) mod ModVal
    let p1 = (rowSum[6] * rowSum[7] * rowSum[8] * rowSum[9] * rowSum[10] * rowSum[11]) mod ModVal
    let p2 = (rowSum[12] * rowSum[13] * rowSum[14] * rowSum[15] * rowSum[16] * rowSum[17]) mod ModVal
    let p3 = rowSum[18] * rowSum[19] * rowSum[20]
    let prod = (((p0 * p1) mod ModVal) * ((p2 * p3) mod ModVal)) mod ModVal
    if (step and 1) == 0:
      total += prod
    else:
      total -= prod
    inc step
```

## Complexity

The table summarizes time and space costs for input count $N$, alphabet size $A = 21$, and reduced matrix dimension $m \le A$.

| Phase | Time | Space |
| --- | --- | --- |
| Input scan and matrix build | $O(N \cdot L)$ | $O(A^2)$ |
| Forced-edge elimination | $O(A^3)$ | $O(A^2)$ |
| Glynn Gray-code permanent | $O(m \cdot 2^{m-1})$ | $O(A^2)$ |

Here $L \le 10$ is the maximum city name length. Even when $m = 21$, Glynn's loop runs $2^{20} = 1{,}048{,}576$ iterations in fixed memory.
