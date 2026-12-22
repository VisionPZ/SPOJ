# XORDEPTH — Shallow XOR Circuits (SPOJ)

https://www.spoj.com/problems/XORDEPTH/

## Problem

Each test case gives an `m x n` binary matrix `A` and a depth limit `D`. Build a two-input XOR circuit computing every row of `A`. Each output must have depth at most `D`, using as few gates as possible.

Input starts with `T`, the number of test cases. Each case gives `n`, `m`, and `D`, then `m` binary strings of length `n`.

For each case, output `k`, then `k` gate pairs `a b`, then `m` output indices `o1` through `om`. Signals `0` through `n-1` are inputs at depth `0`. Gate `g` defines signal `n + g - 1` at depth `max(depth(a), depth(b)) + 1` from two distinct earlier signals.

The table lists the statement bounds and judge limits.

| Parameter | Constraint |
| --- | --- |
| `T` | `30` |
| `n`, `m` | `1 <= n, m <= 256` |
| Row weight `w` | `w >= 1`, `B = sum(w - 1) >= 1` |
| Depth limit `D` | `ceil(log2(w)) <= D <= 100000` |
| Gates `k` | `0 <= k <= 100000` |
| Time / Memory / Source | `15 s` / `1536 MB` / `50000 B` |

The score sums `1000 * k / B` across all cases, and lower is better.

Sample input:

```text
2
4 3 2
1110
0111
1111
4 3 3
1110
0111
1111
```

Sample output:

```text
5
1 2
0 4
4 3
0 3
4 7
5 6 8
4
1 2
0 4
4 3
5 3
5 6 7
```

## Idea

Think of merging common pairs of ingredients before cooking each dish separately. We use depth-aware Paar pairing combined with targeted structural candidates and dead-gate elimination. Each shared gate removes one term per matching row under the Kraft depth budget, keeping the smallest valid circuit.

A naive circuit builds each row alone in `B = sum(w - 1)` gates and wastes every overlap between rows. Building a deterministic portfolio cuts dense random matrices to roughly one-third of `B` and structured matrices below one-twentieth of `B`.

## Why It Works

1. Signals are 256-bit vectors stored as four 64-bit words (`Vec256`), so XOR and intersection popcounts run in constant time.
2. Duplicate target rows map to one unique row, and weight-1 rows map directly to input wires at zero gate cost.
3. A set of existing signals with depths `d1 .. dr` merges into one signal of depth at most `D` iff every `di <= D` and `sum(2^di) <= 2^D` (Kraft capacity).
4. Merging the two lowest-depth signals first (`mergeMinDepth`) always attains that minimum depth bound.
5. Equal-depth merges (`da == db`) add zero Kraft slack (`deltaKraft = 0`), preserving capacity for tight depth limits.
6. Thresholded Paar pairing handles high-overlap pairs fast, and a `256 x 256` `pairOwner` table merges remaining count-2 pairs in linear passes.
7. Targeted candidates catch structured matrices: all-ones complement (`tryAllComplement`), recursive leave-one-out trees (`tryLeaveOneOut`), Prim row-difference forests (`tryRowDiffMst`), low-rank GF(2) basis factors (`tryLowRankFactor`), and transposed circuits (`tryTransposePaar`).
8. Every candidate passes through `finalizeAndKeep`, which enforces operand order, distinct inputs, exact vector match, depth at most `D`, and dead-gate elimination.

The table maps each formula term to its role.

| Term | Meaning |
| --- | --- |
| `kraftCap = 1 shl maxDepth` | Total Kraft weight allowed for any row when `maxDepth <= 60` |
| `deltaKraft = 2^newDepth - 2^da - 2^db` | Extra Kraft slack consumed by combining two signals of different depths |
| `pairScore` | Feasible overlap count weighted by leftover-bit, residual, Jaccard, or depth tie-breakers |
| `liveCount` | Number of gates reachable from the `m` output signals after pruning unused gates |
| `1000 * k / B` | Per-case score relative to the naive independent-row circuit |

Worked example on the first sample case (`n = 4, m = 3, D = 2`):

| Step | Action | Expression | Depth |
| --- | --- | --- | --- |
| Inputs | `x0, x1, x2, x3` | `1000, 0100, 0010, 0001` | `0` |
| Gate 1 (`s4`) | `1 ^ 2` | `0110` (`x1 ^ x2`) | `1` |
| Gate 2 (`s5`) | `0 ^ 4` | `1110` (row 0) | `2` |
| Gate 3 (`s6`) | `4 ^ 3` | `0111` (row 1) | `2` |
| Gate 4 (`s7`) | `0 ^ 3` | `1001` (`x0 ^ x3`) | `1` |
| Gate 5 (`s8`) | `4 ^ 7` | `1111` (row 2) | `2` |

Outputs `5, 6, 8` match all three rows at depth `2`, scoring `1000 * 5 / 7 = 714.29`. When `D = 3`, row 2 uses `5 ^ 3` at depth `3` in `4` gates, scoring `1000 * 4 / 7 = 571.43`.

## Code

Bucket sort orders active signals by descending row count in linear time without allocating closures.

```nim
proc bucketSortActive(active: var seq[int], pops: seq[int], rowCount: int,
                      counts: var seq[int], offsets: var seq[int], sortedBuf: var seq[int]) =
  for val in 0 .. rowCount:
    counts[val] = 0
  let activeLen = active.len
  for idx in 0 ..< activeLen:
    inc counts[pops[active[idx]]]
  var pos = 0
  for val in countdown(rowCount, 0):
    offsets[val] = pos
    pos += counts[val]
  sortedBuf.setLen(activeLen)
  for idx in 0 ..< activeLen:
    let sigId = active[idx]
    let popVal = pops[sigId]
    sortedBuf[offsets[popVal]] = sigId
    inc offsets[popVal]
  swap(active, sortedBuf)
```

`counts`, `offsets`, and `sortedBuf` are reused across iterations. The loop bounds run from `0` to `rowCount` (`<= 256`), costing `O(activeLen + rowCount)` per pass.

The Kraft feasibility filter keeps only rows that still fit inside `kraftCap` after a merge.

```nim
proc computeFeasibleMask(firstCol, secondCol: Vec256, useExactKraft: bool, deltaKraft: uint64,
                         kraftCap: uint64, rowKraft: seq[uint64], feasMask: var Vec256): int =
  var feasCount = 0
  if useExactKraft and deltaKraft != 0'u64:
    for wordIdx in 0 ..< wordCount:
      var bothBits = firstCol[wordIdx] and secondCol[wordIdx]
      var keepBits = 0'u64
      while bothBits != 0'u64:
        let bitPos = countTrailingZeros64(bothBits)
        let rowIdx = (wordIdx shl wordShift) + bitPos
        if deltaKraft <= kraftCap - rowKraft[rowIdx]:
          keepBits = keepBits or (1'u64 shl bitPos)
          inc feasCount
        bothBits = bothBits and (bothBits - 1'u64)
      feasMask[wordIdx] = keepBits
  else:
    for wordIdx in 0 ..< wordCount:
      feasMask[wordIdx] = firstCol[wordIdx] and secondCol[wordIdx]
    feasCount = popCountVec(feasMask)
  feasCount
```

Subtracting `rowKraft[rowIdx]` from `kraftCap` avoids 64-bit unsigned overflow. Equal-depth merges take the fast branch because `deltaKraft` is zero.

The solver orchestrates the baseline, Paar variants, and structural strategies deterministically.

```nim
  let fastStop = paarStopFor(totalOnes)
  if synthesizePaar(numInputs, uniqueRows, initDepths, maxDepth, 1, fastStop, false, false, tmpSigs, tmpGates, tmpDepths):
    finalizeAndKeep(cand, tmpGates, expandUniqueSigs(targetRows.len, rowToUnique, singleBitSig, tmpSigs))
  if maxDepth <= 16:
    if synthesizePaar(numInputs, uniqueRows, initDepths, maxDepth, 1, fastStop, true, false, tmpSigs, tmpGates, tmpDepths):
      finalizeAndKeep(cand, tmpGates, expandUniqueSigs(targetRows.len, rowToUnique, singleBitSig, tmpSigs))
```

Strategy selection depends only on matrix dimensions, density, rank, and `maxDepth`. Every accepted candidate is verified and pruned by `finalizeAndKeep`.

The output writer buffers text in 256 KiB blocks to minimize system calls.

```nim
proc flushBuffer(outputBuffer: var string, forceFlush: bool) =
  if outputBuffer.len > 0 and (forceFlush or outputBuffer.len >= flushBlockBytes):
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)
```

Calling `setLen(0)` reuses the heap buffer across flushes. `main` reads all input into one string and scans integers directly by index.

## Complexity

The table reports time and space costs per case with `n, m <= 256`, total ones `W <= mn`, and emitted gate count `k`.

| Phase | Time | Space |
| --- | --- | --- |
| Input scan and row deduplication | `O(nm)` | `O(nm)` |
| Thresholded Paar + `pairOwner` | `O(k * A + W)` | `O(m^2 + k)` |
| Structural candidates (MST, low-rank, complement, transpose) | `O(m^2 + k * A)` | `O(m^2 + k)` |
| Final verification and dead-gate pruning | `O(k + m)` | `O(k + m)` |
| Total per case | `O(k * A + m^2)` | `O(m^2 + k)` |

Here `A` is the number of active signals above the current threshold. High-degree pairs merge first, and low-degree pairs use `pairOwner`, so `A` stays small.

Naive exact Paar checks all pairs per merge in `O(k^3)` time, and naive row-by-row synthesis needs `B = sum(w - 1)` gates. The portfolio shrinks dense outputs by roughly two-thirds and structured outputs by over 95%.
