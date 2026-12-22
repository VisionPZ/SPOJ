# MYQ9 — Divide And Conquer (SPOJ)

https://www.spoj.com/problems/MYQ9/

## Problem

A country starts with city 1 and adds cities 2 through `n` one at a time.
Each new city connects to existing cities using one helper city `c` and a link rule `x`.
We must bomb the fewest cities so that no two surviving cities share a direct link.

Input begins with `t`, the number of test cases.
Each case gives `n`, followed by `n - 1` lines containing `x` and `c` for city `i + 1`.

Type `1` links only to `c`.
Type `2` links to all neighbors of `c`, and type `3` adds a link to `c` too.

Output prints one integer per test case: the minimum number of cities to bomb.

This table lists the input bounds and judge limits.

| Parameter | Limit |
| :--- | :--- |
| Test cases (`t`) | `1 <= t <= 10` |
| Cities per case (`n`) | `1 <= n <= 10000` |
| Link rule (`x`) | `1`, `2`, or `3` |
| Helper city (`c`) | `1 <= c <= i` |
| Time limit | `1s-3s` |
| Memory limit | `1536MB` |
| Source limit | `50000B` |

The sample input and output appear verbatim below.

```text
2
2
1 1
3
1 1
3 1
```

```text
1
2
```

## Idea

Fold the build history backward like closing nested folders into one summary folder.
Bombing the fewest cities leaves the largest independent set (a group with no direct links inside it).
We store two integers per city: `skipBest` (no boundary city kept) and `takeBest` (at least one boundary city kept).

Each reverse merge updates the helper city in constant time.
A general solver for largest independent set tries exponential subsets, which times out for `n = 10000`.
Reversing the exact construction order solves each case in linear time without building the graph.

## Why It Works

Each surviving city `u` represents a disjoint bag of original cities merged into it.
Every city inside the bag is either internal (no edges outside the bag) or boundary (linked to all current neighbors of `u`).
Initially, each city is its own bag with `skipBest[u] = 0` and `takeBest[u] = 1`.

1. For type `1` (pendant), city `v` links only to `c`, so `v`'s bag becomes internal after merging into `c`.
2. For type `2` (false twin), `v` and `c` share neighbors with no edge between them, so both can be kept.
3. For type `3` (true twin), `v` and `c` share neighbors and share an edge, so at most one boundary stays.

This table gives the exact update when merging `v` into helper `c`.

| Rule (`x`) | New `skipBest[c]` | New `takeBest[c]` |
| :--- | :--- | :--- |
| `1` (pendant) | `helperSkip + max(childSkip, childTake)` | `helperTake + childSkip` |
| `2` (false twin) | `helperSkip + childSkip` | `max(helperTake + max(childSkip, childTake), helperSkip + childTake)` |
| `3` (true twin) | `helperSkip + childSkip` | `max(helperTake + childSkip, helperSkip + childTake)` |

After folding down to city `1`, the answer is `cityCount - max(skipBest[1], takeBest[1])`.

This example traces `n = 5` with operations `(1, 1)`, `(1, 1)`, `(2, 1)`, and `(3, 2)`.

| Step | Operation | Updated helper state |
| :--- | :--- | :--- |
| Start | All cities alone | `skipBest[u] = 0`, `takeBest[u] = 1` for `u = 1..5` |
| `v = 5` | `x = 3, c = 2` | `skipBest[2] = 0`, `takeBest[2] = 1` |
| `v = 4` | `x = 2, c = 1` | `skipBest[1] = 0`, `takeBest[1] = 2` |
| `v = 3` | `x = 1, c = 1` | `skipBest[1] = 1`, `takeBest[1] = 2` |
| `v = 2` | `x = 1, c = 1` | `skipBest[1] = 2`, `takeBest[1] = 2` |

The largest independent set has size `2`, so the minimum bombed count is `5 - 2 = 3`.

## Code

The program reads all input into one buffer and parses non-negative integers without token splitting.

```nim
proc readAllInput(): string =
  result = newStringOfCap(1 shl 20)
  var chunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr chunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLen = result.len
    result.setLen(prevLen + bytesRead)
    copyMem(addr result[prevLen], addr chunk[0], bytesRead)

proc nextInt(inputData: string, scanPos: var int): int =
  let inputLength = inputData.len
  while scanPos < inputLength and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < inputLength and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  return value
```

`readAllInput` loads stdin in 64 KiB chunks and handles missing trailing newlines.
`nextInt` skips spaces, tabs, blank lines, and carriage returns while parsing digits directly.
The problem allows only positive integers, so no sign check is needed.

The reverse fold applies the three merge rules to arrays sized once outside the test loop.

```nim
    for cityIdx in countdown(cityCount, 2):
      let linkType = opTypes[cityIdx]
      let helperIdx = int(helperCities[cityIdx])
      let childSkip = skipBest[cityIdx]
      let childTake = takeBest[cityIdx]
      let helperSkip = skipBest[helperIdx]
      let helperTake = takeBest[helperIdx]
      if linkType == linkPendant:
        let childBest = if childSkip > childTake: childSkip else: childTake
        skipBest[helperIdx] = helperSkip + childBest
        takeBest[helperIdx] = helperTake + childSkip
      elif linkType == linkFalseTwin:
        skipBest[helperIdx] = helperSkip + childSkip
        let childBest = if childSkip > childTake: childSkip else: childTake
        let keepHelper = helperTake + childBest
        let keepChild = helperSkip + childTake
        takeBest[helperIdx] = if keepHelper > keepChild: keepHelper else: keepChild
      else:
        skipBest[helperIdx] = helperSkip + childSkip
        let keepHelper = helperTake + childSkip
        let keepChild = helperSkip + childTake
        takeBest[helperIdx] = if keepHelper > keepChild: keepHelper else: keepChild
```

The loop runs from `cityCount` down to `2`, so every later city already merged into its helper.
Reading `childSkip`, `childTake`, `helperSkip`, and `helperTake` first prevents updating a value before its paired rule reads it.
Each iteration does constant arithmetic work.

The output stage subtracts the best independent set size from `cityCount` and writes into one buffered string.

```nim
    let maxIndependent = if skipBest[1] > takeBest[1]: skipBest[1] else: takeBest[1]
    let bombedCount = cityCount - int(maxIndependent)
    outputBuffer.add($bombedCount)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)

  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
```

`outputBuffer` flushes at 256 KiB blocks and once at the end.
`setLen(0)` reuses the same buffer across flushes without extra allocations.
All counts fit safely inside 32-bit signed integers because `cityCount <= 10000`.

## Complexity

Each phase runs in linear time with linear memory.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Bulk read and scan | `O(t * n)` | `O(input bytes)` |
| Reverse DP fold | `O(n)` per case | `O(n)` |
| Output buffer | `O(t)` | `O(1)` |
| Total | `O(t * n)` | `O(input bytes + n)` |

With `t <= 10` and `n <= 10000`, the reverse fold does under `10^5` steps total.
A general independent-set search takes exponential `O(2^n)` time, and an explicit adjacency matrix needs `O(n^2)` memory.
Linear reverse folding keeps both time and memory tiny.
