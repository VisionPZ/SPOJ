# LITE — Light Switching (SPOJ)

<https://www.spoj.com/problems/LITE/>

## Problem

N lights start off (N up to 100000). Operations are `0 S E` (toggle every switch from S to E) or `1 S E` (count lights on in the range), with 1-based indices. Print each count.

| item | bound |
|---|---|
| lights N | 2 to 100000 |
| operations M | 1 to 100000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
4 5
0 1 2
0 2 4
1 2 3
0 2 4
1 1 4
```

Output:

```
1
2
```

## Idea

A lazy segment tree storing the number of lights on per segment. A toggle over a whole segment turns `on` into `length - on` and flips a lazy flag; queries push the flag down as needed.

## Why It Works

1. Toggling every light of a segment swaps its on count with its off count, which is `length - on`.
2. Two toggles on the same segment cancel, so the lazy flag is a single bit.
3. Pushing the flag before descending keeps every stored count correct.
4. Queries sum the fully covered segments, which partitions the range.

| term | meaning |
|---|---|
| `tree[node]` | lights on in the segment |
| `lazy[node]` | pending toggle for the whole segment |

## Code

**Toggling a segment.** The count flips and the flag remembers it.

```cpp
static void apply(int node, int left, int right) {
  tree[node] = (right - left + 1) - tree[node];
  lazy[node] ^= 1;
}
```

**Range update.** Fully covered segments are toggled, others recurse after a push.

```cpp
static void update(int node, int left, int right, int from, int to) {
  if (to < left || right < from) return;
  if (from <= left && right <= to) {
    apply(node, left, right);
    return;
  }
  push(node, left, right);
  const int middle = (left + right) / 2;
  update(node * 2, left, middle, from, to);
  update(node * 2 + 1, middle + 1, right, from, to);
  tree[node] = tree[node * 2] + tree[node * 2 + 1];
}
```

## Complexity

| phase | time | space |
|---|---|---|
| one operation | O(log N) | O(1) |
| all operations | O(M log N) | O(N) |

| measure | Big O |
|---|---|
| time | O(M log N) |
| space | O(N) |
