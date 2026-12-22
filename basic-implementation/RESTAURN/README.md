# RESTAURN — Working at the Restaurant (SPOJ)

https://www.spoj.com/problems/RESTAURN/

## Problem

A worker moves plates from a waiter to a dishwasher in arrival order (FIFO) using two table piles. Given a sequence of drop and take requests, output valid pile operations that stay within line and move caps.

Each test case starts with an integer `N` (command count), followed by `N` lines of `DROP m` or `TAKE m`. A line containing `0` ends the input and produces no output.

For each `DROP m`, emit `DROP` and `MOVE` steps whose dropped plates sum to `m`. For each `TAKE m`, emit `MOVE` and `TAKE` steps whose taken plates sum to `m`. Separate consecutive test case outputs with one blank line.

This table lists the input bounds and judge limits for each test case.

| Item | Limit |
| :--- | :--- |
| Commands per case (`N`) | `1 <= N <= 1000` |
| Total dropped plates (`M`) | `M <= 100000` |
| Output lines per case | At most `6N` |
| Total plate moves per case | At most `6M` |
| Time limit | `0.200 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

Every `TAKE` request arrives when at least `m` plates remain on the table, and leftover plates can stay at the end.

Sample input:

```text
3
DROP 100
TAKE 50
TAKE 20
3
DROP 3
DROP 5
TAKE 8
0
```

Sample output:

```text
DROP 2 100
MOVE 2->1 100
TAKE 1 50
TAKE 1 20

DROP 2 3
DROP 2 5
MOVE 2->1 8
TAKE 1 8
```

## Idea

Treat the table like two cafeteria trays: drop every new plate on tray 2, and serve every request from tray 1. When tray 1 runs empty, flip all plates from tray 2 onto tray 1 in one batch.

This design is a two-stack queue (two LIFO stacks implementing FIFO order) tracked by two integer counters (`pileOneCount`, `pileTwoCount`). Each plate is dropped once, moved at most once, and taken once, giving `O(1)` amortized work per plate and `O(N)` total time.

A naive method that flips piles on every single command moves the whole table repeatedly and exceeds the `6M` move cap.

## Why It Works

Four facts prove both correctness and resource bounds.

1. Pile 1 always holds the oldest plates with the earliest arrival on top.
2. Pile 2 always holds newer plates with the latest arrival on top.
3. Moving all of pile 2 onto an empty pile 1 reverses its order, putting the oldest plate from pile 2 on top.
4. Every `DROP` emits 1 line, and every `TAKE` emits at most 3 lines (`TAKE 1`, `MOVE 2->1`, `TAKE 1`).

This table summarizes the per-plate and per-command guarantees.

| Quantity | Upper Bound | Judge Limit |
| :--- | :--- | :--- |
| Output lines per `DROP` | `1` | `6` |
| Output lines per `TAKE` | `3` | `6` |
| Output lines per case | `3N` | `6N` |
| Drops onto pile 2 | `M` | `6M` total |
| Moves from pile 2 to pile 1 | `M` | `6M` total |
| Takes from pile 1 | `M` | `6M` total |
| Total plate moves per case | `3M` | `6M` |

Each plate crosses each of the three phases at most once, so total moves never exceed `3M`.

This table traces the algorithm on `DROP 4`, `TAKE 1`, `DROP 6`, `TAKE 5` with numbered plates arriving as `1..10`.

| Step | Command | Emitted | Pile 1 (top..bottom) | Pile 2 (top..bottom) |
| :--- | :--- | :--- | :--- | :--- |
| 1 | DROP 4 | `DROP 2 4` | [] | [4, 3, 2, 1] |
| 2 | TAKE 1 | `MOVE 2->1 4`; `TAKE 1 1` | [2, 3, 4] | [] |
| 3 | DROP 6 | `DROP 2 6` | [2, 3, 4] | [10, 9, 8, 7, 6, 5] |
| 4 | TAKE 5 | `TAKE 1 3`; `MOVE 2->1 6`; `TAKE 1 2` | [7, 8, 9, 10] | [] |

Notice step 4 empties `[2, 3, 4]` from pile 1 before reversing `[10..5]` from pile 2, keeping plates `1` through `6` in strict order.

Guard note: the program tracks only `pileOneCount` and `pileTwoCount`, because physical plate identities follow this invariant automatically. It never touches pile 2 during a `TAKE` while `pileOneCount > 0`.

## Code

Bulk input and constants load all bytes once so parsing runs by array index.

```nim
const flushBlockBytes = 1 shl 18
const firstDigitCode = 48
const maxSpaceCode = 32

var digitBuffer: array[24, char]

proc readAllInput(): string =
  var chunkBuffer = newString(flushBlockBytes)
  result = ""
  while true:
    let bytesRead = stdin.readBuffer(addr chunkBuffer[0], flushBlockBytes)
    if bytesRead <= 0:
      break
    let previousLength = result.len
    result.setLen(previousLength + bytesRead)
    copyMem(addr result[previousLength], addr chunkBuffer[0], bytesRead)
```

The loop reads `flushBlockBytes` (256 KiB) chunks until `bytesRead <= 0`. It avoids per-line syscalls and handles inputs missing a final newline. Total cost is linear in input bytes.

The hand scanner skips whitespace, reads command words, and parses non-negative integers without allocating token strings.

```nim
proc skipWhitespace(inputData: string, scanPos: var int, inputLength: int) {.inline.} =
  while scanPos < inputLength and int(inputData[scanPos]) <= maxSpaceCode:
    inc scanPos

proc readNextInt(inputData: string, scanPos: var int, inputLength: int): int {.inline.} =
  skipWhitespace(inputData, scanPos, inputLength)
  var parsedValue = 0
  while scanPos < inputLength:
    let digitValue = int(inputData[scanPos]) - firstDigitCode
    if digitValue < 0 or digitValue > 9:
      break
    parsedValue = parsedValue * 10 + digitValue
    inc scanPos
  result = parsedValue

proc readIsDropCommand(inputData: string, scanPos: var int, inputLength: int): bool {.inline.} =
  skipWhitespace(inputData, scanPos, inputLength)
  result = scanPos < inputLength and inputData[scanPos] == 'D'
  while scanPos < inputLength and int(inputData[scanPos]) > maxSpaceCode:
    inc scanPos
```

Checking `int(inputData[scanPos]) <= maxSpaceCode` handles spaces, tabs, blank lines, and `CRLF` endings uniformly. Reading `parsedValue` digit by digit handles leading zeros and avoids negative-index traps via `scanPos < inputLength`. Each input byte is visited once.

The output helpers format integers into a scratch array and flush in 256 KiB blocks.

```nim
proc appendInt(outputBuffer: var string, number: int) {.inline.} =
  var remainingValue = number
  var digitCount = 0
  while true:
    let quotient = remainingValue div 10
    digitBuffer[digitCount] = char(firstDigitCode + remainingValue - quotient * 10)
    inc digitCount
    remainingValue = quotient
    if remainingValue == 0:
      break
  while digitCount > 0:
    dec digitCount
    outputBuffer.add(digitBuffer[digitCount])

proc flushIfFull(outputBuffer: var string) {.inline.} =
  if outputBuffer.len >= flushBlockBytes:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)
```

`appendInt` writes digits into `digitBuffer` (24 bytes) and copies them in reverse, avoiding heap string allocations. `flushIfFull` caps `outputBuffer` near `flushBlockBytes` and reuses its memory via `setLen(0)`. Cost is proportional to output bytes.

The main loop resets both pile counters per case and emits operations directly.

```nim
    var pileOneCount = 0
    var pileTwoCount = 0
    var remainingCommands = commandCount
    while remainingCommands > 0:
      dec remainingCommands
      let isDrop = readIsDropCommand(inputData, scanPos, inputLength)
      let plateCount = readNextInt(inputData, scanPos, inputLength)
      if isDrop:
        outputBuffer.add("DROP 2 ")
        appendInt(outputBuffer, plateCount)
        outputBuffer.add('\n')
        pileTwoCount += plateCount
      else:
        var remainingPlates = plateCount
        if pileOneCount > 0:
          let takeFromOne = if remainingPlates < pileOneCount: remainingPlates else: pileOneCount
          outputBuffer.add("TAKE 1 ")
          appendInt(outputBuffer, takeFromOne)
          outputBuffer.add('\n')
          pileOneCount -= takeFromOne
          remainingPlates -= takeFromOne
        if remainingPlates > 0:
          outputBuffer.add("MOVE 2->1 ")
          appendInt(outputBuffer, pileTwoCount)
          outputBuffer.add('\n')
          pileOneCount = pileTwoCount
          pileTwoCount = 0
          outputBuffer.add("TAKE 1 ")
          appendInt(outputBuffer, remainingPlates)
          outputBuffer.add('\n')
          pileOneCount -= remainingPlates
      flushIfFull(outputBuffer)
```

`remainingCommands` executes `commandCount` times with zero heap allocation per command. The branch order guarantees pile 1 is empty before `MOVE 2->1` reverses pile 2. The separator logic emits a blank line only between cases, never after the last case.

## Complexity

Let `C` be the total number of commands across all test cases, `B_in` the input byte length, and `B_out` the output byte length.

This table breaks down time and space across each phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Bulk input read | `O(B_in)` | `O(B_in)` |
| Scanning and simulation | `O(B_in + C)` | `O(1)` |
| Buffered output write | `O(B_out)` | `O(flushBlockBytes)` |
| Total | `O(B_in + C + B_out)` | `O(B_in + flushBlockBytes)` |

Every phase is linear in the input and output sizes, with constant auxiliary state per test case.

A naive simulation storing every plate or flipping piles on every command takes `O(M * N)` time and exceeds the move limit.
