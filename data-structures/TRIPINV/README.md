# TRIPINV — Inverted Triples (SPOJ)

<https://www.spoj.com/problems/TRIPINV/>

## Problem

Count the triples of indices `i < j < k` with `a[i] > a[j] > a[k]` in a sequence of `n` integers.

| item | bound |
|---|---|
| length `n` | 1 <= n <= 100000 |
| values `a[i]` | 1 <= a[i] <= n |
| maximum answer | C(100000, 3) = 166661666700000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample input:

```
4
3 3 2 1
```

Sample output:

```
2
```

The answer exceeds 32 bits, so it is accumulated in `long long`.

## Idea

Fix the middle element of a triple. Every inverted triple `i < j < k` has exactly one middle index `j`, so the total is the sum over `j` of

- `leftGreater[j]`: how many `i < j` have `a[i] > a[j]`, times
- `rightSmaller[j]`: how many `k > j` have `a[j] > a[k]`.

Both counts come from a Fenwick tree (binary indexed tree) over values `1..n`. A left-to-right pass computes `leftGreater`, then the tree is cleared and a right-to-left pass computes `rightSmaller` while accumulating the products. Each pass is `O(n log n)`; checking all triples directly would be `O(n^3)`.

## Why It Works

1. The prefix sum `sum(x)` returns how many inserted values are `<= x`.
2. Before inserting `a[j]`, `j` values are in the tree, so `j - sum(a[j])` counts earlier values strictly greater than `a[j]`. Equal values are subtracted out, keeping the inequality strict.
3. In the second pass the tree holds only indices `k > j`, so `sum(a[j] - 1)` counts later values strictly smaller than `a[j]`.
4. `leftGreater[j] * rightSmaller[j]` counts the triples whose middle element is `j`; every triple has one middle element and is counted once.
5. `C(100000, 3)` fits in a signed 64-bit integer, and the product is widened before multiplication.

## Code

**Fenwick tree operations.** `add` walks upward by the lowest set bit, `sum` walks downward to the root.

```cpp
    auto add = [&](int pos) {
        for (; pos <= n; pos += pos & -pos) ++bit[pos];
    };
    auto sum = [&](int pos) {
        int total = 0;
        for (; pos > 0; pos -= pos & -pos) total += bit[pos];
        return total;
    };
```

**Two passes and the accumulation.** The first pass records left-greater counts, the tree is reset, and the second pass multiplies by right-smaller counts.

```cpp
    std::vector<int> leftGreater(static_cast<size_t>(n));
    for (int i = 0; i < n; ++i) {
        leftGreater[i] = i - sum(a[i]);
        add(a[i]);
    }
    std::fill(bit.begin(), bit.end(), 0);
    long long answer = 0;
    for (int i = n - 1; i >= 0; --i) {
        int rightSmaller = sum(a[i] - 1);
        answer += static_cast<long long>(leftGreater[i]) * rightSmaller;
        add(a[i]);
    }
```

## Complexity

| measure | bound |
|---|---|
| time | O(n log n) |
| space | O(n) |

Each pass performs `n` prefix queries and `n` updates at `O(log n)` each; the input, the value array and the two Fenwick arrays are linear.
