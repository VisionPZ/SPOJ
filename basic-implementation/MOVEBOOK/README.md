# MOVEBOOK — Move the books (SPOJ)

https://www.spoj.com/problems/MOVEBOOK/

## Problem

An infinite strip of cells numbered from `1` holds `N` books at distinct increasing positions. Before Sheldon moves first, Leonard adds two positive gaps `a` and `c`, and Sheldon adds a middle positive gap `b` between them.

Each turn, a player moves the topmost book from any cell left without jumping over another occupied cell, stacking if needed. The player with no legal move loses, and Leonard wants the `K`-th smallest pair `(a, c)` that beats every choice of `b`.

Input starts with `T`, followed by `T` cases. Each case gives `N` and `K`, then `N` increasing book positions on separate lines.

Output one line per case with the `K`-th winning pair `a c`, or `Impossible` if fewer than `K` exist.

This table lists the statement bounds and judge limits.

| Item | Limit |
| :--- | :--- |
| Test cases `T` | `<= 50` |
| Books `N` | `<= 1000` |
| Rank `K` | `<= 10^8` |
| Book position | signed 32-bit integer (`>= 1`) |
| Time limit | `1000 ms` |
| Memory limit | `1536 MB` |
| Source cap | `50000 B` |

The sample below shows one book at cell `1` and asks for the first winning pair.

```text
1
1 1
1
```

The matching output gives the smallest pair of positive integers.

```text
1 1
```

## Idea

The game behaves like coins sliding down a staircase where every other step holds the real score. Counting gaps from the right puts Leonard's `c` and `a` on odd steps and Sheldon's `b` on an even step, so `b` cancels out.

Compute `nimXor` (the bitwise XOR of odd-indexed gaps from the right among the initial books) in one linear pass. Pick the `K`-th positive `firstGap` unequal to `nimXor`, then set `secondGap = firstGap xor nimXor`.

A naive search explores every move sequence and every `b` value, which blows up exponentially. Streaming the gaps finishes each book in `O(1)` time with zero arrays.

## Why It Works

Number the sorted book positions `p_1 <= p_2 <= ... <= p_m` with a virtual wall `p_0 = 1`. Define gap `g_i = p_i - p_{i-1}` for every `i` from `1` to `m`.

1. Moving the topmost book left by `d` cells lowers its gap `g_i` by `d`. It raises the next gap `g_{i+1}` by `d`.
2. Label gaps right to left as `s_1 = g_m` through `s_m = g_1`. Every move shifts stones from `s_r` to `s_{r-1}`, or off the board.
3. This is Staircase Nim: the mover loses exactly when the XOR of odd piles `s_1, s_3, s_5, ...` equals `0`.
4. Adding `a`, `b`, and `c` places `c` and `a` on odd piles, while `b` lands on `s_2`. Thus `b` drops out.
5. Leonard wins for every `b >= 1` exactly when `c xor a xor nimXor = 0`, meaning `c = a xor nimXor`.
6. Positive `a` and `c` allow every `a >= 1` except `a = nimXor`. Infinitely many pairs exist, so `Impossible` never occurs.

This table maps each variable in the final formula to its role.

| Term | Formula | Role |
| :--- | :--- | :--- |
| `nimXor` | XOR of `g_{N-1}, g_{N-3}, ...` | Combined score of the initial odd gaps from the right |
| `wantEvenIndex` | `(bookCount and 1) == 0` | Selects 0-based gap indices matching the parity of `N - 2` |
| `firstGap` | `targetRank` or `targetRank + 1` | `K`-th positive integer after skipping `nimXor` when `nimXor > 0` |
| `secondGap` | `firstGap xor nimXor` | Unique positive partner forcing the starting XOR to `0` |

This worked trace checks `N = 4`, `K = 3`, and positions `2, 5, 9, 10`.

| Step | Expression | Value |
| :--- | :--- | :--- |
| Initial gaps | `[2-1, 5-2, 9-5, 10-9]` | `[1, 3, 4, 1]` |
| Odd gaps from right | `g_3 = 4`, `g_1 = 1` | `nimXor = 4 xor 1 = 5` |
| Valid `firstGap` list | positive integers excluding `5` | `1, 2, 3, 4, 6, ...` |
| Pick `K = 3` | `3 < 5` so keep `3` | `firstGap = 3` |
| Compute partner | `3 xor 5` | `secondGap = 6` |
| Output line | `firstGap secondGap` | `3 6` |

All gaps fit inside signed 64-bit integers (`int64`), preventing overflow even near `2^31 - 1`. The sample `1 1` matches `nimXor = 0`, where `firstGap = 1` and `secondGap = 1`.

## Code

Input reader pulls raw bytes in `64 KiB` chunks into one contiguous buffer.

```nim
proc readAllInput(): string =
  result = newStringOfCap(flushBlockBytes)
  var readChunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr readChunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let oldLength = result.len
    result.setLen(oldLength + bytesRead)
    copyMem(addr result[oldLength], addr readChunk[0], bytesRead)
```

This avoids per-line syscall overhead and handles missing trailing newlines or CRLF endings. Total cost is linear in input bytes.

Integer scanner walks `inputData` by index without splitting strings or allocating tokens.

```nim
proc nextInt64(inputData: string, scanPos: var int): int64 =
  let dataLength = inputData.len
  while scanPos < dataLength:
    let currentChar = inputData[scanPos]
    if (currentChar >= '0' and currentChar <= '9') or currentChar == '-':
      break
    inc scanPos
  var isNegative = false
  if scanPos < dataLength and inputData[scanPos] == '-':
    isNegative = true
    inc scanPos
  var value: int64 = 0
  while scanPos < dataLength:
    let digit = int(inputData[scanPos]) - zeroDigitCode
    if digit < 0 or digit > 9:
      break
    value = value * 10 + digit.int64
    inc scanPos
  if isNegative:
    result = -value
  else:
    result = value
```

It skips arbitrary blank lines, spaces, and tabs while returning exact `int64` values. Using `int64` prevents overflow on leading zeros or 32-bit edge values.

The solver loop streams `bookCount` positions, folds matching gaps into `nimXor`, and computes the pair.

```nim
proc solve() =
  let inputData = readAllInput()
  var scanPos = 0
  let caseCount = nextInt64(inputData, scanPos).int
  var outputBuffer = newStringOfCap(flushBlockBytes)
  for caseIndex in 0 ..< caseCount:
    let bookCount = nextInt64(inputData, scanPos).int
    let targetRank = nextInt64(inputData, scanPos)
    let wantEvenIndex = (bookCount and 1) == 0
    var previousPos: int64 = 1
    var nimXor: int64 = 0
    for bookIndex in 0 ..< bookCount:
      let currentPos = nextInt64(inputData, scanPos)
      if bookIndex < bookCount - 1:
        let indexIsEven = (bookIndex and 1) == 0
        if indexIsEven == wantEvenIndex:
          nimXor = nimXor xor (currentPos - previousPos)
      previousPos = currentPos
    var firstGap = targetRank
    if nimXor > 0 and targetRank >= nimXor:
      firstGap = targetRank + 1
    let secondGap = firstGap xor nimXor
    outputBuffer.add($firstGap)
    outputBuffer.add(' ')
    outputBuffer.add($secondGap)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
```

Checking `nimXor > 0` stops the skip from firing when `nimXor` equals zero. Output collects inside `outputBuffer` and flushes in `256 KiB` blocks with one final write.

## Complexity

Let `B` be the total input byte count and `S` be the sum of `N` across all `T` cases.

This table breaks down time and space across each phase of execution.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Bulk input read | `O(B)` | `O(B)` |
| Gap parity XOR scan | `O(S)` | `O(1)` |
| Pair lookup per case | `O(T)` | `O(1)` |
| Buffered output write | `O(T)` | `O(min(output, 256 KiB))` |
| Total | `O(B + S)` | `O(B)` |

With `T <= 50` and `N <= 1000`, `S` stays under `50000` operations per input. A naive game-tree search over `(a, b, c)` explores exponentially many states and times out immediately.
