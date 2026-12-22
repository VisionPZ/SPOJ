# INS14D — Digo Needs Guns (SPOJ)

https://www.spoj.com/problems/INS14D/

## Problem

Given the number of sides `n` of a simple polygon room, find the minimum number of corner-mounted guards needed to watch the interior of every possible `n`-sided simple polygon. Guards rotate 360 degrees at corners and cannot see through walls.

Input starts with `T`, the number of test cases. Next come `T` integers `n`, one per query.

For each `n`, print one integer: the worst-case minimum guard count.

The table lists the stated bounds and judge limits.

| Parameter | Limit |
| --- | --- |
| Test cases `T` | `1 <= T <= 1000000` |
| Sides `n` | `3 <= n <= 1000000000` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The full input can exceed 11 MB across one million queries.

Sample input:

```text
1
4
```

Sample output:

```text
1
```

## Idea

The Art Gallery Theorem answers this directly: picture slicing any polygon into triangles and assigning each corner one of three colors so every triangle holds all three. At least one color appears at most `floor(n / 3)` times, and placing guards on that color watches every triangle. A comb-shaped polygon with `floor(n / 3)` spikes forces that exact count, so the answer is always `floor(n / 3)` in constant time per query.

Building polygons or running visibility checks fails for `n <= 10^9` and `T <= 10^6`. Buffered integer division solves one million queries in a single streaming pass.

## Why It Works

1. Every simple polygon with `n >= 3` corners can be partitioned into `n - 2` non-overlapping triangles using non-crossing diagonals.
2. The dual graph of a triangulation (triangles connected across shared diagonals) is a tree, so the vertices can always be 3-colored so every triangle contains all three colors.
3. Since the three color classes partition `n` corners, the smallest color class has at most `floor(n / 3)` corners (pigeonhole principle).
4. Each triangle is convex, so a guard at its corner of the chosen color sees the entire triangle; together they watch the entire room.
5. For any `n = 3k + r` (`r` in `{0, 1, 2}`), a comb polygon with `k` narrow spikes has `k` tips that cannot be seen by any single shared corner. Any guard set needs at least `k = floor(n / 3)` guards.

The table maps each mathematical term to its program role.

| Math term | Role | Program name |
| --- | --- | --- |
| Corner count `n` | Polygon wall count | `wallCount` |
| Minimum worst-case guards | `floor(n / 3)` | `wallCount div 3` |
| Input byte chunk | 1 MiB stream buffer | `inputBuf` |
| Output byte chunk | 256 KiB buffered output | `outputBuf` |

Each query streams in, divides by three, and formats digits directly into `outputBuf`.

The table walks through five representative inputs.

| `n` | Spikes `k` | Remainder `n mod 3` | `floor(n / 3)` | Output |
| ---: | ---: | ---: | ---: | ---: |
| `3` | `1` | `0` | `1` | `1` |
| `4` | `1` | `1` | `1` | `1` |
| `5` | `1` | `2` | `1` | `1` |
| `6` | `2` | `0` | `2` | `2` |
| `1000000000` | `333333333` | `1` | `333333333` | `333333333` |

**Guard notes:** `inputBuf` skips spaces, tabs, carriage returns, and blank lines while parsing integers across buffer refills. `outputBuf` carries 24 extra guard bytes so writing any answer plus a newline stays inside the array bounds without per-digit checks.

## Code

Bulk input scanner:
Refills `inputBuf` in 1 MiB chunks and parses non-negative integers while skipping whitespace and handling EOF inside a token.

```nim
proc readNextInt(): int {.inline.} =
  var currentChar = '\0'
  while true:
    if inputPos >= inputLen:
      if not refillInput():
        return -1
    currentChar = inputBuf[inputPos]
    inc inputPos
    if currentChar > ' ':
      break
  if currentChar < '0' or currentChar > '9':
    return -1
  var value = 0
  while currentChar >= '0' and currentChar <= '9':
    value = value * 10 + (ord(currentChar) - firstDigitCode)
    if inputPos >= inputLen:
      if not refillInput():
        break
    currentChar = inputBuf[inputPos]
    inc inputPos
  result = value
```

Buffered two-digit integer writer:
Formats answers with a 200-byte digit-pair table directly into `outputBuf` and flushes once `outputPos` reaches 256 KiB.

```nim
proc writeIntLine(value: int) {.inline.} =
  if outputPos >= outputBufSize:
    flushOutput()
  if value < 10:
    outputBuf[outputPos] = chr(firstDigitCode + value)
    outputBuf[outputPos + 1] = '\n'
    outputPos += 2
    return
  var digitScratch: array[maxDigits, char]
  var remaining = value
  var writeIdx = maxDigits
  while remaining >= 100:
    let pairOffset = (remaining mod 100) shl 1
    remaining = remaining div 100
    writeIdx -= 2
    digitScratch[writeIdx] = digitPairs[pairOffset]
    digitScratch[writeIdx + 1] = digitPairs[pairOffset + 1]
  if remaining >= 10:
    let pairOffset = remaining shl 1
    writeIdx -= 2
    digitScratch[writeIdx] = digitPairs[pairOffset]
    digitScratch[writeIdx + 1] = digitPairs[pairOffset + 1]
  else:
    dec writeIdx
    digitScratch[writeIdx] = chr(firstDigitCode + remaining)
  let digitLen = maxDigits - writeIdx
  copyMem(addr outputBuf[outputPos], addr digitScratch[writeIdx], digitLen)
  outputPos += digitLen
  outputBuf[outputPos] = '\n'
  inc outputPos
```

Main streaming loop:
Reads `caseCount`, outputs `wallCount div 3` for each query, and flushes remaining buffered bytes once at exit.

```nim
proc main() =
  let caseCount = readNextInt()
  for caseIdx in 0 ..< caseCount:
    let wallCount = readNextInt()
    if wallCount < 0:
      break
    writeIntLine(wallCount div 3)
  flushOutput()
```

## Complexity

Let `T` be the query count (`T <= 10^6`) and `B` be the total input byte count (`B <= 1.1 × 10^7`).

The table breaks down time and space by phase.

| Phase | Time | Space |
| --- | --- | --- |
| Bulk input reading and parsing | `O(B)` | `O(1)` (`1 MiB` buffer) |
| Guard bound computation | `O(T)` | `O(1)` |
| Two-digit formatting and output | `O(B)` | `O(1)` (`256 KiB` buffer) |
| Total | `O(B)` | `O(1)` |

Geometric triangulation or visibility search takes superlinear time per polygon and cannot run for `n = 10^9`, while the closed form runs in linear I/O time and constant memory.
