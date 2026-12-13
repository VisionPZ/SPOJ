# BRKSTRNG - Breaking String (SPOJ)

<https://www.spoj.com/problems/BRKSTRNG/>

## Problem

A string of N characters must be broken at M given positions. Breaking a piece of length L costs L, and the order of the breaks changes the total cost. For every test case print the minimum total cost. Input runs to EOF.

| item | bound |
|---|---|
| cases | at most 100 |
| N | 2 to 10000000 |
| M | 1 to 1000, M < N |
| positions | 1 to N-1, ascending |

Sample:

```
20 3
3 8 10
20 4
2 3 8 10
```

Output:

```
37
40
```

## Idea

The M break positions split the string into P = M+1 pieces. Breaking a piece is the reverse of merging two adjacent pieces, and merging costs the sum of their lengths. So the answer is the minimum-cost ordered merge of P weights, which is the interval DP

```
dp[i][j] = position[j+1] - position[i] + min over k in [i, j-1] of dp[i][k] + dp[k+1][j]
```

The cost `position[j+1] - position[i]` obeys the quadrangle inequality, so the optimal split satisfies

```
opt[i][j-1] <= opt[i][j] <= opt[i+1][j]
```

and Knuth optimization narrows each minimum to that window, turning the cubic DP into a quadratic one.

## Why It Works

1. Every break of a piece [a, b) costs b-a, exactly the weight of an internal node in the binary merge tree over the pieces.
2. Any merge order corresponds to a legal break order (break in reverse), so minimizing the merge cost equals minimizing the break cost.
3. The interval DP covers every split point; optimal substructure holds because the cost of the enclosing piece is independent of how the inside was split.
4. For `w(i, j) = position[j+1] - position[i]` the quadrangle inequality holds, so the argmin is monotone and Knuth's bounds are safe.
5. Costs are at most `N * ceil(log2(M+1)) < 10^8`, kept in 64-bit accumulators.

| term | meaning |
|---|---|
| `pieces` | M+1 pieces between consecutive break points |
| `position` | 0, the M break positions, then N |
| `mid` | monotone optimal split table |

## Code

```cpp
        int low = mid[(size_t)left * pieces + right - 1];
        int high = mid[(size_t)(left + 1) * pieces + right];
        if (high > right - 1) high = right - 1;
```

```cpp
          leftPart++;
          rightPart += pieces;
          long long value = *leftPart + *rightPart;
          if (value < bestValue) {
            bestValue = value;
            bestSplit = split;
          }
```

```cpp
        row[right] = bestValue + (position[right + 1] - position[left]);
        mid[(size_t)left * pieces + right] = bestSplit;
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(M^2) | O(M^2) |

| measure | Big O |
|---|---|
| time | quadratic in M per case, linear in the input size |
| space | O(M^2) for the DP and split tables |
