# SNGLOOP1 - Unit digit of p (SPOJ)

<https://www.spoj.com/problems/SNGLOOP1/>

## Problem

A while loop runs `S = 3 * S + 5 * I` for `I = 0 .. 1009`, and `S_k` is the value of `S` written when `I = k + 1`. For positive integers `n < m`, `p` satisfies

`(2 * n + 3) * (p - 1) + (4 / 5) * [(p * S_n) - S_m] = 2 * (m - n)`

for any initial value of `S`. Print the unit digit of `p`.

The input starts with `T`, then `T` lines hold `n m`. The output is one line per case with `p % 10`.

| item | bound |
|---|---|
| cases `T` | < 10001 |
| `n`, `m` | positive, `m > n` |
| time limit | 1 s |
| source limit | 50000 B |

Sample:

```
1
2 3
```

Output:

```
3
```

## Idea

The unknown starting value `S` gets multiplied by 3 at every loop step, so each `S_k` is `3^(k+1) * S` plus a fixed offset that does not depend on `S`. The equality has to hold whatever `S` was, so the total coefficient of `S` must vanish: `p * 3^(n+1) = 3^(m+1)`, which means `p = 3^(m-n)`. The unit digit of a power of 3 cycles 3, 9, 7, 1 with period four, so only `(m - n) % 4` matters and each case costs one subtraction, one modulo and a table lookup. Simulating the loop up to `m` steps would cost O(m) per case, hopeless when `m` reaches 10^18.

## Why It Works

1. One loop step is `S_k = 3 * S_(k-1) + 5 * k`, so `S_k = 3^(k+1) * S + b_k`, where `b_k` is built from the step numbers alone.
2. The equality holds for any initial `S`, so the coefficient of `S`, `(4 / 5) * (p * 3^(n+1) - 3^(m+1))`, must be zero.
3. That forces `p = 3^(m-n)`. Substituting it back leaves an identity in the constant parts, checked exactly with fractions in `gen.py`.
4. Powers of 3 end in 3, 9, 7, 1 for exponents 1, 2, 3, 0 modulo 4, so the answer is a four-entry lookup.

| term | meaning |
|---|---|
| `difference` | `(m - n) % 4` |
| `unitDigit[difference]` | 1, 3, 9, 7 for `difference` = 0, 1, 2, 3 |

Worked example with `n = 2`, `m = 3`, `S = 2`: the steps give `S_0 = 6`, `S_1 = 23`, `S_2 = 79`, `S_3 = 252`. The equality becomes `7 * (p - 1) + (4 / 5) * (79 * p - 252) = 2`, so `351 * p = 1053` and `p = 3`. The gap is 1, the lookup says 3.

## Code

The four possible unit digits, indexed by the exponent modulo 4:

```cpp
  static const int unitDigit[4] = {1, 3, 9, 7};
```

Read both indices as 64-bit values, since the statement gives no upper bound:

```cpp
    long long smallerIndex, largerIndex;
    if (std::scanf("%lld %lld", &smallerIndex, &largerIndex) != 2) return 0;
```

Reduce the gap modulo 4 and print the matching digit:

```cpp
    long long difference = (largerIndex - smallerIndex) % 4;
    std::printf("%d\n", unitDigit[difference]);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |
| all cases | O(T) | O(1) |

| measure | Big O |
|---|---|
| time | O(T) |
| space | O(1) |

The naive loop simulation is O(m) per case, while this costs a fixed number of operations.
