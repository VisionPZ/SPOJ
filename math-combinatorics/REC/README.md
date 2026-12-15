# REC - Recurrence (SPOJ)

<https://www.spoj.com/problems/REC/>

## Problem

Let F0 = 1 and Fn = a × Fn-1 + b for n ≥ 1. For each test case find Fn modulo M.

| item | bound |
|---|---|
| cases T | up to 20000 |
| a, b, n | 0 to 10^100 |
| M | 1 to 100000 |

Sample:

```
3
1 1 1 10
2 1 2 5
5 2 20 30
```

Output:

```
2
2
7
```

## Idea

One step is the affine map A(x) = a·x + b (mod M), so Fn = A^n(1). An affine map is stored as a pair (p, q) meaning x → p·x + q, with composition (p1, q1) ∘ (p2, q2) = (p1·p2, p1·q2 + q1). Since n has up to 101 digits, it is read as a string and the power is built digit by digit from the most significant one: R ← R^10 ∘ A^d, where R^10 is four compositions. a and b are reduced modulo M digit by digit as well.

## Why It Works

1. F0 = 1 and every step applies the same A, so Fn = A^n(1) = p·1 + q for (p, q) = A^n.
2. Affine maps are closed under composition, and the formula above is exactly the formula for the recurrence, so powers can be combined without expanding n.
3. Reading n left to right keeps the invariant R = A^(prefix read so far): appending a digit d gives A^(10·prefix + d) = (A^prefix)^10 ∘ A^d.
4. a, b and every intermediate value only matter modulo M, because composition uses additions and multiplications only.

| term | meaning |
|---|---|
| `Affine` | pair (scale, shift) for x → scale·x + shift |
| `tenthPower` | R^10 through four squarings and compositions |
| `decimalMod` | string to residue modulo M |

## Code

```cpp
Affine compose(const Affine &outer, const Affine &inner, long long mod) {
  Affine result;
  result.scale = outer.scale * inner.scale % mod;
  result.shift = (outer.scale * inner.shift + outer.shift) % mod;
  return result;
}
```

```cpp
    for (const char *cursor = nDigits; *cursor != '\0'; cursor++) {
      Affine tenth = tenthPower(result, mod);
      result = compose(tenth, powers[*cursor - '0'], mod);
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(D) | O(1) |
| all cases | O(T·D) | O(1) |

D is the number of decimal digits of n (at most 101); each digit costs a constant number of modular multiplications.
