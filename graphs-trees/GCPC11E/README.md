# GCPC11E — Magical Crafting (SPOJ)

https://www.spoj.com/problems/GCPC11E/

## Problem

You start with a single magic stone labeled `A`. Each crafting recipe turns one uppercase stone into two ordered uppercase stones for a given diamond cost. Every uppercase stone can also turn into its matching lowercase letter at a fixed cost of 1 diamond.

For each target lowercase string, find whether `A` can produce it. If it can, print the minimum total diamond cost.

The input begins with `C`, the number of test cases. Each test case lists `R` (recipe count) and `L` (query count). Next come `R` lines of `m1 m2 m3 d`, followed by `L` lines of `l s`.

Print `CASE #k` for each test case starting from 1. Print `POSSIBLE WITH X DIAMONDS` (always plural `DIAMONDS`) or `IMPOSSIBLE` for each query.

Here are the statement limits for each variable.

| Parameter | Bound |
| --- | --- |
| Test cases `C` | `1 <= C <= 100` |
| Recipes `R` | `0 <= R <= 30` |
| Queries `L` | `0 <= L <= 10` |
| Recipe cost `d` | `0 <= d <= 1000` |
| String length `l` | `1 <= l <= 100` |
| Time limit | 3.251 s |
| Source limit | 50000 B |

All finite costs stay below 99100, so 32-bit signed integers hold every sum safely.

```text
Input:
2
1 4
A A A 2
3 aaa
8 aaaaaaaa
5 ababa
1 a
3 1
A B C 1
C P C 7
B I C 11
4 icpc

Output:
CASE #1
POSSIBLE WITH 7 DIAMONDS
POSSIBLE WITH 22 DIAMONDS
IMPOSSIBLE
POSSIBLE WITH 1 DIAMONDS
CASE #2
POSSIBLE WITH 23 DIAMONDS
```

## Idea

Think of building the target string like stacking bricks into a pyramid from the bottom row up. Each brick covers one substring and remembers the cheapest diamond cost for every stone that can produce it.

This algorithm is Cocke-Younger-Kasami (CYK) dynamic programming on a grammar already in Chomsky Normal Form. Because every recipe splits one stone into two, subproblems never shrink into cycles. The program stores each span cost in two layouts so the inner split loop reads contiguous memory.

Trying every possible parse tree directly branches exponentially with string length. Bottom-up DP solves each substring once and reaches the minimum cost in polynomial time.

## Why It Works

1. Every recipe has the binary shape `m1 -> m2 m3`, and every default rule turns one stone `X` into `x` at cost 1. No empty or single-stone recipes exist, so every derivation of length `l` uses `l - 1` recipes and `l` default steps.
2. Duplicate recipes with the same `(m1, m2, m3)` triple always reduce to the lowest diamond cost `d`. Keeping only that minimum shrinks the active recipe list without changing any answer.
3. Unreachable stones from `A` and stones that cannot produce letters in the target string never appear in a valid tree. Pruning them first lowers the active symbol count and skips useless table cells.
4. Any derivation of a length-`k` span costs at least `k + (k - 2) * minRuleCost` before its final merge recipe. If a parent stone already beats that floor plus the recipe cost, the pair can be skipped.
5. Storing `dpStart[sym][left][split]` and `dpEnd[sym][right][split]` (cost for `split+1 .. right`) lets both sides walk forward by `split`. Pairing those arrays with 100-bit reachability masks skips pairs that have no valid split point.
6. The maximum finite cost for length 100 is `99 * 1000 + 100 = 99100`. Setting `impossibleCost = 500_000_000` prevents 32-bit overflow when adding two entries together.

This table defines the terms used in the DP transition.

| Term | Meaning |
| --- | --- |
| `dpStart[s][l][r]` | Minimum cost for stone `s` to build `target[l..r]` |
| `dpEnd[s][r][m]` | Minimum cost for stone `s` to build `target[m+1..r]` |
| `startMaskLo/Hi[s][l]` | Bits `r` where `dpStart[s][l][r]` is finite |
| `endMaskLo/Hi[s][r]` | Bits `m` where `dpEnd[s][r][m]` is finite |
| `pairFloor` | Lower bound `spanLen + (spanLen - 2) * minRuleCost` |

Every valid split point satisfies both masks and both tables simultaneously.

This table traces sample case 2 (`icpc` with `A -> B C (1)`, `C -> P C (7)`, and `B -> I C (11)`).

| Span length | Substring | Range | Best stone costs |
| --- | --- | --- | --- |
| 1 | `i`, `c`, `p`, `c` | single chars | `I:1`, `C:1`, `P:1`, `C:1` |
| 2 | `ic` | `[0, 1]` | `B:13` (`1 + 1 + 11`) |
| 2 | `cp` | `[1, 2]` | none |
| 2 | `pc` | `[2, 3]` | `C:9` (`1 + 1 + 7`) |
| 3 | `icp`, `cpc` | `[0, 2]`, `[1, 3]` | none |
| 4 | `icpc` | `[0, 3]` | `A:23` (`13 + 9 + 1`) |

The top span `[0, 3]` gives `A` a final cost of `23`, matching `POSSIBLE WITH 23 DIAMONDS`.

## Code

The program reads all input into one buffer and scans integers, stones, and patterns by index.

```nim
proc readAllInput(): string =
  result = newStringOfCap(1 shl 18)
  var lineText = ""
  while readLine(stdin, lineText):
    result.add lineText
    result.add '\n'
```

`readAllInput` handles blank lines, CRLF endings, and missing trailing newlines by appending `'\n'` after each line. It avoids repeated small parsing allocations and runs in `O(input bytes)`.

The scanner skips whitespace and extracts digits without creating substring objects.

```nim
proc nextInt(inputBuffer: string; scanPos: var int): int =
  skipSpaces(inputBuffer, scanPos)
  let totalLength = inputBuffer.len
  var value = 0
  while scanPos < totalLength:
    let digit = int(inputBuffer[scanPos]) - firstDigitCode
    if digit < 0 or digit > 9:
      break
    value = value * 10 + digit
    scanPos += 1
  return value
```

`nextInt` reads non-negative counts and costs in one linear scan. It stops at the first non-digit character so tabs and spaces work alike.

Before DP starts, each query keeps only stones that can build characters present in `patternBuf`.

```nim
  var aliveMask = 0'u32
  for pos in 0 ..< seqLen:
    aliveMask = aliveMask or (1'u32 shl patternBuf[pos])

  var changed = true
  while changed:
    changed = false
    for idx in 0 ..< reachableCount:
      let recipe = reachableRecipes[idx]
      let parentBit = 1'u32 shl recipe.parentSym
      if (aliveMask and parentBit) == 0'u32:
        if (aliveMask and (1'u32 shl recipe.leftSym)) != 0'u32 and
           (aliveMask and (1'u32 shl recipe.rightSym)) != 0'u32:
          aliveMask = aliveMask or parentBit
          changed = true

  if (aliveMask and 1'u32) == 0'u32:
    return impossibleCost
```

`aliveMask` tracks all stones that can produce at least one substring of the query. If bit 0 (`A`) stays clear, the query exits immediately with `impossibleCost`.

The solver groups active recipes by `(leftSym, rightSym)` pair so each split loop runs once per shared pair.

```nim
  var writeOffset = 0
  for pIdx in 0 ..< pairCount:
    pairRuleStart[pIdx] = writeOffset
    let targetLeft = pairLeftSym[pIdx]
    let targetRight = pairRightSym[pIdx]
    for idx in 0 ..< activeCount:
      let recipe = activeRecipes[idx]
      if recipe.leftSym == targetLeft and recipe.rightSym == targetRight:
        groupedParent[writeOffset] = recipe.parentSym
        groupedCost[writeOffset] = recipe.cost
        writeOffset += 1
    pairRuleCount[pIdx] = writeOffset - pairRuleStart[pIdx]
```

Grouping turns duplicate `(leftSym, rightSym)` rules into a single slice `[pairRuleStart[pIdx] ..< pairRuleStart[pIdx] + pairRuleCount[pIdx]]`. That avoids re-scanning identical split ranges when several parents share two children.

The core DP loop combines `dpStart` and `dpEnd` across increasing span lengths.

```nim
        let commonLo = startMaskLo[lSym][leftIdx] and endMaskLo[rSym][rightIdx]
        let commonHi = startMaskHi[lSym][leftIdx] and endMaskHi[rSym][rightIdx]
        if (commonLo or commonHi) == 0'u64:
          continue
        let ruleBegin = pairRuleStart[pIdx]
        let ruleFinish = ruleBegin + pairRuleCount[pIdx]
        var maxNeeded = 0'i32
        for rIdx in ruleBegin ..< ruleFinish:
          let gap = dpStart[groupedParent[rIdx]][leftIdx][rightIdx] - groupedCost[rIdx]
          if gap > maxNeeded:
            maxNeeded = gap
        if maxNeeded <= pairFloor:
          continue
        var bestPairCost = impossibleCost
        for splitIdx in leftIdx ..< rightIdx:
          let pairSum = dpStart[lSym][leftIdx][splitIdx] + dpEnd[rSym][rightIdx][splitIdx]
          if pairSum < bestPairCost:
            bestPairCost = pairSum
```

The bitmask check skips empty pairs before scanning. The inner `splitIdx` loop holds no early exit branch, keeping both reads sequential for fast execution.

Every update mirrors the new minimum into both `dpStart` and `dpEnd` along with their reachability bits.

```nim
        for rIdx in ruleBegin ..< ruleFinish:
          let parentId = groupedParent[rIdx]
          let candidate = bestPairCost + groupedCost[rIdx]
          if candidate < dpStart[parentId][leftIdx][rightIdx]:
            dpStart[parentId][leftIdx][rightIdx] = candidate
            if rightIdx < 64:
              startMaskLo[parentId][leftIdx] = startMaskLo[parentId][leftIdx] or (1'u64 shl rightIdx)
            else:
              startMaskHi[parentId][leftIdx] = startMaskHi[parentId][leftIdx] or (1'u64 shl (rightIdx - 64))
            if leftIdx > 0:
              let splitPos = leftIdx - 1
              dpEnd[parentId][rightIdx][splitPos] = candidate
              if splitPos < 64:
                endMaskLo[parentId][rightIdx] = endMaskLo[parentId][rightIdx] or (1'u64 shl splitPos)
              else:
                endMaskHi[parentId][rightIdx] = endMaskHi[parentId][rightIdx] or (1'u64 shl (splitPos - 64))
```

`dpEnd[parentId][rightIdx][leftIdx - 1]` stores the exact value of `dpStart[parentId][leftIdx][rightIdx]` for later splits on the right. Updating bits inside the same `(leftIdx, rightIdx)` step cannot match any rule evaluated in the same iteration.

Output collects into `outputBuffer` and flushes in 256 KiB blocks.

```nim
proc flushOutput(outputBuffer: var string; forceFlush: bool) =
  if outputBuffer.len >= flushBlockBytes or (forceFlush and outputBuffer.len > 0):
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Block flushing avoids per-line write calls while keeping memory bounded. The final call after all cases forces the remaining bytes out.

## Complexity

Let `A = 26` be the alphabet size, `R <= 30` the recipe count, and `l <= 100` the query length.

This table lists time and space per phase for one query.

| Phase | Time | Space |
| --- | --- | --- |
| Read and deduplicate recipes | `O(R)` | `O(A^3)` fixed |
| Reachability and alive pruning | `O(A * R + l)` | `O(R + A)` |
| Table initialization | `O(A_active * l^2)` | `O(A * l^2)` fixed |
| Bottom-up CYK DP | `O(l^3 * R)` worst case | `O(A * l^2)` fixed |
| Total per test case | `O(L * l^3 * R)` | `O(A^3 + A * l^2)` |

Fixed arrays total about 2.1 MB across the whole run, so memory stays constant across all `C` test cases.

Recursive backtracking without memoization tries exponentially many binary trees, taking `O(Catalan(l) * R)` time. Bottom-up CYK caps every query at `O(l^3 * R)` with sequential scans and early mask pruning.
