# MAXIMUS — Move your armies (SPOJ)

<https://www.spoj.com/problems/MAXIMUS/>

## Problem

Given N numbered armies starting in country C0, find the minimum number of moves to get all N armies to country C2. Each move takes one army from its current country to the next country determined by its type: army 1 and prime-numbered armies advance in the order C0→C1→C2→C0; composite-numbered armies advance C0→C2→C1→C0. An army can leave a country only when no larger-numbered army shares that country, and enters a country only when no larger-numbered army is already there.

| Input | N, one per line, up to 100 test cases. 0 terminates. |
|---|---|
| Output | One number per test case. |
| Limits | N ≤ 5000, at most 100 cases |
| Time | 1 s |
| Memory | 1536 MB |

### Sample

```
Input:
1
2
3
4
100
0

Output:
2
7
21
49
1299510268586153115889930564780511199231
```

## Idea

The movement rule is a Tower of Hanoi where the largest disk moves first instead of last, and each disk's step direction depends on whether its number is prime or composite. Adding one army doubles the work of all smaller armies, plus a fixed extra cost that depends on whether the new army is an odd composite.

## Why It Works

The process is equivalent to a system where we add armies one at a time from largest to smallest. Let f(N) be the answer for N armies.

1. **Base case**: Army 1 (prime-like) must move C0→C1→C2, so f(1) = 2.

2. **Recurrence**: Adding army N makes every smaller army run through its entire sequence twice (once to clear the way, once to return), plus an extra cost c(N) that accounts for army N's own movement and the clearing overhead.

   f(N) = 2 × f(N-1) + c(N)

3. **Addend by type**:
   - N = 1: c(1) = 2 (base)
   - N = 2: c(2) = 3 (base)
   - N = 3 through the first odd composite: c(N) = 7 (constant)
   - Odd composite N: c(N) = 2 × f(N-2) + 3
   - The value right after an odd composite (N-1 was odd composite): c(N) = 2 × f(N-2) + 3, and this becomes the new constant for all following N until the next odd composite
   - All other N: c(N) = current constant (starts at 7, updated after each odd composite)

4. **Why odd composites change the cost**: A composite army reaches C2 in one step instead of two, but when it needs to vacate C2 to let smaller armies enter, it goes to C1 instead of C0. This shifts the auxiliary peg and forces all smaller armies through an extra cycle, doubling their cost plus a base overhead of 3.

### Worked example

For N = 4 (composite, even):

| n | c(n) | f(n) | calculation |
|---|---|---|---|
| 1 | 2 | 2 | base |
| 2 | 3 | 7 | 2×2 + 3 |
| 3 | 7 | 21 | 2×7 + 7 |
| 4 | 7 | 49 | 2×21 + 7 |

N = 9 (first odd composite):

| n | c(n) | f(n) | calculation |
|---|---|---|---|
| ... | 7 | ... | plateau from previous |
| 9 | 2×f(7)+3 = 885 | 2663 | new series |
| 10 | 2×f(8)+3 = 1781 | 7107 | new plateau value |
| 11-14 | 1781 | ... | plateau holds |

## Code

```python
elif n % 2 == 1 and not is_prime[n]:
    c = 2 * f[n - 2] + 3
elif n >= 3 and n % 2 == 0 and not is_prime[n - 1] and (n - 1) % 2 == 1:
    c = 2 * f[n - 2] + 3
    plateau = c
else:
    c = plateau
```

Odd composites change the cost structure. The successor of an odd composite starts a new plateau value that governs all subsequent N until the next odd composite.

Even composites and primes between odd composites use the current plateau value.

```python
f[n] = 2 * f[n - 1] + c
```

Core recurrence: each new army doubles all previous work and adds its cost c.

```python
f = compute(max_n)
```

Precomputes f[1..max_n] using a sieve for primality and the recurrence above.

Precomputes f[1..max_n] using a sieve for primality and the recurrence above. Each query becomes an O(1) array lookup.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Sieve | O(max_n log log max_n) | O(max_n) |
| Recurrence | O(max_n) | O(max_n) |
| Per query | O(1) | — |
| **Total** | **O(max_n log log max_n)** | **O(max_n)** |

The naive approach (BFS over state space of 3^N configurations) is exponential and infeasible past N ≈ 15. The recurrence reduces the computation to a single pass, producing numbers with up to 1500 decimal digits for N = 5000 using Python's native big integers.