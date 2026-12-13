# CONSEC - Consecutive (SPOJ)

<https://www.spoj.com/problems/CONSEC/>

## Problem

Given a string `S` of uppercase letters and `Q` queries on it:

- `1 i`: print the length of the longest segment `[b, e]` with `0 <= b <= i <= e < |S|` in which every character equals `S[i]`.
- `2 i`: replace `S[i]` with `#`.

For every test case print `Case k:` and then one line per type-1 query. Indices are 0-based, and `S[i]` is never `#` when a query touches it.

| item | bound |
|---|---|
| test cases `T` | `1 <= T <= 15` |
| string length `|S|` | `1 <= |S| <= 200000` |
| queries `Q` | `1 <= Q <= 100000` |
| source limit | `50000B` |
| judge limit | 1-2 s, 1536 MB |

Sample:

```
2
AABBBCCCC
5
1 0
2 1
1 0
2 2
1 3
XXYYY
3
1 3
2 3
1 2
```

Output:

```
Case 1:
2
1
2
Case 2:
3
1
```

## Idea

Walk the queries backwards. The final string is known: every position touched by a type-2 query is `#`, and all other positions are active with their original letter. A union-find over active positions merges adjacent positions that share the same letter, so each maximal equal-letter run is exactly one component.

Processing queries from last to first, a type-2 query re-activates its position and merges it with active equal-letter neighbours; a type-1 query is answered by the size of the component containing `i`. The answer for each type-1 query is stored and printed in forward order.

## Why It Works

1. Going backwards, after undoing every query after index `k`, the active set equals the string state seen by query `k` in the forward run.
2. Components merge only adjacent active positions with equal letters, so each component is exactly a maximal run of one letter.
3. Therefore the component of `i` is the widest segment `[b, e]` containing `i` where all characters equal `S[i]`, which is precisely the requested maximum.
4. A type-2 query never needs to split a run: starting from the final string and adding positions back, each update is an activation, and each position is activated at most once.
5. Union by size with path halving keeps every activation and every answer near-constant amortized time.

| term | meaning |
|---|---|
| `active[i]` | position `i` still holds its letter at the current reverse state |
| `parent`, `componentSize` | union-find over active positions |
| `queryType`, `queryIndex` | stored queries, replayed in reverse |

## Code

**Union-find with path halving.** `findRoot` compresses the path while walking to the component root.

```cpp
int findRoot(int node) {
  while (parent[node] != node) {
    parent[node] = parent[parent[node]];
    node = parent[node];
  }
  return node;
}
```

**Reverse replay.** A type-2 query restores a position and joins it with equal-letter active neighbours; a type-1 query records the component size.

```cpp
    for (int k = queryCount - 1; k >= 0; k--) {
      int position = queryIndex[k];
      if (queryType[k] == 2) {
        active[position] = true;
        if (position > 0 && active[position - 1] && text[position - 1] == text[position]) {
          join(position, position - 1);
        }
        if (position + 1 < length && active[position + 1] && text[position + 1] == text[position]) {
          join(position, position + 1);
        }
      } else {
        answer[k] = componentSize[findRoot(position)];
      }
    }
```

## Complexity

| measure | value |
|---|---|
| time per test case | `O((|S| + Q) * alpha(|S|))` |
| space per test case | `O(|S| + Q)` |

Each position is activated once and each query is replayed once, so the reverse pass is linear up to the inverse-Ackermann factor of union-find. The forward alternative of maintaining run boundaries in a balanced tree costs `O((|S| + Q) log |S|)`; the offline reverse pass avoids that logarithm.
