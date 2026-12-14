# NACCI - N-Nacci (SPOJ)

<https://www.spoj.com/problems/NACCI/>

## Problem

The N-Nacci series starts with `F(0)=0, F(1)=1, ..., F(N-1)=N-1` and every later term is the sum of the previous N terms. For each test case output the last K digits of `F(L)`.

| item | bound |
|---|---|
| N | 2 to 30 |
| K | up to 8 |
| L | up to 1000000000 |
| cases t | up to 10 |

Sample:

```
4
2 1 5
3 6 12
4 1 10
4 2 10
```

Output:

```
5
778
6
16
```

## Idea

Keep the state vector `S(m) = [F(m), F(m-1), ..., F(m-N+1)]`. One step is a fixed N x N companion matrix: its first row is all ones and row i has a single one in column i-1. Then `S(L) = M^(L-(N-1)) * S(N-1)`, computed by binary exponentiation with every entry reduced modulo `10^K`. For `L < N` the answer is simply `L`.

## Why It Works

1. The first row of M sums the whole state, which is exactly the N-Nacci rule; the shift rows move each older term one position down.
2. Induction gives `S(m+1) = M * S(m)`, so `S(L) = M^(L-(N-1)) * S(N-1)` for `L >= N-1`.
3. The last K digits of a number are its residue modulo `10^K`, and addition and multiplication commute with that modulus, so reducing after every operation is exact.
4. Binary exponentiation reaches exponent up to 1e9 in about 30 squarings.

| term | meaning |
|---|---|
| `size` | N |
| `digits` | K |
| `index` | L |

## Code

The companion matrix and the identity seed:

```cpp
          matrix[row][column] = (row == 0) ? 1 : (column == row - 1 ? 1 : 0);
          power[row][column] = (row == column) ? 1 : 0;
```

The accumulation stays inside 64 bits because the modulus is at most `10^8`:

```cpp
        total += (unsigned long long)left[row][inner] *
                 (unsigned long long)right[inner][column];
```

The final dot product with the initial state `[N-1, N-2, ..., 0]`:

```cpp
        answer = (answer + power[0][column] * (long long)(size - 1 - column)) %
                 modulus;
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N^3 log L) | O(N^2) |

| measure | Big O |
|---|---|
| time | 27000 * 30 matrix steps per worst case |
| space | three 30 x 30 matrices |
