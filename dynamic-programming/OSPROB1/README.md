# OSPROB1 — Operating System Problems (Task Scheduling) (SPOJ)

<https://www.spoj.com/problems/OSPROB1/>

## Problem

Given `T <= 500` test cases, each case gives `n` non-negative task weights below `1000`, with `0 <= n <= 100`. In each turn, Lingates takes a contiguous prefix of the remaining tasks, and you take an adjacent contiguous block right after it. On every turn, Lingates must do strictly more total work than you, though your block may be empty.

Divide the list into turns from left to right to maximize your total work. For each test case, print two integers: Lingates's total work and your total work.

## Idea

Define `bestYours[startPos]` as the maximum work you can collect from the suffix starting at index `startPos`. Store prefix sums in `prefixSums`, so any turn covering `[startPos, endPos)` splits at `splitPos` with `startPos < splitPos <= endPos`. Lingates takes `[startPos, splitPos)` and you take `[splitPos, endPos)`.

The strict turn condition requires `prefixSums[splitPos] - prefixSums[startPos] > prefixSums[endPos] - prefixSums[splitPos]`. Rearranging gives `2 * prefixSums[splitPos] > prefixSums[startPos] + prefixSums[endPos]`. For fixed `startPos` and `endPos`, the gain is `prefixSums[endPos] - prefixSums[splitPos] + bestYours[endPos]`.

Because all weights are non-negative, `prefixSums` never decreases. As `endPos` moves right, the threshold `prefixSums[startPos] + prefixSums[endPos]` never decreases, so the earliest valid `splitPos` moves monotonically right. One two-pointer pass computes `bestYours[startPos]` in linear time.

The table summarizes the quantities for one transition starting at `startPos`.

| Role | Interval | Work sum |
| --- | --- | --- |
| Lingates turn | `[startPos, splitPos)` | `prefixSums[splitPos] - prefixSums[startPos]` |
| Your turn | `[splitPos, endPos)` | `prefixSums[endPos] - prefixSums[splitPos]` |
| Remaining suffix | `[endPos, taskCount)` | `bestYours[endPos]` (your optimal total) |

After processing `startPos` down to `0`, print `totalWork - bestYours[0]` and `bestYours[0]`.

## Why It Works

For fixed `startPos` and `endPos`, only the `-prefixSums[splitPos]` term in the turn gain depends on `splitPos`. Picking the smallest `splitPos > startPos` with `2 * prefixSums[splitPos] > prefixSums[startPos] + prefixSums[endPos]` minimizes `prefixSums[splitPos]`. That choice maximizes both the gain and the chance that `splitPos <= endPos`.

Zero-weight tasks never break optimality. If a suffix consists entirely of zeros, `bestYours[startPos]` stays `0` because no positive gain exists. Any leading zeros before a positive task join that task's Lingates block without changing either player's sum.

The transition checks every reachable end position `endPos` and keeps the best combined total. By backward induction from `taskCount` down to `0`, `bestYours[0]` equals the exact optimum.

## Code

The DP loop fills `prefixSums`, sweeps `startPos` backward, advances `splitPos` monotonically, and writes buffered answers.

```nim
  for caseIndex in 0 ..< caseCount:
    let taskCount = readInt(inputData, cursor)
    prefixSums[0] = 0
    for i in 1 .. taskCount:
      prefixSums[i] = prefixSums[i - 1] + readInt(inputData, cursor)
    let totalWork = prefixSums[taskCount]
    bestYours[taskCount] = 0
    var startPos = taskCount - 1
    while startPos >= 0:
      let startSum = prefixSums[startPos]
      var bestValue = 0
      var splitPos = startPos + 1
      for endPos in (startPos + 1) .. taskCount:
        let threshold = startSum + prefixSums[endPos]
        while splitPos <= taskCount and prefixSums[splitPos] * 2 <= threshold:
          inc splitPos
        if splitPos > taskCount:
          break
        if splitPos <= endPos:
          let candidate = (prefixSums[endPos] - prefixSums[splitPos]) + bestYours[endPos]
          if candidate > bestValue:
            bestValue = candidate
      bestYours[startPos] = bestValue
      dec startPos
    let yourWork = bestYours[0]
    let lingatesWork = totalWork - yourWork
    appendInt(outputBuffer, lingatesWork)
    outputBuffer.add(' ')
    appendInt(outputBuffer, yourWork)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushLimit:
      flushOutput(outputBuffer)
  flushOutput(outputBuffer)
```

## Complexity

Each test case iterates `startPos` from `taskCount - 1` down to `0`. Inside that loop, `endPos` and `splitPos` each move forward at most `taskCount` times. Total time per test case is `O(n^2)`.

Across `T` test cases, total time is `O(T * n^2)`, which is at most `500 * 100^2` operations. Fixed arrays `prefixSums` and `bestYours` use `O(n)` extra space besides the input and output buffers.
