# SEAGOD — Searching God (SPOJ)

Problem URL: https://www.spoj.com/problems/SEAGOD/

## Problem

Given a circular binary string `M` of length `L`, an 8-bit rule `R`, and a round count `N`, replace every bit simultaneously for `N` rounds. In each round, the triple `(left, self, right)` in binary indexes `R` from `0` (`000`) to `7` (`111`).

Read test cases until end of file. Each test case holds four tokens: `L`, `M`, `R`, and `N`. Print the final binary string `M` on one line per test case.

These constraints and judge limits govern the program.

| Item | Value |
| :--- | :--- |
| Message length `L` | `0 < L <= 10000` |
| Rule length `R` | `8` binary characters |
| Rounds `N` | `0 <= N <= 10000` |
| Input termination | Read until EOF |
| Time limit | `1000 ms` |
| Memory limit | `1536 MB` |
| Source cap | `50000 B` |

The byte count and round count together reach `10^8` updates per large test case.

Sample input:

```text
5
10111
10101010
1
10
1011010101
11100010
2
```

Sample output:

```text
10000
1011010101
```

## Idea

Treat each 64-bit integer as a row of 64 switches updated by one bitwise pull instead of flipping one switch at a time. Pack the message `M` into 64-bit words and convert the rule `R` into its Algebraic Normal Form (XOR-and-AND polynomial) masks. Each round computes 64 next bits at once in `O(L / 64)` steps, for `O(N * L / 64)` work per test case.

A cell-by-cell simulation takes `O(N * L)` steps per test case and risks timing out when many maximum cases appear together. Packing 64 bits per word and stopping early when a round makes no change cuts the inner work sharply.

## Why It Works

1. Store bit `i` of `M` at bit `i and 63` inside `currentWords[i shr 6]` so cell indices match word positions directly.
2. Build `leftWord` by shifting `curWord` left by `1` and feeding the previous word's top bit (`bit 63`) into bit `0`. For the first word, feed the ring's final cell (`lastCellBit`) into bit `0`.
3. Build `rightWord` by shifting `curWord` right by `1` and feeding the next word's bottom bit (`bit 0`) into bit `63`. For the last word, feed cell `0` (`firstCellBit`) into `lastBitIdx`.
4. Mask the last word with `lastMask = allOneBits shr (63 - lastBitIdx)` so unused upper bits always remain `0`. When `L = 1`, `lastWordIdx = 0` and `lastBitIdx = 0`, so both neighbors point back to bit `0`.
5. Run a 3-pass Fast Möbius Transform (in-place XOR pairing across steps `1`, `2`, and `4`) on the 8 rule masks `anfMasks[0..7]` to get coefficients `coef0..coef7`.
6. Evaluate all 64 cells using seven ANDs and seven XORs, tracking `diffBits` across words to stop early at any fixed point.

Each term in the word update matches one level of the 3-variable binary polynomial.

| Expression | Role |
| :--- | :--- |
| `rightSlice0 = coef0 xor (coef1 and rightWord)` | Partial result when `left = 0, mid = 0` |
| `rightSlice1 = coef2 xor (coef3 and rightWord)` | Contribution toggled by `mid` when `left = 0` |
| `rightSlice2 = coef4 xor (coef5 and rightWord)` | Contribution toggled by `left` when `mid = 0` |
| `rightSlice3 = coef6 xor (coef7 and rightWord)` | Contribution toggled by `left and mid` |
| `midSlice0 = rightSlice0 xor (rightSlice1 and curWord)` | Rule output for `left = 0` |
| `midSlice1 = rightSlice2 xor (rightSlice3 and curWord)` | Difference added when `left = 1` |
| `updatedWord = midSlice0 xor (midSlice1 and leftWord)` | Final 64-bit next state for all 64 cells |

For every triple `(left, mid, right)`, the XOR cancellation recovers the exact original rule bit `R[4*left + 2*mid + right]`.

For Sample 1, `M = 10111`, `R = 10101010`, and `N = 1`. The Fast Möbius Transform turns `R` into `[1, 1, 0, 0, 0, 0, 0, 0]`, which equals `1 xor right`. This table shows every circular triple and its new bit.

| Position | Left | Self | Right | Triple | Index | New Bit |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `0` | `1` | `1` | `0` | `110` | `6` | `1` |
| `1` | `1` | `0` | `1` | `101` | `5` | `0` |
| `2` | `0` | `1` | `1` | `011` | `3` | `0` |
| `3` | `1` | `1` | `1` | `111` | `7` | `0` |
| `4` | `1` | `1` | `1` | `111` | `7` | `0` |

Reading the new bits from position `0` to position `4` yields `10000`, matching Sample 1.

## Code

Bulk input reader and token scanner — reads stdin once and scans integers and token spans without allocating substrings:

```nim
proc readAllInput(): string =
  var lineBuffer = newStringOfCap(16384)
  result = newStringOfCap(262144)
  while readLine(stdin, lineBuffer):
    result.add(lineBuffer)
    result.add('\n')

proc nextInt(rawInput: string; cursor: var int; found: var bool): int =
  let totalLen = rawInput.len
  while cursor < totalLen and isSpace(rawInput[cursor]):
    cursor += 1
  if cursor >= totalLen:
    found = false
    return 0
  var value = 0
  while cursor < totalLen and not isSpace(rawInput[cursor]):
    value = value * 10 + (int(rawInput[cursor]) - asciiZero)
    cursor += 1
  found = true
  result = value

proc nextTokenRange(rawInput: string; cursor: var int; startPos: var int; endPos: var int) =
  let totalLen = rawInput.len
  while cursor < totalLen and isSpace(rawInput[cursor]):
    cursor += 1
  startPos = cursor
  while cursor < totalLen and not isSpace(rawInput[cursor]):
    cursor += 1
  endPos = cursor
```

`isSpace` skips blank lines, tabs, spaces, and carriage returns. `found` turns `false` at EOF so the loop exits cleanly without a trailing newline requirement. Cost is `O(input bytes)`.

Bit packing and final-word mask — loads `M` into `currentWords` and builds a shift-safe mask for unused bits:

```nim
    let wordCount = (bitCount + 63) shr 6
    if wordCount > currentWords.len:
      currentWords.setLen(wordCount)
      nextWords.setLen(wordCount)

    for wordIndex in 0 ..< wordCount:
      currentWords[wordIndex] = 0'u64
    for charIndex in 0 ..< bitCount:
      if rawInput[msgStart + charIndex] == '1':
        let wordIndex = charIndex shr 6
        let bitIndex = charIndex and 63
        currentWords[wordIndex] = currentWords[wordIndex] or (1'u64 shl bitIndex)

    let lastWordIdx = wordCount - 1
    let lastBitIdx = (bitCount - 1) and 63
    let lastMask = allOneBits shr (63 - lastBitIdx)
```

`wordCount` is `ceil(L / 64)` and `lastWordIdx` points to the final packed word. Using `allOneBits shr (63 - lastBitIdx)` avoids a 64-bit shift overflow when `L` divides `64`. Cost is `O(L)`.

Fast Möbius Transform — converts the 8 rule characters into 8 all-zero or all-one ANF masks:

```nim
      for ruleIndex in 0 .. 7:
        anfMasks[ruleIndex] = if rawInput[ruleStart + ruleIndex] == '1': allOneBits else: 0'u64
      anfMasks[1] = anfMasks[1] xor anfMasks[0]
      anfMasks[3] = anfMasks[3] xor anfMasks[2]
      anfMasks[5] = anfMasks[5] xor anfMasks[4]
      anfMasks[7] = anfMasks[7] xor anfMasks[6]
      anfMasks[2] = anfMasks[2] xor anfMasks[0]
      anfMasks[3] = anfMasks[3] xor anfMasks[1]
      anfMasks[6] = anfMasks[6] xor anfMasks[4]
      anfMasks[7] = anfMasks[7] xor anfMasks[5]
      anfMasks[4] = anfMasks[4] xor anfMasks[0]
      anfMasks[5] = anfMasks[5] xor anfMasks[1]
      anfMasks[6] = anfMasks[6] xor anfMasks[2]
      anfMasks[7] = anfMasks[7] xor anfMasks[3]
```

This runs only when `roundCount > 0`. The twelve XOR lines transform the truth table in place with no branches. Cost is `O(1)`.

Word-parallel round loop — updates full words, wraps the final word back to cell `0`, and stops early at fixed points:

```nim
      for roundIndex in 0 ..< roundCount:
        let firstCellBit = currentWords[0] and 1'u64
        var prevWordTail = (currentWords[lastWordIdx] shr lastBitIdx) and 1'u64
        var diffBits = 0'u64

        for wordIndex in 0 ..< lastWordIdx:
          let curWord = currentWords[wordIndex]
          let leftWord = (curWord shl 1) or prevWordTail
          let rightWord = (curWord shr 1) or (currentWords[wordIndex + 1] shl 63)
          prevWordTail = curWord shr 63
          let rightSlice0 = coef0 xor (coef1 and rightWord)
          let rightSlice1 = coef2 xor (coef3 and rightWord)
          let rightSlice2 = coef4 xor (coef5 and rightWord)
          let rightSlice3 = coef6 xor (coef7 and rightWord)
          let midSlice0 = rightSlice0 xor (rightSlice1 and curWord)
          let midSlice1 = rightSlice2 xor (rightSlice3 and curWord)
          let updatedWord = midSlice0 xor (midSlice1 and leftWord)
          nextWords[wordIndex] = updatedWord
          diffBits = diffBits or (updatedWord xor curWord)

        let curWord = currentWords[lastWordIdx]
        let leftWord = (curWord shl 1) or prevWordTail
        let rightWord = (curWord shr 1) or (firstCellBit shl lastBitIdx)
        let rightSlice0 = coef0 xor (coef1 and rightWord)
        let rightSlice1 = coef2 xor (coef3 and rightWord)
        let rightSlice2 = coef4 xor (coef5 and rightWord)
        let rightSlice3 = coef6 xor (coef7 and rightWord)
        let midSlice0 = rightSlice0 xor (rightSlice1 and curWord)
        let midSlice1 = rightSlice2 xor (rightSlice3 and curWord)
        let updatedWord = (midSlice0 xor (midSlice1 and leftWord)) and lastMask
        nextWords[lastWordIdx] = updatedWord
        diffBits = diffBits or (updatedWord xor curWord)

        swap(currentWords, nextWords)
        if diffBits == 0'u64:
          break
```

`prevWordTail` carries the bit leaving word `wordIndex` into word `wordIndex + 1`. Keeping the last word outside the inner loop avoids a per-word branch and handles `wordCount = 1` automatically. Cost is `O(N * L / 64)`.

Buffered bit writer — unpacks `currentWords` into `outputBuffer` and flushes in 256 KiB blocks:

```nim
    let baseLen = outputBuffer.len
    outputBuffer.setLen(baseLen + bitCount + 1)
    var outPos = baseLen
    for wordIndex in 0 ..< lastWordIdx:
      let wordVal = currentWords[wordIndex]
      for bitIndex in 0 .. 63:
        outputBuffer[outPos] = char(asciiZero + int((wordVal shr bitIndex) and 1'u64))
        outPos += 1
    let tailWord = currentWords[lastWordIdx]
    for bitIndex in 0 .. lastBitIdx:
      outputBuffer[outPos] = char(asciiZero + int((tailWord shr bitIndex) and 1'u64))
      outPos += 1
    outputBuffer[outPos] = '\n'

    if outputBuffer.len >= flushThreshold:
      write(stdout, outputBuffer)
      outputBuffer.setLen(0)
```

`outPos` advances sequentially through the pre-sized slice without repeated reallocations. Reusing `outputBuffer` via `setLen(0)` keeps output memory bounded by `flushThreshold`. Cost is `O(L)` per test case.

## Complexity

This table lists the time and space cost of each phase for one test case with message length `L` and round count `N`.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input read and scan | `O(L)` | `O(total input)` |
| Bit packing | `O(L)` | `O(L / 64)` |
| Rule ANF transform | `O(1)` | `O(1)` |
| Bit-parallel rounds | `O(N * L / 64)` | `O(L / 64)` |
| Unpacking and flush | `O(L)` | `O(flushThreshold)` |
| **Total per case** | **`O(L + N * L / 64)`** | **`O(total input + flushThreshold)`** |

Total word storage stays around `160` 64-bit words (`1.3 KB`) for `L <= 10000`, and `outputBuffer` flushes every `262144` bytes.

A naive cell-by-cell simulation takes `O(N * L)` time per test case, performing 64 times more loop iterations in the inner sweep. Word-parallel evaluation keeps maximum-size test runs comfortably inside the `1000 ms` limit.
