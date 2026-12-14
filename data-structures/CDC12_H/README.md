# CDC12_H - Ronny and the Rainbow People (SPOJ)

<https://www.spoj.com/problems/CDC12_H/>

## Problem

A line of N people starts with the number 0 on every letter. Q queries follow, each one naming an interval [A, B]:

- `modification A B`: add one to every person in [A, B]; print `OK`.
- `answer A B`: print the sum of the letters in [A, B].

For each test case print `Scenario #i:` and then one line per query.

| item | bound |
|---|---|
| cases T | up to 100 |
| N | up to 100000 |
| Q | up to 100000 |
| judge limit | 0.3-1 s, 1536 MB, 50000 B source |

Sample:

```
2
4 4
answer 1 4
modification 1 2
modification 2 3
answer 2 2
8 6
modification 2 4
modification 4 8
modification 4 5
answer 8 8
modification 5 7
answer 4 8
```

Output:

```
Scenario #1:
0
OK
OK
2
Scenario #2:
OK
OK
OK
1
OK
11
```

## Idea

Keep the values as a difference array `D`, so `value[i]` is the prefix sum of `D`. A range addition `[l, r] += 1` becomes `D[l] += 1` and `D[r+1] -= 1`. The prefix sum of the values is `P(x) = x * sum(D[1..x]) - sum((i-1) * D[i])`, so two Fenwick trees, one over `D` and one over `(i-1) * D[i]`, answer both query types in logarithmic time.

## Why It Works

1. `value[i] = sum(D[1..i])`, so a range addition is exactly the two difference-array point updates.
2. `P(x) = sum over i <= x of sum over j <= i of D[j] = x * sum(D[1..x]) - sum((j-1) * D[j])`, by counting each `D[j]` once per covered position.
3. A Fenwick tree returns `sum(D[1..x])` and `sum((j-1) * D[j])` in O(log N) each.
4. The answer for `[A, B]` is `P(B) - P(A-1)`, and every modification only touches the two endpoints.

| term | meaning |
|---|---|
| `treeA` | Fenwick tree over the difference array `D` |
| `treeB` | Fenwick tree over `(i-1) * D[i]` |
| `prefixSum` | `P(x)`, the sum of the first x letters |

## Code

```cpp
inline void update(int n, int position, int delta, long long weighted) {
  for (int index = position; index <= n; index += index & -index) {
    treeA[index] += delta;
    treeB[index] += weighted;
  }
}
```

```cpp
inline long long prefixSum(int position) {
  long long sumA = 0;
  long long sumB = 0;
  for (int index = position; index > 0; index -= index & -index) {
    sumA += treeA[index];
    sumB += treeB[index];
  }
  return sumA * position - sumB;
}
```

```cpp
        update(n, left, 1, left - 1);
        if (right < n) update(n, right + 1, -1, -right);
```

## Complexity

| phase | time | space |
|---|---|---|
| one query | O(log N) | O(1) |
| one test case | O(N + Q log N) | O(N) |

| measure | Big O |
|---|---|
| time | O(N + Q log N) per test case |
| space | O(N) |
