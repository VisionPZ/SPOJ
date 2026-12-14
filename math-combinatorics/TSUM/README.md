# TSUM - Triple Sums (SPOJ)

<https://www.spoj.com/problems/TSUM/>

## Problem

Given a sequence of N distinct integers, consider every sum of three elements taken at three different indices. For each obtainable sum, print how many different unordered index triples produce it, in increasing sum order, as `sum_value : number_of_triples`.

| item | bound |
|---|---|
| N | up to 40000 |
| each value | -20000 to 20000 (distinct) |
| sum range | -60000 to 60000 |

Sample:

```
5
-1
2
3
0
5
```

Output:

```
1 : 1
2 : 1
4 : 2
5 : 1
6 : 1
7 : 2
8 : 1
10 : 1
```

## Idea

Let `A(x) = sum x^(s_i)`, `Q(x) = sum x^(2*s_i)` and `R(x) = sum x^(3*s_i)`. The cube `A^3` counts ordered triples with repetition, and inclusion-exclusion over equal indices leaves exactly the ordered triples of three distinct indices:

```
A^3 - 3*A*Q + 2*R
```

Each unordered triple is produced by 6 permutations, so the coefficient divided by 6 is the answer for that sum. Values are shifted by 20000 into `[0, 40000]`, so the sum index lives in `[0, 120000]` and a 131072-point FFT handles all of it: transform `A` and `Q`, combine pointwise, inverse transform once.

## Why It Works

1. Expanding `A^3 = (sum x^(s_i))^3` sums `x^(s_i+s_j+s_k)` over ordered index triples `(i, j, k)`.
2. Triples with exactly two equal indices are counted by `A*Q - R` per position of the repeated pair, and triples with all three equal by `R`, so inclusion-exclusion gives `A^3 - 3*(A*Q - R) - R = A^3 - 3*A*Q + 2*R`.
3. Every unordered triple of distinct indices appears in exactly 6 orders, so dividing the coefficient by 6 yields the requested count.
4. Pointwise evaluation at the roots of unity turns polynomial multiplication into scalar products, and the inverse transform recovers each coefficient; the largest coefficient is far below the double-precision roundoff margin, so rounding is exact.

| term | meaning |
|---|---|
| `first` | FFT of `A`, then `A^3 - 3*A*Q` in frequency space |
| `second` | FFT of `Q` |
| `cubic` | `R` kept as sparse integer counts |
| `kSpan` | 120001 possible shifted sums |

## Code

```cpp
    const Complex value = first[index];
    first[index] = value * value * value - 3.0 * value * second[index];
```

```cpp
    const long long ordered =
        std::llround(first[index].real()) + 2LL * cubic[index];
    if (ordered > 0) {
      std::printf("%d : %lld\n", index - 3 * kOffset, ordered / 6);
    }
```

```cpp
        const Complex even = values[start + offset];
        const Complex odd = values[start + offset + length / 2] * weight;
        values[start + offset] = even + odd;
        values[start + offset + length / 2] = even - odd;
```

## Complexity

| phase | time | space |
|---|---|---|
| read and bucket | O(N) | O(M) |
| two forward FFTs | O(M log M) | O(M) |
| inverse FFT | O(M log M) | O(M) |
| output | O(M) | O(M) |

| measure | Big O |
|---|---|
| time | O(M log M) with M = 131072 |
| space | O(M) |
