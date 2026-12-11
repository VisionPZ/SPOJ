# ORDERSET — Order statistic set (SPOJ)

<https://www.spoj.com/problems/ORDERSET/>

## Problem

Maintain a dynamic set of integers under Q operations: `I x` insert, `D x` delete, `K k` report the k-th smallest, `C x` report how many elements are smaller than x. Values have absolute value up to 10^9 and Q is up to 200000.

| item | bound |
|---|---|
| operations Q | up to 200000 |
| values | -10^9 to 10^9 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
8
I -1
I -1
I 2
C 0
K 2
D -1
K 1
K 2
```

Output:

```
1
2
2
invalid
```

## Idea

Read all operations first and compress every value that appears in `I`, `D` or `C`. A Fenwick tree stores presence counts over the compressed values. `C x` is a prefix sum below x's position, `K k` is a binary-lifting descent for the k-th one, and `I`/`D` toggle a presence flag.

## Why It Works

1. Compression preserves order, so "smaller than x" becomes "index below x's lower bound".
2. The Fenwick prefix sum counts exactly the elements with smaller indices.
3. The descent finds the smallest index whose prefix reaches k, which is the k-th smallest.
4. Presence flags keep the set free of duplicates and make deletes safe.

| term | meaning |
|---|---|
| `universe` | sorted distinct values |
| `tree` | Fenwick counts |
| `present` | set membership flags |
| `kth` | binary-lifting order statistic |

## Code

```cpp
static int kth(int rank) {
  int position = 0;
  for (int step = highestPower; step > 0; step >>= 1) {
    if (position + step <= treeSize && tree[position + step] < rank) {
      position += step;
      rank -= tree[position];
    }
  }
  return position + 1;
}
```

## Complexity

| phase | time | space |
|---|---|---|
| compression | O(Q log Q) | O(Q) |
| each operation | O(log Q) | O(Q) |

| measure | Big O |
|---|---|
| time | O(Q log Q) |
| space | O(Q) |
