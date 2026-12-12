# DOL - Largest Odd Divisor (SPOJ)

<https://www.spoj.com/problems/DOL/>

## Problem

For T test cases, each with an integer N, print the largest odd divisor of N as `Case i: d`.

| item | bound |
|---|---|
| cases T | 1 to 5000 |
| N | 1 to 10^12 |

Sample input:

```
2
2
10
```

Sample output:

```
Case 1: 1
Case 2: 5
```

## Idea

Write N as `2^k * m` with m odd. The largest odd divisor is exactly m, so the program divides N by two while it is even and prints what remains.

## Why It Works

1. Every even N has a factor of two, and dividing by two keeps the odd part unchanged.
2. The loop stops at the first odd value, which is m.
3. Any odd divisor of N divides m, because it cannot contain the factor 2, so m is the largest.
4. Since 2^40 > 10^12, the loop runs at most 40 times per case.

| term | meaning |
|---|---|
| `value` | current N with factors of two removed |
| `index` | case number, from 1 |

## Code

```cpp
    while (value > 0 && value % 2 == 0) value /= 2;
```

```cpp
    std::printf("Case %d: %lld\n", index, value);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(log N) | O(1) |
| whole input | O(T log N) | O(1) |
