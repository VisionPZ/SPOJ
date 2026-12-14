# MAIN111 - Strictly not a Prime (SPOJ)

<https://www.spoj.com/problems/MAIN111/>

## Problem

An integer is "strictly not a prime" when no subsequence of its decimal digits forms a prime number. Count such integers in [A, B].

| item | bound |
|---|---|
| cases T | up to 100000 |
| A, B | 1 to 100000 |

Sample:

```
2
3 6
7 10
```

Output:

```
2
3
```

## Idea

Every value is at most 100000, so precompute the answer for each n once: reject n as soon as a single digit is 2, 3, 5 or 7, otherwise enumerate the at most 2^6 - 1 digit subsequences and test each value with a sieve. Store a prefix count and answer each query as `prefix[B] - prefix[A - 1]`.

## Why It Works

1. A subsequence of the digit string is exactly the number obtained by keeping some digit positions in order, so iterating over all bitmasks covers every subsequence.
2. Building the value with `value = value * 10 + digit` ignores leading zeros, which do not change an integer's value.
3. The longest number has six digits, so every subsequence value is at most n <= 100000 and the sieve covers it exactly.
4. The prefix array is monotone, hence `prefix[B] - prefix[A - 1]` is precisely the count of qualifying integers in [A, B].

| term | meaning |
|---|---|
| `composite` | sieve flags for 0..100000 |
| `prefix` | count of strictly non-prime integers up to an index |

## Code

```cpp
  std::vector<int> prefix(LIMIT + 1, 0);
  for (int n = 1; n <= LIMIT; n++) {
    int digits[6];
    int length = 0;
    for (int value = n; value > 0; value /= 10) {
      digits[length++] = value % 10;
    }
```

```cpp
    for (int mask = 1; mask < (1 << length) && !hasPrime; mask++) {
      int value = 0;
      for (int index = length - 1; index >= 0; index--) {
        if (mask & (1 << index)) value = value * 10 + digits[index];
      }
      if (value >= 2 && !composite[value]) hasPrime = true;
    }
```

```cpp
    std::printf("%d\n", prefix[high] - prefix[low - 1]);
```

## Complexity

| phase | time | space |
|---|---|---|
| precomputation | O(100000 * 2^6 * 6) | O(100000) |
| one query | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(LIMIT * 2^6 * 6 + T) |
| space | O(LIMIT) |
