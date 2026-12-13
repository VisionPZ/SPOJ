# NITT2 - Alp and Gaut (SPOJ)

<https://www.spoj.com/problems/NITT2/>

## Problem

For each of T numbers, up to 10^50000 (at most 50001 digits), decide whether it is divisible by 252 and whether it is divisible by 525.

| item | bound |
|---|---|
| cases T | up to 100 |
| digits of N | up to 50001 |
| N | 1 to 10^50000 |

## Idea

A number too long for any integer type is processed as a string: keep only its remainder modulo 252 and modulo 525, updating `r = (10 r + digit) mod m` for every digit.

## Why It Works

1. If `r` is the remainder of the prefix read so far, then `(10 r + d) mod m` is the remainder of the prefix extended by digit `d`, so after the last digit `r` is `N mod m`.
2. `m` divides `N` exactly when `N mod m == 0`, so the two remainders answer the two questions independently.
3. Every remainder stays below its modulus, so `r * 10 + d` never exceeds 2519 and cannot overflow an `int`.

| term | meaning |
|---|---|
| `rest252` | N modulo 252 |
| `rest525` | N modulo 525 |

## Code

```cpp
        for (const char *cursor = digits; *cursor != '\0'; ++cursor) {
            const int digit = *cursor - '0';
            rest252 = (rest252 * 10 + digit) % 252;
            rest525 = (rest525 * 10 + digit) % 525;
        }
```

```cpp
        std::printf("%s %s\n", rest252 == 0 ? "Yes" : "No", rest525 == 0 ? "Yes" : "No");
```

## Complexity

| phase | time | space |
|---|---|---|
| one number | O(digits) | O(digits) |
| whole input | O(total digits) | O(longest number) |

| measure | Big O |
|---|---|
| time | linear in the input size |
| space | O(longest number) |
