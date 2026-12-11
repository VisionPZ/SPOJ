# IWGBS - Counting binary strings (SPOJ)

<https://www.spoj.com/problems/IWGBS/>

## Problem

Count the binary strings of length N (up to 10000) with no two adjacent zeros, leading zeros allowed, and print the exact number.

| item | bound |
|---|---|
| N | 1 to 10000 |

Sample:

```
2
```

Output:

```
3
```

## Idea

Let `a(n)` be the count: a string ends in 1 (append 1 to any string of length n-1) or in 0 (then the previous character is 1, so append 01 to any string of length n-2). Hence `a(n) = a(n-1) + a(n-2)` with `a(1) = 2`, `a(2) = 3`, i.e. `a(n) = Fibonacci(n+2)`. The numbers have about 2000 digits, so a small big-integer type with base 10^9 limbs is used.

## Why It Works

1. Every valid string ends in 1 or in 10 after the last zero, which gives the two cases.
2. The cases are disjoint and cover everything, so the Fibonacci recurrence is exact.
3. Base 10^9 limbs keep the addition exact for numbers far beyond 64 bits.
4. Printing the top limb plainly and the rest with nine digits reconstructs the decimal number.

| term | meaning |
|---|---|
| `first`, `second` | consecutive Fibonacci values |
| `Big` | little-endian base 10^9 limbs |

## Code

```cpp
  Big first = {1};
  Big second = {2};
  for (int index = 1; index < n; index++) {
    Big following = add(first, second);
    first = second;
    second = following;
  }
  print(second);
```

## Complexity

| phase | time | space |
|---|---|---|
| loop | O(n times digits) | O(digits) |

| measure | Big O |
|---|---|
| time | O(n^2) digit operations |
| space | O(n) |
