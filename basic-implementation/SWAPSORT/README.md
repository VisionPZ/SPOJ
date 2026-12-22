# SWAPSORT — Optimal Swap Sort (SPOJ)

https://www.spoj.com/problems/SWAPSORT/

## Problem

You sort an array of `n` elements that contains exactly `k` distinct values using the fewest possible swaps.
Given `n` and `k`, compute the largest minimum swap count over all such arrays.

Input starts with an integer `T` giving the test count.
Each of the next `T` lines gives two integers `n` and `k`.
Output prints one integer per line, the worst-case minimum swap count for that pair.

The table below lists all constraints and judge limits.

| Field | Value |
| --- | --- |
| Test cases `T` | `1 <= T <= 10^5` |
| Distinct values `k` | `1 <= k <= 10^9` |
| Array length `n` | `k <= n <= 10^9` |
| Time limit | `10 s` |
| Memory limit | `1536 MB` |
| Source limit | `200 B` |

The judge limits tightly bound both input count and source file length.

Sample input:

```
3
1 1
2 1
2 2
```

Sample output:

```
0
0
1
```

## Idea

Think of misplaced items as people standing in each other's chairs who rotate back in closed loops.
To maximize minimum swaps, spread the `n` items evenly across the `k` distinct values.
The closed-form answer is `n - ceil(n / k)`, computed in `O(1)` time per case.

Simulating all permutations takes exponential time and fails for large `n`.
A balanced split minimizes the largest group and gives the worst-case swap count directly.

## Why It Works

1. Group sorted positions into `k` blocks, one per distinct value, with sizes `c_1 >= c_2 >= ... >= c_k >= 1`.
2. Build a directed multigraph with one edge `j -> i` for every element of value `i` sitting in block `j`.
3. Every vertex has equal in-degree and out-degree (`c_v`), so the edges split into directed cycles (counting fixed points as length-1 cycles).
4. A cycle of length `L` settles into fixed points in `L - 1` swaps, so sorting takes `n - C` swaps for `C` cycles.
5. One swap trades edges `(j -> i)` and `(l -> m)` for `(j -> m)` and `(l -> i)`, adding at most one cycle.
6. The sorted array has `n` length-1 cycles, so the minimum swap count equals `n - C_max`, where `C_max` is the largest cycle decomposition size.
7. Decompose any such graph greedily into simple cycles; each simple cycle leaves vertex `1` at most once, so `C_max >= c_1`.
8. Since `c_1 + ... + c_k = n`, the pigeonhole principle forces `c_1 >= ceil(n / k)`, giving the upper bound `n - ceil(n / k)`.
9. Set `c_i` to `floor(n / k) + 1` for the first `n mod k` values, and `floor(n / k)` for the rest.
10. Build `c_1` cycles by placing vertex `1` in all of them and placing each vertex `v >= 2` in the first `c_v` cycles.
11. Order every cycle's non-`1` vertices in strictly increasing order so no directed cycle avoids vertex `1`.
12. Every cycle then uses an edge from vertex `1`, forcing `C_max = c_1 = ceil(n / k)` and `n - ceil(n / k)` swaps.

The table below defines each term in the closed-form formula.

| Expression | Role |
| --- | --- |
| `n` | Total number of elements in the array |
| `k` | Number of distinct values in the array |
| `ceil(n / k)` | Smallest possible size of the largest value group |
| `(n - 1) div k` | Integer floor equal to `ceil(n / k) - 1` |
| `(n - 1) - (n - 1) div k` | Exact value of `n - ceil(n / k)` with no overflow risk |

Subtracting `1` first keeps every intermediate value within `0` to `n - 1`.

Worked example for `n = 5` and `k = 3`:

- Balanced counts are `c = [2, 2, 1]` for target sorted array `[1, 1, 2, 2, 3]`.
- The two directed cycles are `1 -> 2 -> 3 -> 1` and `1 -> 2 -> 1`.
- Placing each value gives worst array `[2, 2, 3, 1, 1]`, which takes `2 + 1 = 3` swaps to sort.
- Evaluating `(5 - 1) - ((5 - 1) div 3)` gives `4 - 1 = 3`.

One edge case needs attention: when `k = 1`, `(n - 1) div 1 = n - 1`, so the formula returns `0`.
Because `n <= 10^9`, `n - 1` and the final answer both fit in a signed 32-bit integer.

## Code

The full program reads all tokens once and applies the formula to each pair.

```nim
import strutils
let a=stdin.readAll.splitWhitespace
for i in 1..a[0].parseInt:
 let n=a[i*2-1].parseInt-1
 echo n-n div a[i*2].parseInt
```

Role: bulk token reader and per-case solver (`O(T)` total time).
`a` holds all whitespace-separated tokens, handling blank lines, tabs, and CRLF line endings.
`i` steps from `1` through `T = a[0].parseInt`, indexing pair `(a[i*2-1], a[i*2])` directly.

`n` stores the element count minus `1`, avoiding the sum `n + k`.
`n - n div k` computes the exact answer in two integer operations.
This compact form stays well below the `200 B` challenge source limit.

## Complexity

The table below lists time and space cost for each phase and the whole program.

| Phase | Time | Space |
| --- | --- | --- |
| Read and split input | `O(L)` | `O(L)` |
| Solve `T` pairs | `O(T)` | `O(1)` |
| Write `T` answers | `O(T log n)` | `O(1)` |
| Total | `O(L)` | `O(L)` |

Here `L` is the total input byte length (at most about `2.2 MB` for `T = 10^5`), so runtime stays linear in input size.
By contrast, checking permutations of an array takes super-exponential time in `n` and fails even for small inputs.

Overall cost is `O(1)` arithmetic per test case and `O(L)` total time and memory.
