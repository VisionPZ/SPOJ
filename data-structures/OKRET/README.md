# OKRET — Okret (SPOJ)

https://www.spoj.com/problems/OKRET/

## Problem

You receive a lowercase text and a list of inclusive index ranges. Reverse each range in order and print the final text.

Input gives the initial text on the first line. The second line holds the step count `M`. Each of the next `M` lines gives two 1-based integers `A` and `B` with `A <= B`.

Output prints the final text on one line after all `M` reversals finish.

The table below summarizes the problem constraints and judge limits.

| Item | Limit |
| :--- | :--- |
| Text length `N` | `1 <= N <= 2,500,000` |
| Step count `M` | `1 <= M <= 2,500` |
| Range bounds `A, B` | `1 <= A <= B <= N` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The large `N` paired with small `M` rewards tracking pieces rather than rewriting characters.

Sample input 1:

```text
lukakuka
3
1 4
5 8
1 8
```

Sample output 1:

```text
kukaluka
```

Sample input 2:

```text
kukulelebodumepcele
5
3 7
10 12
2 10
5 18
5 15
```

Sample output 2:

```text
kubeeludomepcelluke
```

## Idea

Think of the text as a paper ribbon you cut into strips and flip instead of rewriting every letter. This algorithm splits the text into contiguous segments (flat range records) at each reversal boundary.

Each step takes `O(M)` time to split at most two segments and reverse one slice of descriptors. Writing the final text takes one `O(N)` pass over the original input buffer.

Rewriting characters inside every range costs `O(M * N)` operations, which fails when both `N` and `M` reach their maxima. Segment splitting turns billions of character swaps into a few thousand tiny record updates.

## Why It Works

1. The string begins as one forward segment covering indices `0 .. N - 1`.
2. Each reversal `[A, B]` introduces at most two cut points: `A - 1` and `B`.
3. Because there are `M` steps, the final array holds at most `2M + 1` segments.
4. Reversing a contiguous slice of segments reverses their order and toggles each segment's direction flag.
5. Every original character belongs to exactly one segment and keeps its relative order inside that segment.

The table below defines each term used to store and split a segment.

| Term | Meaning |
| :--- | :--- |
| `segStart[i]` | Lowest 0-based offset of segment `i` in the original text |
| `segLen[i]` | Character count of segment `i` (`>= 1`) |
| `segReversed[i]` | `false` for forward reads, `true` for backward reads |
| `cutPos` | 0-based boundary where a query starts or ends |
| `leftLen`, `rightLen` | Piece lengths after splitting one segment at `cutPos` |

These three fields capture any combination of nested splits and flips without moving text bytes.

When a reversed segment is split at local offset `leftLen`, its right half in current order holds the lower original offsets. Therefore, the left piece starts at `origStart + rightLen` and the right piece starts at `origStart`. For a forward segment, the left piece starts at `origStart` and the right piece starts at `origStart + leftLen`.

The trace below follows sample input 1 (`lukakuka`) with format `(start, length, direction: text)`.

| Step | Segment list | Current text |
| :--- | :--- | :--- |
| Start | `(0,8,F:"lukakuka")` | `lukakuka` |
| After `[1,4]` | `(0,4,R:"akul") \| (4,4,F:"kuka")` | `akulkuka` |
| After `[5,8]` | `(0,4,R:"akul") \| (4,4,R:"akuk")` | `akulakuk` |
| After `[1,8]` | `(4,4,F:"kuka") \| (0,4,F:"luka")` | `kukaluka` |

Only two segment descriptors exist at the end, and the final characters match the sample output.

## Code

Bulk input reader and integer scanner.

```nim
proc readAllInput(): string =
  var inputData = newString(readChunkBytes)
  var usedBytes = 0
  var capacity = readChunkBytes
  while true:
    if capacity - usedBytes < readChunkBytes:
      capacity = capacity * 2
      inputData.setLen(capacity)
    let bytesRead = stdin.readBuffer(addr inputData[usedBytes], readChunkBytes)
    if bytesRead <= 0:
      break
    usedBytes = usedBytes + bytesRead
  inputData.setLen(usedBytes)
  result = inputData

proc nextInt(inputData: string, scanPos: var int): int =
  let totalLen = inputData.len
  while scanPos < totalLen and (ord(inputData[scanPos]) < firstDigitCode or ord(inputData[scanPos]) > lastDigitCode):
    inc scanPos
  var value = 0
  while scanPos < totalLen and ord(inputData[scanPos]) >= firstDigitCode and ord(inputData[scanPos]) <= lastDigitCode:
    value = value * 10 + (ord(inputData[scanPos]) - firstDigitCode)
    inc scanPos
  result = value
```

`readAllInput` doubles buffer capacity so reading takes `O(N)` total time with minimal reallocations. `nextInt` scans digits by index, ignoring whitespace, blank lines, and leading zeros. Both avoid per-token heap allocations.

Text bound scanner.

```nim
proc readTextBounds(inputData: string, scanPos: var int, textStart, textLen: var int) =
  let totalLen = inputData.len
  while scanPos < totalLen and ord(inputData[scanPos]) <= spaceCode:
    inc scanPos
  textStart = scanPos
  while scanPos < totalLen and ord(inputData[scanPos]) > spaceCode:
    inc scanPos
  textLen = scanPos - textStart
```

`readTextBounds` skips leading blank lines and spaces, then stops at the first whitespace byte. It keeps the text inside `inputData` without copying 2.5 million bytes. Its cost is `O(N)`.

Segment split helper.

```nim
proc splitAt(segStart, segLen: var seq[int32], segReversed: var seq[bool],
             segCount: var int, startSeg, startPos, cutPos, textLen: int): int =
  if cutPos <= 0:
    return 0
  if cutPos >= textLen:
    return segCount
  var segIdx = startSeg
  var curPos = startPos
  while segIdx < segCount:
    let length = int(segLen[segIdx])
    if curPos == cutPos:
      return segIdx
    if curPos + length > cutPos:
      let leftLen = cutPos - curPos
      let rightLen = length - leftLen
      for moveIdx in countdown(segCount - 1, segIdx + 1):
        segStart[moveIdx + 1] = segStart[moveIdx]
        segLen[moveIdx + 1] = segLen[moveIdx]
        segReversed[moveIdx + 1] = segReversed[moveIdx]
      let origStart = int(segStart[segIdx])
      let isRev = segReversed[segIdx]
      if isRev:
        segStart[segIdx] = int32(origStart + rightLen)
        segStart[segIdx + 1] = int32(origStart)
      else:
        segStart[segIdx] = int32(origStart)
        segStart[segIdx + 1] = int32(origStart + leftLen)
      segLen[segIdx] = int32(leftLen)
      segLen[segIdx + 1] = int32(rightLen)
      segReversed[segIdx + 1] = isRev
      inc segCount
      return segIdx + 1
    curPos = curPos + length
    inc segIdx
  result = segCount
```

`splitAt` scans forward from `startSeg` and shifts trailing records top-down to insert one split piece. Checking `isRev` before computing new starts avoids scrambling reversed segments. It returns the exact boundary index in `O(segCount)` time.

Range reversal helper.

```nim
proc reverseSegmentRange(segStart, segLen: var seq[int32], segReversed: var seq[bool],
                         firstSeg, endSeg: int) =
  var swapLeft = firstSeg
  var swapRight = endSeg - 1
  while swapLeft < swapRight:
    let holdStart = segStart[swapLeft]
    let holdLen = segLen[swapLeft]
    let holdRev = segReversed[swapLeft]
    segStart[swapLeft] = segStart[swapRight]
    segLen[swapLeft] = segLen[swapRight]
    segReversed[swapLeft] = not segReversed[swapRight]
    segStart[swapRight] = holdStart
    segLen[swapRight] = holdLen
    segReversed[swapRight] = not holdRev
    inc swapLeft
    dec swapRight
  if swapLeft == swapRight:
    segReversed[swapLeft] = not segReversed[swapLeft]
```

`reverseSegmentRange` swaps mirrored entries inside `firstSeg..<endSeg` and flips both direction flags. The final `if` flips the middle segment when the slice length is odd. Its cost is `O(segCount)` per step.

Buffered final writer.

```nim
proc writeFinalText(inputData: var string, textStart: int,
                    segStart, segLen: seq[int32], segReversed: seq[bool],
                    segCount: int) =
  var outputBuffer = newString(flushBlockBytes)
  var outPos = 0
  for segIdx in 0 ..< segCount:
    let baseOffset = textStart + int(segStart[segIdx])
    let length = int(segLen[segIdx])
    if segReversed[segIdx]:
      var readPos = baseOffset + length - 1
      var remaining = length
      while remaining > 0:
        let spaceLeft = flushBlockBytes - outPos
        let chunkLen = if remaining < spaceLeft: remaining else: spaceLeft
        for step in 0 ..< chunkLen:
          outputBuffer[outPos + step] = inputData[readPos - step]
        outPos = outPos + chunkLen
        readPos = readPos - chunkLen
        remaining = remaining - chunkLen
        if outPos == flushBlockBytes:
          stdout.write(outputBuffer)
          outPos = 0
    else:
      var readPos = baseOffset
      var remaining = length
      while remaining > 0:
        let spaceLeft = flushBlockBytes - outPos
        let chunkLen = if remaining < spaceLeft: remaining else: spaceLeft
        copyMem(addr outputBuffer[outPos], addr inputData[readPos], chunkLen)
        outPos = outPos + chunkLen
        readPos = readPos + chunkLen
        remaining = remaining - chunkLen
        if outPos == flushBlockBytes:
          stdout.write(outputBuffer)
          outPos = 0
  outputBuffer[outPos] = '\n'
  inc outPos
  outputBuffer.setLen(outPos)
  stdout.write(outputBuffer)
```

`writeFinalText` streams segments into one 256 KiB buffer and flushes whenever it fills. Forward slices copy with `copyMem`, and backward slices walk downward inside the chunk. The invariant `outPos < flushBlockBytes` lets the final newline fit before the last flush.

Main driver.

```nim
proc solve() =
  var inputData = readAllInput()
  var scanPos = 0
  var textStart = 0
  var textLen = 0
  readTextBounds(inputData, scanPos, textStart, textLen)
  let stepCount = nextInt(inputData, scanPos)
  let maxSegments = stepCount * 2 + 2
  var segStart = newSeq[int32](maxSegments)
  var segLen = newSeq[int32](maxSegments)
  var segReversed = newSeq[bool](maxSegments)
  segStart[0] = 0
  segLen[0] = int32(textLen)
  segReversed[0] = false
  var segCount = 1
  for stepIdx in 0 ..< stepCount:
    let leftPos = nextInt(inputData, scanPos) - 1
    let rightPos = nextInt(inputData, scanPos) - 1
    if leftPos < rightPos:
      let firstSeg = splitAt(segStart, segLen, segReversed, segCount, 0, 0, leftPos, textLen)
      let endSeg = splitAt(segStart, segLen, segReversed, segCount, firstSeg, leftPos, rightPos + 1, textLen)
      reverseSegmentRange(segStart, segLen, segReversed, firstSeg, endSeg)
  writeFinalText(inputData, textStart, segStart, segLen, segReversed, segCount)
```

`solve` preallocates `stepCount * 2 + 2` slots so no segment array ever resizes. Equal bounds (`leftPos == rightPos`) skip splitting completely. Searching for `endSeg` starts at `firstSeg`, cutting the second scan shorter.

## Complexity

Total work scales with `O(N + M^2)` time and `O(N + M)` space.

The table below lists the cost of each phase and the overall total.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input read and scan | `O(N + M)` | `O(N)` |
| Segment splits and flips | `O(M^2)` | `O(M)` |
| Buffered output write | `O(N)` | `O(1)` |
| Total | `O(N + M^2)` | `O(N + M)` |

Because `M` is at most 2,500, `M^2` stays tiny compared to `N * M`.

The naive method reverses characters in place for every query, costing `O(N * M)` time. Segment splitting decouples query count from text length and runs in one final linear pass.
