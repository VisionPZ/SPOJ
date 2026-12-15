# NBIN - Nth number with no consecutive 1 bits (SPOJ)

<https://www.spoj.com/problems/NBIN/>

## Problem

List the positive integers in increasing order and keep only those whose
binary representation has no two consecutive 1 bits: 1, 10, 100, 101, 1000...
For T test cases (T up to 1000) report the N-th kept number, N up to 10^15.

| item | bound |
|---|---|
| cases T | up to 1000 |
| N | up to 10^15 |

Sample:

```
3
1
2
3
```

Output:

```
1
10
100
```

## Idea

The kept numbers are the fibbinary numbers. Write N in Zeckendorf form, the
unique sum of pairwise non-consecutive Fibonacci numbers F(2)=1, F(3)=2,
F(4)=3, ...; replacing F(i) by 2^(i-2) turns that sum into the binary
representation of the N-th kept number. Greedily subtract the largest
Fibonacci number that fits, and mark bit i-2.

## Why It Works

1. Every positive integer has exactly one Zeckendorf representation as a sum
   of non-consecutive Fibonacci numbers.
2. Replacing F(i) with 2^(i-2) maps a non-consecutive Fibonacci sum to a binary
   number with non-consecutive set bits, so every N maps to a kept number.
3. Conversely, reading the set bits of a kept number as Fibonacci indices
   gives a non-consecutive Fibonacci sum, which is the Zeckendorf
   representation of exactly one positive integer.
4. Both maps are order preserving and inverse to each other, so the N-th kept
   number is the image of N. Counting confirms the ranks: exactly F(L) kept
   numbers have L bits, and their cumulative count is F(L+1)-1.

## Code

```cpp
    while (value > 0) {
      int index = 2;
      while (index + 1 < LIMIT && fib[index + 1] <= value) index++;
      positions[count++] = index - 2;
      value -= fib[index];
    }
```

```cpp
    for (int bit = length - 1; bit >= 0; bit--) {
      bool set = false;
      for (int term = 0; term < count; term++) {
        if (positions[term] == bit) {
          set = true;
          break;
        }
      }
      std::putchar(set ? '1' : '0');
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one query | O(log N) | O(log N) |
| all queries | O(T log N) | O(log N) |

| measure | Big O |
|---|---|
| time | logarithmic per test case |
| space | O(log N), a fixed Fibonacci table plus one positions array |
