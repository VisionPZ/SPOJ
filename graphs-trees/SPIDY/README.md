# SPIDY — Spiderman vs Sandman (SPOJ)

https://www.spoj.com/problems/SPIDY/

## Problem

Two glass buildings stand side by side, each with `H` stacked windows (`-` closed, `X` open). Starting at the bottom window of the left building, find the fewest turns to reach height `H` or higher while staying at or above Sandman's rising height.

**Input**
- First line: integer `T`, the number of test cases.
- Each test case has three lines: integers `H` and `K`, the left building string of length `H`, and the right building string of length `H`.
- Character `i` (1-indexed) describes the window between height `i - 1` and height `i`: `-` is safe and `X` is open.
- The bottom window of the left building is always `-`.

**Output**
- Print one line per test case: the minimum number of turns to reach height `>= H`, or `NO` if escape is impossible.

The table below lists the problem limits and judge bounds.

| Parameter | Limit |
| :--- | :--- |
| Test cases `T` | `1 <= T <= 10` |
| Building height `H` | `1 <= H <= 10^5` |
| Web jump `K` | `1 <= K <= 10^5` |
| Time limit | 1 s |
| Memory limit | 1536 MB |
| Source limit | 50000 B |

At most `2 * H = 200,000` windows exist in each test case, so linear work per window fits well inside one second.

**Sample input**

```text
2
7 3
---X--X
-X--XX-
6 2
--X-X-
X--XX-
```

**Sample output**

```text
4
NO
```

## Idea

Think of exploring a flooded stairwell in waves, where every wave represents one turn and the water climbs one step behind you. We run Breadth-First Search (BFS, level-by-level exploration in a queue) over the `2 * H` pairs of `(side, floor)`. Each state is expanded once at its earliest possible turn, costing constant work per window. A naive path search without tracking earliest arrival times revisits states and grows exponentially with `H`.

One flat BFS pass finds the shortest escape path or proves no escape exists.

## Why It Works

1. Use 0-indexed floors `0` to `H - 1`, where floor `i` spans height `i` to `i + 1`.
2. Start at `(left, 0)` on turn `0`, so Sandman sits at height `0`.
3. Every move takes one turn and advances Sandman by one floor, so turn `nextStep` requires landing on `floor >= nextStep`.
4. Rising up (`floor + 1`) and jumping across (`floor + jumpStep`) always increase floor by at least one, so they automatically beat Sandman.
5. Sliding down (`floor - 1`) stays safe only when `slideFloor >= nextStep` and the window holds `-`.
6. Jumping or rising to `>= H` exits the building immediately and finishes the search.
7. Because BFS visits states in non-decreasing turn order, the first visit to any `(side, floor)` gives the earliest turn; later visits can never survive better.

This table maps each move from `(buildingSide, floorIndex)` at turn `currentStep` to its next state at `nextStep = currentStep + 1`.

| Move | Next side | Next floor | Escape or safety rule |
| :--- | :--- | :--- | :--- |
| Rise | `buildingSide` | `floorIndex + 1` | Escape if `>= H`; else safe if `-` |
| Slide | `buildingSide` | `floorIndex - 1` | Safe if `>= nextStep` and `-` |
| Jump | `buildingSide xor 1` | `floorIndex + jumpStep` | Escape if `>= H`; else safe if `-` |

Every valid transition runs in constant time and uses no extra allocation.

The table below traces the first sample case (`H = 7`, `K = 3`, left `---X--X`, right `-X--XX-`).

| Turn | Action | Side | Floor | Sandman height |
| :--- | :--- | :--- | :--- | :--- |
| 0 | start | left | 0 | 0 |
| 1 | jump | right | 3 | 1 |
| 2 | slide | right | 2 | 2 |
| 3 | jump | left | 5 | 3 |
| 4 | jump out | right | 8 | 4 |

The winning path hits an exact tie at turn 2 (`floor = 2`, Sandman `= 2`) and escapes on turn 4.

## Code

Bulk input and hand scanner read all bytes once and slice walls by index without copying strings.

```nim
proc readAllInput(): string =
  result = newStringOfCap(readChunkBytes)
  var chunkBuffer: array[readChunkBytes, char]
  while true:
    let bytesRead = stdin.readBuffer(addr chunkBuffer[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let oldLength = result.len
    result.setLen(oldLength + bytesRead)
    copyMem(addr result[oldLength], addr chunkBuffer[0], bytesRead)

proc nextInt(inputData: string, scanPos: var int): int =
  let inputLength = inputData.len
  while scanPos < inputLength and int(inputData[scanPos]) <= spaceCharValue:
    scanPos.inc
  var parsedValue = 0
  while scanPos < inputLength:
    let digitValue = int(inputData[scanPos]) - firstDigitValue
    if digitValue < 0 or digitValue > 9:
      break
    parsedValue = parsedValue * 10 + digitValue
    scanPos.inc
  return parsedValue

proc nextWallStart(inputData: string, scanPos: var int, wallLength: int): int =
  let inputLength = inputData.len
  while scanPos < inputLength and int(inputData[scanPos]) <= spaceCharValue:
    scanPos.inc
  result = scanPos
  scanPos = scanPos + wallLength
```

- `readAllInput` loads stdin in `64 KiB` chunks until EOF (`bytesRead <= 0`).
- `nextInt` skips ASCII whitespace (`<= 32`) and accumulates non-negative digits, avoiding token allocations.
- `nextWallStart` returns the start offset of the wall string inside `inputData` and jumps past `wallLength` bytes.
- Total I/O scanning cost is linear in the input byte count.

Flat BFS packs `(floorIndex, buildingSide)` into one integer and tracks visits with a growing `currentStamp`.

```nim
proc solveCase(
  inputData: string,
  leftWallStart: int,
  rightWallStart: int,
  buildingHeight: int,
  jumpStep: int,
  currentStamp: int,
  visitedStamp: var seq[int],
  queueState: var seq[int],
  queueStep: var seq[int]
): int =
  let stateCapacity = buildingHeight shl 1
  if visitedStamp.len < stateCapacity:
    visitedStamp.setLen(stateCapacity)
    queueState.setLen(stateCapacity)
    queueStep.setLen(stateCapacity)
  var headIndex = 0
  var tailIndex = 1
  visitedStamp[0] = currentStamp
  queueState[0] = 0
  queueStep[0] = 0
  while headIndex < tailIndex:
    let packedState = queueState[headIndex]
    let currentStep = queueStep[headIndex]
    headIndex.inc
    let floorIndex = packedState shr 1
    let buildingSide = packedState and 1
    let nextStep = currentStep + 1
    let riseFloor = floorIndex + 1
    if riseFloor >= buildingHeight:
      return nextStep
    let ownWallStart = if buildingSide == 0: leftWallStart else: rightWallStart
    if inputData[ownWallStart + riseFloor] == safeWindowChar:
      let riseState = (riseFloor shl 1) or buildingSide
      if visitedStamp[riseState] != currentStamp:
        visitedStamp[riseState] = currentStamp
        queueState[tailIndex] = riseState
        queueStep[tailIndex] = nextStep
        tailIndex.inc
    let slideFloor = floorIndex - 1
    if slideFloor >= nextStep and inputData[ownWallStart + slideFloor] == safeWindowChar:
      let slideState = (slideFloor shl 1) or buildingSide
      if visitedStamp[slideState] != currentStamp:
        visitedStamp[slideState] = currentStamp
        queueState[tailIndex] = slideState
        queueStep[tailIndex] = nextStep
        tailIndex.inc
    let jumpFloor = floorIndex + jumpStep
    if jumpFloor >= buildingHeight:
      return nextStep
    let otherSide = buildingSide xor 1
    let otherWallStart = if otherSide == 0: leftWallStart else: rightWallStart
    if inputData[otherWallStart + jumpFloor] == safeWindowChar:
      let jumpState = (jumpFloor shl 1) or otherSide
      if visitedStamp[jumpState] != currentStamp:
        visitedStamp[jumpState] = currentStamp
        queueState[tailIndex] = jumpState
        queueStep[tailIndex] = nextStep
        tailIndex.inc
  return noEscapeValue
```

- The queue holds at most `2 * buildingHeight` entries because `visitedStamp[state] != currentStamp` marks each state once.
- Checking `slideFloor >= nextStep` prevents sliding onto a window Sandman reaches on that turn and guarantees `slideFloor >= 1`.
- Checking `jumpFloor >= buildingHeight` before indexing `inputData` avoids out-of-bounds reads when `K > H`.
- Cost is `O(H)` time and no per-case clearing because `currentStamp` increments each test case.

The driver reuses the arrays across all test cases and flushes output in `256 KiB` blocks.

```nim
proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let testCount = nextInt(inputData, scanPos)
  var visitedStamp: seq[int] = @[]
  var queueState: seq[int] = @[]
  var queueStep: seq[int] = @[]
  var outputBuffer = newStringOfCap(flushBlockBytes)
  var currentStamp = 0
  for caseIndex in 0 ..< testCount:
    currentStamp.inc
    let buildingHeight = nextInt(inputData, scanPos)
    let jumpStep = nextInt(inputData, scanPos)
    let leftWallStart = nextWallStart(inputData, scanPos, buildingHeight)
    let rightWallStart = nextWallStart(inputData, scanPos, buildingHeight)
    let escapeSteps = solveCase(
      inputData,
      leftWallStart,
      rightWallStart,
      buildingHeight,
      jumpStep,
      currentStamp,
      visitedStamp,
      queueState,
      queueStep
    )
    if escapeSteps == noEscapeValue:
      outputBuffer.add("NO\n")
    else:
      outputBuffer.add($escapeSteps)
      outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
```

- `visitedStamp`, `queueState`, and `queueStep` allocate once up to the largest `H` across all test cases.
- `outputBuffer` batches answers and flushes at `flushBlockBytes` (`256 KiB`) plus a final flush after the loop.
- Cost is `O(sum H)` across the entire input file.

## Complexity

The table below gives time and space per phase for `T` test cases with maximum height `H_max`.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input read and scan | `O(sum H)` | `O(input bytes)` |
| BFS per test case | `O(H)` | `O(H_max)` reused |
| Buffered output | `O(T)` | `O(256 KiB)` |
| Total | `O(sum H)` | `O(input bytes + H_max)` |

In Big O terms, the solution runs in `O(T * H_max)` worst-case time and `O(T * H_max)` input space. A recursive depth-first search without earliest-arrival pruning takes exponential time in `H` and risks overflowing the call stack on long corridors.

Stamping a flat BFS array keeps both time and extra memory strictly linear in `H`.
