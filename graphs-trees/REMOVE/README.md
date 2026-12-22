# REMOVE — Help the Airline Company (SPOJ)

https://www.spoj.com/problems/REMOVE/

## Problem

You have `N` cities where every pair shares a direct two-way flight route.
You may delete one route at a time when that route lies on a current four-city cycle (four distinct cities connected in a loop).
Delete routes step by step until `N` routes remain.

Input contains a single integer `N`.
Output one line per deleted route with four space-separated city numbers `A B C D`, meaning route `AB` is deleted through cycle `A-B-C-D-A`.

This table lists the constraints and judge limits.

| Item | Value |
| --- | --- |
| Cities `N` | `4 <= N <= 2000` |
| Initial routes | `N * (N - 1) / 2` |
| Deleted routes | `N * (N - 3) / 2` |
| Final routes | `N` |
| Time limit | 1000 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

Any valid deletion sequence of length `N * (N - 3) / 2` satisfies the judge.

Sample input:

```
4
```

Sample output:

```
2 3 1 4
3 4 2 1
```

## Idea

The plan works like a hub-and-spoke airline that keeps one central hub, every spoke, and one extra route between two outer cities.
City `1` acts as the hub, keeping all routes `(1, i)` for `2 <= i <= N` plus route `(2, N)`.
Every other route gets removed through a short four-city loop that borrows the hub routes.

Each deletion takes constant time using preformatted city digit strings and a fixed output buffer.
A naive search over the graph scans vertices and checks an adjacency matrix for every removed route.
Fixing the target graph removes the search and cuts memory down to one small buffer.

## Why It Works

1. The kept graph contains `N - 1` hub routes `(1, i)` for `2 <= i <= N` plus one extra route `(2, N)`.
   That gives `N` kept routes total.
2. In Phase 1, iterate `firstCity` from `3` to `N - 1` and `secondCity` from `firstCity + 1` to `N`.
   Delete `(firstCity, secondCity)` using cycle `firstCity secondCity 1 2`.
3. All four cities in Phase 1 are distinct because `1 < 2 < firstCity < secondCity <= N`.
   Routes `(secondCity, 1)` and `(1, 2)` are always kept, route `(2, firstCity)` waits until Phase 2, and `(firstCity, secondCity)` disappears now.
4. In Phase 2, iterate `secondCity` from `3` to `N - 1`.
   Delete `(2, secondCity)` using cycle `2 secondCity 1 N`.
5. All four cities in Phase 2 are distinct because `1 < 2 < secondCity < N`.
   Routes `(secondCity, 1)`, `(1, N)`, and `(N, 2)` are always kept, and `(2, secondCity)` disappears now.
6. Phase 1 removes `(N - 2) * (N - 3) / 2` routes and Phase 2 removes `N - 3` routes.
   Their sum equals `N * (N - 3) / 2`, leaving exactly `N` routes.

This table defines the terms in the two deletion phases.

| Term | Meaning |
| --- | --- |
| `cityCount` | Total number of cities `N` |
| `firstCity` | Lower endpoint in a Phase 1 pair (`3 <= firstCity <= N - 1`) |
| `secondCity` | Upper endpoint in Phase 1 or non-hub endpoint in Phase 2 |
| `citySuffix[c]` | Prebuilt byte sequence `"<c> 1 2\n"` for city `c` |
| `outputBuffer` | Fixed byte buffer flushed in `256 KiB` blocks |

Every line in Phase 1 reuses the prebuilt `"<c> 1 2\n"` ending without converting integers again.

This table traces every deletion produced by the program for `N = 5` (10 initial routes, 5 kept routes).

| Step | Output line | Deleted route | Four-city cycle | Routes left |
| --- | --- | --- | --- | --- |
| 1 | `3 4 1 2` | `(3, 4)` | `3-4-1-2-3` | 9 |
| 2 | `3 5 1 2` | `(3, 5)` | `3-5-1-2-3` | 8 |
| 3 | `4 5 1 2` | `(4, 5)` | `4-5-1-2-4` | 7 |
| 4 | `2 3 1 5` | `(2, 3)` | `2-3-1-5-2` | 6 |
| 5 | `2 4 1 5` | `(2, 4)` | `2-4-1-5-2` | 5 |

The final kept routes for `N = 5` are `(1, 2)`, `(1, 3)`, `(1, 4)`, `(1, 5)`, and `(2, 5)`.

## Code

Shared constants and the hand integer scanner for reading `cityCount`:

```nim
const
  maxCities = 2000
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48

proc readNextInt(inputData: string; scanPos: var int): int =
  let totalLen = inputData.len
  while scanPos < totalLen and inputData[scanPos] <= ' ':
    inc scanPos
  var value = 0
  while scanPos < totalLen and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    value = value * 10 + (int(inputData[scanPos]) - firstDigitValue)
    inc scanPos
  return value
```

The scanner skips leading spaces, tabs, blank lines, and carriage returns before parsing digits.
Because `N` stays between `4` and `2000`, the scanner handles positive digits in linear time with zero token allocations.

Precomputing the `"<city> 1 2\n"` byte pattern for every city ID:

```nim
  if cityCount < 4:
    return
  var citySuffix: array[maxCities + 1, array[10, char]]
  var citySuffixLen: array[maxCities + 1, int]
  var digitScratch: array[4, char]
  for city in 1 .. cityCount:
    var remaining = city
    var digitCount = 0
    while remaining > 0:
      digitScratch[digitCount] = char(firstDigitValue + (remaining mod 10))
      remaining = remaining div 10
      inc digitCount
    for pos in 0 ..< digitCount:
      citySuffix[city][pos] = digitScratch[digitCount - 1 - pos]
    citySuffix[city][digitCount] = ' '
    citySuffix[city][digitCount + 1] = '1'
    citySuffix[city][digitCount + 2] = ' '
    citySuffix[city][digitCount + 3] = '2'
    citySuffix[city][digitCount + 4] = '\n'
    citySuffixLen[city] = digitCount + 5
```

This table builds each city label once before the nested output loop starts.
The guard exits cleanly if an input falls below `4`.
Building the table takes `O(N log N)` time, bounded by `2000 * 4` digit writes.

Phase 1 removes every route `(firstCity, secondCity)` with `3 <= firstCity < secondCity <= N`:

```nim
  for firstCity in 3 .. cityCount - 1:
    let prefixLen = citySuffixLen[firstCity] - 4
    var prefix: array[5, char]
    copyMem(addr prefix[0], addr citySuffix[firstCity][0], prefixLen)
    for secondCity in firstCity + 1 .. cityCount:
      let suffixLen = citySuffixLen[secondCity]
      copyMem(addr outputBuffer[bufferPos], addr prefix[0], prefixLen)
      bufferPos += prefixLen
      copyMem(addr outputBuffer[bufferPos], addr citySuffix[secondCity][0], suffixLen)
      bufferPos += suffixLen
      if bufferPos >= flushBlockBytes:
        discard stdout.writeBuffer(addr outputBuffer[0], bufferPos)
        bufferPos = 0
```

Subtracting `4` trims `"1 2\n"` so `prefix` holds `"<firstCity> "`.
Each inner step copies at most `14` bytes into `outputBuffer`, which keeps `64` spare bytes past `flushBlockBytes` to prevent overflow.
Phase 1 runs `(N - 2) * (N - 3) / 2` iterations at `O(1)` work per line.

Phase 2 removes every route `(2, secondCity)` with `3 <= secondCity <= N - 1` and flushes leftover bytes:

```nim
  let lastLen = citySuffixLen[cityCount] - 5
  for secondCity in 3 .. cityCount - 1:
    outputBuffer[bufferPos] = '2'
    outputBuffer[bufferPos + 1] = ' '
    bufferPos += 2
    let midLen = citySuffixLen[secondCity] - 4
    copyMem(addr outputBuffer[bufferPos], addr citySuffix[secondCity][0], midLen)
    bufferPos += midLen
    outputBuffer[bufferPos] = '1'
    outputBuffer[bufferPos + 1] = ' '
    bufferPos += 2
    copyMem(addr outputBuffer[bufferPos], addr citySuffix[cityCount][0], lastLen)
    bufferPos += lastLen
    outputBuffer[bufferPos] = '\n'
    inc bufferPos
    if bufferPos >= flushBlockBytes:
      discard stdout.writeBuffer(addr outputBuffer[0], bufferPos)
      bufferPos = 0

  if bufferPos > 0:
    discard stdout.writeBuffer(addr outputBuffer[0], bufferPos)
```

Subtracting `5` trims `" 1 2\n"` so the final city digits copy verbatim without extra formatting.
The trailing check flushes any partial block smaller than `flushBlockBytes`.
Phase 2 runs `N - 3` iterations at `O(1)` work per line.

Input driver collecting standard input once before calling `solve`:

```nim
proc main() =
  var inputData = ""
  var inputLine = ""
  while readLine(stdin, inputLine):
    inputData.add inputLine
    inputData.add ' '
  var scanPos = 0
  let cityCount = readNextInt(inputData, scanPos)
  solve(cityCount)

main()
```

Appending a space between lines keeps separate lines distinct during scanning.
The driver calls `solve` once and holds zero graph structures.

## Complexity

This table gives time and space cost for each phase and the whole program.

| Phase | Time | Space |
| --- | --- | --- |
| Read and parse input | `O(input bytes)` | `O(input bytes)` |
| Precompute city strings | `O(N)` (at most 4 digits each) | `O(N)` (about 24 KB) |
| Phase 1 deletion output | `O(N^2)` | `O(1)` extra (256 KiB buffer) |
| Phase 2 deletion output | `O(N)` | `O(1)` extra (256 KiB buffer) |
| Total | `O(N^2)` | `O(N)` |

At `N = 2000`, the output contains `1,997,000` lines, so `O(N^2)` matches the required output size.

A naive graph search checks candidate four-cycles in an `N x N` adjacency matrix and takes up to `O(N^3)` or `O(N^4)` time with `O(N^2)` memory.
Precomputing city digit endings and writing one fixed buffer hits the optimal `O(N^2)` time bound with linear memory.
