# HASTOCK — B - Stock Charts (SPOJ)

<https://www.spoj.com/problems/HASTOCK/>

## Problem

Each stock is a line through the same time points. A chart may overlay several stocks only when their lines never cross or touch. Find the minimum number of charts that show every stock.

Input starts with T. Each case gives n (stocks) and k (time points), then n rows of k prices. For each case print `Case #X: Y`, where X is the 1-based case number and Y is the minimum chart count.

| Item | Bound |
|---|---|
| Test cases T | 1 to 100 |
| Stocks n | 1 to 16 |
| Time points k | 2 to 25 |
| Price | 0 to 1000000 |
| Judge limit | 1 s, 1536 MB, 50000 B source |

The small n drives the design: a matching over at most 16 stocks per case.

The sample input:

```
3
3 4
1 2 3 4
2 3 4 6
6 5 4 3
3 3
5 5 5
4 4 6
4 5 4
5 2
1 1
2 2
5 4
4 4
4 1
```

The sample output:

```
Case #1: 2
Case #2: 3
Case #3: 2
```

## Idea

The trick: two lines can share a chart exactly when one stays strictly below the other at every time point. That rule turns each chart into a chain of stocks, so the answer is the smallest number of chains that covers all stocks. Picture stacking cards in piles, where each card must be smaller than the one above it at every checkpoint.

This is the classic minimum path cover of a DAG (a directed graph with no cycles). Add an edge A → B when A is below B at every point. Split each stock into a left and a right copy, and the answer is n minus the maximum matching between the copies.

Matching costs O(n^3) with Kuhn's algorithm, and each of the n^2 edge tests costs O(k). Trying every partition of stocks into charts is exponential in n, which is why the matching route wins.

Takeaway: an order relation that holds at every coordinate is exactly a chain-cover problem.

## Why It Works

1. Two lines that never cross or touch keep one vertical order. The lower stock stays strictly below the upper one at every time point.
2. A chart is therefore a chain of stocks under the strict "below" relation.
3. The relation is transitive, so a chain is a path in the DAG of comparable pairs.
4. A cover with Y paths on n vertices uses n - Y edges. So Y = n - (edges used), and maximizing the edges used is exactly a bipartite matching.
5. Kuhn's augmenting search finds a maximum matching. So n minus the matching size is the minimum chart count.

The main terms:

| Term | Meaning |
|---|---|
| `below` | boolean table: row stock is strictly under column stock at every point |
| `matchedTo` | right stock to left stock pairing in the matching |
| `visited` | right stocks already tried in the current search |
| `matchCount` | size of the maximum matching |
| `stockCount` | stocks in the current case |

The table names the quantities in the matching.

A script trace for four stocks follows:

```
stocks: a=[1, 2], b=[2, 1], c=[3, 3], d=[2, 3]
  a below c
  a below d
  b below c
optimal charts: {a,d} and {b,c} -> 2
greedy charts: {a,c} and {b} and {d} -> 3
```

The greedy packer wastes a chart, while the matching pairs both stocks that can extend a chain. That gap is the trap the heuristic-trap case checks.

## Code

**Input scanner.** One bulk buffer and a hand digit scanner.

```nim
proc nextInt(data: string, pos: var int): int =
  while pos < data.len and (data[pos] < '0' or data[pos] > '9'):
    pos += 1
  var value = 0
  while pos < data.len and data[pos] >= '0' and data[pos] <= '9':
    value = value * 10 + int(data[pos]) - firstDigitValue
    pos += 1
  return value
```

`nextInt` walks `scanPos` past any non-digit, so spaces, tabs, CRLF and blank lines all parse. Each price costs one pass over its digits.

**Pairwise order test.** Fill the 16 by 16 boolean table.

```nim
  for upper in 0..<stockCount:
    for lower in 0..<stockCount:
      var ordered = upper != lower
      var point = 0
      while ordered and point < pointCount:
        if prices[lower][point] >= prices[upper][point]:
          ordered = false
        point += 1
      below[lower][upper] = ordered
```

`ordered` starts false for a stock against itself. A single non-increasing coordinate kills the pair, which keeps touching lines incomparable.

**Augmenting search.** Kuhn's algorithm as a short recursion.

```nim
proc augment(stock: int, stockCount: int, matchedTo: var array[maxStocks, int],
             visited: var array[maxStocks, bool]): bool =
  for other in 0..<stockCount:
    if below[stock][other] and not visited[other]:
      visited[other] = true
      if matchedTo[other] == -1 or
          augment(matchedTo[other], stockCount, matchedTo, visited):
        matchedTo[other] = stock
        return true
  return false
```

Depth is at most `stockCount` (16), so the recursion is safe. One failed search costs O(n^2) edge checks.

**Matching and output.**

```nim
  var matchedTo: array[maxStocks, int]
  for index in 0..<stockCount:
    matchedTo[index] = -1
  var matchCount = 0
  for stock in 0..<stockCount:
    var visited: array[maxStocks, bool]
    if augment(stock, stockCount, matchedTo, visited):
      matchCount += 1
  outputBuffer.add "Case #"
  outputBuffer.add $caseIndex
  outputBuffer.add ": "
  outputBuffer.add $(stockCount - matchCount)
  outputBuffer.add '\n'
```

Each stock is tried once as a left vertex. The answer is `stockCount - matchCount`, formatted per case.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read | O(total input bytes) | O(total input bytes) |
| Edge tests | O(n^2 k) | O(n^2 + n k) |
| Matching | O(n^3) | O(n) |
| Output | O(T) | O(T) |

With n ≤ 16 and k ≤ 25 the per-case work is at most a few thousand operations.

| Measure | Big O |
|---|---|
| Time | O(T (n^2 k + n^3)) |
| Space | O(input bytes) |

Enumerating every partition of stocks into charts is exponential in n, while the matching route stays polynomial.
