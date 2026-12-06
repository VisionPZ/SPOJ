# SORTBIT — Sorted bit sequence (SPOJ)

<https://www.spoj.com/problems/SORTBIT/>

## Problem

For every integer from `m` to `n`, take its 32-bit representation. Sort these representations first by the number of `1` bits and then by their lexicographic order, which is the same as their unsigned 32-bit value. The task is to return the number at rank `k` in that order.

A negative number uses two's complement. The input guarantees `m * n >= 0`, so the range is either all nonnegative, all nonpositive, or ends at zero.

Input: `T`, then `T` lines with `m n k`.

Output: one line per query with the selected number.

| Quantity | Bound |
|---|---|
| Values | `-2^31 <= m <= n <= 2^31 - 1` |
| Rank | `1 <= k <= min(n - m + 1, 2147473547)` |
| Queries | `T <= 1000` |
| Time limit | 5000 ms |
| Memory limit | 1536 MB |

Sample input:

```text
2
0 5 3
-5 -2 2
```

Sample output:

```text
2
-5
```

## Idea

Count how many numbers up to a limit have exactly `c` one-bits, then walk the popcount groups in order. Inside the group that contains rank `k`, binary search the smallest value whose count reaches the target.

The counting routine scans the 32 bits from high to low. When a bit of the limit is `1`, all values with `0` there and `remaining` ones in the lower bits are smaller, so it adds a binomial coefficient. The main loop subtracts whole popcount groups until the answer's group is found, then binary searches that group.

Negative values are handled by casting to unsigned 32-bit, where two's complement order matches lexicographic order. The only special case is a range that ends at zero from below: zero has popcount zero, so it is the first element, and the remaining negatives form a contiguous unsigned range.

## Why It Works

1. A 32-bit string with `c` ones is ordered by its unsigned value among strings with the same `c`.
2. `countUpTo(x, c)` counts values in `[0, x]` with exactly `c` ones using bit positions and binomial coefficients.
3. Subtracting `countUpTo` for the value before the range gives the count inside any unsigned range.
4. Groups with smaller popcount come first, so subtracting whole groups moves the rank to the correct group.
5. Inside one group, the count is nondecreasing in the value, so binary search finds the exact rank.
6. For `m < 0` and `n = 0`, zero is the first element; after removing it, the negatives are a contiguous unsigned range.

| Symbol | Meaning |
|---|---|
| `combinations[i][j]` | `C(i, j)` |
| `countUpTo(value, ones)` | numbers `<= value` with exactly `ones` set bits |
| `countInRange(low, high, ones)` | numbers in the unsigned range with exactly `ones` bits |
| `findKth` | locates the group and binary searches inside it |

For `m = 0`, `n = 5`, the sorted order is `0, 1, 2, 4, 3, 5`. Rank `3` is `2`. For `m = -5`, `n = -2`, the unsigned values are `0xFFFFFFFB` through `0xFFFFFFFE`; sorted by popcount and value they are `-4, -5, -3, -2`. Rank `2` is `-5`.

## Code

The binomial table is built once.

```cpp
long long combinations[bitCount + 1][bitCount + 1];

void buildCombinations() {
    for (int total = 0; total <= bitCount; ++total) {
        combinations[total][0] = 1;
        combinations[total][total] = 1;
        for (int chosen = 1; chosen < total; ++chosen) {
            combinations[total][chosen] =
                combinations[total - 1][chosen - 1] + combinations[total - 1][chosen];
        }
    }
}
```

The digit-DP counts values with exactly a given number of one-bits.

```cpp
long long countUpTo(std::uint32_t value, int ones) {
    if (ones > bitCount) {
        return 0;
    }
    long long result = 0;
    int remaining = ones;
    for (int bit = bitCount - 1; bit >= 0; --bit) {
        if ((value >> bit) & 1u) {
            if (remaining <= bit) {
                result += combinations[bit][remaining];
            }
            --remaining;
            if (remaining < 0) {
                break;
            }
        }
    }
    if (remaining == 0) {
        ++result;
    }
    return result;
}
```

The rank search skips whole popcount groups and binary searches inside one.

```cpp
std::int32_t findKth(long long lowValue, long long highValue, long long rank) {
    if (lowValue < 0 && highValue == 0) {
        if (rank == 1) {
            return 0;
        }
        highValue = -1;
        --rank;
    }
    std::uint32_t low = static_cast<std::uint32_t>(lowValue);
    std::uint32_t high = static_cast<std::uint32_t>(highValue);
    long long remaining = rank;
    for (int ones = 0; ones <= bitCount; ++ones) {
        long long blockCount = countInRange(low, high, ones);
        if (remaining > blockCount) {
            remaining -= blockCount;
            continue;
        }
        long long beforeLow = low == 0 ? 0 : countUpTo(low - 1, ones);
        long long target = beforeLow + remaining;
        std::uint32_t left = low;
        std::uint32_t right = high;
        while (left < right) {
            std::uint32_t middle = left + (right - left) / 2;
            if (countUpTo(middle, ones) >= target) {
                right = middle;
            } else {
                left = middle + 1;
            }
        }
        return static_cast<std::int32_t>(left);
    }
    return 0;
}
```

## Complexity

| Phase | Time | Space |
|---|---|---|
| Binomial table | `O(32^2)` | `O(32^2)` |
| One query | `O(32^2 log 2^32)` | `O(1)` |
| `T` queries | `O(T * 32^3)` | `O(32^2)` |

Total time is `O(T * 32^3)` with a tiny constant and total space is constant. Enumerating the range is impossible when it spans billions of values.
