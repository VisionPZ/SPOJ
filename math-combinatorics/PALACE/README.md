# PALACE — Accomodate the palace (SPOJ)

<https://www.spoj.com/problems/PALACE>

## Problem

An N×N grid of rooms must be filled with people, at most one per room, so every row and every column holds an odd number of people. Count the number of valid arrangements modulo 98777.

**Input:** integer K followed by K test cases, each on its own line. Each test case is a single integer N.

**Output:** For each N, the number of valid fillings modulo 98777, one per line.

| Constraint | Value |
|---|---|
| 1 ≤ N | unspecified upper bound |
| K | unspecified (fits in input) |
| Modulus | 98777 = 7 × 103 × 137 |
| Time limit | 3 s |
| Source limit | 50000 B |
| Languages | All |

**Sample**

```
Input:
1
3

Output:
16
```

## Idea

Think of the grid as an N×N binary matrix where a 1 means a person and 0 means an empty room. Each row and each column must hold an odd number of 1s. Fill the top-left (N−1)×(N−1) cells arbitrarily — that is 2^((N−1)²) choices — because the last cell of each row and each column is then forced to make the row and column sums odd, and the bottom-right corner is consistent. The count per N is 2^((N−1)²). Computing a large power modulo 98777 uses binary exponentiation, about 120 multiplications even when N is 10⁹.

## Why It Works

1. Choose the top-left (N−1)×(N−1) submatrix freely: 2^((N−1)²) possibilities.
2. For each of the first N−1 rows, the last column cell is forced: it must be 1 when the row has an even count so far, 0 when the count is odd, ensuring every row sum becomes odd.
3. For each of the first N−1 columns, the last row cell is forced the same way, ensuring every column sum becomes odd.
4. The bottom-right cell is forced by both its row (step 2) and its column (step 3). These two forced values always agree because the sum of all row entries counted by rows equals the sum counted by columns (both are the total number of 1s in the whole matrix). Therefore no arrangement is double-counted and none is lost.

| Quantity | Value |
|---|---|
| Free cells | (N−1)² |
| Choices per free cell | 2 |
| Total arrangements | 2^((N−1)²) mod 98777 |

Takeaway: the answer depends only on N−1, not on the grid layout itself.

## Code

```cpp
int64_t modPow(int64_t base, int64_t exp, int64_t mod) {
  int64_t result = 1;
  base %= mod;
  while (exp > 0) {
    if (exp & 1) result = (result * base) % mod;
    base = (base * base) % mod;
    exp >>= 1;
  }
  return result;
}
```

**Binary exponentiation.** Squares the base and halves the exponent each round. A set bit triggers a multiplication into the result. Runs in O(log exponent) = O(log(N²)) = O(log N).

```cpp
    int64_t exp = (n - 1) * (n - 1);
    int64_t answer = modPow(2, exp, MOD);
```

**The formula.** Compute the exponent as (N−1)², then raise 2 to that power mod the given modulus. Fits 64-bit for N up to 10⁹.

```cpp
static char inputBuffer[1 << 20];
static char outputBuffer[1 << 18];
```

**Bulk IO.** Read the entire input once, parse integers by walking the buffer, and write results to a block buffer flushed periodically. No per-number system calls.

## Complexity

**Time:** O(K + log N) per test case — binary exponentiation costs at most 120 multiplications even if N reaches 10⁹. Input parsing is linear in total characters. Without fast exponentiation, computing 2^((N−1)²) by repeated multiplication would cost O(N²) and overflow.

**Space:** O(1) extra beyond the IO buffers (about 1 MB). The modulus and intermediate values fit in a few 64-bit registers.