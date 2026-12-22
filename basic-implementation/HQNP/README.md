# HQNP — HQNP Incomputable (SPOJ)

Problem URL: https://www.spoj.com/problems/HQNP/

## Problem

You receive non-negative integers `n`. For each integer, print a valid program in the `HQ0-9+−INCOMPUTABLE?!` language whose final buffer equals `n`.

### Input

- Line 1 holds the integer `T`.
- Each of the next `T` lines holds one non-negative integer `n`.

### Output

Print one single-line program per test case with no whitespace. Any valid program that prints `n` is accepted.

This table lists the stated constraints and judge limits.

| Item | Value |
| --- | --- |
| Test cases `T` | `0 <= T <= 100` |
| Target integer `n` | `0 <= n <= 10^100` |
| Max program length | `10000` commands |
| Max buffer length | `10000` characters |
| Allowed buffer characters | `A-Z`, `a-z`, `0-9` |
| Time limit | `1000 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 bytes` |

### Sample

Input:

```text
3
0
321
4124144
```

Output:

```text
0cccqo
32cc1cccqo
4cc12c4c14cc4cccqo
```

## Idea

Think of a self-quoting template with holes. The command `q` copies the entire source code into the buffer.

The command `o` deletes every character whose 1-based index from the end is prime or a power of two. That always deletes positions `1` through `5`, plus `7`, `8`, `11`, `13`, and so on.

So end every program with `qo` and place the digits of `n` at the surviving indices from the end. Fill every deleted slot before `qo` with the harmless command `c`.

Before `q` runs, the buffer is empty. Every digit `0`–`9` and every `c` leaves an empty buffer empty.

Then `q` loads the full source into the buffer, and `o` erases `qo` and every `c`. Only the digits of `n` remain in exact order.

## Why It Works

1. On an empty buffer, `0`–`9` copy an empty string, and `c` swaps the case of an empty string. So the buffer stays empty until `q` executes.
2. The program contains only digits `0`–`9`, `c`, `q`, and `o`. Every character is alphanumeric, so `q` never injects a forbidden symbol.
3. Index `1` from the end (`o`) is a power of two, and index `2` (`q`) is both prime and a power of two. Command `o` deletes both.
4. Indices `3`, `4`, and `5` are prime or a power of two. Command `o` deletes them too.
5. Every non-prime, non-power-of-two integer `k >= 6` survives `o` in exact order from largest `k` to smallest `k`.
6. The 101st surviving index is `142`, well below the `10000` limit for both program length and buffer length.
7. Leading zeros in the input are stripped before emission, keeping `"0"` for an all-zero number.
8. Non-negative values let the scanner skip non-digits safely because the statement guarantees `0 <= n <= 10^100`.

This table summarizes the key names in the program.

| Term | Meaning |
| --- | --- |
| `fillerCommand` | Harmless command `'c'` placed in deleted slots |
| `quineCommand` | Command `'q'` that copies the program into the buffer |
| `pruneEndCommand` | Command `'o'` that deletes prime and power-of-two end indices |
| `keptPositions` | Growing list of surviving 1-based distances from the end |
| `nextCandidate` | Next integer tested while extending `keptPositions` |

### Worked Example

Consider the sample inputs `0`, `321`, and `4124144`. The first seven surviving end indices are `6, 9, 10, 12, 14, 15, 18`.

This table shows the generated program and final buffer for each sample value.

| Input `n` | Digits | Surviving end indices used | Output program |
| --- | --- | --- | --- |
| `0` | `1` | `6` | `0cccqo` |
| `321` | `3` | `10, 9, 6` | `32cc1cccqo` |
| `4124144` | `7` | `18, 15, 14, 12, 10, 9, 6` | `4cc12c4c14cc4cccqo` |

Trace `32cc1cccqo` step by step.

- Commands `32cc1ccc` run on an empty buffer, so the buffer stays empty.
- Command `q` appends `32cc1cccqo` (length `10`).
- Command `o` deletes end indices `1, 2, 3, 4, 5, 7, 8` (`o, q, c, c, c, c, c`).
- End indices `10, 9, 6` remain, leaving `321`.

## Code

The full program sits in `solution.nim`. It reads all bytes once, scans each digit span, emits each template into a `256 KiB` buffer, and flushes in blocks.

```nim
proc isPrimeOrPowerOfTwo(distanceFromEnd: int): bool =
  if distanceFromEnd <= 0:
    return false
  if (distanceFromEnd and (distanceFromEnd - 1)) == 0:
    return true
  if distanceFromEnd mod 2 == 0:
    return false
  var divisor = 3
  while divisor * divisor <= distanceFromEnd:
    if distanceFromEnd mod divisor == 0:
      return false
    divisor = divisor + 2
  result = true

proc ensureKeptPositions(keptPositions: var seq[int], nextCandidate: var int, neededCount: int) =
  while keptPositions.len < neededCount:
    if not isPrimeOrPowerOfTwo(nextCandidate):
      keptPositions.add(nextCandidate)
    inc nextCandidate
```

The `appendProgram` procedure walks end indices downward from `programLength` to `3`. It inserts digits at matching `keptPositions` entries, inserts `fillerCommand` elsewhere, and finishes with `qo`.

```nim
proc appendProgram(outputBuffer: var string, inputData: string, spanStart, spanEnd: int,
                   keptPositions: var seq[int], nextCandidate: var int) =
  let digitCount = spanEnd - spanStart
  ensureKeptPositions(keptPositions, nextCandidate, digitCount)
  let programLength = keptPositions[digitCount - 1]
  if outputBuffer.len + programLength + 1 > flushBlockBytes:
    flushOutput(outputBuffer)
  var digitOffset = 0
  var keptIndex = digitCount - 1
  for distanceFromEnd in countdown(programLength, 3):
    if keptIndex >= 0 and distanceFromEnd == keptPositions[keptIndex]:
      outputBuffer.add(inputData[spanStart + digitOffset])
      inc digitOffset
      dec keptIndex
    else:
      outputBuffer.add(fillerCommand)
  outputBuffer.add(quineCommand)
  outputBuffer.add(pruneEndCommand)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    flushOutput(outputBuffer)
```

The `nextDigitSpan` scanner reads each raw number and advances past leading zeros while keeping a single `'0'`.

```nim
proc nextDigitSpan(inputData: string, scanPos: var int, spanStart, spanEnd: var int) =
  let totalLen = inputData.len
  while scanPos < totalLen and (ord(inputData[scanPos]) < firstDigitCode or ord(inputData[scanPos]) > lastDigitCode):
    inc scanPos
  spanStart = scanPos
  while scanPos < totalLen and ord(inputData[scanPos]) >= firstDigitCode and ord(inputData[scanPos]) <= lastDigitCode:
    inc scanPos
  spanEnd = scanPos
  while spanStart + 1 < spanEnd and inputData[spanStart] == '0':
    inc spanStart
```

## Complexity

Let `D <= 101` be the maximum digit length of `n`. Let `M <= 142` be the `D`-th surviving index and `S` be the input size.

- Time: `O(M * sqrt(M) + T * M + S)` total. Extending `keptPositions` happens once across all cases, and each case writes at most `M + 1` bytes.
- Space: `O(S + M + B)` where `B = 262144` bytes is the output buffer size.
