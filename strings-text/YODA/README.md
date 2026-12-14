# YODA - Yoda's palindromes (SPOJ)

<https://www.spoj.com/problems/YODA/>

## Problem

Each line is one test case: a sequence of ASCII characters. Only letters count, and case does not matter (`A` equals `a`). For every line, print how many distinct permutations of its letters are palindromes; the empty sequence is a palindrome. If more than one letter has an odd count, no palindrome can use all letters and the answer is `0`.

| item | bound |
|---|---|
| letters per line | not stated |
| answer | at most `e43` per the statement |

Sample:

```
A man, a plan, a canal, Panama!
arD,R!A
B.a.C1/
12[';. =1
```

Output:

```
15120
2
0
1
```

## Idea

A palindrome is fixed by its first half: mirror the half and, when the length is odd, put the single odd letter in the middle. With letter counts `c[i]`, a palindrome of the full multiset exists only if at most one `c[i]` is odd. The half then holds `k[i] = c[i] / 2` copies of each letter, so the number of distinct palindromes is the multinomial

`H! / (k[0]! * k[1]! * ...)` with `H = sum(k[i])`.

Evaluate it as a chain of binomials `C(remaining, k[i])`, each built with the multiplicative formula `C(n, k) = prod (n - k + j) / j`, where every intermediate division is exact. Answers exceed 64 bits in general, so the arithmetic runs on a base-10^9 big integer that only ever multiplies and divides by small integers.

## Why It Works

1. Every palindromic permutation pairs positions from the outside in, so each letter must appear an even number of times except possibly the middle one.
2. Conversely, any arrangement of the half multiset, mirrored, gives a distinct palindrome, so counting palindromes equals counting half arrangements.
3. The half multiset has `k[i] = floor(c[i] / 2)` copies of each letter, and its distinct arrangements number `H! / prod(k[i]!)`.
4. `C(n, k) = C(n, k-1) * (n-k+1) / k` is an integer at each step, and `min(k, n-k)` caps the loop, so the big integer never leaves exact arithmetic.

| term | meaning |
|---|---|
| `counts` | letter tally, case folded |
| `remaining` | letters still to place in the half |
| `choose` | `min(k, remaining - k)` binomial steps |

## Code

```cpp
    if (odd > 1) {
      std::cout << 0 << '\n';
      continue;
    }
```

```cpp
      long long choose = half < remaining - half ? half : remaining - half;
      for (long long step = 1; step <= choose; step++) {
        result.multiply(static_cast<unsigned long long>(remaining - choose + step));
        result.divide(static_cast<unsigned long long>(step));
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| one line | O(L + B * D) | O(L + D) |

| measure | Big O |
|---|---|
| time | line length plus binomial steps times big-integer limbs |
| space | O(line length) |

`L` is the line length, `B` the total binomial steps, and `D` the limb count of the answer.
