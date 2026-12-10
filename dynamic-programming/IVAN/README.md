# IVAN — Ivan and his interesting game (SPOJ)

<https://www.spoj.com/problems/IVAN/>

## Problem

Given two sequences of positive integers, repeatedly remove a positive number of elements from the end of each sequence and pay cost (S1 − K1) × (S2 − K2), where S is the sum of the removed elements and K is the number of elements removed. Both sequences must be emptied in the same move. Minimize the total cost.

| Input | Three lines: L1 L2, then L1 numbers for seq1, then L2 numbers for seq2. |
|---|---|
| Output | One integer: minimum total cost. |
| Limits | L1, L2 ≤ 2000; each element ≤ 1000. |
| Time | 1 s |
| Memory | 1536 MB |

### Sample

```
Input:
3 2
1 2 3
1 2

Output:
2
```

## Idea

Rewrite the cost as (Σ(ai − 1)) × (Σ(bj − 1)): each element with value v contributes (v − 1) to the sum. The problem reduces to partitioning both sequences into the same number of segments (ω) and matching segment sums pairwise. A single element taken alone from one sequence pairs with a whole block from the other. This yields an O(L1·L2) DP where each step peels one element from one sequence against a suffix of the other.

## Why It Works

Define b1[i] = A[i] − 1 and b2[j] = B[j] − 1, both non‑negative. Let ps1[i] = Σb1[1..i], ps2[j] = Σb2[1..j]. Let D[i][j] be the minimum cost for the first i elements of A and first j elements of B.

1. **Base cases**: D[1][j] = b1[1] × (ps2[j] − j). One element from seq1 paired with all of seq2. D[i][1] = b2[1] × (ps1[i] − i), symmetric.

2. **Recurrence**: The last move takes either A[i] alone with a suffix B[k+1..j] of seq2, or B[j] alone with a suffix A[k+1..i] of seq1.
   - D[i][j] = min over k < j of D[i−1][k] + b1[i] × (ps2[j] − ps2[k] − (j−k))
   - D[i][j] = min over k < i of D[k][j−1] + (ps1[i] − ps1[k] − (i−k)) × b2[j]

3. **Optimization**: The min over k separates into a term that depends only on k and a term that depends only on (i, j):
   - The row sub‑problem: b1[i] × (ps2[j] − j) + min_{k<j} (D[i−1][k] − b1[i] × (ps2[k] − k))
   - The column sub‑problem: b2[j] × (ps1[i] − i) + min_{k<i} (D[k][j−1] − b2[j] × (ps1[k] − k))
   Both minima are maintained incrementally, reducing O(N³) to O(N²).

4. **Non‑crossing property**: In an optimal solution, each element of one sequence is taken either alone or as part of a block matching a single element from the other sequence. This is the key lemma that justifies the recurrence.

### Worked example

A = [1, 2, 3], B = [1, 2] → b1 = [0, 1, 2], b2 = [0, 1].

| i | j | b1[i] | ps1[i]−i | b2[j] | ps2[j]−j | row min | col min | D[i][j] |
|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 0 | 0 | 0 | 0 | − | − | 0 |
| 1 | 2 | 0 | 0 | 1 | 1 | − | − | 0 |
| 2 | 1 | 1 | 1 | 0 | 0 | − | − | 0 |
| 3 | 1 | 2 | 3 | 0 | 0 | − | − | 0 |
| 2 | 2 | 1 | 1 | 1 | 1 | 0 | 0 | 1 |
| 3 | 2 | 2 | 3 | 1 | 1 | 0 | 2 | 2 |

The minima are maintained as running values: row min for i=3 starts at D[2][1]−b1[3]×(ps2[1]−1) = 0−2×0 = 0; col min for column 2 after i=2 is D[1][1]−b2[2]×(ps1[1]−1) = 0, then after D[2][2] adds D[2][1]−b2[2]×(ps1[2]−2) = −1 making it −1. The final answer D[3][2] = min(2×1+0, 1×3+(−1)) = min(2, 2) = 2.

## Code

```cpp
table[1][j] = (int64)(arr1[1] - 1) * (int64)(prefix2[j] - j);
table[i][1] = (int64)(arr2[1] - 1) * (int64)(prefix1[i] - i);
```

Base rows and columns: one element from one sequence paired with a full prefix of the other.

```cpp
int64 term1 = b1i * (int64)(prefix2[j] - j) + rowBest;
```

Row‑based recurrence: peel A[i] alone and pair it with a suffix of B. `rowBest` tracks min_{k<j} (table[i−1][k] − b1i × (ps2[k] − k)).

```cpp
int64 term2 = b2j * (int64)(prefix1[i] - i) + colBest[j-1];
```

Column‑based recurrence: peel B[j] alone and pair it with a suffix of A. `colBest` is an array indexed by (j−1), tracking min_{k<i} (table[k][j−1] − b2j × (ps1[k] − k)).

```cpp
table[i][j] = std::min(term1, term2);
```

Pick the cheaper of the two options.

```cpp
colBest[j-1] = std::min(colBest[j-1],
          table[i-1][j-1] - b2j * (int64)(prefix1[i-1] - (i-1)));
        rowBest = std::min(rowBest,
          table[i-1][j] - b1i * (int64)(prefix2[j] - j));
```

Update running minima: `rowBest` for the next j in the same row sweep; `colBest[j-1]` for the next i in the same column.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Input + prefix sums | O(L1 + L2) | O(L1 + L2) |
| DP table | O(L1 × L2) | O(L1 × L2) |
| **Total** | **O(L1 × L2)** | **O(L1 × L2)** |

The naive O(L1² × L2²) DP enumerates all split points explicitly and becomes infeasible for L ≈ 2000. The O(N²) optimization exploits the linear separability of each min‑over‑k expression, reducing the inner loops to a single update per cell.