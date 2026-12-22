# GUESSNM2 — Guess the Numbers (SPOJ)

https://www.spoj.com/problems/GUESSNM2/

## Problem

Given a fully parenthesized arithmetic expression with `n` distinct lowercase unknowns, `n` integers, and a target `m`, decide if some assignment matches `m`.
Every input integer must be assigned to one unknown.
Operators are `+`, `-`, and `*`.

Each test case has two lines.
The first line lists `n`, the `n` values `v1 ... vn`, and the target `m`.
The second line holds the expression with no spaces.

Input ends with a line containing `0 0`.
Print `YES` if a valid assignment exists, or `NO` otherwise.

This table lists the constraints and judge limits.

| Item | Value |
| --- | --- |
| Unknown count `n` | `1 <= n <= 5` |
| Assigned values `vi` | `0 <= vi <= 50` |
| Target value `m` | `0 <= m <= 1000` |
| Time limit | `1000 ms` |
| Source limit | `50000 bytes` |
| Memory limit | `1536 MB` |

Because all inputs are non-negative integers, the scanner skips separators and reads digits with no sign branch.

Sample input:

```
3 2 3 4 14
((a+b)*c)
2 4 3 11
(a-b)
1 2 2
a
0 0
```

Sample output:

```
YES
NO
YES
```

## Idea

Each unknown appears once in the expression.
We assign leaf slots `0` through `n - 1` in left-to-right order and ignore the actual letters.

The parser compiles the expression into at most four flat binary instructions.
We sort the input values and iterate through their unique lexicographical permutations.
For each permutation, we run the flat instructions and compare the root slot against `m`.

## Why It Works

1. Every unknown occurs once, so any bijection from letters to values matches a bijection from leaf slots to values.
2. Each expression has `n` leaves and `n - 1` binary operators.
   Post-order compilation writes each operator result into slot `n + i` after both operands are ready.
3. All values are in `[0, 50]` and `n <= 5`.
   The largest intermediate magnitude is `50^5 = 312,500,000`, which fits in signed `int64` with wide headroom.
4. Negative intermediate values are kept as signed `int64`.
   An expression like `((a-b)*(c-d))` can multiply two negative differences to hit a non-negative target `m`.
5. Sorting `slots[0 .. n-1]` and calling `nextPermutation` visits each distinct assignment of the multiset once.
   Duplicate input values shrink the search automatically.
6. If a `+` or `*` operator joins two leaves `l` and `r`, swapping their values leaves the result unchanged.
   Skipping permutations where `slots[l] > slots[r]` preserves at least one valid representative from each pair.
7. Bulk reading into `inputData`, direct digit scanning, and buffered output with `1 shl 18` bytes keep I/O overhead low.

This table lists the roles of the main arrays.

| Symbol | Role |
| --- | --- |
| `slots` | Holds permuted leaf values in `0 .. n-1` and operator outputs in `n .. 2n-2` |
| `srcLeft`, `srcRight` | Operand slot indices for each compiled binary instruction |
| `opCode` | Encoded operator (`1` for `+`, `2` for `-`, `3` for `*`) |
| `commLeft`, `commRight` | Leaf-slot pairs joined directly by `+` or `*` |
| `outputBuffer` | Output buffer flushed at `262144` bytes and once at exit |

## Code

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  ReadChunkBytes = 1 shl 16
  FlushBlockBytes = 1 shl 18
  OpAdd = 1
  OpSub = 2
  OpMul = 3

var
  inputData = ""
  scanPos = 0
  outputBuffer = newStringOfCap(FlushBlockBytes + 64)
  exprBuf: array[32, char]
  exprPos = 0
  leafCount = 0
  instCount = 0
  commCount = 0
  srcLeft: array[8, int]
  srcRight: array[8, int]
  opCode: array[8, int]
  commLeft: array[4, int]
  commRight: array[4, int]
  slots: array[16, int64]

proc readAllStdin(): string =
  var chunk = newString(ReadChunkBytes)
  result = newStringOfCap(ReadChunkBytes)
  while true:
    let got = stdin.readBuffer(addr chunk[0], ReadChunkBytes)
    if got <= 0:
      break
    let oldLen = result.len
    result.setLen(oldLen + got)
    copyMem(addr result[oldLen], addr chunk[0], got)

proc flushOutput() =
  if outputBuffer.len > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], outputBuffer.len)
    outputBuffer.setLen(0)

proc appendLine(text: string) {.inline.} =
  outputBuffer.add(text)
  if outputBuffer.len >= FlushBlockBytes:
    flushOutput()

proc readNextInt(value: var int64): bool =
  let dataLen = inputData.len
  while scanPos < dataLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  if scanPos >= dataLen:
    return false
  var acc: int64 = 0
  while scanPos < dataLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    acc = acc * 10'i64 + int64(ord(inputData[scanPos]) - ord('0'))
    inc scanPos
  value = acc
  return true

proc readNextExpr(): int =
  let dataLen = inputData.len
  while scanPos < dataLen and ord(inputData[scanPos]) <= 32:
    inc scanPos
  var length = 0
  while scanPos < dataLen and ord(inputData[scanPos]) > 32:
    if length < 32:
      exprBuf[length] = inputData[scanPos]
      inc length
    inc scanPos
  return length

proc compileNode(unknownCount: int): int =
  if exprBuf[exprPos] == '(':
    inc exprPos
    let leftNode = compileNode(unknownCount)
    let opChar = exprBuf[exprPos]
    inc exprPos
    let rightNode = compileNode(unknownCount)
    inc exprPos
    var code = OpMul
    if opChar == '+':
      code = OpAdd
    elif opChar == '-':
      code = OpSub
    if code != OpSub and leftNode < unknownCount and rightNode < unknownCount:
      commLeft[commCount] = leftNode
      commRight[commCount] = rightNode
      inc commCount
    let slot = unknownCount + instCount
    srcLeft[instCount] = leftNode
    srcRight[instCount] = rightNode
    opCode[instCount] = code
    inc instCount
    return slot
  let leafSlot = leafCount
  inc leafCount
  inc exprPos
  return leafSlot

proc sortPrefix(count: int) {.inline.} =
  for i in 1 ..< count:
    let key = slots[i]
    var j = i - 1
    while j >= 0 and slots[j] > key:
      slots[j + 1] = slots[j]
      dec j
    slots[j + 1] = key

proc nextPermutation(count: int): bool {.inline.} =
  var pivot = count - 2
  while pivot >= 0 and slots[pivot] >= slots[pivot + 1]:
    dec pivot
  if pivot < 0:
    return false
  var successor = count - 1
  while slots[successor] <= slots[pivot]:
    dec successor
  let temp = slots[pivot]
  slots[pivot] = slots[successor]
  slots[successor] = temp
  var leftIdx = pivot + 1
  var rightIdx = count - 1
  while leftIdx < rightIdx:
    let swapVal = slots[leftIdx]
    slots[leftIdx] = slots[rightIdx]
    slots[rightIdx] = swapVal
    inc leftIdx
    dec rightIdx
  return true

proc canReachTarget(unknownCount: int; targetValue: int64): bool =
  sortPrefix(unknownCount)
  if unknownCount == 1:
    return slots[0] == targetValue
  exprPos = 0
  leafCount = 0
  instCount = 0
  commCount = 0
  let rootSlot = compileNode(unknownCount)
  while true:
    var symmetricOk = true
    for k in 0 ..< commCount:
      if slots[commLeft[k]] > slots[commRight[k]]:
        symmetricOk = false
        break
    if symmetricOk:
      for i in 0 ..< instCount:
        let leftVal = slots[srcLeft[i]]
        let rightVal = slots[srcRight[i]]
        let code = opCode[i]
        var resVal: int64
        if code == OpAdd:
          resVal = leftVal + rightVal
        elif code == OpSub:
          resVal = leftVal - rightVal
        else:
          resVal = leftVal * rightVal
        slots[unknownCount + i] = resVal
      if slots[rootSlot] == targetValue:
        return true
    if not nextPermutation(unknownCount):
      break
  return false

proc main() =
  inputData = readAllStdin()
  var unknownCount64: int64 = 0
  while readNextInt(unknownCount64):
    let unknownCount = int(unknownCount64)
    if unknownCount == 0:
      break
    for i in 0 ..< unknownCount:
      var val: int64 = 0
      if not readNextInt(val):
        flushOutput()
        return
      slots[i] = val
    var targetValue: int64 = 0
    if not readNextInt(targetValue):
      break
    if readNextExpr() == 0:
      break
    if canReachTarget(unknownCount, targetValue):
      appendLine("YES\n")
    else:
      appendLine("NO\n")
  flushOutput()

main()
```

## Complexity

Each test case compiles the expression in `O(n)` time.
Evaluating all unique permutations takes `O(n! * n)` time.
With `n <= 5`, that is at most `120` permutations and `4` operations per permutation.

Working memory is `O(n)` fixed-size arrays.
Total memory depends only on the input string and the `256 KiB` output buffer.
