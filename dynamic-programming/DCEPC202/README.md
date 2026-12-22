# DCEPC202 — Unique Paths (SPOJ)

https://www.spoj.com/problems/DCEPC202/

## Problem

A corridor has length `n` and width `5`, indexed from `(0, 0)` to `(n-1, 4)`. Students walk from `(0, 0)` to `(n-1, 4)` along shortest paths using right and up steps. Five tiles are broken: `(0, 2)`, `(n/2, 0)`, `(n/2, 2)`, `(n/2, 4)`, and `(n-1, 2)`.

Input starts with `T`, followed by `T` integers `K`. For each `K`, output the minimum length `n` that yields at least `K` distinct shortest paths.

The table lists the statement bounds and judge limits.

| Parameter | Constraint |
| --- | --- |
| `T` | `1 <= T <= 10` |
| `K` | `2 <= K <= 10^18` |
| `n` (statement note) | `4 <= n <= 10000` |
| Time / Memory / Source | `2 s` / `1536 MB` / `50000 B` |

The note states `4 <= n <= 10000`, which covers `K <= 208374941675000`. The solver searches up to `n = 100000` so values up to `10^18` also work.

Sample input:

```text
2
2
9
```

Sample output:

```text
4
6
```

## Idea

Every shortest path must cross column `m = n div 2` through either `(m, 1)` or `(m, 3)`. The other three tiles in column `m` are broken, so these two gates partition all valid paths.

This yields a closed-form polynomial `f(n)` that increases strictly for `n >= 4`. Binary search finds the smallest `n` with `f(n) >= K` in constant time.

## Why It Works

1. A shortest path takes `n - 1` right steps and `4` up steps, never moving left or down.
2. In column `m = n div 2`, tiles `(m, 0)`, `(m, 2)`, and `(m, 4)` are broken.
3. A path crossing `(m, 1)` must enter from `(m-1, 1)` and exit to `(m+1, 1)`.
4. A path crossing `(m, 3)` must enter from `(m-1, 3)` and exit to `(m+1, 3)`.
5. Let `r = n - 1 - m`; paths through `(m, 1)` count `m * (C(r+2, 3) - r)`.
6. By symmetry, paths through `(m, 3)` count `(C(m+2, 3) - m) * r`.
7. For even `n = 2k`, the sum simplifies to `k * (k - 1) * (k^2 + 2k - 5) / 3`.
8. For odd `n = 2k + 1`, the sum simplifies to `k^2 * (k - 1) * (k + 4) / 3`.
9. Dividing the factor divisible by `3` before multiplying keeps every intermediate below `high(int64)`.

The table maps each formula term to its geometric role.

| Term | Meaning |
| --- | --- |
| `m = n div 2` | Broken middle column index |
| `r = n - 1 - m` | Number of columns to the right of column `m` |
| `C(r+2, 3) - r` | Paths from `(m+1, 1)` to `(n-1, 4)` avoiding `(n-1, 2)` |
| `C(m+2, 3) - m` | Paths from `(0, 0)` to `(m-1, 3)` avoiding `(0, 2)` |

Worked values near the sample cases:

| `n` | `m` | `r` | Via `(m, 1)` | Via `(m, 3)` | Total `f(n)` |
| --- | --- | --- | --- | --- | --- |
| `4` | `2` | `1` | `0` | `2` | `2` |
| `5` | `2` | `2` | `4` | `4` | `8` |
| `6` | `3` | `2` | `6` | `14` | `20` |

For `K = 2`, the first length reaching `2` is `4`. For `K = 9`, `f(5) = 8 < 9` and `f(6) = 20 >= 9`, so the answer is `6`.

## Code

Exact arithmetic in `countShortestPaths` avoids floating-point rounding near `10^18` and prevents 64-bit overflow.

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  MinCorridor = 4'i64
  MaxCorridor = 100000'i64
  ReadChunkSize = 1 shl 16
  OutBufferSize = 1 shl 18

var
  rawInput: seq[char] = @[]
  inputPos = 0
  readChunk: array[ReadChunkSize, char]
  outBuffer: array[OutBufferSize, char]
  outPos = 0

proc loadAllInput() =
  while true:
    let bytesRead = readBuffer(stdin, addr readChunk[0], ReadChunkSize)
    if bytesRead <= 0:
      break
    let prevLen = rawInput.len
    rawInput.setLen(prevLen + bytesRead)
    copyMem(addr rawInput[prevLen], addr readChunk[0], bytesRead)

proc readNextInt64(value: var int64): bool =
  let totalLen = rawInput.len
  while inputPos < totalLen and ord(rawInput[inputPos]) <= ord(' '):
    inc(inputPos)
  if inputPos >= totalLen:
    return false
  var acc = 0'i64
  while inputPos < totalLen:
    let ch = rawInput[inputPos]
    if ch < '0' or ch > '9':
      break
    acc = acc * 10'i64 + int64(ord(ch) - ord('0'))
    inc(inputPos)
  value = acc
  return true

proc flushOutput() =
  var sent = 0
  while sent < outPos:
    let written = writeBuffer(stdout, addr outBuffer[sent], outPos - sent)
    if written <= 0:
      break
    sent += written
  outPos = 0

proc writeChar(ch: char) =
  if outPos == OutBufferSize:
    flushOutput()
  outBuffer[outPos] = ch
  inc(outPos)

proc writeInt64(value: int64) =
  if value == 0'i64:
    writeChar('0')
    return
  var digits: array[32, char]
  var count = 0
  var cur = value
  while cur > 0'i64:
    let quot = cur div 10'i64
    digits[count] = chr(ord('0') + int(cur - quot * 10'i64))
    cur = quot
    inc(count)
  while count > 0:
    dec(count)
    writeChar(digits[count])

proc countShortestPaths(length: int64): int64 =
  let half = length div 2'i64
  if (length and 1'i64) == 0'i64:
    let pairProd = half * (half - 1'i64)
    let quadTerm = half * half + 2'i64 * half - 5'i64
    if (pairProd mod 3'i64) == 0'i64:
      return (pairProd div 3'i64) * quadTerm
    return pairProd * (quadTerm div 3'i64)
  var firstTerm = half
  var secondTerm = half - 1'i64
  var thirdTerm = half + 4'i64
  if (firstTerm mod 3'i64) == 0'i64:
    firstTerm = firstTerm div 3'i64
  elif (secondTerm mod 3'i64) == 0'i64:
    secondTerm = secondTerm div 3'i64
  else:
    thirdTerm = thirdTerm div 3'i64
  return (firstTerm * half) * (secondTerm * thirdTerm)

proc minCorridorLength(requiredPaths: int64): int64 =
  var low = MinCorridor
  var high = MaxCorridor
  while low < high:
    let mid = low + ((high - low) shr 1)
    if countShortestPaths(mid) >= requiredPaths:
      high = mid
    else:
      low = mid + 1'i64
  return low

proc solve() =
  loadAllInput()
  var testCount = 0'i64
  if not readNextInt64(testCount):
    return
  var requiredPaths = 0'i64
  for _ in 0'i64 ..< testCount:
    if not readNextInt64(requiredPaths):
      break
    writeInt64(minCorridorLength(requiredPaths))
    writeChar('\n')
  flushOutput()

solve()
```

## Complexity

Let `N = 100000` be the search bound and `T` be the number of test cases.

| Metric | Bound |
| --- | --- |
| Time | `O(T log N)` |
| Working space | `O(1)` |
| I/O buffers | `O(input bytes)` plus `256 KiB` output buffer |

With `T <= 10` and `log2(100000) < 17`, the solver runs fewer than `170` formula evaluations per file.
