# TWENTYQ — Twenty Questions (SPOJ)

Problem URL: https://www.spoj.com/problems/TWENTYQ/

## Problem

You know every object in a finite set, and each object has `m` yes-or-no features. No two objects share all feature values. Find the smallest worst-case number of feature questions needed to identify any hidden object.

### Input

- Multiple datasets follow one after another.
- Each dataset starts with two integers `m` and `n` for feature count and object count.
- The next `n` lines each hold one binary string of length `m`.
- A line containing `0 0` ends the input.

### Output

Print one integer per dataset giving the minimum worst-case number of questions, followed by a newline.

This table lists the stated constraints and judge limits.

| Item | Value |
| --- | --- |
| Features `m` | `0 < m <= 11` |
| Objects `n` | `0 < n <= 128` |
| Distinct objects | Guaranteed per dataset |
| Time limit | `1000 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 bytes` |

All datasets terminate with a `0 0` sentinel line.

### Sample

Input:

```text
8 1 
11010101 
11 4 
00111001100 
01001101011 
01010000011 
01100110001 
11 16 
01000101111 
01011000000 
01011111001 
01101101001 
01110010111 
01110100111 
10000001010 
10010001000 
10010110100 
10100010100 
10101010110 
10110100010 
11001010011 
11011001001 
11111000111 
11111011101 
11 12 
10000000000 
01000000000 
00100000000 
00010000000 
00001000000 
00000100000 
00000010000 
00000001000 
00000000100 
00000000010 
00000000001 
00000000000
9 32 
001000000 
000100000 
000010000 
000001000 
000000100 
000000010 
000000001
000000000 
011000000 
010100000 
010010000 
010001000 
010000100 
010000010 
010000001 
010000000 
101000000 
100100000 
100010000 
100001000 
100000100 
100000010 
100000001 
100000000 
111000000 
110100000 
110010000 
110001000 
110000100 
110000010 
110000001 
110000000 
0 0
```

Output:

```text
0
2
4
11
9
```

## Idea

Think of playing Guess Who on a board of cards, where each question flips down all cards that disagree. You want the plan that leaves the fewest questions even for the unluckiest hidden card.

The program uses top-down dynamic programming (caching subproblem answers) over ternary feature states (`0` unasked, `1` answered zero, `2` answered one). Each candidate object set fits inside two `64`-bit integers (`objLo`, `objHi`).

Before recursing, the program drops constant features and duplicate or complementary feature columns. Inside each state, it checks the most balanced splits first and stops when it hits `ceil(log2(count))`.

A naive search without memoization re-explores identical question sequences and explodes exponentially. Caching at most `3^11 = 177147` states solves every dataset cleanly and fast.

## Why It Works

1. Any constant feature puts all remaining objects in one child, so asking it wastes a question.
2. Two features with identical or complementary bitmasks split every subset into the same two groups.
3. Because objects are distinct, one remaining object needs `0` questions and two remaining objects need `1` question.
4. A binary decision tree of height `h` separates at most `2^h` objects, so every subset of size `c` needs at least `ceil(log2(c))` questions.
5. Testing the most balanced split first finds tight upper bounds early and prunes worse splits when `ceil(log2(maxChild)) + 1 >= bestDepth`.
6. Evaluating the larger child first lets the search skip the smaller child whenever `firstDepth + 1 >= bestDepth`.
7. A stamp counter (`currentStamp`) resets the memo table in `O(1)` time between datasets.
8. Every pruning rule preserves exact optimality because `memo[state]` stores the true minimum before returning.

This table defines each main variable and helper used in the algorithm.

| Term | Meaning |
| --- | --- |
| `pow3` | Powers of `3` for base-`3` state indexing up to `3^11` |
| `ceilLog2Table` | Precomputed `ceil(log2(count))` lower bound for `0..128` |
| `featLo`, `featHi` | `128`-bit object mask where each kept feature equals `1` |
| `memo`, `seenStamp` | Flat DP cache and generation stamp avoiding full clears |
| `activeMask` | Bitmask of non-constant, non-duplicate features on a subset |

Each term maps directly to one fixed-size array or local variable with no per-dataset heap allocation.

### Worked Example

Consider the second sample dataset (`m = 11`, `n = 4`):

- Object `0`: `00111001100`
- Object `1`: `01001101011`
- Object `2`: `01010000011`
- Object `3`: `01100110001`

This table shows how feature reduction compresses all `11` columns before search begins (object `0` is the rightmost bit).

| Raw Feature | Bitmask | Action |
| --- | --- | --- |
| `0` | `0000` | Drop constant |
| `1` | `1110` | Keep |
| `2` | `1001` | Keep |
| `3` | `0101` | Keep |
| `4` | `0011` | Keep |
| `5` | `1010` | Drop complement of `3` |
| `6` | `1000` | Keep |
| `7` | `0011` | Drop duplicate of `4` |
| `8` | `0001` | Drop complement of `1` |
| `9` | `0110` | Drop complement of `2` |
| `10` | `1110` | Drop duplicate of `1` |

Only `5` distinct splitting features remain from the original `11` columns.

At the root, `objCount = 4` gives `lowerBound = ceil(log2(4)) = 2`. Feature `2` (`1001`) splits the four objects into `{0, 3}` and `{1, 2}`, each of size `2`.

Each size-`2` child returns `1` immediately, so the candidate cost is `1 + max(1, 1) = 2`. That matches `lowerBound`, so the search stops and prints `2`.

## Code

Compiler pragmas and fixed constants size every static table for `m <= 11` and `n <= 128`.

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 18
  outputBufferBytes = 1 shl 18
  maxFeatures = 11
  maxObjects = 128
  maxStates = 177147
  digitZeroCode = 48
  digitNineCode = 57
  charZero = '0'
  charOne = '1'
  charNewline = '\n'
```

- `maxStates` equals `3^11 = 177147`, the exact ternary state count.
- `readChunkBytes` and `outputBufferBytes` batch I/O in `256 KiB` blocks.
- Pragmas turn off bounds checks and pass `-O3` to the C compiler.

Global arrays hold the tables and memo cache across all datasets without reallocation.

```nim
var
  pow3: array[maxFeatures + 1, int]
  ceilLog2Table: array[maxObjects + 1, int]
  memo: array[maxStates, uint8]
  seenStamp: array[maxStates, int32]
  currentStamp: int32 = 0
  featLo: array[maxFeatures, uint64]
  featHi: array[maxFeatures, uint64]
  outputBuffer: string
  outputPos: int = 0
```

- `memo` uses one byte per state because answers never exceed `11`.
- `seenStamp` distinguishes datasets without zeroing `177147` entries each time.
- Total static storage stays below `1 MB`.

Table setup and `64`-bit population count avoid library imports and run in constant time.

```nim
proc initTables() =
  pow3[0] = 1
  for index in 1 .. maxFeatures:
    pow3[index] = pow3[index - 1] * 3
  ceilLog2Table[0] = 0
  ceilLog2Table[1] = 0
  var powerValue = 1
  var logValue = 0
  for count in 2 .. maxObjects:
    if powerValue < count:
      powerValue = powerValue shl 1
      inc logValue
    ceilLog2Table[count] = logValue
  outputBuffer = newString(outputBufferBytes)
  outputPos = 0

proc popcount64(value: uint64): int =
  var bits = value
  bits = bits - ((bits shr 1) and 0x5555555555555555'u64)
  bits = (bits and 0x3333333333333333'u64) + ((bits shr 2) and 0x3333333333333333'u64)
  bits = (bits + (bits shr 4)) and 0x0F0F0F0F0F0F0F0F'u64
  result = int((bits * 0x0101010101010101'u64) shr 56)
```

- `initTables` fills `pow3`, `ceilLog2Table`, and `outputBuffer` once at startup.
- `popcount64` counts set bits in `12` arithmetic operations using parallel bit masks.
- Pure `uint64` math guarantees identical behavior across compiler versions.

Bulk reading, byte scanning, and buffered writing handle arbitrary whitespace and large multi-dataset inputs.

```nim
proc readAllInput(): string =
  var inputData = newString(0)
  var chunkBuffer = newString(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunkBuffer[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLen = inputData.len
    inputData.setLen(previousLen + bytesRead)
    copyMem(addr inputData[previousLen], addr chunkBuffer[0], bytesRead)
  result = inputData

proc nextInt(inputData: string, scanPos: var int): int =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let code = ord(inputData[scanPos])
    if code >= digitZeroCode and code <= digitNineCode:
      break
    inc scanPos
  if scanPos >= totalLen:
    return -1
  var value = 0
  while scanPos < totalLen:
    let code = ord(inputData[scanPos])
    if code < digitZeroCode or code > digitNineCode:
      break
    value = value * 10 + (code - digitZeroCode)
    inc scanPos
  result = value

proc nextBitChar(inputData: string, scanPos: var int): char =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let ch = inputData[scanPos]
    inc scanPos
    if ch == charZero or ch == charOne:
      return ch
  result = charZero
```

- `nextInt` skips spaces, tabs, blank lines, and carriage returns, and returns `-1` at EOF.
- `nextBitChar` reads the next `'0'` or `'1'` byte without allocating substrings.
- Every input byte is scanned once in `O(bytes)` time.

Output buffering writes one decimal answer and newline per dataset and flushes in blocks.

```nim
proc flushOutput() =
  if outputPos > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputPos)
    outputPos = 0

proc writeIntLine(value: int) =
  if outputPos + 16 > outputBufferBytes:
    flushOutput()
  if value < 10:
    outputBuffer[outputPos] = chr(digitZeroCode + value)
    inc outputPos
  else:
    var digitBuf: array[12, char]
    var digitCount = 0
    var remaining = value
    while remaining > 0:
      digitBuf[digitCount] = chr(digitZeroCode + (remaining - (remaining div 10) * 10))
      remaining = remaining div 10
      inc digitCount
    for idx in countdown(digitCount - 1, 0):
      outputBuffer[outputPos] = digitBuf[idx]
      inc outputPos
  outputBuffer[outputPos] = charNewline
  inc outputPos
```

- Answers in `0..9` take the single-character fast path.
- Larger answers (`10` or `11`) format into a stack buffer with no heap allocation.
- `flushOutput` writes remaining bytes once at program exit.

`solveState` filters active splits on the current subset, sorts them by balance, and recurses with exact pruning.

```nim
proc solveState(state: int, availMask: int, objLo, objHi: uint64,
                objCount: int, featureCount: int): int =
  if objCount <= 1:
    return 0
  if objCount == 2:
    return 1
  if seenStamp[state] == currentStamp:
    return int(memo[state])

  let lowerBound = ceilLog2Table[objCount]
  var candFeat: array[maxFeatures, int]
  var candMaxCnt: array[maxFeatures, int]
  var candZeroLo: array[maxFeatures, uint64]
  var candZeroHi: array[maxFeatures, uint64]
  var candZeroCnt: array[maxFeatures, int]
  var candOneLo: array[maxFeatures, uint64]
  var candOneHi: array[maxFeatures, uint64]
  var candOneCnt: array[maxFeatures, int]
  var candCount = 0
  var activeMask = 0

  var scanMask = availMask
  while scanMask != 0:
    let lowestBit = scanMask and (-scanMask)
    scanMask = scanMask xor lowestBit
    var featIdx = 0
    var tempBit = lowestBit
    while tempBit > 1:
      tempBit = tempBit shr 1
      inc featIdx
    let oneLo = objLo and featLo[featIdx]
    let oneHi = objHi and featHi[featIdx]
    if (oneLo == 0'u64 and oneHi == 0'u64) or (oneLo == objLo and oneHi == objHi):
      continue
    let zeroLo = objLo xor oneLo
    let zeroHi = objHi xor oneHi
    var duplicateFound = false
    for prevIdx in 0 ..< candCount:
      if (oneLo == candOneLo[prevIdx] and oneHi == candOneHi[prevIdx]) or
         (oneLo == candZeroLo[prevIdx] and oneHi == candZeroHi[prevIdx]):
        duplicateFound = true
        break
    if duplicateFound:
      continue
    let oneCnt = popcount64(oneLo) + popcount64(oneHi)
    let zeroCnt = objCount - oneCnt
    let maxCnt = if oneCnt >= zeroCnt: oneCnt else: zeroCnt
    var insertPos = candCount
    while insertPos > 0 and candMaxCnt[insertPos - 1] > maxCnt:
      candFeat[insertPos] = candFeat[insertPos - 1]
      candMaxCnt[insertPos] = candMaxCnt[insertPos - 1]
      candZeroLo[insertPos] = candZeroLo[insertPos - 1]
      candZeroHi[insertPos] = candZeroHi[insertPos - 1]
      candZeroCnt[insertPos] = candZeroCnt[insertPos - 1]
      candOneLo[insertPos] = candOneLo[insertPos - 1]
      candOneHi[insertPos] = candOneHi[insertPos - 1]
      candOneCnt[insertPos] = candOneCnt[insertPos - 1]
      dec insertPos
    candFeat[insertPos] = featIdx
    candMaxCnt[insertPos] = maxCnt
    candZeroLo[insertPos] = zeroLo
    candZeroHi[insertPos] = zeroHi
    candZeroCnt[insertPos] = zeroCnt
    candOneLo[insertPos] = oneLo
    candOneHi[insertPos] = oneHi
    candOneCnt[insertPos] = oneCnt
    activeMask = activeMask or lowestBit
    inc candCount

  var bestDepth = featureCount + 1
  for idx in 0 ..< candCount:
    if ceilLog2Table[candMaxCnt[idx]] + 1 >= bestDepth:
      break
    let featIdx = candFeat[idx]
    let nextMask = activeMask xor (1 shl featIdx)
    let zeroState = state + pow3[featIdx]
    let oneState = zeroState + pow3[featIdx]
    var worstChild: int
    if candZeroCnt[idx] >= candOneCnt[idx]:
      let firstDepth = solveState(zeroState, nextMask, candZeroLo[idx], candZeroHi[idx],
                                  candZeroCnt[idx], featureCount)
      if firstDepth + 1 >= bestDepth:
        continue
      let secondDepth = solveState(oneState, nextMask, candOneLo[idx], candOneHi[idx],
                                   candOneCnt[idx], featureCount)
      worstChild = if firstDepth >= secondDepth: firstDepth else: secondDepth
    else:
      let firstDepth = solveState(oneState, nextMask, candOneLo[idx], candOneHi[idx],
                                  candOneCnt[idx], featureCount)
      if firstDepth + 1 >= bestDepth:
        continue
      let secondDepth = solveState(zeroState, nextMask, candZeroLo[idx], candZeroHi[idx],
                                   candZeroCnt[idx], featureCount)
      worstChild = if firstDepth >= secondDepth: firstDepth else: secondDepth
    let candidateDepth = 1 + worstChild
    if candidateDepth < bestDepth:
      bestDepth = candidateDepth
      if bestDepth == lowerBound:
        break

  seenStamp[state] = currentStamp
  memo[state] = uint8(bestDepth)
  result = bestDepth
```

- Sorting candidates by `candMaxCnt` lets `ceilLog2Table[candMaxCnt[idx]] + 1 >= bestDepth` break out of the loop early.
- Removing constant and duplicate splits from `activeMask` shrinks every child call.
- Testing the larger child first skips the smaller child when the larger already ties or beats `bestDepth`.

`solveDataset` builds the `128`-bit feature columns, strips redundant columns, advances the stamp, and invokes `solveState`.

```nim
proc solveDataset(rawFeatureCount, objectCount: int,
                  inputData: string, scanPos: var int): int =
  var rawLo: array[maxFeatures, uint64]
  var rawHi: array[maxFeatures, uint64]
  for featIdx in 0 ..< rawFeatureCount:
    rawLo[featIdx] = 0'u64
    rawHi[featIdx] = 0'u64

  for objIdx in 0 ..< objectCount:
    var objBit = 0'u64
    let isHigh = objIdx >= 64
    if isHigh:
      objBit = 1'u64 shl (objIdx - 64)
    else:
      objBit = 1'u64 shl objIdx
    for featIdx in 0 ..< rawFeatureCount:
      let bitChar = nextBitChar(inputData, scanPos)
      if bitChar == charOne:
        if isHigh:
          rawHi[featIdx] = rawHi[featIdx] or objBit
        else:
          rawLo[featIdx] = rawLo[featIdx] or objBit

  if objectCount <= 1:
    return 0
  if objectCount == 2:
    return 1

  var allLo = 0'u64
  var allHi = 0'u64
  if objectCount >= 64:
    allLo = 0xFFFFFFFFFFFFFFFF'u64
    let highCount = objectCount - 64
    if highCount == 64:
      allHi = 0xFFFFFFFFFFFFFFFF'u64
    elif highCount > 0:
      allHi = (1'u64 shl highCount) - 1'u64
  else:
    allLo = (1'u64 shl objectCount) - 1'u64

  var keptCount = 0
  for featIdx in 0 ..< rawFeatureCount:
    let loMask = rawLo[featIdx]
    let hiMask = rawHi[featIdx]
    if (loMask == 0'u64 and hiMask == 0'u64) or (loMask == allLo and hiMask == allHi):
      continue
    let compLo = allLo xor loMask
    let compHi = allHi xor hiMask
    var duplicateFound = false
    for prevIdx in 0 ..< keptCount:
      if (loMask == featLo[prevIdx] and hiMask == featHi[prevIdx]) or
         (compLo == featLo[prevIdx] and compHi == featHi[prevIdx]):
        duplicateFound = true
        break
    if duplicateFound:
      continue
    featLo[keptCount] = loMask
    featHi[keptCount] = hiMask
    inc keptCount

  inc currentStamp
  if currentStamp == 0:
    for idx in 0 ..< maxStates:
      seenStamp[idx] = 0
    currentStamp = 1

  let fullMask = (1 shl keptCount) - 1
  result = solveState(0, fullMask, allLo, allHi, objectCount, keptCount)
```

- `allLo` and `allHi` guard against shifting by `64` when `objectCount` is `64` or `128`.
- Column reduction skips constant, identical, and complementary features before DP starts.
- Wraparound handling resets `seenStamp` only if `currentStamp` overflows `int32`.

`solveAll` reads all input once, loops until the `0 0` sentinel, and flushes output once.

```nim
proc solveAll() =
  initTables()
  let inputData = readAllInput()
  var scanPos = 0
  while true:
    let featureCount = nextInt(inputData, scanPos)
    if featureCount < 0:
      break
    let objectCount = nextInt(inputData, scanPos)
    if objectCount < 0:
      break
    if featureCount == 0 and objectCount == 0:
      break
    let answer = solveDataset(featureCount, objectCount, inputData, scanPos)
    writeIntLine(answer)
  flushOutput()

solveAll()
```

- Early exit on `-1` prevents an infinite loop if input ends without `0 0`.
- `flushOutput` runs once after all datasets finish.

## Complexity

Let `m` be the feature count (`m <= 11`) and `n` be the object count (`n <= 128`).

This table summarizes time and space per phase for one dataset.

| Phase | Time | Space |
| --- | --- | --- |
| Read and parse `n` strings | `O(n * m)` | `O(m)` words |
| Feature deduplication | `O(m^2)` | `O(m)` words |
| Memoized ternary DP | `O(m * 3^m)` worst case | `O(3^m)` |
| Buffered output | `O(1)` per dataset | `256 KiB` shared buffer |

Every dataset shares the same fixed buffers and memo array.

- Worst-case time per dataset: `O(m * 3^m)`, at most `11 * 3^10 = 649539` transitions with `m <= 11`.
- Total space: `O(3^m)`, under `1 MB` for `memo` and `seenStamp` plus the I/O buffers.
- Contrast: a naive search without memoization tries every feature ordering and takes `O(m! * 2^m)` time.

Pre-filtering redundant columns and pruning against `ceil(log2(count))` keep nearly every real dataset far below the `3^m` bound.
