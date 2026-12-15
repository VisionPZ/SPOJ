# AEROLITE - Aerolite (SPOJ)

<https://www.spoj.com/problems/AEROLITE/>

## Problem

An RE is a string over `{ [ ( ) ] }` built from the empty string, concatenation, `(A)` when A has no `[ ] { }`, `[A]` when A has no `{ }`, and `{A}` for any RE. The depth is 0 for the empty string, the maximum over a concatenation, and one more than the inside for a wrapped part. Given L1 `{}` pairs, L2 `[]` pairs, L3 `()` pairs and a depth D, count the REs with exactly those parts and depth exactly D, modulo 11380. The input holds exactly 10 test cases.

| item | bound |
|---|---|
| test cases | exactly 10 |
| L1, L2, L3 | 0 to 10 |
| D | 0 to 30 |
| modulus | 11380 |

Sample (the statement shows only three of the ten lines):

```
1 1 1 1
0 0 6 3
1 1 1 2
```

Output:

```
6
57
8
```

## Idea

Every non-empty RE splits uniquely into a sequence of atoms, each atom being one wrapped RE, so an RE is a sequence of atoms and its depth is the maximum atom depth. Keep three tables for depth at most d: `roundCount[d][c]` (only `()`), `squareCount[d][b][c]` (`[]` and `()`), `fullCount[d][a][b][c]` (everything). An atom at depth d is `(X)` with X round at depth d-1, `[X]` with X square at depth d-1, or `{X}` with X full at depth d-1. A sequence of atoms is the convolution closure `seq = 1 + atom*seq`, computed in increasing count order, and the answer is `fullCount[D] - fullCount[D-1]`.

## Why It Works

1. Brackets are matched, so the atom starting at a position ends at its unique matching bracket: the atom decomposition of a string is unique and the count is over strings, not parses.
2. `(A)` may contain only `()`: that is exactly the round language, counted by `roundCount`.
3. `[A]` may contain `[]` and `()` but no `{}`: that is exactly the square language, counted by `squareCount`.
4. `{A}` may contain anything: that is the full language, counted by `fullCount`.
5. Concatenation takes the maximum depth and wrapping adds one, so the atoms available for depth at most d are built from the tables at depth d-1, and `1/(1-atom)` counts all sequences of them.
6. `fullCount[d]` counts depth at most d, so subtracting the depth at most d-1 table leaves depth exactly d.

| term | meaning |
|---|---|
| `atomRound` | generating polynomial of `(X)` atoms |
| `atomSquare` | generating polynomial of `[X]` and `(X)` atoms |
| `atomFull` | generating polynomial of `{X}`, `[X]` and `(X)` atoms |

## Code

```cpp
        roundCount[depth][0] = 1;
        for (int c = 1; c <= MAXL; ++c) {
            long long total = atomRound[c];
            for (int u = 1; u < c; ++u) {
                total += static_cast<long long>(atomRound[u]) * roundCount[depth][c - u];
            }
            roundCount[depth][c] = static_cast<int>(total % MOD);
        }
```

```cpp
                    if (a >= 1) {
                        value += fullCount[depth - 1][a - 1][b][c];
                    }
                    if (b >= 1 && a == 0) {
                        value += squareCount[depth - 1][b - 1][c];
                    }
                    if (c >= 1 && a == 0 && b == 0) {
                        value += roundCount[depth - 1][c - 1];
                    }
```

```cpp
        if (d == 0) {
            answer = fullCount[0][l1][l2][l3];
        } else {
            answer = fullCount[d][l1][l2][l3] - fullCount[d - 1][l1][l2][l3];
            if (answer < 0) {
                answer += MOD;
            }
        }
```

## Complexity

| phase | time | space |
|---|---|---|
| precompute | O(MAXD * MAXL^6) | O(MAXD * MAXL^3) |
| one case | O(1) | O(1) |

With MAXL = 10 and MAXD = 30 the precompute is about 5*10^7 additions and the tables hold 31*11^3 integers, well under 200 KB.
