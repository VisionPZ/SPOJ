# MAY99_2 - Manku Words (SPOJ)

<https://www.spoj.com/problems/MAY99_2/>

## Problem

Words over the five letters ordered m < a < n < k < u, listed by length and then lexicographically. For n up to 10^18 print the n-th word.

| item | bound |
|---|---|
| cases t | up to 100 |
| n | up to 10^18 |

Sample:

```
5
10
4
16
17
31
```

Output:

```
mu
k
nm
na
mmm
```

## Idea

Subtract the blocks of lengths 1, 2, ... (5, 25, 125, ...) until the rank fits one block. Inside a block, the rank minus one in base 5 gives the digits, mapped m, a, n, k, u.

## Why It Works

1. Words of a fixed length are ordered lexicographically, which is the digit order of the alphabet.
2. Base-5 digits enumerate all 5^L words of length L in exactly that order.
3. The block subtraction finds the length of the target.
4. 5^26 exceeds 10^18, so 64-bit arithmetic suffices.

| term | meaning |
|---|---|
| `block` | 5^length |
| `index` | rank minus one inside the block |
| `digits` | base-5 digits mapped to letters |

## Code

```cpp
    unsigned long long block = 5;
    int length = 1;
    while (n > block) {
      n -= block;
      block *= 5;
      length++;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one rank | O(log n) | O(1) |

| measure | Big O |
|---|---|
| time | O(t log n) |
| space | O(1) |
