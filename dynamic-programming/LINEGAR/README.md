# LINEGAR — Linear Garden (SPOJ)

https://www.spoj.com/problems/LINEGAR/

## Problem

You receive a length `N`, a modulus `M`, and a string of `N` characters from `{L, P}`. A string is balanced when every contiguous substring has at most two more `L` than `P` or two more `P` than `L`. Find the 1-based alphabetical position (rank) of the given string among all balanced strings of length `N`, modulo `M`.

Input gives three lines:
- Line 1: integer `N`.
- Line 2: integer `M`.
- Line 3: balanced string of length `N` made of `L` and `P`.

Output prints one integer from `0` to `M - 1`, followed by a newline.

This table lists the stated constraints and judge limits.

| Parameter | Limit |
| :--- | :--- |
| Plant count `N` | `1 <= N <= 1,000,000` |
| Modulus `M` | `7 <= M <= 10,000,000` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The sample input gives `N = 5`, `M = 7`, and `PLPPL`.

```text
5
7
PLPPL
```

The sample output is `5`, because `PLPPL` is garden number `12` and `12 mod 7 = 5`.

```text
5
```

## Idea

Think of counting dictionary pages before a word by summing the words that start with an earlier letter. Here, `L` comes before `P`. Whenever the string has `P` at index `plantIndex`, we test placing `L` instead and add the count of balanced completions.

Treat `L` as `+1` and `P` as `-1` to track a running prefix balance. A string is balanced when the highest balance minus the lowest balance never exceeds `2`. From any valid state, the number of balanced completions depends only on powers of two, so each position takes constant time.

A naive search explores up to exponentially many strings, which fails long before `N = 1,000,000`. Direct powers of two turn the whole rank calculation into one linear pass.

## Why It Works

1. Let `curBalance` be the prefix sum after reading some plants, with initial value `0`. Every substring balance equals the difference between two prefix balances.
2. Thus, a string is balanced if and only if `maxBalance - minBalance <= 2` across all prefixes.
3. Let `trySpan = tryMax - minBalance` be the span after placing `L` at `plantIndex`, with `remaining = N - 1 - plantIndex` positions left.
4. When `trySpan == 2`, the balance stays inside a fixed interval of width `2` (`{lo, lo+1, lo+2}`). From the middle value `lo + 1`, every odd step chooses either edge and the next step returns to the middle. That gives `2^ceil(remaining / 2)` completions.
5. From an edge value (`lo` or `lo + 2`), the first step is forced to the middle if `remaining >= 1`. That leaves `2^floor(remaining / 2)` completions.
6. When `trySpan == 1`, the walk stays inside `[lo - 1, lo + 1]` or `[lo, lo + 2]`, sharing one alternating walk inside `[lo, lo + 1]`. By inclusion-exclusion, the count is `2^ceil(remaining / 2) + 2^floor(remaining / 2) - 1`.
7. When `trySpan > 2`, placing `L` breaks balance, so it contributes `0` completions.
8. When `M` is a power of two, both `powTwo[halfUp]` and `powTwo[halfDown]` can be `0`. Adding `M` when `addCount < 0` keeps every term in `[0, M - 1]`.

This table lists the closed-form completion counts for every valid branch.

| Span after `L` | Relative position | Completions for `remaining` steps |
| :--- | :--- | :--- |
| `trySpan == 1` | `0` or `1` | `(2^halfUp + 2^halfDown - 1) mod M` |
| `trySpan == 2` | `1` (middle) | `2^halfUp mod M` |
| `trySpan == 2` | `0` or `2` (edge) | `2^halfDown mod M` |
| `trySpan > 2` | any | `0` |

Here `halfUp = (remaining + 1) div 2` and `halfDown = remaining div 2`.

The table below traces the sample `PLPPL` (`N = 5`, `M = 7`) starting at `gardenRank = 1`.

| `plantIndex` | Plant | Trial `(min, max, bal)` | `trySpan` | `remaining` | Exact count | Added mod `7` | `gardenRank` mod `7` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `0` | `P` | `(0, 1, 1)` | `1` | `4` | `7` | `0` | `1` |
| `1` | `L` | skipped | `-` | `-` | `0` | `0` | `1` |
| `2` | `P` | `(-1, 1, 1)` | `2` | `2` | `2` | `2` | `3` |
| `3` | `P` | `(-1, 0, 0)` | `1` | `1` | `2` | `2` | `5` |
| `4` | `L` | skipped | `-` | `-` | `0` | `0` | `5` |

The exact counts sum to `1 + 7 + 2 + 2 = 12`, and `12 mod 7 = 5`.

## Code

Bulk input reading loads stdin once with doubling storage growth.

```nim
proc readAllInput() =
  while true:
    if inputLength == inputData.len:
      inputData.setLen(inputData.len * 2)
    let bytesRead = stdin.readBuffer(addr inputData[inputLength], inputData.len - inputLength)
    if bytesRead <= 0:
      break
    inputLength += bytesRead
```

Doubling keeps total copy work linear even for a megabyte string. Stopping when `bytesRead <= 0` handles EOF with or without a trailing newline.

The scanner reads integers and plant letters without splitting or allocating tokens.

```nim
proc readNextInt(): int =
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue >= firstDigitValue and byteValue <= firstDigitValue + 9:
      break
    inc scanPos
  var parsedValue = 0
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue < firstDigitValue or byteValue > firstDigitValue + 9:
      break
    parsedValue = parsedValue * 10 + (byteValue - firstDigitValue)
    inc scanPos
  result = parsedValue

proc readNextPlant(): char =
  while scanPos < inputLength:
    let plantChar = inputData[scanPos]
    inc scanPos
    if plantChar == 'L' or plantChar == 'P':
      return plantChar
  result = 'L'
```

Skipping non-digit bytes handles blank lines, tabs, leading spaces, and CRLF line endings. Each input byte is visited at most once in `O(inputLength)` time.

Output buffering writes into one string and flushes at `flushBlockBytes` (`262144` bytes).

```nim
proc appendLine(value: int) =
  outputBuffer.add($value)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)
```

One final flush writes the remaining bytes in a single call.

Precomputing powers of two up to `halfLimit = (plantCount + 1) div 2` avoids division and exponentiation.

```nim
  let halfLimit = (plantCount + 1) div 2
  var powTwo = newSeq[int32](halfLimit + 1)
  powTwo[0] = 1
  for stepIndex in 1..halfLimit:
    var doubled = int(powTwo[stepIndex - 1]) + int(powTwo[stepIndex - 1])
    if doubled >= modulus:
      doubled -= modulus
    powTwo[stepIndex] = int32(doubled)
```

Each entry fits in `int32` because `modulus <= 10,000,000`. Subtracting `modulus` on overflow replaces a modulo instruction.

The main loop updates the balance envelope and adds valid `L`-branch counts when seeing `P`.

```nim
  var minBalance = 0
  var maxBalance = 0
  var curBalance = 0
  var gardenRank = 1
  for plantIndex in 0..<plantCount:
    let plantChar = readNextPlant()
    if plantChar == 'P':
      let tryBalance = curBalance + 1
      let tryMax = if tryBalance > maxBalance: tryBalance else: maxBalance
      let trySpan = tryMax - minBalance
      if trySpan <= maxBalanceSpan:
        let remaining = plantCount - 1 - plantIndex
        let halfUp = (remaining + 1) div 2
        let halfDown = remaining div 2
        var addCount = 0
        if trySpan == 1:
          addCount = int(powTwo[halfUp]) + int(powTwo[halfDown]) - 1
          if addCount < 0:
            addCount += modulus
          elif addCount >= modulus:
            addCount -= modulus
        else:
          if tryBalance - minBalance == 1:
            addCount = int(powTwo[halfUp])
          else:
            addCount = int(powTwo[halfDown])
        gardenRank += addCount
        if gardenRank >= modulus:
          gardenRank -= modulus
      dec curBalance
      if curBalance < minBalance:
        minBalance = curBalance
    else:
      inc curBalance
      if curBalance > maxBalance:
        maxBalance = curBalance
```

The `trySpan <= maxBalanceSpan` guard prevents counting illegal `L` prefixes. The `addCount < 0` check fixes negative wrap when `M` is a power of two.

## Complexity

This table breaks down time and space across each phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Bulk input read | `O(N)` | `O(N)` |
| Power-of-two table | `O(N)` | `O(N)` (`~2 MB` at max `N`) |
| Single-pass ranking | `O(N)` | `O(1)` |
| Buffered output | `O(log M)` | `O(1)` |
| Total | `O(N)` | `O(N)` |

Total time is `O(N)` and total memory is `O(N)`. By contrast, enumerating balanced gardens takes exponential time `O(2^(N/2))`.

Both time and memory grow strictly linearly with `N`.
