# SPCQ - Smallest nice number (SPOJ)

<https://www.spoj.com/problems/SPCQ/>

## Problem

A number is "nice" when it is divisible by the sum of its digits. For each n, output the smallest nice number greater than or equal to n.

| item | bound |
|---|---|
| cases T | up to 10^4 |
| n | 1 to 10^18 |

Sample:

```
3
11
22
2
```

Output:

```
12
24
2
```

## Idea

Scan upward from n and stop at the first value divisible by its digit sum. Nice numbers are dense: the longest gap measured below 10^18 is 356, so each case needs only a few hundred divisibility checks.

## Why It Works

1. Candidates are tested in increasing order, so the first hit is the smallest nice number greater than or equal to n.
2. The scan always terminates: the next power of ten has digit sum 1 and is divisible by it.
3. n is at most 10^18 and the answer is at most n plus the gap, so everything fits in 64 bits; the digit sum is at most 171.

| term | meaning |
|---|---|
| `digitSum` | sum of the decimal digits |
| `value` | current candidate |

## Code

```cpp
static int digitSum(unsigned long long value) {
  int total = 0;
  while (value > 0) {
    total += static_cast<int>(value % 10);
    value /= 10;
  }
  return total;
}
```

```cpp
    while (value % static_cast<unsigned long long>(digitSum(value)) != 0) {
      value++;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(gap * digits) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the gap between consecutive nice numbers, times 19 digits |
| space | O(1) |
