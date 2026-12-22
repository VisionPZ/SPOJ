# INTCOMB — Combination Of Integers (SPOJ)

https://www.spoj.com/problems/INTCOMB/

## Problem

Given a list of positive integers, count how many positive integers cannot be formed as a non-negative integer sum of those values. If infinitely many positive integers stay unreachable, print `Infinite`.

- Input starts with an integer count of test cases (about 30).
- Each test case sits on one line: an integer `n`, followed by `n` space-separated positive integers.
- Output prints one line per test case: either the count of unreachable positive integers or `Infinite`.

This table lists the stated constraints and judge limits.

| Parameter | Limit |
| :--- | :--- |
| Test cases | About 30 |
| List length `n` | `1 <= n <= 30` |
| Input values `a_i` | `1 <= a_i <= 100000` |
| Time limit | 1000 ms |
| Source cap | 50000 bytes |
| Memory limit | 1536 MB |

The answer for coprime values near 100000 reaches `4999850001`, which exceeds a 32-bit integer.

Sample input:

```text
3
2 2 4
2 4 5
3 11 12 13
```

Sample output:

```text
Infinite
6
30
```

## Idea

Think of paying amounts with coins where adding the smallest coin keeps the remainder unchanged. Once you can form one amount for a remainder modulo the smallest coin (`baseMod`), every larger amount with that same remainder is also reachable. So the program finds the smallest reachable quotient (`quotTable[r]`) for each remainder instead of checking every positive integer one by one.

The algorithm is residue-cycle dynamic programming (relaxing each coin around its remainder cycles modulo `baseMod`). Each added coin takes linear work over `baseMod` remainders, avoiding a priority queue. A naive simulation over all amounts fails because unreachable gaps stretch past `10^10`.

Store quotients instead of raw distances so every table entry fits in `int32` and the final answer is their direct sum.

## Why It Works

1. If `baseMod` equals `1`, every positive integer is a multiple of `1`, so the count is `0`.
2. If the greatest common divisor (`totalGcd`) of all inputs exceeds `1`, every sum stays a multiple of `totalGcd`, so the answer is `Infinite`.
3. Otherwise `totalGcd` equals `1`, so every remainder modulo `baseMod` has a finite smallest reachable sum `d[r] = quotTable[r] * baseMod + r`.
4. For any remainder `r`, the unreachable positive integers congruent to `r` modulo `baseMod` are `r, r + baseMod, ..., d[r] - baseMod`.
5. There are `quotTable[r]` such unreachable positive integers, including `0` for `r = 0` because `0` is not positive.
6. Adding a coin `currValue = quotWeight * baseMod + remWeight` breaks the remainders into `gcd(baseMod, remWeight)` disjoint cycles.
7. Because `currValue > baseMod`, no vertex with the minimum `quotTable` value in a cycle can drop further.
8. Starting at a minimum vertex in each cycle and sweeping forward once settles every vertex in that cycle.
9. Cycle `0` always starts at remainder `0` because `quotTable[0] = 0` is strictly below every other entry.

This table lists every term in the quotient update and sum formulas.

| Term | Meaning |
| :--- | :--- |
| `baseMod` | Smallest input integer in the test case |
| `quotWeight` | Integer quotient `currValue div baseMod` |
| `remWeight` | Remainder `currValue mod baseMod` |
| `shiftedPos` | Unwrapped next remainder `currPos + remWeight` |
| `carry` | `1` when `shiftedPos >= baseMod`, else `0` |
| `candQuot` | Candidate quotient `quotTable[currPos] + quotWeight + carry` |
| `missingCount` | Final 64-bit sum of `quotTable[r]` for `1 <= r < baseMod` |

Each update keeps `quotTable[r]` inside `0..99999`, far below the sentinel `infQuotient = 1000000`.

Worked example for sample case 3 (`11, 12, 13`, so `baseMod = 11`):

- Coin `12` has `quotWeight = 1` and `remWeight = 1`.
- Sweeping from remainder `0` sets `quotTable = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]`.
- Coin `13` has `quotWeight = 1` and `remWeight = 2`.
- Sweeping from remainder `0` lowers `quotTable` to `[0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5]`.

This table shows the final unreachable integers for each remainder in sample case 3.

| Remainder `r` | `quotTable[r]` | Smallest sum `d[r]` | Missing positive integers |
| ---: | ---: | ---: | :--- |
| 0 | 0 | 0 | none |
| 1 | 1 | 12 | 1 |
| 2 | 1 | 13 | 2 |
| 3 | 2 | 25 | 3, 14 |
| 4 | 2 | 26 | 4, 15 |
| 5 | 3 | 38 | 5, 16, 27 |
| 6 | 3 | 39 | 6, 17, 28 |
| 7 | 4 | 51 | 7, 18, 29, 40 |
| 8 | 4 | 52 | 8, 19, 30, 41 |
| 9 | 5 | 64 | 9, 20, 31, 42, 53 |
| 10 | 5 | 65 | 10, 21, 32, 43, 54 |

Summing the `quotTable[r]` column gives `30`, matching sample output 3.

Overflow note: `quotTable` stores `int32` quotients capped below `100000`, while `missingCount` uses `int64` to hold answers up to `4999850001`.

## Code

Role: bulk input reader and hand integer scanner.

```nim
proc readAllInput(): string =
  result = newStringOfCap(1 shl 14)
  var inputLine = newStringOfCap(256)
  while readLine(stdin, inputLine):
    result.add inputLine
    result.add '\n'

proc readNextInt(inputData: string, scanPos: var int): int =
  let dataLen = inputData.len
  while scanPos < dataLen:
    let byteCode = int(inputData[scanPos])
    if byteCode >= firstDigitCode and byteCode <= lastDigitCode:
      break
    inc scanPos
  if scanPos >= dataLen:
    return -1
  var parsedValue = 0
  while scanPos < dataLen:
    let byteCode = int(inputData[scanPos])
    if byteCode < firstDigitCode or byteCode > lastDigitCode:
      break
    parsedValue = parsedValue * 10 + (byteCode - firstDigitCode)
    inc scanPos
  parsedValue
```

`readAllInput` buffers all input once, skipping string splits and blank lines. `readNextInt` walks `scanPos` across positive digit bytes and returns `-1` at EOF. Total parsing cost is linear in the input byte length.

Role: one forward relaxation sweep around a single remainder cycle.

```nim
proc relaxCycle(
  quotTable: var seq[int32],
  baseMod: int,
  remWeight: int,
  quotWeight: int32,
  startPos: int,
  cycleLength: int
) =
  var currPos = startPos
  for step in 1 ..< cycleLength:
    let shiftedPos = currPos + remWeight
    if shiftedPos >= baseMod:
      let nextPos = shiftedPos - baseMod
      let candQuot = quotTable[currPos] + quotWeight + 1'i32
      if candQuot < quotTable[nextPos]:
        quotTable[nextPos] = candQuot
      currPos = nextPos
    else:
      let candQuot = quotTable[currPos] + quotWeight
      if candQuot < quotTable[shiftedPos]:
        quotTable[shiftedPos] = candQuot
      currPos = shiftedPos
```

The loop runs `cycleLength - 1` steps starting at a minimum vertex `startPos`. Comparing `shiftedPos >= baseMod` wraps the index and adds the carry of `1` without modulo division. Every step runs in constant time and updates `quotTable` in place.

Role: per-case solver handling fast exits, redundant-coin skipping, and cycle DP.

```nim
proc solveCase(
  values: var array[maxInputItems, int],
  itemCount: int,
  quotTable: var seq[int32]
): int64 =
  sortValues(values, itemCount)
  let baseMod = values[0]
  if baseMod == 1:
    return 0'i64
  var totalGcd = baseMod
  for i in 1 ..< itemCount:
    totalGcd = gcdInt(totalGcd, values[i])
  if totalGcd > 1:
    return -1'i64
  quotTable[0] = 0'i32
  for i in 1 ..< baseMod:
    quotTable[i] = infQuotient
  var prevValue = baseMod
  for i in 1 ..< itemCount:
    let currValue = values[i]
    if currValue == prevValue:
      continue
    prevValue = currValue
    let remWeight = currValue mod baseMod
    if remWeight == 0:
      continue
    let quotWeight = int32(currValue div baseMod)
    if quotTable[remWeight] <= quotWeight:
      continue
    let cycleCount = gcdInt(baseMod, remWeight)
    let cycleLength = baseMod div cycleCount
    relaxCycle(quotTable, baseMod, remWeight, quotWeight, 0, cycleLength)
    for startRem in 1 ..< cycleCount:
      var bestPos = startRem
      var bestQuot = quotTable[startRem]
      var probePos = startRem + remWeight
      if probePos >= baseMod:
        probePos -= baseMod
      for step in 1 ..< cycleLength:
        let probeQuot = quotTable[probePos]
        if probeQuot < bestQuot:
          bestQuot = probeQuot
          bestPos = probePos
        probePos += remWeight
        if probePos >= baseMod:
          probePos -= baseMod
      if bestQuot < infQuotient:
        relaxCycle(quotTable, baseMod, remWeight, quotWeight, bestPos, cycleLength)
  var missingCount = 0'i64
  for i in 1 ..< baseMod:
    missingCount += int64(quotTable[i])
  missingCount
```

`solveCase` sorts at most 30 values, handles `baseMod == 1`, and rejects `totalGcd > 1`. It skips duplicates, multiples of `baseMod`, and coins already dominated by `quotTable[remWeight] <= quotWeight`. Cycle `0` skips the minimum search; unreachable cycles stay skipped when `bestQuot == infQuotient`.

Role: driver reusing one `quotTable` buffer and writing output in `256 KiB` chunks.

```nim
proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let testCount = readNextInt(inputData, scanPos)
  if testCount <= 0:
    return
  var quotTable = newSeq[int32](maxPossibleValue + 1)
  var values: array[maxInputItems, int]
  var outputBuffer = newStringOfCap(flushBlockBytes)
  for caseIndex in 0 ..< testCount:
    let itemCount = readNextInt(inputData, scanPos)
    if itemCount <= 0:
      break
    for i in 0 ..< itemCount:
      values[i] = readNextInt(inputData, scanPos)
    let answer = solveCase(values, itemCount, quotTable)
    if answer < 0'i64:
      outputBuffer.add "Infinite\n"
    else:
      outputBuffer.add $answer
      outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer
```

`main` allocates `quotTable` once across all test cases instead of resizing per case. It appends each result to `outputBuffer` and flushes in blocks of `1 shl 18` bytes. Reusing `outputBuffer` via `setLen 0` avoids repeated allocations.

## Complexity

Let `T` be the test case count, `n` the list length, and `m = baseMod` the smallest input value in a case.

This table summarizes time and space cost per phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input read and scan | `O(input bytes)` | `O(input bytes)` |
| Sort and gcd check | `O(n^2 + n log M)` | `O(n)` |
| Cycle relaxation | `O(n * m)` | `O(m)` |
| Final quotient sum | `O(m)` | `O(1)` |
| Buffered output | `O(output bytes)` | `O(flushBlockBytes)` |
| Total per test case | `O(n * m)` | `O(m)` |

With `T <= 30`, `n <= 30`, and `m <= 100000`, the worst-case table holds 100001 `int32` entries (`~400 KB`).

A naive coin-change array up to the largest unreachable integer needs `O(m * M)` time and memory, reaching `10^10` steps. Naive residue-graph Dijkstra adds an `O(log m)` heap factor on every relaxation. Linear cycle sweeps eliminate the heap and keep all work inside one compact `int32` array.
