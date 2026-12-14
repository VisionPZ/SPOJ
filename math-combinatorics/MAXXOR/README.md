# MAXXOR - Maximum XOR (SPOJ)

<https://www.spoj.com/problems/MAXXOR/>

## Problem

Given two integers L and R, find the maximum value of `a XOR b` over all pairs with `L <= a <= R` and `L <= b <= R`. The input is one line with the two integers and the output is one integer, the answer.

| item | bound |
|---|---|
| L, R | 0 to 1000000000 |

Sample:

```
1 10
```

Output:

```
15
```

## Idea

Let `k` be the highest bit where L and R differ. Every number in `[L, R]` shares the same bits above `k`, so no XOR can set a bit above `k`. Every bit from `k` down to `0` can be set at once: take `a` with bit `k` equal to 0 and all lower bits 1, and `b` with bit `k` equal to 1 and all lower bits 0. Both lie inside `[L, R]`, and `a XOR b` is exactly `2^(k+1) - 1`, the largest value with bits only up to `k`. When `L == R` the only pair is `(L, L)`, so the answer is 0.

## Why It Works

1. Above bit `k` the values L and R agree, so all `a, b` in `[L, R]` share that prefix and `a XOR b` has no bit above `k`; the answer is at most `2^(k+1) - 1`.
2. Let `p` be the shared prefix above `k`, with L having bit `k` = 0 and R having bit `k` = 1. Then `a = p 0 111...1` satisfies `a >= L` (same prefix and bit, lower bits are all 1) and `a < R` (bit `k` is 0), so `a` is legal.
3. Symmetrically `b = p 1 000...0` satisfies `b > L` (bit `k` is 1) and `b <= R` (same prefix and bit, lower bits are 0), so `b` is legal.
4. `a XOR b = 0...0 111...1 = 2^(k+1) - 1`, which meets the bound from step 1, so it is optimal.
5. If `L == R`, then `a = b = L` and the answer is 0. The code also swaps when `L > R`, keeping the range well formed.

| term | meaning |
|---|---|
| `k` | highest bit where L and R differ |
| `span` | `L XOR R`, whose bit length is `k + 1` |
| `mask` | `2^(k+1) - 1`, built by shifting in 1 bits |

## Code

```cpp
        if (left > right) {
            long long temporary = left;
            left = right;
            right = temporary;
        }
        if (left == right) {
            std::printf("0\n");
            continue;
        }
```

```cpp
        unsigned long long span = static_cast<unsigned long long>(left ^ right);
        unsigned long long mask = 1;
        while (span >>= 1) {
            mask = (mask << 1) | 1;
        }
        std::printf("%llu\n", mask);
```

## Complexity

| phase | time | space |
|---|---|---|
| one pair | O(1), at most 30 bit shifts | O(1) |

| measure | Big O |
|---|---|
| time | constant |
| space | constant |
