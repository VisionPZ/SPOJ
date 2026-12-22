# UCV2013D — Distributing V-Energy (SPOJ)

https://www.spoj.com/problems/UCV2013D/

## Problem

A city grid has buildings at every avenue-street intersection, some blocked road segments, and several energy deposits. Each deposit starts with `K` units of energy, each building uses `C` units before sending the rest to open neighbors, and we must report the lowest energy reaching any building and how many buildings receive it.

Each test case gives `K` and `C`, then grid size `N` (avenues) and `M` (streets). Next come `B` blocked segments `T I J1 J2`, where `T` is `A` (avenue) or `S` (street), `I` is its index, and `J1` to `J2` is the blocked span. Then come `D` deposit coordinates `(Ai, Si)`. Input ends with `0 0`. Print `Q P` per case: lowest energy `Q` and building count `P`.

The table below lists the problem limits.

| Parameter | Limit |
| :--- | :--- |
| Initial energy `K`, consumption `C` | `0 <= K, C <= 10000` |
| Grid dimensions `N`, `M` | `1 <= N, M <= 1000` |
| Blocked segments `B` | `0 <= B <= N * M - N - M` |
| Deposits `D` | `0 <= D <= min(1000, N * M)` |
| Time limit | `1s-10s` (target `1000 ms`) |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

All coordinates are 0-indexed and all numbers fit in 32-bit signed integers.

Sample input:

```text
2 1
2 3
0
2
0 0
0 2
12 2
3 3
2
A 2 0 1
S 1 1 2
1
2 0
0 0
```

Sample output:

```text
0 1
2 1
```

## Idea

Energy fades at the same fixed rate per step, like ripples losing height on a flat pond. Every building only keeps its largest arriving wave, so its final energy depends solely on the shortest unblocked distance from the nearest deposit.

We run a multi-source breadth-first search (BFS, expanding one distance layer at a time) from all deposits together. Each building enters the queue at most once in `O(1)` time. A naive priority-queue simulation pays logarithmic heap overhead on up to one million cells per case.

Multi-source BFS finds the exact energy and count in one linear sweep.

## Why It Works

1. Every deposit starts at distance `0` with energy `K`.
2. Along any unblocked path of `d` steps, energy drops by `C` per step to `max(0, K - d * C)`.
3. Since `C >= 0`, energy never increases with distance. The largest value reaching a building comes from a shortest path.
4. Once `d * C >= K`, no building at that distance or farther gets positive energy. Every unreached building has energy `0`.
5. If fewer than `N * M` buildings receive positive energy, the answer is `Q = 0` and `P = N * M - visited`.
6. If every building receives positive energy and `C = 0`, every building gets `K`, so `Q = K` and `P = N * M`.
7. If every building receives positive energy and `C > 0`, the last non-empty BFS layer holds the minimum energy `K - d * C` and its exact count.
8. Each cell stores four direction bits in one byte (`edgeMask`), with outer borders pre-blocked. The BFS loop skips coordinate bounds checks.
9. Single-edge blocks flip bits directly. Multi-edge blocks accumulate in difference arrays (`rowDiff`, `colDiff`) and sweep once in linear time.
10. A visit counter (`currentStamp`) avoids clearing the four-megabyte visit array between cases.

The table below defines each term in the energy formula.

| Term | Meaning |
| :--- | :--- |
| `d` | Shortest unblocked step count from any deposit |
| `maxDist` | `(K - 1) div C`, the farthest distance with positive energy when `C > 0` |
| `visited` | `queueTail`, the count of buildings reached with positive energy |
| `lastLayerCount` | Number of buildings discovered at the final BFS layer |
| `Q` | `0` if `visited < N * M`, `K` if `C = 0`, else `K - currentDist * C` |

Those five terms determine the output without storing per-cell energies.

For the second sample (`K = 12`, `C = 2`, `3 x 3`, blocked `A 2 0 1` and `S 1 1 2`, deposit `(2, 0)`), the step distances and energies are:

```text
Dist grid:
Avenue 0:  2   3   4
Avenue 1:  1   2   3
Avenue 2:  0   5   4
Energy grid:
Avenue 0:  8   6   4
Avenue 1: 10   8   6
Avenue 2: 12   2   4
Min: 2 Count: 1
```

Building `(2, 1)` sits behind both walls at distance `5`, so `Q = 12 - 5 * 2 = 2` and `P = 1`.

## Code

Bulk input reads stdin once into a flat string in 64 KiB chunks.

```nim
proc readAllInput(): string =
  var inputData = newStringOfCap(readChunkBytes)
  var readChunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr(readChunk[0]), readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLength = inputData.len
    inputData.setLen(prevLength + bytesRead)
    copyMem(addr(inputData[prevLength]), addr(readChunk[0]), bytesRead)
  result = inputData
```

This loop copies bytes sequentially without per-line syscalls. It stays linear in input byte length.

The hand scanner reads non-negative integers directly from `inputData`.

```nim
proc readNextInt(inputData: string, scanPos: var int, parsedValue: var int): bool =
  let inputLength = inputData.len
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue >= firstDigitValue and byteValue <= lastDigitValue:
      break
    inc scanPos
  if scanPos >= inputLength:
    return false
  var accumulator = 0
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue < firstDigitValue or byteValue > lastDigitValue:
      break
    accumulator = accumulator * 10 + (byteValue - firstDigitValue)
    inc scanPos
  parsedValue = accumulator
  result = true
```

It skips blank lines, tabs, carriage returns, and leading zeros without allocating strings. Each byte is scanned once.

Output buffering writes answers in 256 KiB blocks.

```nim
proc appendAnswer(outputBuffer: var string, minEnergy, minCount: int) =
  outputBuffer.add $minEnergy
  outputBuffer.add ' '
  outputBuffer.add $minCount
  outputBuffer.add '\n'
  if outputBuffer.len >= flushBlockBytes:
    flushOutput(outputBuffer)
```

One `flushBlockBytes` check prevents per-line stream overhead while bounding memory. A final flush in `main` drains the tail.

Border setup clears only the active `rowCount * colCount` prefix and closes outer edges.

```nim
proc initBorders(rowCount, colCount: int) =
  let totalCells = rowCount * colCount
  zeroMem(addr(edgeMask[0]), totalCells)
  for colIndex in 0 ..< colCount:
    edgeMask[colIndex] = edgeMask[colIndex] or blockUp
    let bottomCell = totalCells - colCount + colIndex
    edgeMask[bottomCell] = edgeMask[bottomCell] or blockDown
  var rowOffset = 0
  for rowIndex in 0 ..< rowCount:
    edgeMask[rowOffset] = edgeMask[rowOffset] or blockLeft
    let rightCell = rowOffset + colCount - 1
    edgeMask[rightCell] = edgeMask[rightCell] or blockRight
    rowOffset += colCount
```

Setting the four outer wall bits handles `1 x 1` grids automatically. The loop runs in `O(N * M)` time from `zeroMem`.

Wide blocked spans use a difference sweep to keep blocking linear.

```nim
proc applyWideAvenueBlocks(rowCount, colCount: int) =
  var rowOffset = 0
  for rowIndex in 0 ..< rowCount:
    var activeCount: int32 = 0
    for colIndex in 0 ..< colCount - 1:
      let cellIndex = rowOffset + colIndex
      activeCount += rowDiff[cellIndex]
      rowDiff[cellIndex] = 0
      if activeCount > 0:
        edgeMask[cellIndex] = edgeMask[cellIndex] or blockRight
        edgeMask[cellIndex + 1] = edgeMask[cellIndex + 1] or blockLeft
    rowDiff[rowOffset + colCount - 1] = 0
    rowOffset += colCount
```

Clearing `rowDiff` inside the sweep prevents state leaks across cases. Overlapping segments cost `O(N * M)` total, not `O(B * M)`.

The layered BFS loop expands only cells that can deliver positive energy.

```nim
  while queueHead < queueTail and queueTail < totalCells and
        (consumeEnergy == 0 or currentDist < maxDist):
    let layerEnd = queueTail
    while queueHead < layerEnd:
      let cellIndex = int(bfsQueue[queueHead])
      inc queueHead
      let mask = edgeMask[cellIndex]
      if (mask and blockRight) == 0'u8:
        let nextCell = cellIndex + 1
        if visitStamp[nextCell] != stamp:
          visitStamp[nextCell] = stamp
          bfsQueue[queueTail] = int32(nextCell)
          inc queueTail
      if (mask and blockLeft) == 0'u8:
        let nextCell = cellIndex - 1
        if visitStamp[nextCell] != stamp:
          visitStamp[nextCell] = stamp
          bfsQueue[queueTail] = int32(nextCell)
          inc queueTail
      if (mask and blockDown) == 0'u8:
        let nextCell = cellIndex + colCount
        if visitStamp[nextCell] != stamp:
          visitStamp[nextCell] = stamp
          bfsQueue[queueTail] = int32(nextCell)
          inc queueTail
      if (mask and blockUp) == 0'u8:
        let nextCell = cellIndex - colCount
        if visitStamp[nextCell] != stamp:
          visitStamp[nextCell] = stamp
          bfsQueue[queueTail] = int32(nextCell)
          inc queueTail
    if queueTail > layerEnd:
      inc currentDist
      lastLayerCount = queueTail - layerEnd
```

Stopping when `queueTail == totalCells` or `currentDist == maxDist` cuts wasted expansion. Checking one byte `mask` replaces four coordinate bounds checks.

## Complexity

The table below gives time and space cost per phase for one case of size `N * M` with `B` blocks and `D` deposits.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input scan | `O(input bytes)` | `O(input bytes)` |
| Border and block setup | `O(N * M + B)` | `O(N * M)` |
| Multi-source BFS | `O(N * M + D)` | `O(N * M)` |
| Output buffering | `O(output bytes)` | `O(1)` |
| Total per case | `O(N * M + B + D)` | `O(N * M)` |

When `K = 0` or no deposit exists, border setup and BFS are skipped entirely, leaving `O(B + D)`.

Overall time is `O(N * M + B + D)` per case and space is `O(N * M)` (about 9 MB without wide spans, 17 MB with them). A naive heap-based simulation costs `O((N * M) log (N * M))` per case and allocates priority-queue nodes across the entire grid.
