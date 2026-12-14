# IITKWPCH - Friends (SPOJ)

<https://www.spoj.com/problems/IITKWPCH/>

## Problem

Two numbers are friends when their decimal representations share at least one digit. For an array of n numbers, count the pairs i < j with a[i] and a[j] friends.

| item | bound |
|---|---|
| cases T | 1 to 7 |
| n | up to 1000000 |
| values a[i] | 1 to 10^18 |

Sample:

```
4
2
12 13
3
10 12 24
3
5 6 7
4
10 11 211 3
```

Output:

```
1
2
0
3
```

## Idea

Encode each number by a 10-bit mask: bit d is set when digit d occurs in the number. Two numbers are friends exactly when their masks intersect, so count the numbers per mask, then subtract the disjoint-mask pairs from all n(n-1)/2 pairs.

## Why It Works

1. A pair is not friends exactly when no digit is common, which is exactly `(mask1 & mask2) == 0`.
2. Summing `count[m1] * count[m2]` over every mask pair with an empty intersection counts each non-friend pair once.
3. Numbers with mask 0 can only pair with each other, which is covered by `count[0] * (count[0] - 1) / 2`.
4. The largest answer is n(n-1)/2 = 499999500000 for n = 10^6, which fits in a signed 64-bit integer.

## Code

Mask of a token, built straight from the input buffer:

```cpp
    while (c == '0') {
        c = nextChar();
    }
    int mask = 0;
    while (c >= '0' && c <= '9') {
        mask |= 1 << (c - '0');
        c = nextChar();
    }
```

All pairs minus disjoint pairs:

```cpp
        long long total = static_cast<long long>(n) * (n - 1) / 2;
        long long disjoint = count[0] * (count[0] - 1) / 2;
        for (int first = 0; first < 1024; ++first) {
            for (int second = first + 1; second < 1024; ++second) {
                if ((first & second) == 0) {
                    disjoint += count[first] * count[second];
                }
            }
        }
        std::printf("%lld\n", total - disjoint);
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(n + 1024^2) | O(1024) |
| all cases | O(sum n + T * 1024^2) | O(1024) |
