# FLIB - Fibonacci numbers (SPOJ)

<https://www.spoj.com/problems/FLIB/>

## Problem

G(0) = 0 and G(n) = G(n-1) + f(4n-1) for n > 0, where f(i) is the i-th Fibonacci number. For each of t test cases print G(n) modulo 1000000007.

| item | bound |
|---|---|
| cases t | less than 40000 |
| n | 0 to 2^51 - 1 |
| modulus | 1000000007 |

Sample:

```
2
2
4
```

Output:

```
15
714
```

## Idea

The sum telescopes: since f(2k)f(2k+1) - f(2k-2)f(2k-1) = f(2k)^2 + f(2k-1)^2 = f(4k-1), the prefix sum is G(n) = f(2n)f(2n+1). One fast-doubling pass over the bits of 2n yields both f(2n) and f(2n+1) modulo 1000000007.

## Why It Works

1. Fibonacci has f(2k)f(2k+1) = f(2k)^2 + f(2k)f(2k-1) and f(2k-2)f(2k-1) = f(2k)f(2k-1) - f(2k-1)^2, so the difference of consecutive products is f(2k)^2 + f(2k-1)^2.
2. The identity f(2m+1) = f(m)^2 + f(m+1)^2 with m = 2k-1 turns that difference into f(4k-1), exactly the term added by G.
3. Summing the differences from k = 1 to n collapses to f(2n)f(2n+1), with the k = 0 product f(0)f(1) = 0 matching G(0).
4. Fast doubling keeps the pair (f(k), f(k+1)) and replaces it by (f(2k), f(2k+1)) using f(2k) = f(k)(2f(k+1) - f(k)) and f(2k+1) = f(k)^2 + f(k+1)^2.
5. Reading the bits of 2n from the highest down builds the pair for 2n; all operations are exact in 64-bit integers reduced modulo 1000000007, so no precision is lost.

| term | meaning |
|---|---|
| `current` | f(k) modulo the modulus |
| `next` | f(k+1) modulo the modulus |
| `doubled` | f(2k) modulo the modulus |
| `doubledNext` | f(2k+1) modulo the modulus |

## Code

```cpp
    const std::uint64_t doubled =
        current * ((2 * next + kMod - current) % kMod) % kMod;
```

```cpp
    const std::uint64_t doubledNext =
        (current * current % kMod + next * next % kMod) % kMod;
```

```cpp
  return current * next % kMod;
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(log n) | O(1) |
| all cases | O(t log n) | O(1) |

| measure | Big O |
|---|---|
| time | 52 doubling steps per case |
| space | O(1) |
