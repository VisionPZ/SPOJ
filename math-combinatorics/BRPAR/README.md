# BRPAR - Brackets parade (SPOJ)

<https://www.spoj.com/problems/BRPAR/>

## Problem

Count the correct bracket sequences that consist of `k1` pairs of the 1st bracket type, `k2` pairs of the 2nd type and so on up to `km` pairs of the `m`-th type, modulo 1000000007.

| item | bound |
|---|---|
| cases n | up to 1000 |
| bracket types m | up to 100 |
| total pairs per case | up to 1000 |

Sample:

```
3
1 4
2 2 2
3 1 2 3
```

Output:

```
14
84
7920
```

## Idea

Let `K = k1 + ... + km`. A non-empty correct sequence starts with an opening bracket of some type, and its matching closing bracket splits the rest into an inside and an outside part that are both correct again. With `F` the generating function of correct sequences this is `F = 1 + (x1 + ... + xm) F^2`, so `F = C(x1 + ... + xm)` where `C(t)` is the Catalan generating function. The coefficient of `x1^k1 ... xm^km` is `C_K * K!/(k1! ... km!)`, which equals `(2K)! / ((K+1)! k1! ... km!)`, evaluated with precomputed factorials and inverse factorials.

## Why It Works

1. Every non-empty correct sequence has a unique first bracket, and its matching close is unique, so the decomposition into first pair, inside and outside is a bijection.
2. Both the inside and the outside are correct sequences, which gives `F = 1 + (sum xi) F^2` and its solution `F = C(sum xi)`.
3. Expanding `C(t) = sum C_K t^K` and `t^K = (x1 + ... + xm)^K` gives the multinomial coefficient, so the count is `C_K * K!/(k1! ... km!)`.
4. Using `C_K = (2K)!/((K+1)! K!)` cancels `K!` and leaves `(2K)! / ((K+1)! k1! ... km!)`, all computed modulo 1000000007.

| term | meaning |
|---|---|
| `totalPairs` | `K`, the sum of all pair counts of one case |
| `denominator` | product of the inverse factorials of the `ki` |

## Code

```cpp
  for (int index = 1; index <= kMaxFactorial; index++) {
    factorial[index] = factorial[index - 1] * index % kMod;
  }
```

```cpp
      denominator = denominator * inverseFactorial[pairs] % kMod;
```

```cpp
    long long answer = factorial[2 * totalPairs] * inverseFactorial[totalPairs + 1] % kMod;
    answer = answer * denominator % kMod;
```

## Complexity

| phase | time | space |
|---|---|---|
| precomputation | O(2000) | O(2000) |
| one case | O(m) | O(1) |

| measure | Big O |
|---|---|
| time | O(2000 + total input size) |
| space | O(2000) |
