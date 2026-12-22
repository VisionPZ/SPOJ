# SPWORLD — Korra in the Spirit World (SPOJ)

https://www.spoj.com/problems/SPWORLD/

## Problem

Two players share a set of independent polygons described by their side counts. On each turn, a player cuts one polygon along a non-adjacent diagonal into two coprime polygons (greatest common divisor 1). The player with no legal cut loses, and the task asks who wins under best play.

Input starts with `T`, the number of test cases. Each test case holds `N`, the polygon count, followed by `N` side counts. Output `Aang` if the first player wins, or `Korra` otherwise, one answer per line.

This table lists the stated input bounds and judge limits.

| Parameter | Bound or Limit |
| :--- | :--- |
| Test cases `T` | `T <= 15` |
| Polygons per case `N` | `N <= 7` |
| Sides per polygon | `3 <= sides <= 1000` |
| Time limit | 1000 ms |
| Memory limit | 1536 MB |
| Source limit | 50000 bytes |

A single valid input file is at most 558 bytes and its output is at most 90 bytes.

Sample input:

```text
2
3 5 6 7
2 6 7
```

Sample output:

```text
Aang
Korra
```

## Idea

Treat the game like slicing paper shapes along a crease. Each cut replaces one polygon with two independent smaller polygons. Sprague-Grundy theory (which maps each shape to a Nim heap size) reduces the board to one XOR sum.

A diagonal cut splits an `s`-gon into `x`- and `y`-gons. The halves satisfy `x+y = s+2`, `x >= 3`, `y >= 3`, and `gcd(x, y) = 1`.

Those Grundy values follow a modulo-3 rule: `g(s) = (s+2) mod 3` for `s >= 3`, except `g(3) = g(6) = g(12) = 0`. That formula costs `O(1)` time per polygon instead of scanning splits in a DP table.

Each polygon maps straight to its Grundy value, and the XOR of all `N` values decides the winner.

## Why It Works

1. A non-adjacent diagonal splits the `s` edges into two arcs of length at least 2. The cut edge adds one side to each half, so `x >= 3`, `y >= 3`, and `x+y = s+2`.
2. The two new polygons move independently, so Sprague-Grundy gives `g(s) = mex({ g(x) xor g(y) })` over legal coprime pairs `(x, y)`. Here `mex` means the smallest missing non-negative integer.
3. A board of `N` polygons has value `nimSum = g(s_1) xor ... xor g(s_N)`. `Aang` wins if `nimSum != 0`, and `Korra` wins if `nimSum == 0`.
4. By induction, `g(s) = (s+2) mod 3` for all `s >= 3` except `{3, 6, 12}`, where `g(s) = 0`. Coprime halves cannot both be multiples of 3, blocking each class's own residue from the XOR set.
5. For `s = 12` (`x+y = 14`), the only coprime splits are `(3, 11)` and `(5, 9)`, giving XORs `1` and `3`. Thus `g(12) = 0`, while every `s >= 13` reaches all needed smaller XOR values.

This table names each term in the reduction.

| Term | Meaning |
| :--- | :--- |
| `s` | Side count of one polygon (`s >= 3`) |
| `x, y` | Side counts of the two cut halves (`x + y = s + 2`, `gcd(x, y) = 1`) |
| `g(s)` | Grundy value of a single `s`-gon |
| `mex(S)` | Smallest non-negative integer not in set `S` |
| `nimSum` | Bitwise XOR of `g(s)` across all `N` polygons in a case |

Every term maps directly to one integer operation in the final loop.

This script-generated table lists legal coprime splits and Grundy values for `s = 3` through `15`.

| `s` | `s + 2` | Legal splits `(x, y) -> g(x)^g(y)` | `g(s)` | `(s + 2) mod 3` |
| ---: | ---: | :--- | ---: | ---: |
| 3 | 5 | none | 0 | 2 |
| 4 | 6 | none | 0 | 0 |
| 5 | 7 | `(3,4)->0^0=0` | 1 | 1 |
| 6 | 8 | `(3,5)->0^1=1` | 0 | 2 |
| 7 | 9 | `(4,5)->0^1=1` | 0 | 0 |
| 8 | 10 | `(3,7)->0^0=0` | 1 | 1 |
| 9 | 11 | `(3,8)->0^1=1, (4,7)->0^0=0, (5,6)->1^0=1` | 2 | 2 |
| 10 | 12 | `(5,7)->1^0=1` | 0 | 0 |
| 11 | 13 | `(3,10)->0^0=0, (4,9)->0^2=2, (5,8)->1^1=0, (6,7)->0^0=0` | 1 | 1 |
| 12 | 14 | `(3,11)->0^1=1, (5,9)->1^2=3` | 0 | 2 |
| 13 | 15 | `(4,11)->0^1=1, (7,8)->0^1=1` | 0 | 0 |
| 14 | 16 | `(3,13)->0^0=0, (5,11)->1^1=0, (7,9)->0^2=2` | 1 | 1 |
| 15 | 17 | `(3,14)->0^1=1, (4,13)->0^0=0, (5,12)->1^0=1, (6,11)->0^1=1, (7,10)->0^0=0, (8,9)->1^2=3` | 2 | 2 |

The only mismatches in this range are `3`, `6`, and `12`, where the table reports `0` instead of `2`.

On the sample, case 1 has `[5, 6, 7]` giving `1 xor 0 xor 0 = 1`, so `Aang` wins. Case 2 has `[6, 7]` giving `0 xor 0 = 0`, so `Korra` wins.

## Code

Compiler pragmas and shared buffer constants:

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  flushBlockBytes = 1 shl 18
  firstDigitValue = 48
```

This disables runtime checks on the judge build and enables C optimization. `flushBlockBytes` caps the output buffer at 256 KiB before writing.

Hand-written unsigned integer scanner:

```nim
proc readNextInt(inputData: string, scanPos: var int, parsedValue: var int): bool =
  let dataLength = inputData.len
  while scanPos < dataLength:
    let byteValue = int(inputData[scanPos]) - firstDigitValue
    if byteValue >= 0 and byteValue <= 9:
      break
    inc scanPos
  if scanPos >= dataLength:
    return false
  var accumulator = 0
  while scanPos < dataLength:
    let byteValue = int(inputData[scanPos]) - firstDigitValue
    if byteValue < 0 or byteValue > 9:
      break
    accumulator = accumulator * 10 + byteValue
    inc scanPos
  parsedValue = accumulator
  return true
```

`scanPos` advances once across `inputData`, skipping blank lines, tabs, spaces, and carriage returns. It parses digits without allocating strings and returns `false` at EOF.

Closed-form Grundy value for one polygon:

```nim
proc polygonGrundy(sideCount: int): int =
  if sideCount == 3 or sideCount == 6 or sideCount == 12:
    return 0
  return (sideCount + 2) mod 3
```

The branch handles the three exceptions where `g(s)` drops from `2` to `0`. Every other polygon returns `(sideCount + 2) mod 3` in constant time.

Bulk input read:

```nim
var inputData = newStringOfCap(1 shl 12)
var inputLine = newStringOfCap(1 shl 8)
while readLine(stdin, inputLine):
  inputData.add(inputLine)
  inputData.add('\n')
```

All input lines append into one `inputData` string before scanning starts. Adding `'\n'` preserves token boundaries even when the last line has no newline.

Per-case XOR loop and buffered output:

```nim
var outputBuffer = newStringOfCap(flushBlockBytes)
var scanPos = 0
var caseCount = 0

if readNextInt(inputData, scanPos, caseCount):
  for caseIndex in 0 ..< caseCount:
    var polygonCount = 0
    if not readNextInt(inputData, scanPos, polygonCount):
      break
    var nimSum = 0
    for polygonIndex in 0 ..< polygonCount:
      var sideCount = 0
      if not readNextInt(inputData, scanPos, sideCount):
        break
      nimSum = nimSum xor polygonGrundy(sideCount)
    if nimSum != 0:
      outputBuffer.add("Aang\n")
    else:
      outputBuffer.add("Korra\n")
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)

if outputBuffer.len > 0:
  stdout.write(outputBuffer)
```

Each case resets `nimSum` to `0`, XORs `polygonCount` Grundy values, and appends one winner line to `outputBuffer`. The buffer flushes at 256 KiB and once more after the loop.

## Complexity

Let `S` be the input byte length, `T` the case count, `N` the polygons per case, and `M` the maximum side count.

This table breaks down time and space by phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Bulk input read | `O(S)` | `O(S)` |
| Scanning and XOR evaluation | `O(T * N)` | `O(1)` |
| Buffered output write | `O(T)` | `O(T)` capped at 256 KiB |
| Total | `O(S + T * N)` | `O(S)` |

The entire program runs in linear time over the input with no dynamic programming table.

A naive dynamic programming table evaluates all coprime splits up to `M`, costing `O(M^2 log M)` time and `O(M)` memory. The closed-form rule skips that precomputation completely and answers every polygon in `O(1)`.
