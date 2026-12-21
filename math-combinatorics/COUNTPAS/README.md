# COUNTPAS — Counting Pascal (SPOJ)

<https://www.spoj.com/problems/COUNTPAS/>

## Problem

Pascal's triangle has one entry per position `(n, k)` with `0 <= k <= n`, and the entry is the binomial `C(n, k)`. For each K, count how many entries are different from 1 and at most K.

Input holds several K on separate lines, ending with -1. Output is one count per line.

| Item | Bound |
|---|---|
| K | 2 to 10^9 |
| Terminator | -1 |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The sample input:

```
2
6
-1
```

The sample output:

```
1
10
```

## Idea

Walk the triangle entry by entry, but notice that each entry belongs to a pair `(n, k)`, and the mirror entry `(n, n-k)` is a separate position. The task counts ordered pairs with `1 <= k <= n-1` and `C(n, k) <= K`.

For a fixed k, `C(n, k)` grows with n, so the valid n form one range starting at `k+1`. That makes the pair set small: only about 47k pairs have a value below 10^9. The program reads every query first, enumerates each pair once, and adds one to a difference array at the first sorted query with `K` at least the pair's value. A prefix sum then answers every query.

The sweep costs `O(sqrt(maxK) + Q log Q)` for Q queries, independent of how many queries share a value. Recomputing each query on its own costs `O(Q * sqrt(K))`, which grows with the input size.

The takeaway: when many queries ask about the same precomputed objects, sweep the objects once and diff the queries.

## Why It Works

1. Every triangle entry is `C(n, k)`, and the two sides of the triangle are distinct positions, so pairs are ordered.
2. For fixed k and `n >= k`, `C(n, k)` strictly increases with n.
3. Enumerating k and then n visits every interesting pair once, and the total is about `sqrt(K)` values.
4. A pair with value v counts for exactly the queries with `K >= v`.
5. Sorted queries make that set a suffix, so one increment at the first index with `K >= v` records it for all of them.
6. A prefix sum over the sorted queries gives each query its pair count.
7. Column k = 1 contributes one pair for each n from 2 to K, which is `K-1` per query.
8. Past the boundary column, `C(k+2,k) > maxK`, so only the pair `(k+1, k)` exists and each remaining k adds one, giving `max(0, K - column)` per query.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `column` | k, the column of the triangle |
| `row` | n, the row of the triangle |
| `value` | `C(row, column)` |
| `sortedValues` | all K values in order |
| `difference` | suffix increments for pair counts |
| `running` | prefix sum of `difference` |

The table names every quantity in the sweep.

A script trace for K = 6 follows:

```
K=6
row 1: [1, 1] interior <= K: [] total 0
row 2: [1, 2, 1] interior <= K: [2] total 1
row 3: [1, 3, 3, 1] interior <= K: [3, 3] total 3
row 4: [1, 4, 6, 4, 1] interior <= K: [4, 6, 4] total 6
rows 5..6: two entries each (the 1-side pairs) -> +4
answer 10
```

The two 1-side entries of rows 5 and 6 are the only ones left, and they add four.

## Code

**Read all queries.** The whole input is collected before any counting.

```nim
var values = newSeq[int64]()
var limit = nextInt()
while limit != -1:
  values.add limit
  limit = nextInt()
```

The scanner skips any non-digit, keeps the minus sign, and returns -1 at end of input. Storing the queries lets one pass serve all of them.

**Sweep the pairs.** Each pair value marks the suffix of queries it can satisfy.

```nim
var column: int64 = 2
while (column + 1) * (column + 2) div 2 <= maximumLimit:
  var value = column + 1
  var row = column + 1
  while value <= maximumLimit:
    var low = 0
    var high = values.len
    while low < high:
      let middle = (low + high) shr 1
      if sortedValues[middle] < value: low = middle + 1
      else: high = middle
    if low < values.len:
      inc difference[low]
    inc row
    value = value * row div (row - column)
  inc column
```

The binomial uses `C(row, k) = C(row-1, k) * row / (row - k)`, an exact division. The binary search finds the first query that can use the pair, and the difference array records a suffix increment in `O(1)`.

**Answer the queries.** One prefix pass fills the sorted ranks.

```nim
var running: int64 = 0
for rank in 0..<values.len:
  running += difference[rank]
  let query = order[rank]
  answers[query] = running + (values[query] - 1)
  let tail = values[query] - column
  if tail > 0:
    answers[query] += tail
```

`running` counts the pairs with value at most this query's K. The `values[query] - 1` term is the k = 1 column and the tail term covers the remaining single pairs.

**Output.** One count per line in the original order.

```nim
var outputBuffer = ""
for answer in answers:
  outputBuffer.add $answer
  outputBuffer.add '\n'
stdout.write outputBuffer
```

The buffer holds one short line per query, and one write flushes it.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read | `O(input bytes)` | `O(Q)` |
| Sort queries | `O(Q log Q)` | `O(Q)` |
| Enumerate pairs | `O(sqrt(maxK) log Q)` | `O(Q)` |
| Prefix answers | `O(Q)` | `O(Q)` |

Q is the number of queries.

| Measure | Big O |
|---|---|
| Time | `O(input + Q log Q + sqrt(maxK) log Q)` |
| Space | `O(Q)` |

Answers computed one query at a time cost `O(Q * sqrt(K))`, which is why the shared sweep matters.
