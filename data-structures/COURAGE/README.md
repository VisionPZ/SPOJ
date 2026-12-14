# COURAGE - Courage (SPOJ)

<https://www.spoj.com/problems/COURAGE/>

## Problem

N magical apple trees hold a non-negative count each. Three events update or query them: `EAT x y` removes x apples from tree y, `GROW x y` adds x apples to tree y, and `COUNT l r` asks for the sum of apples on trees l..r minus the apples on a tree holding the minimum of that range.

| item | bound |
|---|---|
| trees N | 1 to 100000 |
| events P | 1 to 100000 |
| apples per tree | 0 to 10^9 |
| time limit | 1 s |
| source limit | 50000 B |

Sample:

```
10
6 5 12 48 3 20 4 2 3 7
6
COUNT 2 4
COUNT 7 9
GROW 12 4
COUNT 2 4
EAT 6 9
COUNT 7 9
```

Output:

```
60
10
63
5
```

## Idea

Keep a segment tree over the trees. Every node stores two values: the sum of its segment and the minimum of its segment. A `COUNT l r` query collects both aggregates over the range, and the answer is `sum - minimum`. `EAT` and `GROW` are point updates: add the signed delta to the leaf, then recompute the ancestors.

## Why It Works

1. The range minimum is exactly the value Courage refuses to count, so `sum(range) - min(range)` removes the minimum tree from the total.
2. A segment tree node combines children with `sum = left.sum + right.sum` and `min = min(left.min, right.min)`, which is associative, so any range can be covered by a few nodes.
3. Point updates only change the path from the leaf to the root, so recomputing that path restores every aggregate.
4. The power-of-two layout with padding minima set to a huge sentinel keeps the minimum of the real range unchanged.
5. All values live in signed 64-bit integers, and the input buffer is enlarged so the 3 MB maximum input is read in a few calls.

| term | meaning |
|---|---|
| `treeSize` | smallest power of two at least N |
| `treeSum[node]` | sum of apples in the node segment |
| `treeMin[node]` | minimum apples in the node segment |

## Code

```cpp
  for (int node = treeSize - 1; node >= 1; node--) {
    treeSum[node] = treeSum[node * 2] + treeSum[node * 2 + 1];
    treeMin[node] = std::min(treeMin[node * 2], treeMin[node * 2 + 1]);
  }
```

```cpp
      int left = static_cast<int>(amount) + treeSize;
      int right = position + 1 + treeSize;
      long long total = 0;
      long long lowest = (1LL << 62);
      while (left < right) {
        if (left & 1) {
          total += treeSum[left];
          lowest = std::min(lowest, treeMin[left]);
          left++;
        }
        if (right & 1) {
          right--;
          total += treeSum[right];
          lowest = std::min(lowest, treeMin[right]);
        }
        left >>= 1;
        right >>= 1;
      }
```

```cpp
      int node = position + treeSize;
      treeSum[node] += delta;
      treeMin[node] += delta;
      node >>= 1;
      while (node >= 1) {
        treeSum[node] = treeSum[node * 2] + treeSum[node * 2 + 1];
        treeMin[node] = std::min(treeMin[node * 2], treeMin[node * 2 + 1]);
        node >>= 1;
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| build | O(N) | O(N) |
| each event | O(log N) | O(1) |
| whole input | O((N + P) log N) | O(N) |

| measure | Big O |
|---|---|
| time | O(N + P log N) |
| space | O(N) |
