# PYRSUM — Pyramid Sums (SPOJ)

https://www.spoj.com/problems/PYRSUM/

## Problem

You start with empty columns numbered `1` through `1000000`.
Each command either stacks a 2D pyramid centered at a column or counts blocks inside an inclusive column range.

The first line holds the test count `T`.
Each test case starts with an operation count `N`, followed by `N` lines:

- `build centre w` adds a pyramid of odd width `w` centered at `centre`, height `H = (w + 1) / 2`, and `H * H` blocks.
- `count left right` prints the total blocks currently in columns `left` through `right` inclusive.

Print each answer on its own line.
Put one blank line between consecutive test cases.
Use 64-bit integers because block totals exceed 32-bit limits.

This table lists the stated limits and judge constraints.

| Item | Limit |
| :--- | :--- |
| Test cases `T` | `1 <= T <= 20` |
| Operations per case `N` | `1 <= N <= 1000` |
| Column index | `1 <= col <= 1000000` |
| Time limit | `1000 ms` |
| Memory limit | `1536 MB` |
| Source cap | `50000 B` |

The sample input contains four test cases with overlapping and disjoint pyramids.

```text
4
3
build 5 3
build 6 5
count 4 7
2
build 200 99
count 151 151
4
build 2 1
count 1 1
count 2 2
count 1 2
6
build 5000 3999
count 1 10000
build 2 1
build 3 1
count 2 2
count 2 3
```

```text
12

1

0
1
1

4000000
1
2
```

## Idea

Store each pyramid as four numbers and ask each pyramid how many blocks fall inside the query window.
This works like sliding a ruler over a stack of paper triangles instead of counting every square cell.

Each `build` appends one record in `O(1)` time.
Each `count` sums the exact overlap of every prior pyramid with `[queryLeft, queryRight]` in `O(1)` time per pyramid.
Updating individual columns across a width of `999999` takes `O(W)` time per build and times out.

This keeps memory tiny and avoids building any million-column array.

## Why It Works

1. A pyramid with center `centerPos` and odd width `w` has height `heightVal = (w + 1) / 2`.
2. It covers columns from `leftEdge = centerPos - heightVal + 1` to `rightEdge = centerPos + heightVal - 1`.
3. Column heights rise `1, 2, ..., heightVal` up to `centerPos`, then fall `heightVal - 1, ..., 1` to `rightEdge`.
4. The first `spanLen` columns on the rising slope hold `spanLen * (spanLen + 1) / 2` blocks (a triangular sum).
5. The last `tailLen` columns on the falling slope hold `tailLen * (tailLen + 1) / 2` blocks.
6. The blocks inside `[queryLeft, queryRight]` equal `pyramidPrefix(queryRight) - pyramidPrefix(queryLeft - 1)`.
7. For `heightVal <= 500000`, `spanLen * (spanLen + 1)` stays below `3e11` and fits inside 64-bit signed integers.

This table summarizes every term used for one pyramid.

| Term | Formula | Meaning |
| :--- | :--- | :--- |
| `heightVal` | `(secondArg + 1) shr 1` | Peak height `(w + 1) / 2` |
| `leftEdge` | `firstArg - heightVal + 1` | Leftmost column of the pyramid |
| `rightEdge` | `firstArg + heightVal - 1` | Rightmost column of the pyramid |
| `totalBlocks` | `heightVal * heightVal` | Total blocks across the full pyramid |
| `spanLen` | `limitCol - leftEdge + 1` | Columns covered on the rising slope |
| `tailLen` | `rightEdge - limitCol` | Columns left outside on the falling slope |

Each term maps directly to one integer expression with zero floating-point math.

Consider the first sample case: `build 5 3`, `build 6 5`, and `count 4 7`.
Pyramid A has `heightVal = 2`, span `[4, 6]`, and `totalBlocks = 4`.
Pyramid B has `heightVal = 3`, span `[4, 8]`, and `totalBlocks = 9`.

This table shows the column heights across columns `4` through `8`.

| Column | `4` | `5` | `6` | `7` | `8` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Pyramid A (`5, 3`) | `1` | `2` | `1` | `0` | `0` |
| Pyramid B (`6, 5`) | `1` | `2` | `3` | `2` | `1` |
| Total | `2` | `4` | `4` | `2` | `1` |

For `count 4 7`, `prevCol` is `3`.
Pyramid A gives `4 - 0 = 4`.

For Pyramid B, `tailLen = 8 - 7 = 1` leaves `9 - 1 = 8`.
The sum is `4 + 8 = 12`.

## Code

The program reads input in one reusable buffer, scans tokens by byte, and writes answers in buffered blocks.

This block defines the fixed buffer sizes and parallel pyramid arrays.

```nim
const
  bufferCap = 1 shl 18
  maxOperations = 1024
  asciiZero = 48

var
  inputBuffer: array[bufferCap, char]
  inputPos = 0
  inputLen = 0
  outputBuffer: array[bufferCap, char]
  outputPos = 0
  digitBuffer: array[24, char]
  leftEdges: array[maxOperations, int64]
  centerPositions: array[maxOperations, int64]
  rightEdges: array[maxOperations, int64]
  totalBlocksList: array[maxOperations, int64]
```

Storing pyramid fields in flat arrays avoids heap allocation and keeps every scan sequential.
`maxOperations = 1024` holds up to `1000` builds per test case.

This block scans unsigned 64-bit integers and command keywords from `inputBuffer`.

```nim
proc readInt64(parsedValue: var int64): bool =
  var currentChar: char
  while true:
    if not nextByte(currentChar):
      return false
    if currentChar >= '0' and currentChar <= '9':
      break
  var acc = int64(int(currentChar) - asciiZero)
  while true:
    if not nextByte(currentChar):
      break
    if currentChar < '0' or currentChar > '9':
      break
    acc = acc * 10 + int64(int(currentChar) - asciiZero)
  parsedValue = acc
  return true

proc readCommand(commandChar: var char): bool =
  var currentChar: char
  while true:
    if not nextByte(currentChar):
      return false
    if currentChar > ' ':
      break
  commandChar = currentChar
  while true:
    if not nextByte(currentChar):
      break
    if currentChar <= ' ':
      break
  return true
```

Both scanners skip arbitrary whitespace, blank lines, tabs, and CRLF line endings.
Each byte enters the scanner once, so parsing takes `O(input bytes)` time.

This block computes the cumulative blocks in columns up to `limitCol` for one pyramid.

```nim
proc pyramidPrefix(leftEdge, centerPos, rightEdge, totalBlocks, limitCol: int64): int64 =
  if limitCol < leftEdge:
    return 0
  if limitCol >= rightEdge:
    return totalBlocks
  if limitCol <= centerPos:
    let spanLen = limitCol - leftEdge + 1
    return (spanLen * (spanLen + 1)) shr 1
  let tailLen = rightEdge - limitCol
  return totalBlocks - ((tailLen * (tailLen + 1)) shr 1)
```

The first two branches clamp queries outside the pyramid span.
Bit-shifting right by `1` divides an even product `spanLen * (spanLen + 1)` without a division instruction.
Cost is `O(1)`.

This block processes all test cases, records builds, answers counts, and flushes output once at the end.

```nim
proc solveAll() =
  var testCaseCount: int64
  if not readInt64(testCaseCount):
    return
  var caseIndex: int64 = 0
  while caseIndex < testCaseCount:
    if caseIndex > 0:
      appendChar('\n')
    var opCount: int64
    if not readInt64(opCount):
      break
    var pyramidCount = 0
    var opIndex: int64 = 0
    while opIndex < opCount:
      var commandChar: char
      if not readCommand(commandChar):
        break
      var firstArg: int64
      var secondArg: int64
      if not readInt64(firstArg) or not readInt64(secondArg):
        break
      if commandChar == 'b' or commandChar == 'B':
        let heightVal = (secondArg + 1) shr 1
        leftEdges[pyramidCount] = firstArg - heightVal + 1
        centerPositions[pyramidCount] = firstArg
        rightEdges[pyramidCount] = firstArg + heightVal - 1
        totalBlocksList[pyramidCount] = heightVal * heightVal
        inc pyramidCount
      else:
        let queryLeft = firstArg
        let queryRight = secondArg
        var blockTotal: int64 = 0
        if queryLeft <= queryRight:
          let prevCol = queryLeft - 1
          for i in 0 ..< pyramidCount:
            let leftEdge = leftEdges[i]
            let rightEdge = rightEdges[i]
            if rightEdge < queryLeft or leftEdge > queryRight:
              continue
            let centerPos = centerPositions[i]
            let totalBlocks = totalBlocksList[i]
            if leftEdge >= queryLeft and rightEdge <= queryRight:
              blockTotal += totalBlocks
            else:
              blockTotal += pyramidPrefix(leftEdge, centerPos, rightEdge, totalBlocks, queryRight) -
                            pyramidPrefix(leftEdge, centerPos, rightEdge, totalBlocks, prevCol)
        appendInt64(blockTotal)
      inc opIndex
    inc caseIndex
  flushOutput()
```

Disjoint pyramids skip immediately, and fully contained pyramids add `totalBlocks` without prefix calls.
`pyramidCount` resets to `0` at the start of every test case so no state leaks.
Looping `i` over `0 ..< pyramidCount` costs `O(pyramidCount)` per query.

## Complexity

This table breaks down time and space costs for each phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input scan | `O(input bytes)` | `O(bufferCap)` |
| Each `build` | `O(1)` | `O(1)` |
| Each `count` | `O(pyramidCount)` | `O(1)` |
| Output buffer | `O(output bytes)` | `O(bufferCap)` |
| Total | `O(T * N^2)` | `O(N + bufferCap)` |

At most `500` builds and `500` counts per case give `250000` iterations per case and `5000000` across `T = 20`.
A column-by-column array update needs `O(T * N * W)` time, reaching `2e10` updates in the worst case.
Constant-size flat arrays keep memory under `1 MB` and finish well inside the limit.
