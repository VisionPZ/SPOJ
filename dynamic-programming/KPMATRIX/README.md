# KPMATRIX — Matrix (SPOJ)

<https://www.spoj.com/problems/KPMATRIX/>

## Problem

A matrix of integers, two bounds `A` and `B`, are given. The task is to count the submatrices whose element sum lies between `A` and `B`, inclusive.

Input: `N M`, then `N` rows of `M` values, then `A B`.

Output: one integer, the number of qualifying submatrices.

| Quantity | Bound |
|---|---|
| Rows and columns | `1 <= N, M <= 250` |
| Sum of any submatrix | absolute value at most `10^9` |
| Bounds | `-10^9 <= A <= B <= 10^9` |
| Time limit | 10000 ms |
| Memory limit | 1536 MB |

Sample input:

```text
3 3
1 0 0
0 1 0
0 0 1
1 3
```

Sample output:

```text
26
```

## Idea

Fix the top and bottom rows. Between them, every submatrix becomes a contiguous slice of a one-dimensional array of column sums. Counting valid submatrices is then a prefix-sum range query.

For each pair of rows, add the new row into `columnSum`. Build prefix sums over the columns. A submatrix between two columns `i` and `j` has sum `prefix[j] - prefix[i]`. We need `A <= prefix[j] - prefix[i] <= B`, which is `prefix[j] - B <= prefix[i] <= prefix[j] - A`. A Fenwick tree over compressed prefix values counts earlier `prefix[i]` in that range in `O(log M)`.

The program transposes the matrix when it has more rows than columns, so the outer row-pair loop runs over the smaller dimension. The naive way checks all four borders and costs `O(N^2 M^2)`.

## Why It Works

1. A submatrix is determined by its top row, bottom row, left column, and right column.
2. For fixed top and bottom, `columnSum[c]` is the sum of that column inside the strip.
3. A submatrix of the strip is a contiguous column range, so its sum is the difference of two prefix sums.
4. The inequality `A <= prefix[j] - prefix[i] <= B` rearranges to a value range for `prefix[i]`.
5. Processing columns left to right inserts only earlier prefixes, so every counted pair has `i < j`.

| Symbol | Meaning |
|---|---|
| `columnSum[c]` | sum of column `c` between the current top and bottom rows |
| `prefix[c]` | prefix sum of `columnSum` |
| `sortedPrefix` | compressed values for the Fenwick tree |
| `answer` | number of qualifying submatrices |

For the sample identity matrix, the qualifying sums are `1` for 19 submatrices, `2` for 6, and `3` for 1. The total is `19 + 6 + 1 = 26`.

## Code

The outer pair of loops fixes the strip and accumulates column sums.

```cpp
    for (long long topRow = 0; topRow < rowCount; ++topRow) {
        std::fill(columnSum.begin(), columnSum.end(), 0);
        for (long long bottomRow = topRow; bottomRow < rowCount; ++bottomRow) {
            for (long long column = 0; column < columnCount; ++column) {
                columnSum[column] += matrix[bottomRow][column];
            }
            prefix[0] = 0;
            for (long long column = 0; column < columnCount; ++column) {
                prefix[column + 1] = prefix[column] + columnSum[column];
            }
            sortedPrefix.assign(prefix.begin(), prefix.end());
            std::sort(sortedPrefix.begin(), sortedPrefix.end());
```

The Fenwick query counts earlier prefixes inside the allowed value window.

```cpp
            for (long long column = 0; column <= columnCount; ++column) {
                long long lowValue = prefix[column] - upperBound;
                long long highValue = prefix[column] - lowerBound;
                int lowPosition = static_cast<int>(
                    std::lower_bound(sortedPrefix.begin(), sortedPrefix.end(), lowValue) -
                    sortedPrefix.begin()) + 1;
                int highPosition = static_cast<int>(
                    std::upper_bound(sortedPrefix.begin(), sortedPrefix.end(), highValue) -
                    sortedPrefix.begin());
                answer += fenwick.rangeSum(lowPosition, highPosition);
                int currentPosition = static_cast<int>(
                    std::lower_bound(sortedPrefix.begin(), sortedPrefix.end(), prefix[column]) -
                    sortedPrefix.begin()) + 1;
                fenwick.add(currentPosition, 1);
            }
```

The Fenwick tree stores counts and answers prefix-count queries.

```cpp
    void add(int position, int value) {
        while (position <= size) {
            tree[position] += value;
            position += position & -position;
        }
    }

    int prefixSum(int position) const {
        int result = 0;
        while (position > 0) {
            result += tree[position];
            position -= position & -position;
        }
        return result;
    }

    int rangeSum(int leftPosition, int rightPosition) const {
        if (leftPosition > rightPosition) {
            return 0;
        }
        return prefixSum(rightPosition) - prefixSum(leftPosition - 1);
    }
```

## Complexity

Let `R = min(N, M)` and `C = max(N, M)` after transposition.

| Phase | Time | Space |
|---|---|---|
| One row pair | `O(C log C)` | `O(C)` |
| All row pairs | `O(R^2 C log C)` | `O(C)` |
| Transpose | `O(N M)` | `O(N M)` |

Total time is `O(R^2 C log C)` and total space is `O(N M + C)`. The four-border scan pays `O(R^2 C^2)` and is far slower at the maximum size.
