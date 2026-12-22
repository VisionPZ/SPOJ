# SNAKYNUM — Snaky Numbers (SPOJ)

Problem URL: https://www.spoj.com/problems/SNAKYNUM/

## Problem

You receive $T$ test cases. Each test case contains two integers $N$ and $M$ ($1 \le N \le 10^9$, $2 \le M \le 10^9 + 7$).

A non-negative integer without leading zeros is snaky if adjacent digits strictly alternate between increasing and decreasing. Every single-digit integer from `0` through `9` is snaky. For each test case, print the count of snaky numbers of length at most $N$ modulo $M$.

## Idea

Split length-$L$ snaky numbers ($L \ge 2$) by their final digit $d$ and last direction:

- $\mathrm{up}_L[d]$ counts sequences ending with a rise (`prev < d`), so $d \in \{1, \dots, 9\}$.
- $\mathrm{dn}_L[d]$ counts sequences ending with a fall (`prev > d`), so $d \in \{0, \dots, 8\}$.

Reindex both arrays onto $0 \dots 8$ by setting $u_L[i] = \mathrm{up}_L[i + 1]$ and $w_L[i] = \mathrm{dn}_L[8 - i]$. Both directions then share one $9 \times 9$ transition matrix $P$, where $P_{i, j} = 1$ if and only if $i + j \ge 8$:

$$u_L = P w_{L-1}, \qquad w_L = P u_{L-1}$$

Adding the two equations collapses the state from 18 entries to 9. Define $s_L = u_L + w_L$, so $s_L = P s_{L-1}$ for all $L \ge 3$ with base vector $s_2[i] = 2i + 1$.

The answer for $N \ge 2$ equals $10 + \mathbf{1}^\top \left(\sum_{k=0}^{N-2} P^k\right) s_2 \pmod M$. Compute the geometric matrix sum $S(K) = \sum_{k=0}^{K-1} P^k$ for $K = N - 1$ using iterative binary doubling.

## Why It Works

For length $2$, no leading zero is allowed, so the first digit lies in $\{1, \dots, 9\}$. That gives $\mathrm{up}_2[i + 1] = i$ and $\mathrm{dn}_2[8 - i] = i + 1$ for $0 \le i \le 8$. Their sum is $s_2[i] = 2i + 1$, totaling $81$ two-digit snaky numbers plus $10$ single-digit numbers.

For $L \ge 3$, digit `0` is valid as a previous digit in a rising step, while digit `9` is valid in a falling step:

$$u_L[i] = \sum_{j=0}^{i} \mathrm{dn}_{L-1}[j] = \sum_{j=8-i}^{8} w_{L-1}[j], \qquad w_L[i] = \sum_{p=9-i}^{9} \mathrm{up}_{L-1}[p] = \sum_{j=8-i}^{8} u_{L-1}[j]$$

Because $P$ acts identically on both vectors, linearity preserves $s_L = u_L + w_L = P s_{L-1}$ at every length. Thus no direction flag is needed after combining $u_2$ and $w_2$.

The binary doubling loop maintains $(S(m), P^m)$ and applies two exact identities from the highest bit of $K$ down to bit $0$:

- Doubling step: $S(2m) = S(m) + P^m S(m)$ and $P^{2m} = P^m P^m$.
- Odd step: $S(2m + 1) = S(2m) + P^{2m}$ and $P^{2m + 1} = P P^{2m}$.

Multiplying by $P$ is a reverse suffix sum over each column, so the odd step costs $O(9^2)$ time. With $M \le 10^9 + 7$, a dot product of nine values below $M$ is at most $9(10^9 + 6)^2 < 9.01 \times 10^{18}$. That fits in unsigned 64-bit arithmetic without overflow before taking the single final remainder.

## Code

The helper `mulMat` computes a $9 \times 9$ matrix product modulo $M$, and `mulByP` applies $P$ via a column suffix sum:

```nim
proc mulMat(a, b: Mat9; modVal: uint64): Mat9 =
  for i in 0 .. 8:
    for j in 0 .. 8:
      var acc = 0'u64
      for k in 0 .. 8:
        acc += a[i][k] * b[k][j]
      result[i][j] = acc mod modVal

proc mulByP(a: Mat9; modVal: uint64): Mat9 =
  for j in 0 .. 8:
    var acc = 0'u64
    for i in 0 .. 8:
      acc += a[8 - i][j]
      if acc >= modVal:
        acc -= modVal
      result[i][j] = acc
```

The solver `solveSnaky` handles $N = 1$ directly and evaluates the geometric sum for $N \ge 2$:

```nim
proc solveSnaky(n, modVal: uint64): uint64 =
  if n == 1'u64:
    return 10'u64 mod modVal
  let steps = n - 1'u64
  var highestBit = 0
  var temp = steps
  while temp > 1'u64:
    temp = temp shr 1
    inc highestBit
  var powMat: Mat9
  var sumMat: Mat9
  for i in 0 .. 8:
    powMat[i][i] = 1'u64
  for bit in countdown(highestBit, 0):
    var prod = mulMat(powMat, sumMat, modVal)
    addMat(sumMat, prod, modVal)
    powMat = mulMat(powMat, powMat, modVal)
    if ((steps shr bit) and 1'u64) != 0'u64:
      addMat(sumMat, powMat, modVal)
      powMat = mulByP(powMat, modVal)
  var total = 10'u64 mod modVal
  for j in 0 .. 8:
    var colSum = 0'u64
    for i in 0 .. 8:
      colSum += sumMat[i][j]
      if colSum >= modVal:
        colSum -= modVal
    let initWeight = uint64(2 * j + 1) mod modVal
    total = (total + colSum * initWeight) mod modVal
  return total
```

## Complexity

The table reports time and space costs for $T$ test cases, maximum length $N$, and matrix dimension $d = 9$.

| Phase | Time | Space |
| --- | --- | --- |
| Geometric matrix doubling per query | $O(d^3 \log N)$ | $O(d^2)$ |
| Total across $T$ test cases | $O(T d^3 \log N)$ | $O(d^2)$ plus I/O buffers |

Because $d = 9$ is fixed, each test case performs at most $30$ doubling steps and runs in constant memory.
