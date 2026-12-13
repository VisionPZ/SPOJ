# CSQUARE - Just a Square (SPOJ)

<https://www.spoj.com/problems/CSQUARE/>

## Problem

Compute a^b mod m for T test cases. The base a and the modulus m are decimal numbers, while the exponent b is written in base 3 with fewer than 250 digits.

| item | bound |
|---|---|
| a | ≤ 10^9 |
| b | base-3, fewer than 250 digits |
| m | ≤ 10^5 |

Sample:

```
2
2 10 10
3 21101 19
```

Output:

```
8
3
```

## Idea

Read b as a string and fold it from the most significant digit. If p is the prefix processed so far and d is the next base-3 digit, the new prefix is 3p+d, so a^(3p+d) = (a^p)^3 * a^d. Keep r = a^p mod m, cube it, and multiply by a^d, where d is 0, 1 or 2 and a^d is obtained by at most two multiplications.

## Why It Works

1. The invariant after each digit is r = a^p mod m for the prefix p read so far.
2. Appending digit d changes p to 3p+d, and (a^p)^3 * a^d = a^(3p+d), so the update preserves the invariant.
3. Reducing after every multiplication keeps every intermediate value below m^2 ≤ 10^10, which fits in a signed 64-bit integer.
4. After the last digit p equals b, hence r = a^b mod m.

## Code

```cpp
            long long square = result * result % m;
            result = square * result % m;
            int digit = b[position] - '0';
            for (int step = 0; step < digit; ++step) result = result * base % m;
```

```cpp
        if (scanf("%lld %299s %d", &a, b, &m) != 3) return 1;
        if (m == 1) {
            printf("0\n");
            continue;
        }
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(number of base-3 digits) | O(1) |
| whole input | O(total digits of all exponents) | O(1) |

The exponent is never converted to a binary integer; only the 300-byte digit buffer is stored.
