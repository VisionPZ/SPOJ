# MATRIX2 — Submatrix of submatrix (SPOJ)

<https://www.spoj.com/problems/MATRIX2/>

## Problem

A large matrix P is described by its first column: every next cell in a row follows `P[i][j] = (P[i][j-1] * 71 + 17) mod 100 + 1`. Pick an A × B window Q of P, then pick a C × D window K that lies strictly inside Q, touching none of Q's border. Report the largest possible value of `sum(Q) - sum(K)`.

Input starts with the test count t. Each case gives `N M A B C D`, then N lines with `P[i][1]`. Output one integer per case: the best difference.

| Item | Bound |
|---|---|
| test cases t | 1 ≤ t ≤ 10 |
| matrix size | 1 ≤ N, M ≤ 1000 |
| Q size | 1 ≤ A ≤ N, 1 ≤ B ≤ M |
| K size | 0 ≤ C ≤ A − 2, 0 ≤ D ≤ B − 2 |
| cell values | 1 to 100 |
| judge limits | 1 s, 1536 MB, 50000 B source |

The matrix bound N × M ≤ 10⁶ per case drives the design: every pass over P must be linear.

The sample:

```
1
3 3 3 3 1 1
1
2
3
```

```
260
```

## Idea

Slide a window over the K sums and keep the smallest value in view, like a line of people ordered by height where a shorter newcomer makes everyone taller behind him irrelevant.

The algorithm is a 2D monotonic deque. Compute every Q sum and every K sum with a prefix sum. Then run a minimum filter over the K-sum grid, first along each row and then down each column. Each deque holds candidate indices with increasing values, so its front is always the window minimum, and each index enters and leaves once. The cost is O(1) amortized per cell. Rescanning every K position for every Q would cost O(N²M²) comparisons.

The takeaway: separate the window sums from the window minimum, then let two deque passes do the minimum in linear time.

## Why It Works

1. Each row of P is fixed by its first value, so the N input numbers describe the whole matrix.
2. A prefix sum turns any rectangle into four lookups: `S[r+h][c+w] - S[r][c+w] - S[r+h][c] + S[r][c]`.
3. K is strictly inside Q when its top-left corner lies in rows `[i+1, i+A-C-1]` and columns `[j+1, j+B-D-1]`, giving `(A-C-1) × (B-D-1)` candidates.
4. A minimum over a fixed rectangle splits into row minima followed by column minima, because the two directions are independent.
5. The deque keeps indices increasing and values increasing. A new value pops the back while the back is at least as large, and an index older than the window leaves from the front.
6. The answer is the largest `Qsum - Kmin` over all Q positions.

| Term | Meaning |
|---|---|
| `rows`, `cols` | matrix dimensions N and M |
| `qRows`, `qCols` | outer window Q dimensions A and B |
| `kRows`, `kCols` | inner window K dimensions C and D |
| `blockSum` | sum of every C × D window of P |
| `windowRows` | `A - C - 1`, legal K rows inside one Q |
| `windowCols` | `B - D - 1`, legal K columns inside one Q |
| `rowMinimum` | horizontal minimum of `blockSum` over `windowCols` |
| `windowMinimum` | vertical minimum of `rowMinimum` over `windowRows` |

The last row is exactly the smallest K sum available to each Q.

A script-traced example with N=5, M=6, A=4, B=5, C=1, D=2 and first column 1, 2, 3, 4, 5:

```
P:
    [1, 89, 37, 45, 13, 41]
    [2, 60, 78, 56, 94, 92]
    [3, 31, 19, 67, 75, 43]
    [4, 2, 60, 78, 56, 94]
    [5, 73, 1, 89, 37, 45]
K sums (row, col):
     90  126   82   58   54
     62  138  134  150  186
     34   50   86  142  118
      6   62  138  134  150
     78   74   90  126   82
Q sums:
    870 1130
    890 1150
per Q:
   Q(0,0) sum=870 interior K=[138, 134, 50, 86] min=50 diff=820
   Q(0,1) sum=1130 interior K=[134, 150, 86, 142] min=86 diff=1044
   Q(1,0) sum=890 interior K=[50, 86, 62, 138] min=50 diff=840
   Q(1,1) sum=1150 interior K=[86, 142, 138, 134] min=86 diff=1064
answer 1064
```

The winning Q is the bottom-right one: its 2 × 2 block of K sums has minimum 86.

## Code

**Input scanner.** Walks one buffer by index and consumes digits only:

```cpp
int nextInt() {
  while (scanPos < inputLength && inputData[scanPos] <= ' ') ++scanPos;
  int value = 0;
  while (scanPos < inputLength && inputData[scanPos] >= '0' && inputData[scanPos] <= '9') {
    value = value * 10 + (inputData[scanPos] - '0');
    ++scanPos;
  }
  return value;
}
```

**Row generation.** One input value starts a row; the recurrence fills the rest in place:

```cpp
    for (int row = 0; row < rows; ++row) {
      int value = nextInt();
      for (int col = 0; col < cols; ++col) {
        matrix[row][col] = value;
        value = (value * 71 + 17) % 100 + 1;
      }
    }
```

**Prefix sum.** Each cell stores the sum of everything above and to its left:

```cpp
    for (int row = 0; row < rows; ++row) {
      for (int col = 0; col < cols; ++col) {
        prefixSum[row + 1][col + 1] = matrix[row][col] + prefixSum[row][col + 1]
            + prefixSum[row + 1][col] - prefixSum[row][col];
      }
    }
```

**Rectangle lookup.** Four corners answer any window sum in constant time:

```cpp
int rectangleSum(int row, int col, int height, int width) {
  return prefixSum[row + height][col + width] - prefixSum[row][col + width]
       - prefixSum[row + height][col] + prefixSum[row][col];
}
```

**Horizontal minimum filter.** One deque per row, popped from the back by value and from the front by age:

```cpp
void slidingMinimumRows(int rowCount, int colCount, int windowWidth,
                        int source[][maxSide], int target[][maxSide]) {
  for (int row = 0; row < rowCount; ++row) {
    int head = 0;
    int tail = 0;
    for (int col = 0; col < colCount; ++col) {
      int value = source[row][col];
      while (tail > head && source[row][dequeStore[tail - 1]] >= value) --tail;
      dequeStore[tail++] = col;
      if (dequeStore[head] <= col - windowWidth) ++head;
      if (col >= windowWidth - 1) target[row][col - windowWidth + 1] = source[row][dequeStore[head]];
    }
  }
}
```

**Vertical minimum filter.** The same deque logic, now walking rows inside one column:

```cpp
void slidingMinimumColumns(int rowCount, int colCount, int windowHeight,
                           int source[][maxSide], int target[][maxSide]) {
  for (int col = 0; col < colCount; ++col) {
    int head = 0;
    int tail = 0;
    for (int row = 0; row < rowCount; ++row) {
      int value = source[row][col];
      while (tail > head && source[dequeStore[tail - 1]][col] >= value) --tail;
      dequeStore[tail++] = row;
      if (dequeStore[head] <= row - windowHeight) ++head;
      if (row >= windowHeight - 1) target[row - windowHeight + 1][col] = source[dequeStore[head]][col];
    }
  }
}
```

**Combining the passes.** The horizontal pass shrinks the width, the vertical pass shrinks the height:

```cpp
      int windowRows = qRows - kRows - 1;
      int windowCols = qCols - kCols - 1;
      slidingMinimumRows(blockRows, blockCols, windowCols, blockSum, rowMinimum);
      int horizontalCount = blockCols - windowCols + 1;
      slidingMinimumColumns(blockRows, horizontalCount, windowRows, rowMinimum, windowMinimum);
```

**Answer scan.** Each Q pairs its own sum with the minimum K sum at offset `(1, 1)` inside it:

```cpp
      for (int row = 0; row + qRows <= rows; ++row) {
        for (int col = 0; col + qCols <= cols; ++col) {
          int value = rectangleSum(row, col, qRows, qCols) - windowMinimum[row + 1][col + 1];
          if (value > bestDifference) bestDifference = value;
        }
      }
```

## Complexity

Every stage reads each matrix cell a constant number of times.

| Phase | Time | Space |
|---|---|---|
| input read | one pass over input bytes | input bytes |
| matrix generation | O(NM) | O(NM) |
| prefix sum | O(NM) | O(NM) |
| K sums | O((N−C+1)(M−D+1)) | O(NM) |
| horizontal minimum | O((N−C+1)(M−D+1)) | O(NM) |
| vertical minimum | O((N−C+1)(M−D+1)) | O(NM) |
| Q scan | O((N−A+1)(M−B+1)) | O(1) |
| output | one line per case | O(1) |

| Measure | Big O |
|---|---|
| Time | O(NM) per test case |
| Space | O(NM) for the fixed tables |

A naive nested scan over every Q and every K inside it costs O(N²M²), while the two deque passes settle all K minima in O(NM).
