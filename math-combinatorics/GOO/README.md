# GOO - Haba and Goba (SPOJ)

<https://www.spoj.com/problems/GOO/>

## Problem

For each n (1 ≤ n ≤ 50, t ≤ 50 cases), count the n-bit binary numbers whose first bit is 1, and the total number of 1 bits needed to write all of them.

| item | bound |
|---|---|
| cases t | up to 50 |
| bits n | 1 to 50 |

Sample:

```
2
2
3
```

Output:

```
2 3
4 8
```

## Idea

Exactly half of the 2^n strings start with 1, so there are 2^(n-1) numbers. The leading 1 contributes 2^(n-1) ones. Each of the remaining n-1 positions is free and is 1 in half of the strings, 2^(n-2) times, so the total is 2^(n-1) + (n-1)·2^(n-2). For n=1 the second term is zero: one number, one 1.

## Why It Works

1. Fixing the first bit to 1 leaves n-1 free bits, giving exactly 2^(n-1) numbers.
2. The first bit is 1 in every one of them: 2^(n-1) ones.
3. A free position is 1 in exactly half of the strings by bit symmetry: 2^(n-2) ones per position, (n-1)·2^(n-2) in total.
4. Positions are disjoint, so summing their contributions counts every 1 exactly once.

## Code

```cpp
    unsigned long long numbers = 1ULL << (bitCount - 1);
```

```cpp
    unsigned long long ones =
        numbers + static_cast<unsigned long long>(bitCount - 1) * (numbers / 2);
```

```cpp
    std::printf("%llu %llu\n", numbers, ones);
```

## Complexity

| measure | value |
|---|---|
| time per case | O(1) |
| space | O(1) |
| total time | O(t) |
