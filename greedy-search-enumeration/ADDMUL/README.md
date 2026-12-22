# ADDMUL — To Add or to Multiply (SPOJ)

https://www.spoj.com/problems/ADDMUL/

## Problem

You have a processor with two commands: `A` adds `a`, and `M` multiplies by `m`. Find the shortest program that maps every integer in `[p, q]` into `[r, s]`, breaking ties alphabetically (`A` before `M`).

Each test case gives six integers `a m p q r s` on a line, ending at `0 0 0 0 0 0`. Print `Case k:` followed by `empty`, `impossible`, or alternating space-separated runs like `1A 2M`.

The table below lists the input bounds and judge limits.

| Item | Value |
| --- | --- |
| Values `a, m, p, q, r, s` | `1` to `10^9` |
| Interval order | `p <= q` and `r <= s` |
| Stop line | `0 0 0 0 0 0` |
| Time limit | `0.100 s` |
| Source limit | `50000 B` |
| Memory limit | `1536 MB` |

Every valid program acts on positive integers within these bounds.

Sample input:

```text
1 2 2 3 10 20
1 3 2 3 22 33
3 2 2 3 4 5
5 3 2 3 2 3
0 0 0 0 0 0 
```

Sample output:

```text
Case 1: 1A 2M
Case 2: 1M 2A 1M
Case 3: impossible
Case 4: empty
```

## Idea

Think of choosing `A` counts between `k` multiplications as making change with coin sizes `1, m, m^2, ..., m^k`. Fix the number of `M` commands `k`, and the valid total add-value becomes one integer range `[lowTarget, highTarget]`. For each `k` from largest to smallest, pick the target in that range with the fewest coins and the largest value.

Each `M` multiplies every input by `m`, so both operations preserve order and only the endpoints `p` and `q` matter. Since `m >= 2` grows fast, at most `30` values of `k` fit below `10^9`, giving `O(k^2)` work per case. A direct search over `(low, high)` states branches exponentially and blows past the time limit.

That coin-change view reduces a huge shortest-path search to thirty tiny division loops.

## Why It Works

1. Adding a positive `a` and multiplying by a positive `m` both preserve order, so `[p, q]` fits in `[r, s]` iff `f(p) >= r` and `f(q) <= s`.
2. A program with `k` copies of `M` computes `f(x) = m^k * x + a * sum(c_i * m^i)`, where `c_i` is the number of `A` commands followed by `i` copies of `M`.
3. When `m = 1`, multiplying changes nothing, so `k = 0` is always best.
4. For `m >= 2`, every `k` must satisfy `m^k * q <= s` and `m^k * (q - p) <= s - r`, capping `k` at `29`.
5. For one target sum `S`, greedily taking the largest power of `m` minimizes `sum(c_i)`, because replacing `m` copies of `m^i` with one `m^(i+1)` saves `m - 1` commands.
6. Among equal-length canonical digit tuples, a larger `S` produces a larger leading `c_i`, which puts `A` before `M` and wins alphabetically.
7. Scanning digits from `m^k` down to `1`, if the low and high quotients differ (`lowQuot < highQuot`), choosing `ceil(lowTarget / stepPower) * stepPower` sets all lower digits to zero and uniquely wins.
8. Across different values of `k` with the same total length, comparing `(c_k, c_{k-1}, ...)` from the front picks the exact alphabetical winner because the first differing slot puts `A` before `M`.

The table below maps each formula term to its code name.

| Term | Meaning | Code name |
| --- | --- | --- |
| `m^k` | Multiplier after `k` copies of `M` | `powerValue` |
| `min(s / q, (s - r) / (q - p))` | Largest legal multiplier | `maxPower` |
| `max(0, ceil((r - m^k * p) / a))` | Smallest valid coin sum | `lowTarget` |
| `floor((s - m^k * q) / a)` | Largest valid coin sum | `highTarget` |
| `m^(k - slotIndex)` | Coin value at slot `slotIndex` | `stepPower` |

Each term uses `64`-bit integer math with no overflow because `maxPower * q <= s <= 10^9`.

The script trace below checks sample case 2 (`a=1, m=3, p=2, q=3, r=22, s=33`) up to `k=2`:

| `k` | `powerValue` | Scaled `[p, q]` | Add range `[lowTarget, highTarget]` | Best counts | Total length |
| --- | --- | --- | --- | --- | --- |
| `0` | `1` | `[2, 3]` | `[20, 30]` | `(20)` | `20` |
| `1` | `3` | `[6, 9]` | `[16, 24]` | `(6, 0)` | `7` |
| `2` | `9` | `[18, 27]` | `[4, 6]` | `(0, 2, 0)` | `4` |
| `3` | `27` | `[54, 81]` | beyond `33` | stop | stop |

At `k=2`, picking `S=6` yields `1M 2A 1M`. It beats `S=4` (`1M 1A 1M 1A`) alphabetically.

## Code

Input reader scans non-negative integers from one bulk buffer in `O(input bytes)`:

```nim
proc readNextInt(inputData: string, scanPos: var int, hasValue: var bool): int64 =
  let totalLength = inputData.len
  while scanPos < totalLength and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  if scanPos >= totalLength:
    hasValue = false
    return 0
  var parsedValue: int64 = 0
  while scanPos < totalLength and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    parsedValue = parsedValue * 10 + int64(int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  hasValue = true
  return parsedValue
```

It skips whitespace, tabs, blank lines, and carriage returns safely because all values are non-negative.

Base cases handle `empty`, `impossible`, and `mulFactor == 1` in `O(1)` time:

```nim
  if inputLow >= targetLow and inputHigh <= targetHigh:
    outputBuffer.add "empty\n"
    return
  if inputHigh > targetHigh:
    outputBuffer.add "impossible\n"
    return
  if mulFactor == 1:
    let needAdds = (targetLow - inputLow + addStep - 1) div addStep
    let maxAdds = (targetHigh - inputHigh) div addStep
    if needAdds <= maxAdds:
      appendPositiveInt(outputBuffer, needAdds)
      outputBuffer.add "A\n"
    else:
      outputBuffer.add "impossible\n"
    return
```

Checking `inputHigh > targetHigh` first guarantees `targetLow > inputLow` and `targetHigh >= inputHigh` in the `mulFactor == 1` branch.

The core loop walks `mulCount` downward and jumps straight to the best coin count in `O(mulCount)` per step:

```nim
      let topQuot = lowTarget div powerValue
      if bestLength < 0 or int64(mulCount) + topQuot <= bestLength:
        var remLow = lowTarget
        var remHigh = highTarget
        var addTotal: int64 = 0
        var pruned = false
        for slotIndex in 0..mulCount:
          if remLow == 0:
            currentCounts[slotIndex] = 0
          else:
            let stepPower = powers[mulCount - slotIndex]
            let lowQuot = remLow div stepPower
            let highQuot = remHigh div stepPower
            if lowQuot < highQuot:
              var chosenCount = lowQuot
              if (remLow mod stepPower) != 0:
                chosenCount = lowQuot + 1
              currentCounts[slotIndex] = chosenCount
              addTotal = addTotal + chosenCount
              remLow = 0
            else:
              currentCounts[slotIndex] = lowQuot
              addTotal = addTotal + lowQuot
              remLow = remLow mod stepPower
              remHigh = remHigh mod stepPower
            if bestLength >= 0 and int64(mulCount) + addTotal > bestLength:
              pruned = true
              break
```

Setting `remLow = 0` once `lowQuot < highQuot` zeros every remaining slot and skips extra division steps.

Tie-breaking compares candidate count arrays from the front in `O(mulCount)` time:

```nim
        if not pruned:
          let currentLength = int64(mulCount) + addTotal
          var takeCurrent = false
          if bestLength < 0 or currentLength < bestLength:
            takeCurrent = true
          elif currentLength == bestLength:
            let sharedMax = if mulCount < bestMulCount: mulCount else: bestMulCount
            for compareIndex in 0..sharedMax:
              if currentCounts[compareIndex] != bestCounts[compareIndex]:
                takeCurrent = currentCounts[compareIndex] > bestCounts[compareIndex]
                break
          if takeCurrent:
            bestLength = currentLength
            bestMulCount = mulCount
            for copyIndex in 0..mulCount:
              bestCounts[copyIndex] = currentCounts[copyIndex]
```

Two equal-length programs with different `mulCount` always differ within `0..sharedMax`, so the loop always decides cleanly.

The formatter collapses adjacent `M` commands and drops zero-length `A` runs in `O(bestMulCount)` time:

```nim
proc appendProgram(outputBuffer: var string, counts: array[maxMulSteps, int64], mulCount: int) =
  var mulRun = 0
  var hasToken = false
  for slotIndex in 0..mulCount:
    if counts[slotIndex] > 0:
      if mulRun > 0:
        if hasToken:
          outputBuffer.add ' '
        appendPositiveInt(outputBuffer, int64(mulRun))
        outputBuffer.add 'M'
        hasToken = true
        mulRun = 0
      if hasToken:
        outputBuffer.add ' '
      appendPositiveInt(outputBuffer, counts[slotIndex])
      outputBuffer.add 'A'
      hasToken = true
    if slotIndex < mulCount:
      inc mulRun
  if mulRun > 0:
    if hasToken:
      outputBuffer.add ' '
    appendPositiveInt(outputBuffer, int64(mulRun))
    outputBuffer.add 'M'
  outputBuffer.add '\n'
```

Trailing `M` runs flush after the loop, and `appendPositiveInt` prints digits without heap allocations.

The main loop reads chunks once, solves each tuple, and flushes `outputBuffer` in `256 KiB` blocks:

```nim
while true:
  let addStep = readNextInt(inputData, scanPos, hasValue)
  if not hasValue:
    break
  let mulFactor = readNextInt(inputData, scanPos, hasValue)
  if not hasValue:
    break
  let inputLow = readNextInt(inputData, scanPos, hasValue)
  if not hasValue:
    break
  let inputHigh = readNextInt(inputData, scanPos, hasValue)
  if not hasValue:
    break
  let targetLow = readNextInt(inputData, scanPos, hasValue)
  if not hasValue:
    break
  let targetHigh = readNextInt(inputData, scanPos, hasValue)
  if not hasValue:
    break
  if addStep == 0 and mulFactor == 0 and inputLow == 0 and inputHigh == 0 and targetLow == 0 and targetHigh == 0:
    break
  inc caseNumber
  outputBuffer.add "Case "
  appendPositiveInt(outputBuffer, int64(caseNumber))
  outputBuffer.add ": "
  solveCase(addStep, mulFactor, inputLow, inputHigh, targetLow, targetHigh, outputBuffer)
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0

if outputBuffer.len > 0:
  stdout.write outputBuffer
```

The final check flushes any remaining bytes after the terminator or end of input.

## Complexity

Let `K = floor(log_m(s / q))` (at most `29` for `m >= 2`). The table below gives time and space per phase for `T` test cases.

| Phase | Time | Space |
| --- | --- | --- |
| Read and scan input | `O(input bytes)` | `O(input bytes)` |
| Solve each case | `O(K^2)` | `O(K)` |
| Format and flush output | `O(output bytes)` | `O(flushBlockBytes)` |
| Total | `O(T * K^2 + input + output)` | `O(input + flushBlockBytes)` |

Every case runs in at most a few hundred integer steps, while naive breadth-first search over intervals grows exponentially with program length.
