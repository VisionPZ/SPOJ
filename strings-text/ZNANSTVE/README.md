# ZNANSTVE - Science (SPOJ)

<https://www.spoj.com/problems/ZNANSTVE/>

## Problem

A table holds R rows and C columns of lowercase letters, and no two columns are equal. Rows are deleted from the top. How many rows can go while every remaining column stays different?

The first line gives R and C. The next R lines give the table. One integer is printed: the largest number of deletable top rows.

| item | bound |
|---|---|
| R (rows) | 2 to 1000 |
| C (columns) | 2 to 1000 |
| letters | lowercase English |
| judge time | 1 s |
| judge memory | 1536 MB |

Sample:

```
2 6
dobarz
adatak
```

Output:

```
0
```

## Idea

Read each column from its bottom letter upward, and the table turns into C strings. Two columns become equal exactly when the cut sits below their last differing letter. The smallest legal height is one more than the longest shared suffix, so the answer is R minus that height.

The algorithm reverses every column, sorts the C reversed strings, and scans neighboring pairs for their common prefix. The largest such prefix m gives the answer R - 1 - m. The naive alternative tries every cut height and compares all columns, which costs O(R^2 C).

## Why It Works

1. Deleting k top rows leaves a suffix of the table, and each column becomes a suffix of its original string.
2. Two columns are equal on the remaining table exactly when their common suffix is at least as long as the remaining table.
3. Let m be the longest suffix shared by any two columns. A remaining height L is legal exactly when L > m.
4. The smallest legal height is m + 1, so the answer is R - (m + 1).
5. In sorted order, the largest common prefix of any pair equals the largest common prefix of some adjacent pair, so one scan finds m.

| term | meaning |
|---|---|
| R | number of rows |
| m | longest shared suffix of two columns |
| answer | R - 1 - m |

Worked example on the third sample:

```
4 6
mrvica
mrvica
marica
mateja
```

The reversed columns are `mmmm`, `aarr`, `trvv`, `eiii`, `jccc`, `aaaa`. Sorted they are `aaaa`, `aarr`, `eiii`, `jccc`, `mmmm`, `trvv`. Neighboring prefixes have lengths 2, 0, 0, 0, 0, so m = 2 and the answer is 4 - 1 - 2 = 1.

## Code

Building each reversed column from the bottom row:

```cpp
    for (int rowIndex = rowCount - 1; rowIndex >= 0; rowIndex--) {
      columns[columnIndex].push_back(rows[rowIndex][columnIndex]);
    }
```

The loop starts at the last row, so each string begins with the bottom letter. Its cost is O(R) per column.

Scanning one neighboring pair after the sort:

```cpp
    while (shared < rowCount && previous[shared] == current[shared]) shared++;
```

The bound `rowCount` keeps the scan inside both strings. The scan costs O(R C) in total.

The final line:

```cpp
  std::printf("%d\n", rowCount - longestSharedSuffix - 1);
```

## Complexity

| phase | time | space |
|---|---|---|
| read the table | O(R C) | O(R C) |
| reverse columns | O(R C) | O(R C) |
| sort columns | O(R C log C) | O(R C) |
| neighbor scan | O(R C) | O(1) |

| measure | Big O |
|---|---|
| time | O(R C log C) |
| space | O(R C) |

The naive form costs O(R^2 C), because it rebuilds the column comparison for every cut height.
