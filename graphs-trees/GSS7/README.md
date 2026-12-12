# GSS7 - Can you answer these queries VII (SPOJ)

<https://www.spoj.com/problems/GSS7/>

## Problem

A tree of N nodes, each with an integer value, receives Q operations:

- `1 a b`: print the maximum contiguous sum on the path a→b, empty segment allowed, so the answer is at least 0.
- `2 a b c`: assign c to every node on the path a→b.

| item | bound |
|---|---|
| N | 100000 |
| Q | 100000 |
| value `xi` | 10000 in absolute value |
| assigned `c` | 10000 in absolute value |
| time limit | 0.2 s to 1 s |
| source limit | 50000 B |
| memory limit | 1536 MB |

Sample:

```
5
-3 -2 1 2 3
1 2
2 3
1 4
4 5
3
1 2 5
2 3 4 2
1 2 5
```

Output:

```
5
9
```

## Idea

Cut the tree into heavy-light chains, lay each chain on consecutive positions of one array, and keep a segment tree over that array. Every segment stores four numbers: the total, the best prefix, the best suffix and the best subarray, all with the empty segment allowed so they never drop below zero.

A path splits into O(log N) chain intervals. Climbing from both endpoints, each interval is read from the segment tree and glued into an accumulator with the merge operation. Intervals climbed from the lower endpoint arrive ancestor-first while the path runs node-first, so their prefix and suffix are swapped before merging. A path assignment is the same climb with a lazy range-assign in place of a range query.

## Why It Works

1. Heavy-light decomposition gives every root path O(log N) chains, because each light edge at least halves the subtree, and nodes of one chain hold consecutive positions.
2. The merge of two adjacent segments is exact for the maximum subarray: the best is either inside the left part, inside the right part, or crosses the border as left suffix plus right prefix. Prefix and suffix follow the same split.
3. Reversing a segment swaps prefix and suffix and keeps total and best, which is precisely the reading order change when a chain is climbed upward.
4. Lazy assignment is idempotent: a whole segment with value c has total `len * c` and prefix, suffix, best all `max(0, len * c)`, so pending values can overwrite each other and never need to be combined.
5. The empty segment is the identity of the merge, so unused accumulator sides and padding leaves change nothing.

| term | meaning |
|---|---|
| `total` | sum of the segment |
| `prefix` | best sum of a prefix, empty allowed |
| `suffix` | best sum of a suffix, empty allowed |
| `best` | best contiguous sum, empty allowed |

## Code

**Merge.** The only combining rule; used by the tree and by path accumulation.

```cpp
SegmentValue mergeValues(const SegmentValue& left, const SegmentValue& right) {
  SegmentValue merged;
  merged.total = left.total + right.total;
  long long throughLeft = left.total + right.prefix;
  merged.prefix = left.prefix > throughLeft ? left.prefix : throughLeft;
  long long throughRight = right.total + left.suffix;
  merged.suffix = right.suffix > throughRight ? right.suffix : throughRight;
  long long crossing = left.suffix + right.prefix;
  long long best = left.best > right.best ? left.best : right.best;
  merged.best = best > crossing ? best : crossing;
  return merged;
}
```

**Lazy assignment.** A covered cell takes the value at once; the pending tag is pushed before any partial descent.

```cpp
void applyAssignment(int cell, int length, long long value) {
  segmentTree[cell].total = value * length;
  long long positive = segmentTree[cell].total > 0 ? segmentTree[cell].total : 0;
  segmentTree[cell].prefix = positive;
  segmentTree[cell].suffix = positive;
  segmentTree[cell].best = positive;
  pendingValue[cell] = value;
  hasPending[cell] = true;
}
```

**Path query.** Two accumulators climb the chains; each chain piece is reversed before it joins the endpoint side it came from.

```cpp
SegmentValue queryPath(int firstNode, int secondNode) {
  SegmentValue leftPart = identityValue();
  SegmentValue rightPart = identityValue();
  int nodeA = firstNode;
  int nodeB = secondNode;
  while (chainHead[nodeA] != chainHead[nodeB]) {
    if (nodeDepth[chainHead[nodeA]] >= nodeDepth[chainHead[nodeB]]) {
      SegmentValue piece = queryRange(1, 0, segmentBase - 1, chainPosition[chainHead[nodeA]], chainPosition[nodeA]);
      leftPart = mergeValues(leftPart, reversedValue(piece));
      nodeA = parentNode[chainHead[nodeA]];
    } else {
      SegmentValue piece = queryRange(1, 0, segmentBase - 1, chainPosition[chainHead[nodeB]], chainPosition[nodeB]);
      rightPart = mergeValues(rightPart, reversedValue(piece));
      nodeB = parentNode[chainHead[nodeB]];
    }
  }
  if (nodeDepth[nodeA] >= nodeDepth[nodeB]) {
    SegmentValue piece = queryRange(1, 0, segmentBase - 1, chainPosition[nodeB], chainPosition[nodeA]);
    leftPart = mergeValues(leftPart, reversedValue(piece));
  } else {
    SegmentValue piece = queryRange(1, 0, segmentBase - 1, chainPosition[nodeA], chainPosition[nodeB]);
    leftPart = mergeValues(leftPart, piece);
  }
  return mergeValues(leftPart, reversedValue(rightPart));
}
```

## Complexity

| phase | time | space |
|---|---|---|
| chain build | O(N) | O(N) |
| segment tree build | O(N) | O(N) |
| path query | O(log² N) | O(1) |
| path assignment | O(log² N) | O(1) |

| measure | Big O |
|---|---|
| time | O(N + Q log² N) |
| space | O(N) |
