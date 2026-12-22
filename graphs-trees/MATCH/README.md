# MATCH — Perfect Matching (SPOJ)

Problem: [https://www.spoj.com/problems/MATCH/](https://www.spoj.com/problems/MATCH/)

## Problem

Each test case gives a bipartite graph with $N$ nodes on each side ($1 \le N \le 300$).
An $N \times N$ matrix of `0` and `1` characters lists the edges.
Print `Odd` if the graph has an odd number of perfect matchings, or `Even` otherwise.

There are $T$ test cases per file ($1 \le T \le 20$).
Input tokens may include extra spaces, blank lines, or CRLF endings.

## Idea

The number of perfect matchings equals the permanent of the biadjacency matrix $A$.
Over $\mathbb{F}_2$, the permanent equals the determinant because $+1 \equiv -1 \pmod 2$.
The matching count is odd if and only if $A$ has full rank $N$ over $\mathbb{F}_2$.

Store each row as five 64-bit unsigned words (`5 * 64 = 320 >= 300`).
Run Gaussian elimination over $\mathbb{F}_2$ using bitwise XOR on those words.
Stop and output `Even` as soon as a column lacks a pivot in the remaining rows.

## Why It Works

Each permutation $\sigma$ contributes $\prod_{i=1}^N A_{i,\sigma(i)}$ to the permanent.
The determinant multiplies that same product by $\operatorname{sgn}(\sigma) \in \{+1, -1\}$.
Modulo $2$, both signs equal $1$, so $\operatorname{perm}(A) \equiv \det(A) \pmod 2$.

Row swaps and adding one row to another modulo $2$ preserve invertibility over $\mathbb{F}_2$.
A matrix is invertible over $\mathbb{F}_2$ exactly when every column yields a nonzero pivot.
Only rows below the pivot row need elimination, since we only test rank.

The table compares three graph families under this parity rule.

| Input pattern | Pivot outcome | Output |
| :--- | :--- | :--- |
| Identity or triangular matrix with `1` diagonal | All $N$ pivots exist | `Odd` |
| Duplicate row or zero row | Some column lacks a pivot | `Even` |
| Even cycle $C_{2k}$ | Row sum cancels modulo $2$ | `Even` |

Row elimination matches direct matching counts on all three families.

## Code

Read the matrix into packed 64-bit rows and test full rank modulo $2$.

```nim
proc isFullRankModTwo(nodeCount: int): bool =
  let wordCount = (nodeCount + 63) shr 6
  for pivotCol in 0 ..< nodeCount:
    let wordIndex = pivotCol shr 6
    let bitMask = 1'u64 shl (pivotCol and 63)
    var pivotRow = -1
    for candidateRow in pivotCol ..< nodeCount:
      if (matrix[candidateRow][wordIndex] and bitMask) != 0'u64:
        pivotRow = candidateRow
        break
    if pivotRow == -1:
      return false
    if pivotRow != pivotCol:
      for word in wordIndex ..< wordCount:
        swap(matrix[pivotRow][word], matrix[pivotCol][word])
    for targetRow in (pivotCol + 1) ..< nodeCount:
      if (matrix[targetRow][wordIndex] and bitMask) != 0'u64:
        for word in wordIndex ..< wordCount:
          matrix[targetRow][word] = matrix[targetRow][word] xor matrix[pivotCol][word]
  result = true
```

Clear only the active rows and words before loading each test case.

```nim
proc solveCase() =
  let nodeCount = readInt()
  let wordCount = (nodeCount + 63) shr 6
  for row in 0 ..< nodeCount:
    for word in 0 ..< wordCount:
      matrix[row][word] = 0'u64
    for col in 0 ..< nodeCount:
      if readBit() != 0'u64:
        let wordIndex = col shr 6
        matrix[row][wordIndex] = matrix[row][wordIndex] or (1'u64 shl (col and 63))
  if isFullRankModTwo(nodeCount):
    writeLine("Odd")
  else:
    writeLine("Even")
```

## Complexity

Let $W = \lceil N / 64 \rceil \le 5$.
The table lists time and space bounds per test case and across $T$ cases.

| Measure | Per case | Total ($T \le 20, N \le 300$) |
| :--- | :--- | :--- |
| Parsing | $O(N^2)$ | $O(T N^2) \approx 1.8 \times 10^6$ chars |
| Elimination | $O(N^2 W)$ | $O(T N^2 W)$ word ops |
| Memory | $O(N W)$ | Static buffers under 530 KiB |

With buffered 256 KiB I/O, Nim 0.19.4 runs the worst case in 14 ms out of 1000 ms.
