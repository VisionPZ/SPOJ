# ADV04H — Join (SPOJ)

<https://www.spoj.com/problems/ADV04H/>

## Problem

Given two tables of positive integers, each with unique column names, answer `q` inner equijoin queries. Each query selects an ordered list of columns and joins rows where one column from the first table equals one column from the second table. Print each query header, its matched rows in lexicographic numeric order with duplicates preserved, and a blank line after every query.

Input lists the column names, row count, and integer rows of the first table, then the same for the second table, then `q` and two lines per query (`SELECT ...` and `JOIN ON c1=c2`).

The problem bounds are below.

| Item | Bound |
|---|---|
| Columns `k1`, `k2` | 2 to 10 |
| Rows `n1`, `n2` | 1 to 50000 |
| Table integers | 1 to 99999 |
| Queries `q` | 1 to 10 |
| Matched rows per query | at most 50000 |
| Judge limit | 1 s, 1536 MB, 50000 B source |

Every query result fits within 50000 rows even when both tables reach 50000 rows.

Sample input and expected output appear side by side below.

| Sample input | Sample output |
|---|---|
| `id1 a b` / `4` / `1 2 3` / `2 2 3` / `3 2 4` / `2 4 4` / `id2 c d` / `3` / `3 3 3` / `5 2 1` / `1 3 4` / `3` / `SELECT a,b,c` / `JOIN ON id1=d` / `SELECT id1,d` / `JOIN ON a=c` / `SELECT id2,id1,d` / `JOIN ON b=c` | `a b c` / `2 3 2` / `2 4 3` / (blank) / `id1 d` / `1 1` / `2 1` / `3 1` / (blank) / `id2 id1 d` / `1 1 4` / `1 2 4` / `3 1 3` / `3 2 3` / (blank) |

The output separates columns with single spaces and terminates each query block with a blank line.

## Idea

Checking every row pair from both tables takes `O(n1 * n2)` time, which performs 2.5 billion checks per query at maximum bounds. Because table values lie in `1..99999`, a direct-addressed array maps each join key of the second table to a flat linked list of its rows in `O(n2)` time. A generation stamp resets the table between queries in `O(1)` time without clearing the array.

Probing each row of the first table finds all matching pairs `(baseOne, baseTwo)` in `O(n1 + matched)` time. Storing flat base offsets eliminates row-stride multiplication during sorting and printing.

Sorting matched rows with an iterative 3-way multi-key quicksort compares one selected column at a time. When many rows share a prefix, equal keys advance to the next column in a single linear pass rather than repeating comparisons from column 0.

## Why It Works

1. Every value in the second table is non-negative and at most `maxValTwo`, so `headKey` and `stampKey` indexed by key have zero collisions.
2. When `stampKey[key] != stampVal`, the bucket resets to `-1` on first visit, so earlier queries never leak stale rows.
3. For each row in table 1, walking `headKey[key]` via `nextRow` emits every matching row pair, preserving full multiset duplicates.
4. Dijkstra 3-way partitioning splits each active range into `< pivotVal`, `== pivotVal`, and `> pivotVal` on column `depth`.
5. Only the equal group advances to `depth + 1`, so the output order matches exact lexicographic tuple order on all selected columns.
6. An explicit stack and deterministic `xorshift32` pivot prevent stack overflow and worst-case quadratic splits on sorted or reversed data.

The key arrays and their roles appear below.

| Variable | Role |
|---|---|
| `dataOne`, `dataTwo` | flat `int32` storage of both tables |
| `headKey`, `nextRow` | intrusive linked list per join key in table 2 |
| `stampKey` | query number marking active buckets |
| `pairsOne`, `pairsTwo` | flat base offsets of matched row pairs |
| `selIsTwo`, `selOffset` | table flag and column offset for each selected column |
| `outBuf` | 256 KiB output buffer flushed via `writeBuffer` |

Each array stays compact in memory and supports cache-friendly linear scans.

The five stages of each query appear below.

| Stage | Action |
|---|---|
| 1. Parse | Read `SELECT` columns and `JOIN ON` column names |
| 2. Index | Push each row of table 2 into its stamped key list |
| 3. Probe | Walk matching lists for each row of table 1 |
| 4. Sort | Order `(baseOne, baseTwo)` pairs with 3-way multi-key quicksort |
| 5. Emit | Format selected integers into the 256 KiB output buffer |

Every query passes once through these five stages with no dynamic result matrix allocation.

## Code

**Direct-address join.** Stamped buckets group table 2 rows by the join column and match every row of table 1.

```nim
  let stampVal = int32(queryIdx)
  for rowTwo in 0..<rowsTwo:
    let baseTwo = rowTwo * colsTwoCount
    let key = int(dataTwo[baseTwo + joinTwo])
    if stampKey[key] != stampVal:
      stampKey[key] = stampVal
      headKey[key] = -1'i32
    nextRow[rowTwo] = headKey[key]
    headKey[key] = int32(rowTwo)
  pairsOne.setLen(0)
  pairsTwo.setLen(0)
  for rowOne in 0..<rowsOne:
    let baseOne = rowOne * colsOneCount
    let key = int(dataOne[baseOne + joinOne])
    if key >= 0 and key < bucketCap and stampKey[key] == stampVal:
      var matchRow = headKey[key]
      while matchRow >= 0:
        pairsOne.add int32(baseOne)
        pairsTwo.add matchRow * int32(colsTwoCount)
        matchRow = nextRow[int(matchRow)]
```

The guard on `key` protects against out-of-range keys from table 1, and each match stores ready-to-add row offsets.

**Multi-key 3-way quicksort.** An explicit stack drives Dutch-flag partitioning on one selected column at a time.

```nim
    let span = hi - lo + 1
    let pivotIdx = lo + int(nextRand() mod uint32(span))
    let isTwo = selIsTwo[depth]
    let colOff = selOffset[depth]
    var lt = lo
    var gt = hi
    var cur = lo
    if isTwo:
      let pivotVal = dataTwo[int(pairsTwo[pivotIdx]) + colOff]
      while cur <= gt:
        let curVal = dataTwo[int(pairsTwo[cur]) + colOff]
        if curVal < pivotVal:
          swapPairs(lt, cur)
          inc lt
          inc cur
        elif curVal > pivotVal:
          swapPairs(cur, gt)
          dec gt
        else:
          inc cur
    else:
      let pivotVal = dataOne[int(pairsOne[pivotIdx]) + colOff]
      while cur <= gt:
        let curVal = dataOne[int(pairsOne[cur]) + colOff]
        if curVal < pivotVal:
          swapPairs(lt, cur)
          inc lt
          inc cur
        elif curVal > pivotVal:
          swapPairs(cur, gt)
          dec gt
        else:
          inc cur
    if lt - 1 > lo:
      stack.add SortRange(lo: int32(lo), hi: int32(lt - 1), depth: int32(depth))
    if hi > gt + 1:
      stack.add SortRange(lo: int32(gt + 1), hi: int32(hi), depth: int32(depth))
    if depth + 1 < selCount and gt > lt:
      stack.add SortRange(lo: int32(lt), hi: int32(gt), depth: int32(depth + 1))
```

Hoisting `isTwo` and `colOff` keeps the inner partition loop simple, and only equal runs advance to `depth + 1`.

**Buffered two-digit formatter.** Formatting pairs of digits cuts divisions in half and avoids per-integer heap allocations.

```nim
  while value >= 100:
    let pairIdx = (value mod 100) * 2
    value = value div 100
    digits[digitCount] = DigitPairs[pairIdx + 1]
    inc digitCount
    digits[digitCount] = DigitPairs[pairIdx]
    inc digitCount
```

Writing directly into `outBuf` and flushing in 256 KiB chunks keeps I/O overhead low even on multi-megabyte outputs.

## Complexity

Let `k = selCount` be the number of selected columns and `r` be the number of matched rows in a query. The table breaks down each phase.

| Phase | Time | Space |
|---|---|---|
| Parse both tables | `O(n1 * k1 + n2 * k2)` | `O(n1 * k1 + n2 * k2)` |
| Build and probe buckets | `O(n1 + n2 + r)` | `O(maxValTwo + n2)` |
| Multi-key 3-way quicksort | `O(r log r + r * k)` expected | `O(r + log r)` |
| Format and write output | `O(r * k)` | `O(1)` buffer |

Every query avoids quadratic row-pair enumeration and avoids rescanning shared column prefixes during sorting.

The overall totals across all `q` queries appear below.

| Measure | Big O |
|---|---|
| Time | `O(n1 * k1 + n2 * k2 + q * (n1 + n2 + r * (log r + k)))` |
| Space | `O(n1 * k1 + n2 * k2 + maxValTwo + r)` |

Memory stays around a few megabytes, and runtime stays well under the judge time limit.
