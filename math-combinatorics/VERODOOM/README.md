# VERODOOM - Vero and Domino (SPOJ)

<https://www.spoj.com/problems/VERODOOM/>

## Problem

A domino set holds every unordered piece `(a, b)` with `0 <= a <= b <= N`. For each `N`, report the total number of dots over all pieces of the `N`-max set.

| item | bound |
|---|---|
| cases T | up to 150000 |
| N | 0 to 50000000 |

Sample:

```
2
6
1
```

Output:

```
168
3
```

## Idea

Each number `k` from `0` to `N` appears in exactly `N + 1` pieces: once as the low half of every piece `(k, b)` with `b >= k`, and once as the high half of every piece `(a, k)` with `a < k`. So the total is `(N + 1) * (0 + 1 + ... + N) = N * (N + 1) * (N + 2) / 2`.

## Why It Works

1. The pieces are exactly the pairs `a <= b`, so there are `(N + 1)(N + 2) / 2` of them.
2. Summing the pairs by their first coordinate gives `sum_{b} sum_{a<=b} (a + b)`; regrouping by the value `k` counts `N - k + 1` appearances as a low half and `k` as a high half, `N + 1` in total.
3. Hence total dots `= (N + 1) * N(N + 1)/2 = N(N + 1)(N + 2)/2`.
4. At `N = 50000000` the answer is about `6.25 * 10^22`, beyond 64 bits, so the product is held in `unsigned __int128`.

| term | meaning |
|---|---|
| `n` | maximum dots N |
| `value` | 128-bit answer accumulator |

## Code

```cpp
    unsigned __int128 n = static_cast<unsigned __int128>(maximum);
    printAnswer(n * (n + 1) * (n + 2) / 2);
```

```cpp
  do {
    digits[length++] = static_cast<char>('0' + static_cast<int>(value % 10));
    value /= 10;
  } while (value != 0);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |
| whole input | O(T) | O(1) |
