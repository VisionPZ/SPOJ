# DCEPC12E - End of Fun (SPOJ)

<https://www.spoj.com/problems/DCEPC12E/>

## Problem

Two N x N matrices A and B, then Q queries. Each query sets one element of A or B to a new value and asks for the sum of all entries of the matrix product A x B. Indices are 0-based.

| item | bound |
|---|---|
| N | 1 to 100 |
| Q | 1 to 100000 |
| matrix entries | -1000000 to 1000000 |

Sample:

```
2
1 2
3 4
4 3
2 1
3
A 1 1 2
B 0 1 3
A 0 0 10
```

Output:

```
40
40
103
```

## Idea

The sum of all entries of A x B is

```
sum over i, j of (A x B)[i][j]
  = sum over i, j, k of A[i][k] * B[k][j]
  = sum over k of (column sum of A at k) * (row sum of B at k)
```

So keep `columnA[k] = sum of A[i][k]` and `rowB[k] = sum of B[k][j]`, plus their dot product `total`. A query that changes one element by `delta` updates exactly one marginal and `total` in constant time.

## Why It Works

1. Expanding the product into the triple sum is exact, with no reordering assumptions beyond finite sums.
2. The triple sum factors into `sum_k columnA[k] * rowB[k]`, a dot product of two marginal vectors.
3. Changing `A[i][j]` to `value` moves `columnA[j]` by `delta = value - old`, so `total` moves by `delta * rowB[j]`.
4. Changing `B[i][j]` moves `rowB[i]` by `delta`, so `total` moves by `delta * columnA[i]`.
5. With `|entries| <= 10^6` and `N <= 100`, each marginal is at most `10^8` and `total` is at most `100 * 10^16 = 10^18`, which fits a signed 64-bit integer.

## Code

Marginals and the initial dot product:

```cpp
  for (int i = 0; i < n; i++) {
    for (int j = 0; j < n; j++) {
      columnA[j] += a[i][j];
      rowB[i] += b[i][j];
    }
  }
  long long total = 0;
  for (int k = 0; k < n; k++) total += columnA[k] * rowB[k];
```

One query in constant time:

```cpp
    if (which == 'A') {
      long long delta = value - a[i][j];
      a[i][j] = value;
      columnA[j] += delta;
      total += delta * rowB[j];
    } else {
      long long delta = value - b[i][j];
      b[i][j] = value;
      rowB[i] += delta;
      total += delta * columnA[i];
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| read matrices | O(N^2) | O(N^2) |
| each query | O(1) | O(1) |
| whole input | O(N^2 + Q) | O(N^2) |

| measure | Big O |
|---|---|
| time | quadratic in N plus linear in Q |
| space | O(N^2) for the two matrices |
