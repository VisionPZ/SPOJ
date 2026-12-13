# MAIN113 - Special Strings (SPOJ)

<https://www.spoj.com/problems/MAIN113/>

## Problem

A string of letters X, Y, Z is special if some three consecutive letters contain one X, one Y and one Z. For each of T test cases, count the strings of length N that are not special.

| item | bound |
|---|---|
| cases T | up to 30 |
| N | 1 to 30 |

Sample:

```
1
2
```

Output:

```
9
```

## Idea

Count valid prefixes by the relation between their last two letters: `equalEnd` for prefixes whose last two letters are equal, `differentEnd` for prefixes whose last two letters differ. A new triple is special exactly when the last two letters differ and the new letter differs from both, so with equal last letters all 3 choices are legal (1 keeps them equal, 2 make them differ) and with different last letters only 2 are legal (1 keeps them different, 1 makes them equal).

| term | meaning |
|---|---|
| `equalEnd` | valid strings of a length ending in two equal letters |
| `differentEnd` | valid strings of a length ending in two different letters |

## Why It Works

1. A length-n prefix is valid exactly when every triple inside it is not special; appending one letter can only create the triple of the last two letters plus the new one.
2. From last two equal (a, a): appending a keeps them equal, appending b or c makes them differ, so 1 + 2 transitions.
3. From last two different (a, b): appending b makes them equal and appending a makes them differ, while appending c would complete X, Y, Z, so 1 + 1 transitions.
4. The base length 1 has 3 strings and is treated as equal-ended, which yields 9 for length 2 and 3 for length 1.
5. Counts stay below 3^30 < 2^63, so signed 64-bit integers hold every answer exactly.

## Code

```cpp
    equalEnd[length + 1] = equalEnd[length] + differentEnd[length];
    differentEnd[length + 1] = 2 * equalEnd[length] + differentEnd[length];
```

```cpp
    std::printf("%lld\n", equalEnd[length] + differentEnd[length]);
```

## Complexity

| phase | time | space |
|---|---|---|
| precompute lengths 1..30 | O(30) | O(30) |
| one test case | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(max N + T) |
| space | O(max N) |
