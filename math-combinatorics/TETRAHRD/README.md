# TETRAHRD - Tetranacci (SPOJ)

<https://www.spoj.com/problems/TETRAHRD/>

## Problem

The Tetranacci sequence is `a_n = a_{n-1} + a_{n-2} + a_{n-3} + a_{n-4}` with `a_0 = a_1 = a_2 = 0` and `a_3 = 1`. For each of `t` queries `(m, n)` print `a_m + a_{m+1} + ... + a_n` modulo `1000000007`.

| item | bound |
|---|---|
| cases t | up to 4000 |
| m, n | 0 ≤ m ≤ n ≤ 10^9 |
| modulus | 1000000007 |

Sample:

```
2
1 2
1919 5393
```

Output:

```
0
66616
```

## Idea

Carry the five-element state `[a_k, a_{k-1}, a_{k-2}, a_{k-3}, S_k]` where `S_k = a_0 + ... + a_k`. One fixed 5×5 matrix advances `k` by one, so `M^(n-3)` applied to the state at `k = 3` yields both `a_n` and `S_n`. The powers `M^(2^i)` are precomputed once, and every query becomes two prefix evaluations: `S_n - S_{m-1}`.

## Why It Works

1. The recurrence is linear, so one step of the sequence is exactly a matrix-vector product.
2. Row 0 of the matrix is `(1,1,1,1,0)`, giving `a_{k+1} = a_k + a_{k-1} + a_{k-2} + a_{k-3}`; row 4 is the same plus 1 in the sum column, giving `S_{k+1} = S_k + a_{k+1}`.
3. From `[a_3, a_2, a_1, a_0, S_3] = [1, 0, 0, 0, 1]`, binary exponentiation applies `M^(n-3)` in `O(log n)` steps.
4. The range sum is `S_n - S_{m-1}`, with `S_{-1} = S_0 = S_1 = S_2 = 0`, and the residue is normalized back into `[0, modulus)`.

## Code

```cpp
Matrix multiply(const Matrix &left, const Matrix &right) {
  Matrix result{};
  for (int row = 0; row < 5; row++) {
    for (int column = 0; column < 5; column++) {
      long long total = 0;
      for (int inner = 0; inner < 5; inner++) {
        total += left.cell[row][inner] * right.cell[inner][column] % kMod;
      }
      result.cell[row][column] = total % kMod;
    }
  }
  return result;
}
```

```cpp
    long long total = (prefixSum(powers, high) - prefixSum(powers, low - 1)) % kMod;
    if (total < 0) {
      total += kMod;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| precompute powers | O(log n · 5^3) | O(log n · 5^2) |
| one query | O(log n · 5^2) | O(1) |

| measure | Big O |
|---|---|
| time | O(t log n) with the constant 5^3 |
| space | O(log n) matrices |
