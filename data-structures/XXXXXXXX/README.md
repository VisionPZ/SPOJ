# XXXXXXXX - Sum of Distinct Numbers (SPOJ)

<https://www.spoj.com/problems/XXXXXXXX/>

## Problem

An array of N integers supports two operations: `U x y` sets the x-th element to y, and `Q x y` asks for the sum of the distinct values among positions x..y (for {1, 2, 3, 2, 7} the answer is 1+2+3+7 = 13).

| item | bound |
|---|---|
| N | up to 50000 |
| Q | up to 100000 |
| values | signed 32-bit |

Sample:

```
5
1 2 4 2 3
3
Q 2 4
U 4 7
Q 2 4
```

Output:

```
6
13
```

## Idea

Let `next[i]` be the next position holding the same value as position i (or N+1). A value contributes to `[l, r]` only at its last occurrence inside the range, so the answer is the sum of `a[i]` over positions `i` in `[l, r]` with `next[i] > r`.

`next[]` is maintained with a `std::map<int, std::set<int>>` of positions per value: changing position x only relinks x and its predecessor/successor in the old and new value chains. The pairs `(i, next[i])` with weight `a[i]` live in a Fenwick tree over positions whose nodes hold compressed Fenwick trees over `next` values. Every `next` value that can ever appear is collected in a first offline pass over the operations, so each node's inner tree is built once at full size.

## Why It Works

1. Among the occurrences of one value inside `[l, r]`, the last one has its next occurrence outside the range (`next[i] > r`), while every earlier one points to another occurrence still inside the range. Summing `a[i]` over `next[i] > r` therefore counts each distinct value exactly once.
2. An update removes x from the old value's ordered set and inserts it into the new one; only the predecessor in each chain changes its `next` pointer, plus x itself, so `next[]` remains exact.
3. A Fenwick node over positions aggregates weights of a prefix of positions, and its inner Fenwick over sorted `next` values aggregates those with `next` above any threshold. `bitSum(r, r) - bitSum(l - 1, r)` is exactly the range sum with `next[i] > r`.
4. Every coordinate used by any update was registered during the offline pass, so no later point update falls outside a node's compressed coordinate list.

| term | meaning |
|---|---|
| `nxt[i]` | next position with the same value, N+1 if none |
| `coord[i]` | sorted distinct next values ever stored in Fenwick node i |
| `fen[i]` | inner Fenwick over weights for node i |
| `totalSum[i]` | sum of all weights currently in node i |

## Code

```cpp
static long long bitSum(int p, int threshold) {
  long long result = 0;
  for (int i = p; i > 0; i -= i & -i) {
    int idx = int(std::upper_bound(coord[i].begin(), coord[i].end(), threshold) -
                  coord[i].begin());
    long long prefix = 0;
    for (int j = idx; j > 0; j -= j & -j) {
      prefix += fen[i][j];
    }
    result += totalSum[i] - prefix;
  }
  return result;
}
```

```cpp
  if (p) changeNext(p, nx);
  std::set<int>& target = positions[y];
  auto ins = target.insert(x).first;
  int qq = 0;
  int m = n + 1;
  if (ins != target.begin()) qq = *std::prev(ins);
  auto tn = std::next(ins);
  if (tn != target.end()) m = *tn;
  if (qq) changeNext(qq, x);
  changeNext(x, m);
  changeValue(x, y);
```

```cpp
      std::printf("%lld\n", bitSum(r, r) - bitSum(l - 1, r));
```

## Complexity

| phase | time | space |
|---|---|---|
| one update or query | O(log^2 N) | O(1) |
| preprocessing (coordinate collection) | O((N + Q) log N) | O((N + Q) log N) |

| measure | Big O |
|---|---|
| time | O((N + Q) log^2 N) |
| space | O((N + Q) log N) |
