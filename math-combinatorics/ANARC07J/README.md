# ANARC07J - Johny Hates Math (SPOJ)

<https://www.spoj.com/problems/ANARC07J/>

## Problem

Restore missing plus signs in each equation on the left side of `=`. Every addend must be positive, have one to five digits, and have no leading zero.

If multiple solutions exist, print one with the fewest plus signs. If no valid partition exists, print `IMPOSSIBLE`.

Input starts with `N`, the number of expressions. Each following line has one expression with no more than 256 characters.

| Item | Limit |
|---|---|
| Test cases `N` | `N <= 100` |
| Line length | `<= 256` characters |
| Addend length | `1` to `5` digits |
| Leading zero | Not allowed |
| Time limit | `0.807 s` |
| Memory limit | `1536 MB` |

Sample input:

```
3
4123=19
15442147612367219875=472
111=8
```

Sample output:

```
4+12+3=19
15+44+21+47+61+23+67+21+98+75=472
IMPOSSIBLE
```

## Idea

Subtracting the digit sum of the left side shrinks every target sum by a factor of nine. Dividing all adjusted weights by their global greatest common divisor shrinks the state space further.

If the adjusted target sits above half the maximum sum, flip every transition to track deficit from the suffix maximum. That caps the working target below `288,750`, so each reachable set fits in about `4,500` 64-bit words.

Test candidate addend counts in increasing order with tight prefix and suffix sum bounds. Once the smallest valid count wins, rebuild one matching partition with periodic bitset checkpoints.

## Why It Works

1. Any decimal number equals its digit sum modulo `9`. So every valid partition of `lhs` produces the same remainder modulo `9` as the digit sum of `lhs`.
2. Setting `w(pos, len) = (value - chunkDigitSum) / 9` turns the target into `(T - digitSum) / 9`. Every valid transition keeps a nonnegative integer weight.
3. If every positive weight shares a factor `g`, the target must be divisible by `g`. Dividing all weights and the target by `g` keeps the exact same valid partitions.
4. For any path from `0` to `L`, summing `maxSuffix[i] - (w(i, len) + maxSuffix[i + len])` equals `maxSuffix[0] - sum(w)`. Every flipped weight stays nonnegative because `maxSuffix[i]` is the best suffix sum.
5. Backward bitmask filters check small moduli up to `64`. Any residue absent from `suffixMasks[0]` proves the target is unreachable in microseconds.
6. Precomputing `prefMin`, `prefMax`, `sufMin`, and `sufMax` per addend count clamps every active bitset slice to a narrow window. Updating positions from high to low lets one bitset array advance in place without overwriting unread states.
7. After two failed candidate counts, a single-pass reachability bitset checks if any count works. Impossible gaps fail right away instead of testing every remaining count.
8. If a long prefix repeats one nonzero digit with at most `12` trailing digits, a direct count solver replaces the bitset loop. That cuts `9...91111` cases from hundreds of milliseconds to under a millisecond.
9. During reconstruction, saving bitset snapshots every `8` steps limits peak memory. Replaying one short segment recovers every predecessor bit and picks the smallest matching chunk length from right to left.

| Term | Value |
|---|---|
| Max left-side length `L` | `<= 254` digits |
| Max possible sum | `51 * 99999 = 5,099,949` |
| Max adjusted sum | `<= 566,407` |
| Max target after flip | `<= 283,203` |
| Bitset width `W` | `<= 4,426` words (`uint64`) |
| Checkpoint stride `B` | `8` steps |

For `4123=19`, the digit sum is `10`, so the adjusted target is `(19 - 10) / 9 = 1`. The unique partition `4+12+3` uses `3` chunks with weights `0 + 1 + 0 = 1`.

For `111=8`, the digit sum is `3`, and `8 - 3 = 5` is not divisible by `9`. The program rejects it immediately as `IMPOSSIBLE`.

## Code

Role: advance one exact addend-count bitset layer in place using prefix and suffix bounds.

```nim
proc advanceOneStep(solver: var Solver, length: int, target: int, neededWords: int,
                    totalChunks: int, step: int) =
  let remAfter = totalChunks - step
  let remBefore = remAfter + 1
  let minPos = max(step - 1, length - 5 * remBefore)
  let maxPos = min(length - 1, 5 * (step - 1))
  for pos in 0 ..< minPos:
    solver.hiWord[pos] = -1
  for pos in (maxPos + 1) .. length:
    solver.hiWord[pos] = -1
  for pos in countdown(maxPos, minPos):
    if solver.hiWord[pos] >= 0 and solver.digits[pos] != 0 and solver.maxSuffix[pos] >= 0:
      let sLo = max(int(solver.prefMin[pos][step - 1]),
        if solver.sufMax[pos][remBefore] >= 0'i32: target - int(solver.sufMax[pos][remBefore]) else: infValue)
      let sHi = min(int(solver.prefMax[pos][step - 1]),
        if int(solver.sufMin[pos][remBefore]) <= target: target - int(solver.sufMin[pos][remBefore]) else: -1)
      if sLo <= sHi:
        let srcLo = max(solver.loWord[pos], sLo shr 6)
        let srcHi = min(solver.hiWord[pos], sHi shr 6)
        if srcLo <= srcHi:
          let srcPtr = cast[ptr UncheckedArray[uint64]](addr solver.dp[pos][0])
          for chunkLen in 1 .. 5:
            let nextPos = pos + chunkLen
            if nextPos > length or solver.sufMax[nextPos][remAfter] < 0'i32:
              continue
            let shift = solver.weights[pos][chunkLen]
            if shift > target:
              continue
            let nMin = max(int(solver.prefMin[nextPos][step]),
              if solver.sufMax[nextPos][remAfter] >= 0'i32: target - int(solver.sufMax[nextPos][remAfter]) else: infValue)
            let nMax = min(int(solver.prefMax[nextPos][step]),
              if int(solver.sufMin[nextPos][remAfter]) <= target: target - int(solver.sufMin[nextPos][remAfter]) else: -1)
            if nMin > nMax:
              continue
            let wordShift = shift shr 6
            let bitShift = shift and 63
            let loLim = nMin shr 6
            let hiLim = min(neededWords - 1, nMax shr 6)
            let maxSrc = min(srcHi, hiLim - wordShift)
            let minSrc = max(srcLo, loLim - wordShift - (if bitShift == 0: 0 else: 1))
            if minSrc > maxSrc:
              continue
            let nLo = max(loLim, minSrc + wordShift)
            let nHi = min(hiLim, maxSrc + wordShift + (if bitShift == 0: 0 else: 1))
            let dstPtr = cast[ptr UncheckedArray[uint64]](addr solver.dp[nextPos][0])
            if solver.hiWord[nextPos] < 0:
              zeroMem(addr dstPtr[nLo], (nHi - nLo + 1) * 8)
              solver.loWord[nextPos] = nLo
              solver.hiWord[nextPos] = nHi
            else:
              if nLo < solver.loWord[nextPos]:
                zeroMem(addr dstPtr[nLo], (solver.loWord[nextPos] - nLo) * 8)
                solver.loWord[nextPos] = nLo
              if nHi > solver.hiWord[nextPos]:
                zeroMem(addr dstPtr[solver.hiWord[nextPos] + 1], (nHi - solver.hiWord[nextPos]) * 8)
                solver.hiWord[nextPos] = nHi
            if bitShift == 0:
              for wi in minSrc .. maxSrc:
                dstPtr[wi + wordShift] = dstPtr[wi + wordShift] or srcPtr[wi]
            else:
              let rightShift = 64 - bitShift
              let firstVal = srcPtr[minSrc]
              if firstVal != 0'u64:
                let firstDst = minSrc + wordShift
                if firstDst >= loLim:
                  dstPtr[firstDst] = dstPtr[firstDst] or (firstVal shl bitShift)
                if firstDst + 1 <= hiLim:
                  dstPtr[firstDst + 1] = dstPtr[firstDst + 1] or (firstVal shr rightShift)
              if maxSrc > minSrc:
                let midEnd = maxSrc - 1
                for wi in (minSrc + 1) .. midEnd:
                  let val = srcPtr[wi]
                  let dstIdx = wi + wordShift
                  dstPtr[dstIdx] = dstPtr[dstIdx] or (val shl bitShift)
                  dstPtr[dstIdx + 1] = dstPtr[dstIdx + 1] or (val shr rightShift)
                let lastVal = srcPtr[maxSrc]
                if lastVal != 0'u64:
                  let lastDst = maxSrc + wordShift
                  if lastDst >= loLim:
                    dstPtr[lastDst] = dstPtr[lastDst] or (lastVal shl bitShift)
                  if lastDst + 1 <= hiLim:
                    dstPtr[lastDst + 1] = dstPtr[lastDst + 1] or (lastVal shr rightShift)
    solver.hiWord[pos] = -1
```

## Complexity

Let `L` be the left-side length (`L <= 254`). Let `K` be the smallest addend count and `W` the word width (`W <= 4,426`).

- Time per case: `O(L^2)` for count bounds, plus `O(K * L * W)` per tested count. Window clamping keeps most layers far smaller than `L * W`.
- Reconstruction: `O(K * L * W)` with checkpoint stride `8` to replay each segment once.
- Space: `O(L^2 + L * W)` for reusable DP buffers, plus `O((K / B) * activeWords)` for periodic snapshots.
