# GEEKOUNT - Geek Count (SPOJ)

<https://www.spoj.com/problems/GEEKOUNT/>

## Problem

For each test case with L ≤ R, count the values i in [L, R] whose digit product f(i) is even.

| item | bound |
|---|---|
| cases t | up to 100 |
| L, R | 1 to 1000000000 |

Sample:

```
2
2 12
4 23
```

Output:

```
6
12
```

## Idea

A product is odd exactly when every factor is odd, so f(i) is even unless every digit of i is odd. The count is the range size minus the number of all-odd-digit values, and that number is obtained per digit length and per matching prefix.

## Why It Works

1. A digit 0 makes the product 0, which is even, and any even digit makes it even; the product is odd only when all digits are odd.
2. Every d-digit all-odd number is counted by `5^d`: each position takes 1, 3, 5, 7 or 9, and an odd leading digit is never 0.
3. For the length of n itself, the scan adds `smallerOdd * 5^remaining` at each position: the odd digits below the current one, followed by any odd suffix.
4. An even digit ends the scan because no longer prefix can equal n and stay all-odd; if every digit is odd, n itself is added.
5. `odd(R) - odd(L-1)` removes the all-odd values from the interval, leaving exactly the even products.

| term | meaning |
|---|---|
| `total` | all-odd-digit numbers up to n |
| `span` | R - L + 1 |
| `oddProduct` | all-odd-digit numbers inside [L, R] |

## Code

```cpp
    long long total = 0;
    long long shorter = 1;
    for (int len = 1; len < length; ++len) {
        shorter *= 5;
        total += shorter;
    }
```

```cpp
        long long span = right - left + 1;
        long long oddProduct = countAllOddDigits(right) - countAllOddDigits(left - 1);
        std::printf("%lld\n", span - oddProduct);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(log R) | O(1) |

| measure | Big O |
|---|---|
| time | O(t log R) |
| space | O(1) |
