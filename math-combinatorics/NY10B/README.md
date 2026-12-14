# NY10B - Nim-B Sum (SPOJ)

<https://www.spoj.com/problems/NY10B/>

## Problem

The Nim-B sum of X and Y is computed by writing both in base B, adding corresponding digits modulo B, and reading the digit string back in base B. For each of P data sets (B, X, Y), print the data set number and the decimal value of the Nim-B sum.

| item | bound |
|---|---|
| data sets P | 1 to 1000 |
| base B | 2 to 2000000 |
| X, Y | 0 to 2000000 |

Sample:

```
4
1 2 123 456
2 3 123 456
3 4 123 456
4 5 123 456
```

Output:

```
1 435
2 300
3 307
4 429
```

## Idea

Peel both numbers in base B from the least significant digit: the digit of X is `x % base`, and `x /= base` moves to the next one. The Nim-B sum digit is `(x % base + y % base) % base`; accumulate it with the running place value and multiply the place by B. The loop ends when both numbers are exhausted.

## Why It Works

1. `x % base` is exactly the current base-B digit of X and `x / base` shifts X right by one digit, so every position is visited once.
2. By definition each Nim-B sum digit is the sum of the two digits modulo B, which is what the expression computes.
3. `place` is `B^k` at position k, so `digit * place` converts the digit back to decimal; summing gives the decimal value of the base-B digit string.
4. Missing leading digits are zero, so stopping when both numbers are zero drops nothing.
5. Every digit sum modulo B is at most the ordinary digit sum, hence the result is at most X + Y = 4000000, and the largest place value is below B * 2000000 = 4 * 10^12, both exact in 64 bits.

## Code

```cpp
      result += ((x % base + y % base) % base) * place;
```

```cpp
    std::printf("%d %lld\n", number, result);
```

## Complexity

| phase | time | space |
|---|---|---|
| one data set | O(log_B max(X, Y)) digits | O(1) |

| measure | Big O |
|---|---|
| time | at most 21 digit steps per data set |
| space | O(1) |
