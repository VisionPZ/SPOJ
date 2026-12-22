# HWORK — Johnny and the Optimisation of Homework (SPOJ)

<https://www.spoj.com/problems/HWORK/>

## Problem

Johnny must copy `n` short words using carbon paper that makes `k` identical sheets at once. He can erase extra letters on each sheet so only assigned words remain.

Write one shortest possible text `S` and place each word on a sheet so words never overlap on the same sheet.

The input starts with `t` (`t = 1000`). Each case gives `n` and `k`, followed by `n` words over `a`, `b`, `c`, and `d`.

For each case, print `case i Y` or `case i N`. On `Y`, print `S` on one line and `n` 1-based start positions below it.

The score for a solved case is the sum of word lengths minus the length of `S`. A negative score makes the whole run wrong.

| Item | Bound |
|---|---|
| Test cases `t` | `t = 1000` |
| Words `n`, copies `k` | `1 <= k <= n <= 512` |
| Word length | `4..12` over `a..d` |
| Judge limit | `17000 ms`, `50000 B` source |

The sample input:

```
1
4 2
aaaa
aaaa
aaaa
bbaaa
```

The sample output (score `17 - 10 = 7`):

```
case 1 Y
bbaaaaaaaa
7
3
7
1
```

## Idea

Think of each letter slot in `S` as a stack with capacity `k`. A placement works if and only if every slot holds at most `k` words.

We pack words into blocks from largest overlap (`12`) down to smallest (`1`). Each block keeps only its first `12` and last `12` letters and depths during merges.

Before each overlap pass, a `4`-mer index embeds single words that already fit inside an existing block for zero cost. A short relocate pass then moves words into free copies and deletes empty slots.

The solver runs a small set of deterministic variants and keeps the shortest valid string. For `k = 1`, no overlap is allowed, so it outputs simple concatenation with score `0`.

## Why It Works

Intervals on a line can be split into `k` disjoint sheets if and only if peak overlap depth is at most `k`. Checking slot depths enforces sheet feasibility directly.

1. Every word uses `2` bits per letter, so any length-`12` word fits inside one `uint32`.
2. Merging block `v` onto the end of block `u` with overlap `ov` is legal when `depth(u suffix) + depth(v prefix) <= k`.
3. Only the first and last `12` slots of a block affect future overlaps, so each merge updates in `O(1)` time.
4. A weighted union-find tree tracks each word offset relative to its root block with path compression.
5. Removing a position of depth `0` never splits any word, so compaction preserves every placement.

The core terms in the solver:

| Term | Meaning |
|---|---|
| `findRoot` | iterative path-compressed offset lookup inside a block |
| `embedWordFromIndex` | checks a `4`-mer index to place a word inside an existing block |
| `mergeAtOverlap` | pairs suffixes and prefixes at fixed overlap `ov` within capacity `k` |
| `materializeAndRefine` | builds `S`, moves words off depth-`1` slots, and compacts holes |

Every variant starts from valid blocks and only applies legal merges or moves. Fallback concatenation guarantees score is never negative.

## Code

**Offset union-find.** Finds a word's root block and accumulates its exact offset iteratively without recursion.

```nim
proc findRoot(node: int32): int32 =
  var cur = node
  var top = 0
  while bPar[cur] != cur:
    tmpStack[top] = cur
    inc(top)
    cur = bPar[cur]
  let root = cur
  while top > 0:
    dec(top)
    let x = tmpStack[top]
    bDelta[x] += bDelta[bPar[x]]
    bPar[x] = root
  return root
```

Iterative compression handles a `512`-deep merge chain safely and uses no heap allocations.

**Constant-time block merge.** Merges block `v` onto block `u` with overlap `ov` while updating only the `12`-slot prefix and suffix windows.

```nim
proc mergeBlocks(u, v, ov: int32) =
  let lu = bLen[u]
  let lv = bLen[v]
  let shift = lu - ov
  let newLen = lu + lv - ov
  let slU = bSuffLen[u]
  var newPrefCh: array[MaxWordLen, uint8]
  var newPrefDp: array[MaxWordLen, uint16]
  var newSuffCh: array[MaxWordLen, uint8]
  var newSuffDp: array[MaxWordLen, uint16]
  let newPL: int32 = if newLen < MaxWordLen: newLen else: int32(MaxWordLen)
  for j in 0..<newPL:
    if j < lu:
      newPrefCh[j] = bPrefCh[u][j]
      var dp = bPrefDp[u][j]
      if j >= shift:
        dp = dp + bPrefDp[v][j - shift]
      newPrefDp[j] = dp
    else:
      let vj = j - shift
      newPrefCh[j] = bPrefCh[v][vj]
      newPrefDp[j] = bPrefDp[v][vj]
  let newSL = newPL
  let newSuffStart = newLen - newSL
  let vSuffStart = lv - bSuffLen[v]
  let uSuffStart = lu - slU
  for k in 0..<newSL:
    let pos = newSuffStart + k
    if pos >= shift:
      let vj = pos - shift
      newSuffCh[k] = bSuffCh[v][vj - vSuffStart]
      var dp = bSuffDp[v][vj - vSuffStart]
      if pos < lu:
        dp = dp + bSuffDp[u][pos - uSuffStart]
      newSuffDp[k] = dp
    else:
      newSuffCh[k] = bSuffCh[u][pos - uSuffStart]
      newSuffDp[k] = bSuffDp[u][pos - uSuffStart]
  for j in 0..<newPL:
    bPrefCh[u][j] = newPrefCh[j]
    bPrefDp[u][j] = newPrefDp[j]
  bPrefLen[u] = newPL
  updatePrefStats(u)
  for j in 0..<newSL:
    bSuffCh[u][j] = newSuffCh[j]
    bSuffDp[u][j] = newSuffDp[j]
  bSuffLen[u] = newSL
  updateSuffStats(u)
  bLen[u] = newLen
  bWordCnt[u] += bWordCnt[v]
  bPar[v] = u
  bDelta[v] = shift
  bAlive[v] = false
```

Each merge runs at most `12` steps per window regardless of block length. Exact character strings wait until materialization at the end.

**Capacity check.** Verifies that combined overlap depth never exceeds `k` before accepting a merge.

```nim
proc canOverlapExact(u, v, ov: int32): bool {.inline.} =
  let uOff = bSuffLen[u] - ov
  let kLim = uint16(capK)
  for j in 0..<ov:
    if bSuffDp[u][uOff + j] + bPrefDp[v][j] > kLim:
      return false
  return true
```

Fast prefix and suffix maximums skip this loop whenever the sum is already at most `k` or either side is full.

## Complexity

Let `n <= 512`, `L <= 12` be max word length, and `S <= 6144` be total word characters per case.

| Phase | Time | Space |
|---|---|---|
| Input read and bitpack | `O(S)` | `1 shl 18` buffer |
| Containment tape and `4`-mer index | `O(L * S)` | `O(S)` |
| Bucketed greedy merges | `O(L * n)` typical | `O(n + 2048)` |
| Relocate and hole compaction | `O(S)` typical | `O(S)` |
| Buffered output | `O(S)` | `1 shl 18` buffer |

All arrays are static and reused across all `t` cases with no per-case allocation.

| Benchmark (`1000 x 512`) | Wall Time | Output Size |
|---|---|---|
| `08_max_input` (`k = 512`, len `12`) | `388 ms` | `6.50 MB` |
| `09_max_output` (`k = 1`, len `12`) | `31 ms` | `8.62 MB` |
| `13_long_run` (mixed `k`, len `4..12`) | `1734 ms` | `4.43 MB` |
| `14_extreme` (biased/dups, len `4..12`) | `1758 ms` | `3.91 MB` |

Every benchmark stays near `10%` of the `17000 ms` judge limit under Nim `0.19.4`.
