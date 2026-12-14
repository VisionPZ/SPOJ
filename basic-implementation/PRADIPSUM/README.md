# PRADIPSUM - Sum of consecutive numbers (SPOJ)

<https://www.spoj.com/problems/PRADIPSUM/>

## Problem

Every line holds two integers `a` and `b`; input ends at EOF. For each pair, print the sum of every integer between `a` and `b`, inclusive.

| item | bound |
|---|---|
| pairs per file | until EOF |
| a, b | -100000000 to 100000000 |

Sample input:

```
2 5
5 10
```

Sample output:

```
14
45
```

## Idea

The numbers from `a` to `b` form an arithmetic progression with `b - a + 1` terms, so its sum is `(a + b) * (b - a + 1) / 2`. When `a > b`, swap the pair first so the interval is always read low to high. With `|a|, |b| <= 10^8` the sum stays below `4 * 10^16`, which fits comfortably in a signed 64-bit integer.

## Why It Works

1. Reordering the endpoints does not change the set of integers between them, so swapping `a > b` is safe.
2. The terms `a, a+1, ..., b` pair up as `a+b`, `(a+1)+(b-1)`, ... with a constant total `a+b` per pair.
3. There are `b-a+1` terms, so the total is `(a+b) * (b-a+1) / 2`; the product is always even because either the term count is even or `a+b` is even when the count is odd.
4. Reading pairs with `scanf` until it returns EOF consumes any line layout: spaces, tabs, blank lines and CRLF.

## Code

```cpp
    if (first > second) {
      long long temporary = first;
      first = second;
      second = temporary;
    }
```

```cpp
    long long count = second - first + 1;
    std::printf("%lld\n", (first + second) * count / 2);
```

## Complexity

| phase | time | space |
|---|---|---|
| one pair | O(1) | O(1) |
| whole file | O(pairs) | O(1) |
