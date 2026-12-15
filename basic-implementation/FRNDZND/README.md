# FRNDZND - Friend Zoned (SPOJ)

<https://www.spoj.com/problems/FRNDZND/>

## Problem

An array of N integers answers Q queries. For a query `[L, R]` take the multiset of the range, generate every subset, xor each subset, and xor all those values. Output the result.

| item | bound |
|---|---|
| N | up to 100000 |
| Q | up to 100000 |
| array values | 0 to 1000000000 |

Sample:

```
4 2
1 3 3 3
1 1
2 4
```

Output:

```
1
0
```

## Idea

A range of length k has 2^k subsets, and each of its k positions belongs to exactly 2^(k-1) of them. Every element is therefore xored an even number of times whenever k >= 2, so all of them cancel. Only a one-element range survives, and its answer is the element itself.

## Why It Works

1. Fix a position i of the range. Choosing any subset of the other k-1 positions decides the rest, so i appears in exactly 2^(k-1) subsets.
2. Xoring all subset values counts each array value 2^(k-1) times, and x xor x = 0, so pairs cancel.
3. For k >= 2, 2^(k-1) is even, hence the answer is 0.
4. For k = 1 the only subsets are the empty set and the element, whose xors 0 and a give a.

| term | meaning |
|---|---|
| `k` | `R - L + 1`, the range length |
| `values[i]` | array element, the answer when `L == R` |

## Code

```cpp
    std::printf("%lld\n", left == right ? values[left - 1] : 0LL);
```

```cpp
  if (std::scanf("%d %d", &n, &q) != 2) return 0;
  std::vector<long long> values(n);
```

## Complexity

| phase | time | space |
|---|---|---|
| read array | O(N) | O(N) |
| all queries | O(Q) | O(1) |
| total | O(N + Q) | O(N) |
