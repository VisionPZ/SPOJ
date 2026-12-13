# MAXSUB - Maximum Subset (SPOJ)

<https://www.spoj.com/problems/MAXSUB/>

## Problem

For each of T arrays (T ≤ 20, n ≤ 50000, |element| ≤ 10^9), output the maximum sum of a non-empty subset and the number of distinct subsets attaining it, the count modulo 1,000,000,009. The sum itself is never reduced modulo.

Sample:

```
2
5
1 -1 1 -1 1
6
-200 -100 -100 -400 -232 -450
```

Output:

```
3 1
-100 2
```

## Idea

Every positive element raises the sum, so the optimal subset contains all positives and no negatives. Zeros are free, so each zero doubles the number of optimal subsets. When no positive exists the optimum is the largest element: if a zero is present it is 0 and every non-empty subset of zeros is optimal, otherwise only copies of the maximum qualify.

## Why It Works

1. Dropping a positive `p` loses `p` while adding negatives can only lose more, so all positives must be included.
2. Adding a negative strictly lowers the sum and adding a zero changes nothing, so with at least one positive the optimum is `sum(positives)` counted `2^zeros` times.
3. If all elements are ≤ 0 and a zero exists, the optimum is 0, reached exactly by the non-empty subsets of zeros: `2^zeros - 1`.
4. Otherwise all elements are negative: a multi-element subset sums below its largest element, so only single occurrences of the maximum reach the optimum.

## Code

```cpp
long long power_mod(long long base, long long exponent) {
  long long result = 1;
  base %= kMod;
  while (exponent > 0) {
    if ((exponent & 1) != 0) {
      result = result * base % kMod;
    }
    base = base * base % kMod;
    exponent >>= 1;
  }
  return result;
}
```

```cpp
    if (has_positive) {
      total = positive_sum;
      count = power_mod(2, zero_count);
    } else if (zero_count > 0) {
      total = 0;
      count = (power_mod(2, zero_count) - 1 + kMod) % kMod;
    } else {
      total = maximum;
      count = maximum_count % kMod;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(n + log z) | O(1) |
| all cases | O(total elements) | O(1) |

`z` is the number of zeros; each element is read once and the modular exponentiation costs O(log z).
